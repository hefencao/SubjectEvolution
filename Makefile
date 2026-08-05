.PHONY: test test-src validate-docs validate-parameter validate-scoped validate-integration validate-full validate-release parity parity-gpu conda-sync conda-check verify-dist release-check release-env release-env-info package exploration-snapshot

PYTHON ?= python
PREVIOUS_WHEEL ?=
RELEASE_ENV ?= .release-env
PROJECT_ARCHIVE ?= se_project.zip

VALIDATION_TESTS ?=
VALIDATION_REPORT ?= .validation/VALIDATION_REPORT.json
VALIDATION_ALLOW_NO_TESTS ?= 0
EXPLORATION_SNAPSHOT ?= se_exploration_snapshot.zip
EXPLORATION_BASELINE ?= main
EXPLORATION_RECORD ?=

validate-docs:
	PYTHONPATH=src $(PYTHON) -m se.cmd.validate --profile docs --project . --report $(VALIDATION_REPORT)

validate-parameter:
	PYTHONPATH=src $(PYTHON) -m se.cmd.validate --profile parameter --project . $(foreach test,$(VALIDATION_TESTS),--test $(test)) $(if $(filter 1,$(VALIDATION_ALLOW_NO_TESTS)),--allow-no-tests,) --report $(VALIDATION_REPORT)

validate-scoped:
	PYTHONPATH=src $(PYTHON) -m se.cmd.validate --profile scoped --project . $(foreach test,$(VALIDATION_TESTS),--test $(test)) --report $(VALIDATION_REPORT)

validate-integration:
	PYTHONPATH=src $(PYTHON) -m se.cmd.validate --profile integration --project . $(foreach test,$(VALIDATION_TESTS),--test $(test)) --report $(VALIDATION_REPORT)

validate-full:
	PYTHONPATH=src $(PYTHON) -m se.cmd.validate --profile full --project . --test-report .validation/FINAL_TEST_REPORT.json --report $(VALIDATION_REPORT)

validate-release:
	PYTHONPATH=src $(PYTHON) -m se.cmd.validate --profile release --project . --test-report .validation/FINAL_TEST_REPORT.json --report $(VALIDATION_REPORT)

exploration-snapshot:
	$(PYTHON) scripts/package_exploration_snapshot.py --project . --baseline-ref $(EXPLORATION_BASELINE) --output $(EXPLORATION_SNAPSHOT) $(if $(EXPLORATION_RECORD),--record $(EXPLORATION_RECORD),)

# Normal test path after ``make conda-sync``.
test:
	$(PYTHON) scripts/run_test_shards.py --project . --shards 5 --report .validation/FINAL_TEST_REPORT.json

# Bootstrap path for CI or a clean checkout that is not installed editable.
test-src:
	PYTHONPATH=src $(PYTHON) scripts/run_test_shards.py --project . --shards 5 --report .validation/FINAL_TEST_REPORT.json

# CPU-emulated stage parity always runs; real-device tests run when CUDA/CuPy is available.
parity:
	$(PYTHON) -m pytest -q tests/test_parity.py

# Target-GPU release gate. Fails instead of skipping when no usable CUDA/CuPy device exists.
parity-gpu:
	rm -rf .validation/GPU_PARITY_REPORTS
	mkdir -p .validation/GPU_PARITY_REPORTS
	SE_REQUIRE_GPU_PARITY=1 SE_GPU_PARITY_REPORT_DIR=.validation/GPU_PARITY_REPORTS $(PYTHON) -m pytest -q tests/test_parity.py
	$(PYTHON) scripts/summarize_gpu_parity_reports.py --project . --reports-dir .validation/GPU_PARITY_REPORTS --output .validation/GPU_PARITY_REPORTS

# Preferred local workflow. Source changes are immediately visible after this
# one editable install; rerun only after changing pyproject entry points,
# dependencies, version metadata, or moving the checkout.
conda-sync:
	$(PYTHON) scripts/check_version_consistency.py --project .
	$(PYTHON) scripts/clean_project_bytecode.py --project .
	@test -n "$$CONDA_PREFIX" || (echo "Activate the intended conda environment first." && exit 2)
	$(PYTHON) -m pip install --no-deps --no-build-isolation -e .
	$(PYTHON) scripts/verify_conda_editable.py --project . --require-conda

conda-check:
	$(PYTHON) scripts/run_conda_check.py --project . --shards 5 --docs-dir .validation/conda

verify-dist:
	$(PYTHON) scripts/verify_dist.py --project . $(if $(PREVIOUS_WHEEL),--previous-wheel $(PREVIOUS_WHEEL),)

release-check:
	$(PYTHON) scripts/verify_portable_docs.py --project .
	$(PYTHON) scripts/run_release_check.py --project . --test-report .validation/FINAL_TEST_REPORT.json --report .validation/RELEASE_CHECK_REPORT.json $(if $(PREVIOUS_WHEEL),--previous-wheel $(PREVIOUS_WHEEL),)
	$(PYTHON) scripts/verify_portable_docs.py --project .
	@echo "release-check is an artifact audit only; conda-sync is the local runtime workflow."

release-env: test-src
	$(PYTHON) scripts/verify_dist.py --project . --work-dir $(RELEASE_ENV) $(if $(PREVIOUS_WHEEL),--previous-wheel $(PREVIOUS_WHEEL),)
	@echo "Persistent artifact-validation environment: $(RELEASE_ENV)/venv"

release-env-info:
	@echo "Local conda runtime: make conda-sync"
	@echo "Artifact validation only: make release-check or make release-env"

package:
	$(PYTHON) scripts/package_project_archive.py --project . --output $(PROJECT_ARCHIVE)
