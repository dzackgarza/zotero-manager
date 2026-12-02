set fallback := true

[private]
install:
    uv sync --dev

[private]
lint:
    uv run ruff check .

[private]
format:
    uv run ruff format .

[private]
typecheck:
    uv run basedpyright

[private]
test:
    uv run pytest

[private]
check: lint typecheck test

[private]
test-ci: check

[doc("Run one test file or an exact case in that file.")]
test-file file case="":
    @ai-test-focus --runner pytest --file {{quote(file)}} {{if case == "" { "" } else { "--case " + quote(case) }}}

[private]
test-commit:
    @ai-review-ci local-check --scope staged

[private]
test-push:
    @ai-review-ci local-check --scope push
