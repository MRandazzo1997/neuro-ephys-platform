Problem statement v1

Purpose. A platform that lets a researcher run reproducible spike sorting on NWB electrophysiology recordings and retrieve traceable results through an API.

User. A researcher (neuroscience or clinical research) who submits recordings and retrieves sorted single-unit results.

Input. NWB files containing extracellular recordings.

Functional requirements

ID	Requirement
FR-1	The system accepts an NWB file and runs validation before any processing.
FR-2	Validation checks that the file is valid NWB, contains an electrical series, declares sampling rate and channel count, and has a non-zero duration. A failed check returns a clear, specific error.
FR-3	The system runs spike sorting on a validated file through a sorter-independent interface.
FR-4	The system stores single-unit results: unit IDs, spike times, and basic per-unit metrics (e.g. firing rate).
FR-5	Every stored result carries provenance: input file hash, sorter name and version, parameters, and timestamp.
FR-6	The API returns stored results and their provenance for a given recording.

Non-functional requirements and constraints

ID	Requirement
NFR-1	No code path loads a whole file into memory. Data is read lazily and in chunks.
NFR-2	Test data is under 100 MB. Demo data is a few GB at most.
NFR-3	The core is sorter-agnostic. Adding a sorter must not change the domain layer.
NFR-4	Sorters used must run on the target laptop (16 GB RAM, GTX 1650 Ti).
NFR-5	Processing is reproducible: the same file, sorter and parameters give the same result.

Out of scope

Online or real-time recordings
Personal or patient data (public or synthetic datasets only)
Network-level analysis (population dynamics, connectivity)
Reimplementing spike sorting algorithms (we wrap existing ones)
User interface (optional later, read-only)

Why this shape. Each requirement is testable, so each can map to a test. You can show this mapping in an interview. It is the same traceability idea that IEC 62304 expects, at a small scale.

Open points, to be decided later:

NFR-5 may be hard for sorters that are nondeterministic. We'll define "same result" (e.g. fixed seed, or tolerance) when we choose the sorters.
Which sorters fit your hardware. This will be an architecture decision record (ADR).