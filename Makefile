JOBS ?= 8
SAMPLES ?= 100
DC_SAMPLES ?= 300
STEP_SAMPLES ?= 30
EXT_OUT ?= verification/extended
EXT_FLAGS ?=
FIRST_SEED ?= 1
MC_OUT ?= verification/mc
MC_FLAGS ?=
export PDK_ROOT ?= /foss/pdks
export PDK = gf180mcuD
WORK := .amp/in/benches
RESULTS ?= results
REPORT ?= verification/performance

.PHONY: help test sim sim-full test-quick sim-quick sim-reuse review report verify-layout
.PHONY: test-dc test-stability test-transient test-line test-psrr test-noise test-load
.PHONY: test-mc test-mc-full test-mismatch test-process test-combined
.PHONY: test-package test-extended test-pvt-extra test-mc-targeted test-pilot

help: ## List commands (default; no simulation)
	@awk -F ':.*## ' '/^[a-z-]+:.*## / {printf "  make %-16s %s\n", $$1, $$2}' Makefile

test: sim-full ## Full electrical suite (JOBS=8 by default)
test-quick: sim-quick ## Smaller suite in results/quick
sim: sim-full

sim-full:
	./sim/run_all.sh --full --load-steps full --jobs $(JOBS)

sim-quick:
	./sim/run_all.sh --quick --jobs $(JOBS) --out .amp/in/run-quick --results results/quick

sim-reuse:
	./sim/run_all.sh --full --reuse --jobs $(JOBS)

test-dc: ## RUN and standby DC sweeps, IQ and dropout
	python3 sim/run.py --full --dc-only --jobs $(JOBS) --out $(WORK)/dc

test-stability: ## Loop controls, full AC matrix and numerical pulse checks
	python3 sim/check_loopgain.py --out $(WORK)/loopgain
	python3 sim/run.py --full --ac-only --jobs $(JOBS) --out $(WORK)/ac
	python3 sim/check_stability.py $(WORK)/ac --jobs $(JOBS) --out $(WORK)/stability

test-transient: ## 270 exact load steps (0 to/from 100 mA)
	python3 sim/check_load_steps.py --jobs $(JOBS) --corners typical ff ss fs sf \
		--temps -40 27 125 --volts 3.0 3.3 3.6 --caps-pf 10 100 300 --out $(WORK)/load-steps

test-line: ## DC line regulation and VIN pulses
	python3 sim/check_line.py --full --jobs $(JOBS) --out $(WORK)/line

test-psrr: ## Schematic and hot extracted PSRR
	python3 sim/check_psrr.py --full --jobs $(JOBS) --out $(WORK)/psrr
	python3 sim/check_psrr.py --slot-pex --jobs $(JOBS) --out $(WORK)/slot-psrr

test-noise: ## Integrated and spot output noise
	python3 sim/check_noise.py --full --jobs $(JOBS) --out $(WORK)/noise

test-load: ## Programmable load codes and overrides
	python3 sim/check_load_codes.py

test-mismatch: ## Local mismatch on TT/SS/FF/SF/FS (SAMPLES=100 each)
test-process: ## Global process variation only
test-combined: ## Global process plus local mismatch
test-mismatch test-process test-combined:
	python3 sim/check_mc.py --mc $(@:test-%=%) --jobs $(JOBS) --samples $(SAMPLES) \
		--first-seed $(FIRST_SEED) --out "$(MC_OUT)" $(MC_FLAGS)

test-mc: ## All three seeded DC screens at 27 C / 3.3 V
	$(MAKE) -k test-mismatch test-process test-combined

test-mc-full: ## All three DC screens over 3 temperatures and 3 supplies
	$(MAKE) test-mc MC_FLAGS="--temps -40 27 125 --volts 3.0 3.3 3.6 $(MC_FLAGS)"

test-pvt-extra: ## Expanded PVT, including separate 1 nF characterization
	python3 sim/check_extended.py pvt --jobs $(JOBS) --out "$(EXT_OUT)" $(EXT_FLAGS)

test-mc-targeted: ## Fixed-corner mismatch: PM and PSRR (100 seeds), steps (30)
	python3 sim/check_extended.py mc --jobs $(JOBS) --out "$(EXT_OUT)" --first-seed $(FIRST_SEED) \
		--samples $(SAMPLES) --step-samples $(STEP_SAMPLES) $(EXT_FLAGS)

test-pilot: ## One case per added bench plus two nominal DC seeds
	$(MAKE) -k test-pvt-extra test-mc-targeted test-mc EXT_FLAGS="--pilot $(EXT_FLAGS)" \
		MC_OUT="$(EXT_OUT)/pilot/dc" SAMPLES=2

test-extended: ## Resume extra PVT, targeted mismatch and 300-seed full DC MC
	@failed=0; $(MAKE) -k test-pvt-extra test-mc-targeted || failed=1; \
		$(MAKE) test-mc-full SAMPLES=$(DC_SAMPLES) || failed=1; exit $$failed

test-package: ## Fresh baseline and report, then resumable extended checks
	@failed=0; $(MAKE) test || failed=1; $(MAKE) report || failed=1; \
		$(MAKE) test-extended || failed=1; exit $$failed

report: ## Export Markdown, CSV and manifest from saved RESULTS (no simulation)
	python3 sim/make_report.py --results "$(RESULTS)" --out "$(REPORT)"

verify-layout: ## Check GDS against the recorded SHA-256 and inspect hierarchy (not DRC/LVS)
	@awk '/^SHA-256:/ {print substr($$2,2,64) "  gds/slot_17.gds"}' layout/STATUS.md | shasum -a 256 -c -
	python3 scripts/check_slot_gds.py gds/slot_17.gds

review: ## Rebuild review plots from saved data
	python3 sim/make_review_plots.py
