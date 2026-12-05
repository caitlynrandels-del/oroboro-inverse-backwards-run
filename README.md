# oroboro-inverse-backwards-run

Speculative backward constraint-satisfaction run of a metastatic-cascade model: start from a required end state (no colonies at month 120, or a fully cleared tank) and solve backwards for the settings and mesh shape that guarantee it.

> **Speculative computational modelling only. No clinical claims.** Every number is a model output. This is not medical information and nothing here is advice.

## What this is

The original forward studies swept settings and counted how often colonies appeared. This run copies those models (it does not edit them), adds a clearly labelled real-time reconcile/"hold" weight in the copy, and asks what exact conditions are sufficient for zero colonization. The backward solver finds a non-trivial mesh condition (S\*) and several other exact routes; a forward check then confirms the bounds. Details are in `README_PLAIN.md` and `RESULTS_SUMMARY.md`.

The original working trees were not changed. Before-and-after sha256 hashes are in `provenance/ORIGINALS_UNCHANGED.md`.

## Start here

- `README_PLAIN.md`: plain-language summary.
- `RESULTS_SUMMARY.md`: every number, with 95% intervals.
- `BOUNDARY_CONDITIONS.md` and `BOUNDARY_CONDITIONS_printed.txt`: the exact printed conditions, topology and Levy weights.
- `MODEL_ADJUSTMENTS.md`: every change made in the copy, with diffs, labelled as new.
- `COMPARISON_TO_FORWARD.md`: how this relates to the earlier 1.21-million-run forward study.
- `ITERATION_LOG.md`: stage history and validator counts.
- `charts/`: seven charts (SVG wrappers with the PNG embedded).
- `code/`, `data/`, `launcher/`: solver, verify arms, analysis, parameter files, and the launcher job and logs.

## Related public repositories

These are the earlier, unchanged public trees this run was compared with or copied from:

- [metastatic-cascade-analysis](https://github.com/caitlynrandels-del/metastatic-cascade-analysis)
- [oroboro-multidb-sim-v3](https://github.com/caitlynrandels-del/oroboro-multidb-sim-v3)
- [oroboro-multidb-sim-v4](https://github.com/caitlynrandels-del/oroboro-multidb-sim-v4)
- [oroboro-metastasis-ecosystem](https://github.com/caitlynrandels-del/oroboro-metastasis-ecosystem)
- [oroboro-metastasis-wall](https://github.com/caitlynrandels-del/oroboro-metastasis-wall)
- [oroboro-launcher](https://github.com/caitlynrandels-del/oroboro-launcher)
- [Oroboro](https://github.com/caitlynrandels-del/Oroboro) (native metastasis model under `research/metastasis-native`)

## What was left out

`source_copy/` (local snapshots of the original trees) and compressed raw verify dumps were not uploaded. See `SKIPPED_FILES.md`. The copies were skipped because they are large and, in several cases, already on GitHub in the repositories listed above.

## Copyright / License
Copyright (c) 2026 Caitlyn Connor Randels. All rights reserved.

Viewing and interacting with the site at https://ccrandels.com/ is permitted. Copying, modifying, redistributing, or reusing the code, design, data, or concepts (including Oroboro, Orb logic, Unified System, and RMF) without written permission is prohibited.
