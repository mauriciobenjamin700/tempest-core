# tempest-core: developer and release commands. Nothing here depends on
# GitHub Actions; run `make` to list the targets.

.DEFAULT_GOAL := help
.PHONY: help install lint fmt type test check audit build docs-build docs-serve docs-deploy publish clean

help: ## List the targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

install: ## Sync dependencies with every extra
	uv sync --all-extras

lint: ## ruff check + format check
	uv run --extra dev ruff check .
	uv run --extra dev ruff format --check .

fmt: ## ruff autofix + format
	uv run --extra dev ruff check --fix .
	uv run --extra dev ruff format .

type: ## mypy --strict
	uv run --extra dev mypy --strict tempest_core

test: ## pytest
	uv run --extra dev pytest -q

check: lint type test ## Run every gate

PIP_AUDIT_VERSION := 2.10.1
AUDIT_IGNORE :=
AUDIT_ARGS ?=

# Audits the committed resolution (`--locked`) with every extra. `--strict`
# fails when a package cannot be audited, so a lookup failure never reads as
# "no advisories". An ID in AUDIT_IGNORE needs its reason written here.
audit: ## Fail on any known advisory in the locked resolution (pip-audit)
	@req=$$(mktemp) && \
		uv export --locked --quiet --all-extras --no-dev --no-hashes --no-emit-project \
			--format requirements-txt -o "$$req" && \
		uvx pip-audit@$(PIP_AUDIT_VERSION) -r "$$req" --disable-pip --no-deps --strict \
			--progress-spinner off $(foreach id,$(AUDIT_IGNORE),--ignore-vuln $(id)) $(AUDIT_ARGS); \
		status=$$?; rm -f "$$req"; exit $$status

build: ## Build sdist + wheel into dist/
	rm -rf dist
	uv build

# Run from a clean checkout of the pushed tag. The PyPI token is typed at the
# hidden prompt or piped on stdin, never exported: the script refuses to start
# with UV_PUBLISH_TOKEN in its environment. DRY_RUN=1 does everything except
# the upload and the GitHub Release, and needs no token.
publish: ## Check, build, upload to PyPI and create the GitHub Release. Usage: make publish VERSION=X.Y.Z [DRY_RUN=1]
	@test -n "$(VERSION)" || (echo 'Usage: make publish VERSION=X.Y.Z [DRY_RUN=1]'; exit 1)
	uv run --no-project python scripts/publish.py --version $(VERSION) $(if $(DRY_RUN),--dry-run)

docs-build: ## Build the bilingual docs site into ./site/ (strict)
	uv run --extra docs mkdocs build --strict

docs-serve: ## Serve the docs at http://127.0.0.1:8000
	uv run --extra docs mkdocs serve

# Run from a clean checkout of origin/main. Builds once (strict, both locales)
# and pushes that directory to gh-pages, which Pages serves as "Deploy from a
# branch". DRY_RUN=1 skips the push.
docs-deploy: ## Build the docs (strict) and push the site to gh-pages. Usage: make docs-deploy [DRY_RUN=1]
	uv run --no-project python scripts/deploy_docs.py $(if $(DRY_RUN),--dry-run)

clean: ## Remove caches, build artifacts and the built site
	rm -rf dist build site *.egg-info .pytest_cache .mypy_cache .ruff_cache
