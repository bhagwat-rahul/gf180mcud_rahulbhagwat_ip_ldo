JOBS ?= 8

.PHONY: test sim sim-full sim-quick sim-reuse review

test sim: sim-full

sim-full:
	./sim/run_all.sh --full --load-steps full --jobs $(JOBS)

sim-quick:
	./sim/run_all.sh --quick --jobs $(JOBS) --out .amp/in/run-quick --results results/quick

sim-reuse:
	./sim/run_all.sh --full --reuse --jobs $(JOBS)

review:
	python3 sim/make_review_plots.py
