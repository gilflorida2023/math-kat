# Math-KAT: Streaming cryptographic verification for mathematical sequences
#
# Targets:
#   test         - Run pytest
#   lint         - Run ruff linter
#   typecheck    - Run mypy (optional)
#   generate-all - Generate/regenerate all manifests
#   verify-all   - Verify all manifests
#   check        - Check manifest integrity
#   clean        - Remove __pycache__ and .egg-info

.PHONY: test lint generate-all verify-all check clean

PYTHON := python3
TEST    := $(PYTHON) -m pytest
RUFF    := ruff
MANIFEST_DIR := manifests

# Default: run tests
test:
	$(TEST) tests/ -v

lint:
	$(RUFF) check src/ tests/

typecheck:
	$(PYTHON) -m mypy src/ || true

generate-all:
	# A000040 - Primes (via fastsieve)
	$(PYTHON) -m math_kat.cli gen A000040 -t ci_smoke count 1000 -t dev count 100000 --outdir $(MANIFEST_DIR)
	# A000045 - Fibonacci
	$(PYTHON) -m math_kat.cli gen A000045 -t ci_smoke count 1000 -t dev count 100000 --outdir $(MANIFEST_DIR)
	# A000108 - Catalan
	$(PYTHON) -m math_kat.cli gen A000108 -t ci_smoke count 1000 -t dev count 10000 --outdir $(MANIFEST_DIR)
	# A000142 - Factorial
	$(PYTHON) -m math_kat.cli gen A000142 -t ci_smoke count 1000 -t dev count 10000 --outdir $(MANIFEST_DIR)
	# A000010 - Totient
	$(PYTHON) -m math_kat.cli gen A000010 -t ci_smoke count 1000 -t dev count 100000 --outdir $(MANIFEST_DIR)

verify-all:
	for mf in $(MANIFEST_DIR)/A*.json; do \
		if [ "$$(basename $$mf)" = "index.json" ]; then continue; fi; \
		oid=$$(basename $$mf .json); \
		echo "=== $$oid ==="; \
		$(PYTHON) -m math_kat.cli verify $$oid --manifest $(MANIFEST_DIR) --tier ci_smoke; \
	done

check:
	$(PYTHON) -m math_kat.cli check --manifest $(MANIFEST_DIR)

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name '*.egg-info' -exec rm -rf {} + 2>/dev/null || true
	rm -rf .mypy_cache .pytest_cache
