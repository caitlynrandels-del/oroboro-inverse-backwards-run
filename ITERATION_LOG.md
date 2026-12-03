# ITERATION LOG

Speculative computational modeling only. No clinical claims.

## Stage history (from `launcher/logs/inverse_manifest.json`; times as logged, Dec 3 2026)
| Stage | Script | Exit | Window | Done by |
|---|---|---|---|---|
| preflight | preflight.py | 0 | 16:05:51–16:06:00 UTC | first helper |
| topology | weave_solver.py | 0 | 16:06:00–16:06:33 UTC | first helper |
| params | make_params.py | 0 | 16:06:33 UTC | first helper |
| verify (main, ladder, static, param, residual, timing) | verify_forward.py | 0 | 10:06:39–10:33:31 CST | first helper |
| verify (+ Levy-weights arms) | verify_forward.py, spec_levy.json | 0 | 10:35:56–10:37:46 CST | first helper |
| backward | backward_solver.py | 0 | 10:37:46 CST | first helper |
| phase3 | phase3_monitor.py | 0 | 10:37:47–10:38:05 CST | first helper |
| analyze | analyze.py | 0 | 10:38:05–10:38:06 CST | first helper |
| charts | charts.py | 0 | 10:40:34–10:40:37 CST | finishing helper |
| print_boundary_conditions | print_boundary_conditions.py (run directly, log `launcher/logs/inverse_print_bc.log`) | 0 | 10:40 CST | finishing helper |
| docs | make_docs.py | 0 | 10:40:39–10:40:40 CST | finishing helper |
| guard + guard_compare | hash_originals.py, guard_compare.py | 0 | 10:40:40–10:40:47 CST | finishing helper |
| zip | make_zip.py | 0 | 10:40:47–10:40:49 CST | finishing helper |

## Validation machinery
- Redstone torch (`code/update_sequence.py`): 71 verified parameter-set iterations logged in `data/update_sequence_log.jsonl`; 0 value corrections.
- fixSyntax (`code/fixsyntax.py`): 15 repair events on the loose-JSON arm spec `arms_spec.json5` (`data/fixsyntax_events.jsonl`).
- The finishing helper made no ordering or syntax fixes: no stage failed, so no new torch/fixSyntax events were created.
- Whole-vs-parts reconciliation was checked for every arm (`data/whole_vs_parts_all.csv`).

## Findings from earlier stages carried into this log
- Preflight: with every new option off, the copy is bit-identical to the original native model (125/125 runs).
- Closed loop must start at month 1 (later starts let colonies form: month 12 0.10%, month 60 2.42%, month 108 7.54%).
- Only the ratio W_hold/J matters; minimum ratio 9.0 (8.991 Levy units).
