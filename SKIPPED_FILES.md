# Files not uploaded

These files exist in the local run folder but were not pushed to this repository. Nothing was altered locally.

## `source_copy/` (1337 files)

This folder is a local snapshot of the original working trees used as read-only inputs. It was omitted because it is large (~337 MB) and because those originals are already public, or are large raw simulation dumps that this connector does not store.

| Local copy | files | Where the original already lives (or why it was skipped) |
|---|---|---|
| `source_copy/metastatic-cascade-analysis_github/` | 145 | Already on GitHub: [metastatic-cascade-analysis](https://github.com/caitlynrandels-del/metastatic-cascade-analysis) |
| `source_copy/native_metastasis_original_copy/` | 56 | Native metastasis model, also in the public [Oroboro](https://github.com/caitlynrandels-del/Oroboro) repository under `research/metastasis-native` |
| `source_copy/forward_1p21M_prevention_sim_copy/` | 1136 | Local copy of the 1.21-million-run prevention simulation working tree, including large raw CSV dumps (see `provenance/zip_skipped_files.txt`) |

sha256 hashes taken before and after this run (`provenance/ORIGINALS_UNCHANGED.md`, `provenance/originals_sha256_BEFORE.json`, `provenance/originals_sha256_AFTER.json`) are included, so the omitted trees can be checked against the originals without redistributing them.

## Compressed raw tables

Per-arm raw verify dumps and the phase-3 monitor row dump. Summary CSVs and JSON results are included.

| path | reason |
|---|---|
| `data/phase3_monitor_rows.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/A0_native_baseline.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/A0s_stress_open_loop.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/A0w_open_native_levy_weights_0.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/A1_Sstar_closed_loop.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/A1p_Sstar_pinned_0.65.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/A1s_Sstar_stress.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/A1w_Sstar_native_levy_weights_0.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/A1ws_Sstar_stress_native_levy_weights_0.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/A1x_Sstar_stress_shed_x3.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/B_barrier_0.55.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/B_col_accept_0.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/B_exit_p_0.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/B_organ_perm_scale_0.3529.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/B_wake_maintenance_1.0.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/Bp_barrier_0.50_probe.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/Bp_barrier_0.53_probe.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/Bp_barrier_0.55_probe.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/Bp_organ_perm_scale_0.3529_probe.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/Bp_organ_perm_scale_0.40_probe.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/Bp_wake_maintenance_0.99_probe.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/D_seed_threshold_0.85.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/D_shed_0.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/Dp_seed_threshold_0.80_probe.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_native_omega_0.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_native_omega_2.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_native_omega_4.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_native_omega_6.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_native_omega_8.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_native_omega_9.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_stress_omega_0.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_stress_omega_1.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_stress_omega_10.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_stress_omega_14.014.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_stress_omega_2.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_stress_omega_3.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_stress_omega_4.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_stress_omega_5.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_stress_omega_6.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_stress_omega_7.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_stress_omega_8.5.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_stress_omega_8.9.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_stress_omega_8.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/L_stress_omega_9.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/R_closed_clear_shed_0.002.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/R_closed_clear_shed_0.005.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/R_closed_clear_shed_0.01.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/R_closed_clear_shed_0.02.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/R_closed_clear_shed_0.05.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/R_closed_clear_shed_0.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/R_closed_shed_0.002.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/R_closed_shed_0.005.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/R_closed_shed_0.01.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/R_closed_shed_0.02.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/R_closed_shed_0.05.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/R_closed_shed_0.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/S0_native_mesh_escapes_closed.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/S1_static_rim_weave.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/S1s_static_rim_weave_stress.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/S1x_rim_weave_reopen_adapt_on.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/S1x_rim_weave_reopen_bowl0.5.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/S1x_rim_weave_reopen_hop0.2.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/S1x_rim_weave_reopen_repair0.08.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/S2_closed_niche_degenerate.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/T_closed_start_108.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/T_closed_start_12.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/T_closed_start_2.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/T_closed_start_60.csv.gz` | compressed raw table or log (.gz) |
| `data/verify/Ts_closed_start_60_stress.csv.gz` | compressed raw table or log (.gz) |

## Notes

- Charts are stored as `.svg` wrappers with the PNG embedded as base64 (the GitHub interface used for this upload stores text files only).
