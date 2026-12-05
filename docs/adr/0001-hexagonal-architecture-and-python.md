# ADR-0001: Hexagonal architecture, Python backend

## Status
Accepted

## Context
The platform ingests NWB recordings, runs spike sorting through interchangeable sorters (NFR-3), and stores results with provenance (FR-5).
The domain logic must be testable without files, databases or sorters.

## Decision
- Hexagonal architecture: `domain` (pure logic, no I/O), `application`
  (use cases), `adapters` (NWB, sorters, database, HTTP).
- Dependencies point inward only: adapters may import the domain, never the reverse.
- Python 3.12 backend, because the neuroscience ecosystem (SpikeInterface, NWB) is Python.

## Consequences
- Sorters can be swapped without touching the domain.
- The domain is tested with fast unit tests; adapters get integration tests.
- More folders and indirection than a simple script. Accepted for testability.
