# ADR-0003: Sorter port

## Status

Accepted

## Context

The platform must run spike sorters without the domain knowing which one is used. The `Sorter` port lets us swap sorters without touching the domain or application layers. It runs a spike sorter on a recording, given typed parameters, and returns the sorted single-unit results.

## Decision

* **Input is metadata only.** The port receives a `RecordingRef`, a frozen dataclass with fields `location` (str), `content_sha256` (str), `sampling_rate_hz` (float), `n_channels` (int) and `duration_s` (float). The adapter resolves it into real data (lazy reading). Raw traces never enter the domain or application (ADR-0002).
* **Signature.** The port is a generic `typing.Protocol`, `Sorter[P]`, with
  `run(ref: RecordingRef, params: P, seed: int, timeout_s: float) -> SortResult`.
  The seed and the time limit are explicit arguments of `run`, so the type checker forces every adapter to receive them.
* **Typed parameters.** `P` is a params type specific to each sorter. It must be immutable and serializable into `Provenance` (tuples, no lists).
* **Seed.** Range `0 <= seed < 2**32`, validated at the use case. For the fake sorter, different seeds give different units. Real adapters may ignore the seed; how the contract suite handles this is an open item.
* **Output.** `run` returns a `SortResult` with `sorter_name` (str), `sorter_version` (str) and `units` (`tuple[Unit, ...]`). A `Unit` represents one neuronal unit and owns its spike train, position and template. Spike times are float64 seconds, positions are in µm, templates are in µV. Adapters convert from sample indices using `sampling_rate_hz`, so the port always speaks seconds.
* **Errors.** Four errors, all inheriting from `SorterError(Exception)`:
  * `InvalidInput`: corrupted or unreadable input data.
  * `OutOfResources`: out of memory. An OOM kill cannot be caught as an exception, so the adapter detects the dead process and raises this.
  * `SorterTimeout`: raised when a run exceeds `timeout_s`. Kept separate from `OutOfResources` because the use case reacts differently (longer time limit vs. smaller input).
  * `SorterFailed`: internal sorter crash. The original exception is chained and is not exposed through the API.
* **Invariants.**
  * `SortResult`: spike times are sorted, finite and within `[0, duration_s]`; unit ids are unique.
  * `RecordingRef`: `content_sha256` is a 64-character lowercase hex digest (SHA-256); `n_channels > 0`; `duration_s > 0`; `sampling_rate_hz > 0`.
  * `run` arguments: `timeout_s > 0`.
* **Provenance.** The use case builds `Provenance` for each run. The adapter reports sorter name and version through `SortResult`.
* **Two levels of "same result" (NFR-5), given equal `ref` and `params`.**
  * Level 1: with the fake sorter and an equal seed, the returned `SortResult` is equal (same units, same spike trains). The Level 1 tests must also fail if the fake ignores the seed or uses a global RNG (checked by hand when the tests are written).
  * Level 2, deferred until real sorters exist: applies to real sorters across machines or GPUs and allows equivalence within a tolerance. Two units match if at least `min_agreement` (0.8, provisional) of their spikes coincide within `spike_match_window_s` (1 ms, provisional). Two results are equivalent if enough units match (fraction to be defined). Values are revisable in Phase 2.

## Consequences

* Inputs carry no data, which respects the "no raw traces in domain/application" rule of ADR-0002.
* The type checker catches a missing seed or time limit on `run`. It does not catch an invalid seed value, which the use case validates.
* A unit and its spike train cannot be inconsistent, because the unit owns its spike train.
* Cost: one params class per sorter, plus its serialization, and more tests for typed parameters.
* Cost: determinism is only guaranteed on the same machine and software (Level 1). GPU sorters may not meet it.
* Cost: OOM kills need subprocess supervision in the adapter, which is more infrastructure work in later phases.
* Parameters are tuples only, so they are immutable. Other list-like values in `Provenance` are not covered by this ADR and remain an open item.

## Alternatives considered

* **Raw traces as input:** breaks the hexagonal boundary and ADR-0002.
* **A bare path (str) as input:** no content hash, so no input identity for `Provenance` and no reproducibility check; it also leaks an infrastructure detail.
* **Separate collections of units and spike trains linked by id:** easy to break (a spike train added without its unit, or the reverse).
* **Seed inside params:** a new adapter could forget the seed field and the type checker would not notice. Cost of the chosen option: every adapter must accept a seed even if it ignores it.
* **One generic dict for parameters:** cannot check that the parameters are valid for the chosen sorter. Cost of the chosen option: one params class per sorter.

## Open items

* How the contract suite handles sorters with no seed concept.
* The fraction of matched units that makes two results equivalent (Level 2).
* Other list-like values in `Provenance`.
* Who sets `timeout_s`: a use case default or the caller.
* Which random generator the fake uses (`numpy.random.default_rng` accepts any non-negative integer, so the `2**32` bound is a conservative choice, compatible with legacy `RandomState` and 32-bit sorter seeds).