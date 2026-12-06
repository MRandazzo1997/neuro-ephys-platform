# ADR-0001: Hexagonal architecture, Python backend

## Status
Accepted

## Context
The platform ingests NWB recordings, runs spike sorting through
interchangeable sorters (NFR-3), and stores results with provenance (FR-5).
The domain logic must be testable without files, databases or sorters.

## Decision
- Hexagonal architecture: `domain` (pure logic, no I/O), `application`
  (use cases and ports), `adapters` (NWB, sorters, database, HTTP).
- Dependencies point inward only: adapters may import the domain and
  application, never the reverse.
- Ports (interfaces that adapters implement) live in `application/ports/`
  and are defined as `typing.Protocol`, shaped by what the use cases need.
- Python 3.12 backend, because the neuroscience ecosystem (SpikeInterface,
  NWB) is Python.

## Consequences
- Sorters can be swapped without touching the domain.
- The domain is tested with fast unit tests; adapters get integration tests.
- More folders and indirection than a simple script. Accepted for testability.

## Alternatives considered
- Layered architecture: NWB readers and sorters may differ greatly. The
  dependency of business logic on the data layer would require writing a lot
  of different code, specific to each reader and sorter.
- C#: even though the developer is more skilled in it than in Python, the
  spike sorting world is developed in Python. One would still need to load
  Python packages from the C# code. Two languages mean two toolchains,
  harder packaging and harder debugging.
