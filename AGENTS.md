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

## Architecture (see ADR-0001)
- `domain`: pure logic. It must not import from `application` or `adapters`,
  and must not do I/O (files, network, database).
- `application`: use cases. It may import `domain` only.
- `adapters`: NWB, sorters, database, HTTP. They may import `domain` and `application`.
- Never load a whole recording into memory (NFR-1). Read lazily, in chunks.

## Workflow
- One task per branch and per PR, with a small diff.
- Write the failing test first, then the code that makes it pass.
- Do not add dependencies without asking.
- Do not edit `.github/`, `pyproject.toml` or the ADRs unless the task says so.
- Never commit secrets, real patient data, or data files above 1 MB.
- Do not commit directly to `main`.

## Pull requests
Describe what changed and why, which requirement ID it serves (e.g. FR-2),
and which tests cover it.

## When unsure
Stop and ask. Do not guess requirements or invent features.
