# AGENTS.md

## Project
Platform for reproducible spike sorting of NWB recordings.
Requirements: `docs/problem-statement.md`. Decisions: `docs/adr/`.
Read both before starting a task.

## Commands
- Install: `uv sync --locked`
- Test: `uv run pytest`
- Lint: `uv run ruff check .`
- Format check: `uv run ruff format --check .`
Run all four before declaring a task finished and report the results.

## Architecture (see ADR-0001, ADR-0002)
- `domain`: entities and value objects. Standard library and numpy only.
  No I/O. Must not import `application` or `adapters`.
- `application`: use cases and ports (`application/ports/`, as `typing.Protocol`).
  Imports `domain`, the standard library and numpy only.
- `adapters`: implement the ports (NWB, sorters, database, HTTP). May import
  `domain`, `application` and declared third-party libraries.
- Raw voltage traces never enter `domain` or `application`.
- Never load a whole recording into memory (NFR-1). Read lazily, in chunks.

## Workflow
- One task per branch and per PR, with a small diff.
- Write the failing test first, then the code that makes it pass.
- Do not add dependencies without asking.
- Do not edit `.github/`, `pyproject.toml` or the ADRs unless the task says so.
- Never commit secrets, real patient data, or data files above 1 MB.
- Do not commit directly to `main`.
- Committed test fixtures stay under 1 MB. Larger test data is generated at
  run time from synthetic generators. Demo data is downloaded by a script
  and never committed.

## Pull requests
Describe what changed and why, which requirement ID it serves (e.g. FR-2),
and which tests cover it.

## When unsure
Stop and ask. Do not guess requirements or invent features.
