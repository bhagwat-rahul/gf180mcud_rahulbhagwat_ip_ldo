JOBS ?= 8

.PHONY: sim sim-full sim-quick sim-reuse

sim: sim-full

sim-full:
	./sim/run_all.sh --full --jobs $(JOBS)

sim-quick:
	./sim/run_all.sh --quick --jobs $(JOBS)

sim-reuse:
	./sim/run_all.sh --full --reuse --jobs $(JOBS)
