JOBS ?= 8

.PHONY: sim sim-full sim-quick sim-reuse review

sim: sim-full

sim-full:
	./sim/run_all.sh --full --load-steps full --jobs $(JOBS)

sim-quick:
	./sim/run_all.sh --quick --jobs $(JOBS)

sim-reuse:
	./sim/run_all.sh --full --reuse --jobs $(JOBS)

review:
	python3 sim/make_review_plots.py
