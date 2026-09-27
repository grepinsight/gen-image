# Justfile for gen-image

# Install dependencies
install:
    uv sync

# Run tests
test:
    uv run python -m pytest

# Run linter and formatter
lint:
    uv run ruff check src/ tests/
    uv run ruff format src/ tests/

# Build the package
build:
    uv build

# Run the CLI (for testing)
run *ARGS:
    uv run gen-image {{ARGS}}

# Clean build artifacts
clean:
    rm -rf dist/ build/ *.egg-info .pytest_cache .ruff_cache
    find . -type d -name __pycache__ -exec rm -rf {} +

# Show available commands
help:
    @just --list

# Annotated tag for the manifest version (run after the release commit)
tag:
    #!/usr/bin/env bash
    set -euo pipefail
    v="v$(grep -m1 -E '^version *=' pyproject.toml | cut -d'"' -f2)"
    git rev-parse -q --verify "refs/tags/$v" >/dev/null && { echo "$v already tagged"; exit 0; }
    git tag -a "$v" -m "$v"
    echo "tagged $v"
