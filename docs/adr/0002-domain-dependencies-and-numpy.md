# ADR-0002: Allowed dependencies per layer, numpy in the domain

## Status
Accepted

## Context
ADR-0001 states that dependencies point inward but not which third-party
libraries each layer may use. Spike times per unit can contain millions of
values, and numpy arrays are the natural type for them.

## Decision
- `domain`: Python standard library and numpy only.
- `application`: `domain`, standard library and numpy.
- `adapters`: any library declared in `pyproject.toml`.
- Raw voltage traces never enter the domain or the application. They are
  read lazily by adapters (NFR-1). Only derived results (spike times,
  metrics) are passed inward.
- Any other third-party library in `domain` requires a new ADR.

## Consequences
- No conversion code between numpy and domain types for spike data.
- The domain is coupled to numpy. Accepted as a deliberate exception.
- The boundary can be enforced automatically (planned: import-linter in CI).
