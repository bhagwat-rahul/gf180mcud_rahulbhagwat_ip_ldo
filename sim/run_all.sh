#!/usr/bin/env bash
# One-command LDO characterization.
#
# Run inside the IIC-OSIC container after `iic-pdk gf180mcuD`:
#
#   ./sim/run_all.sh --full --jobs 8
#   make sim
#
# The broad matrix, exact load-step check, stability validation, plots and a
# small results/ bundle are produced.  Known failing gates are reported, not
# hidden: the script continues to the summary and exits nonzero at the end.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

MODE=full
JOBS="${JOBS:-8}"
WORK="$ROOT/.amp/in/run-all"
RESULTS="$ROOT/results"
LOAD_STEPS=nominal
REUSE=0
STABILITY=1
EXTRA_TESTS=1

usage() {
    cat <<EOF
Usage: $0 [--full|--quick] [--jobs N] [--out DIR] [--results DIR]
          [--load-steps nominal|full|skip] [--reuse] [--no-stability]
          [--no-extra]

  --full             5 corners x 3 temperatures x 3 supplies (default)
  --quick            typical / 27 C / 3.3 V only
  --jobs N           parallel ngspice jobs (default $JOBS)
  --out DIR          raw work directory (default .amp/in/run-all)
  --results DIR      local summary bundle (default results)
  --load-steps MODE  nominal (default), full 270-case matrix, or skip
  --reuse            keep an existing run/results.json and rerun the rest
  --no-stability     skip check_stability.py
  --no-extra         skip PSRR, line-regulation and noise benches

The script must run inside the IIC-OSIC tools container with PDK_ROOT set
(usually after `iic-pdk gf180mcuD`).
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --full) MODE=full; shift ;;
        --quick) MODE=quick; shift ;;
        --jobs) JOBS="$2"; shift 2 ;;
        --out) WORK="$2"; shift 2 ;;
        --results) RESULTS="$2"; shift 2 ;;
        --load-steps) LOAD_STEPS="$2"; shift 2 ;;
        --reuse) REUSE=1; shift ;;
        --no-stability) STABILITY=0; shift ;;
        --no-extra) EXTRA_TESTS=0; shift ;;
        -h|--help) usage; exit 0 ;;
        *) echo "unknown argument: $1" >&2; usage >&2; exit 2 ;;
    esac
done

case "$LOAD_STEPS" in nominal|full|skip) ;; *) echo "bad --load-steps $LOAD_STEPS" >&2; exit 2 ;; esac
[[ "$JOBS" =~ ^[1-9][0-9]*$ ]] || { echo "--jobs must be positive" >&2; exit 2; }

export PDK_ROOT="${PDK_ROOT:-/foss/pdks}"
# This repository is GF180MCU-D only. A stale PDK variable from another
# project would otherwise be copied into the manifest.
export PDK=gf180mcuD
mkdir -p "$WORK" "$RESULTS"

for tool in python3 ngspice xschem; do
    command -v "$tool" >/dev/null 2>&1 || {
        echo "missing $tool; run inside the IIC-OSIC container after 'iic-pdk gf180mcuD'" >&2
        exit 2
    }
done
[[ -f "$PDK_ROOT/$PDK/libs.tech/ngspice/sm141064.spice" ]] || {
    echo "GF180MCU-D models not found under $PDK_ROOT/$PDK" >&2
    exit 2
}

echo "[run_all] root=$ROOT"
echo "[run_all] mode=$MODE jobs=$JOBS load-steps=$LOAD_STEPS extra=$EXTRA_TESTS pdk=$PDK_ROOT/$PDK"

# Never publish an earlier pass when a bench aborts before writing its JSON.
rm -f "$RESULTS/SUMMARY.md" "$RESULTS/manifest.json" "$WORK/stability/ERROR.txt" || exit 2
for name in loopgain run load-steps psrr slot-psrr line noise stability; do
    if [[ "$name" == run && "$REUSE" == 1 && -f "$WORK/run/results.json" ]]; then
        continue
    fi
    rm -f "$WORK/$name.exit" "$WORK/$name/results.json" "$RESULTS/$name/results.json" || exit 2
done

failed=0
run_step() {
    local name="$1"
    shift
    echo "[run_all] $name: $*"
    "$@" >"$WORK/$name.log" 2>&1
    local code=$?
    printf '%s\n' "$code" >"$WORK/$name.exit" || exit 2
    if [[ "$code" == 0 ]]; then
        echo "PASS  $name"
    else
        echo "FAIL  $name (exit $code): $WORK/$name.log"
        failed=1
    fi
    return 0
}

# 1. Analytical loop-gain controls (no PDK needed).
run_step loopgain python3 sim/check_loopgain.py --out "$WORK/loopgain"
run_step load-codes python3 sim/check_load_codes.py

# 2. Broad DC/AC/dropout/transient/startup/PGOOD matrix.
if [[ "$REUSE" == 1 && -f "$WORK/run/results.json" ]]; then
    echo "[run_all] reuse $WORK/run/results.json"
    [[ -f "$WORK/run.exit" && "$(cat "$WORK/run.exit")" == 0 ]] || failed=1
else
    if [[ "$MODE" == full ]]; then
        run_step run python3 sim/run.py --full --jobs "$JOBS" --out "$WORK/run"
    else
        run_step run python3 sim/run.py --jobs "$JOBS" --out "$WORK/run"
    fi
fi

# 3. Independent exact 0<->100 mA / 100 ns load-step check.
if [[ "$LOAD_STEPS" == nominal ]]; then
    run_step load-steps python3 sim/check_load_steps.py \
        --jobs "$JOBS" --out "$WORK/load-steps"
elif [[ "$LOAD_STEPS" == full ]]; then
    run_step load-steps python3 sim/check_load_steps.py \
        --jobs "$JOBS" --corners typical ff ss fs sf \
        --temps -40 27 125 --volts 3.0 3.3 3.6 \
        --caps-pf 10 100 300 --out "$WORK/load-steps"
else
    echo "[run_all] load-steps skipped"
fi

# 3b. Additional LDO characterization: PSRR, line regulation/transient, noise.
if [[ "$EXTRA_TESTS" == 1 ]]; then
    extra=()
    [[ "$MODE" == full ]] && extra+=(--full)
    run_step psrr python3 sim/check_psrr.py \
        --jobs "$JOBS" "${extra[@]}" --out "$WORK/psrr"
    if [[ "$MODE" == full ]]; then
        run_step slot-psrr python3 sim/check_psrr.py \
            --slot-pex --jobs "$JOBS" --out "$WORK/slot-psrr"
    fi
    run_step line python3 sim/check_line.py \
        --jobs "$JOBS" "${extra[@]}" --out "$WORK/line"
    run_step noise python3 sim/check_noise.py \
        --jobs "$JOBS" "${extra[@]}" --out "$WORK/noise"
fi

# 4. Numerical stability validation of the saved full-matrix decks.
if [[ "$STABILITY" == 1 && -f "$WORK/run/results.json" ]]; then
    run_step stability python3 sim/check_stability.py \
        "$WORK/run" --out "$WORK/stability" --jobs "$JOBS"
    if [[ -f "$WORK/stability.exit" && "$(cat "$WORK/stability.exit")" != 0 ]]; then
        mkdir -p "$WORK/stability"
        tail -25 "$WORK/stability.log" >"$WORK/stability/ERROR.txt" 2>/dev/null || true
    fi
fi

# 5. Plots and editable-sheet renders.
if [[ -f "$WORK/run/results.json" ]]; then
    run_step plots python3 sim/plot.py "$WORK/run" --out "$WORK/artifacts"
    run_step schematics python3 sim/render.py --out "$WORK/artifacts"
fi

# 6. Local measurements and manifest.
run_step summarize python3 sim/summarize.py \
    --work "$WORK" --out "$RESULTS" --mode "$MODE" --load-steps "$LOAD_STEPS"

# 7. Design-review figure pack from the same raw run.
run_step review python3 sim/make_review_plots.py --results "$RESULTS"

if [[ -f "$RESULTS/SUMMARY.md" ]]; then
    echo "[run_all] summary: $RESULTS/SUMMARY.md"
else
    echo "Missing summary: see $WORK/summarize.log" >&2
    failed=1
fi
exit "$failed"
