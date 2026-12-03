# RESULTS SUMMARY — inverse / backwards constraint-satisfaction run

**Speculative computational modeling only. No clinical claims, no medical advice, no treatment implications. Every number is a model output.**

Generated 2026-12-03 10:40 CST from `data/results_tables.json`, `data/verify_summary_all.csv`, `data/backward_solver_results.json`, `data/weave_topology.json`, `data/phase3_summary.csv`.

## 0. Sources used
- **Native model:** `/workspace/oroboro-research/metastasis_native` (`oro_native.py`, `oro_mesh.py`, `params.json`). It is byte-identical (`oro_native.py`, `oro_mesh.py`, `params.json`) to the GitHub clone `/workspace/oroboro-repos/Oroboro/research/metastasis-native` at commit `3da6114`, so it is the code behind `Oroboro/research/metastasis-native`. It was copied to `source_copy/native_metastasis_original_copy/`.
- **Forward 1.21M study:** model and per-run data in `/workspace/oroboro-prevention-sim` (`oro_cascade.py`, `harness.py`, `run_all.py`, `data/`), copied to `source_copy/forward_1p21M_prevention_sim_copy/`. The paper repo `caitlynrandels-del/metastatic-cascade-analysis` was freshly cloned (HEAD `636855785e8f`) to `source_copy/metastatic-cascade-analysis_github/`.
- **Launcher:** `/workspace/oroboro-launcher` (`oro`, `lib/`), copied to `launcher/`. The new job is `launcher/jobs/inverse/main.py`. **Redstone torch / update sequence:** `oroboro-multidb-sim-v4/code/update_sequence.py`, copied unchanged. **fixSyntax:** `oroboro-metastasis-wall/code/fixsyntax.py`, copied, with only its import path changed to use the local copy.

## 1. Review of the forward native model (original line numbers)
| Concept you named | In the code? | Where (original `research/metastasis-native`) |
|---|---|---|
| NaCl polarity mesh | yes | `oro_mesh.py` 49–128: BFS 2-colouring from Genesis (62–80); an edge is **locked** iff its end charges are opposite or it is repaired, otherwise **frustrated** (82–91); flip-all inversion test (111–119) |
| Dream-catcher niche, odd-cycle weave | yes | `oro_mesh.py` 9–15, 209–244: per organ a wheel (hub, 8 spokes, 8-node rim, organ node, 2 return edges, 1 approach edge). Each hub–spoke–rim face is a triangle (odd cycle). Native start: 49 nodes, 89 edges, 32 frustrated |
| Frustrated loops binding cells | partly | `oro_native.py` 412–414: a dormant cell on a frustrated edge cannot colonize. Cells are seated by `_seat_on_niche` (436–452). But niche repair (`_adapt_niche` 873–919), the hop rule (403–408) and AdaptOrDie (427–433) move them onto lockable edges. Baseline end state: 1.40 of 6.46 dormant cells per run still on frustrated edges |
| Oasis salience gate 0.65 | yes | `params.json` `salience.valuation_threshold = 0.65`. `OasisGate` 178–190; `make_env` 838–854: threshold = 0.65 + rest bump 0.2 (if load > 40) + damper pressure |
| Dictator ledger | yes (stream only) | `Dictator.stream` 115–128 → `Transcriber.ingest` 98–112. It never changes node polarity |
| Levy weights | yes | `params.json` `levy_weights` (clear 1, detach 7, fail 2, colonize 14, exit 4, extract 4); `LevyLedger.assess` 131–144. The weights only enter as the pulse spike (pulse − EMA)/EMA (996–999), so **multiplying all of them by a constant changes nothing**. Mesh edge weight J = 0.999 for every edge (`oro_mesh.py` 93–96) |
| Delta reconciliation | real, but on the threshold only | `run()` 986–1001: a damped occupancy + Levy spike → `pressure` → next month's Oasis threshold. It does **not** modify node state |
| `reconcile()` | **logging stub / post-hoc** | `reconcile_whole_vs_parts` (1147–1152) is an accounting check after a run. In the user's repo `Oroboro/consciousness-mapping/metastasis_extended_sim.py` line 95 and `metastasis_data_informed_sim.py` line 125, `reconcile()` only counts cells and logs them |

## 2. New in the copy (labelled schematic): real-time closed-loop reconcile()
`code/inverse_loop.py`. Every month, and *instantly* after any event that seats a dormant cell (arrival, hop, AdaptOrDie, re-anneal), the Dictator streams one "hold" entry per occupied niche edge. Levy weighs each entry with `W_hold` (containment field h_e = W_hold × occupants). The niche is then restabilized exactly: all 1,024 charge configurations of its 10 nodes are scored, and the minimum of E = Σ J_e·F_e − Σ h_e·F_e is taken (F_e = 1 if frustrated). Ties go first to configurations that frustrate every occupied edge, then to the fewest flips. An occupied *repaired* edge loses its repair if h_e > J_e. The NaCl rule, Genesis and the circulation ring are not changed. The occupancy delta (whole = sum of parts) and the inversion symmetry are checked every month. All checks passed in every arm (column "checks").

## 3. Phase 2 result: exact minimum hold weight
For every non-empty occupancy pattern of the 17 occupiable niche edges (2^17 − 1 patterns × 1,024 configurations), I computed the smallest W_hold/J for which every minimum-energy configuration frustrates every occupied edge. **W*/J = 9**, so **W_hold ≥ 8.991** (J = 0.999). The value is the same for all 20 organ niches and for landing-only patterns. It is reached by a 9-edge occupancy path (see `BOUNDARY_CONDITIONS.md`).

Tightness ladder (`data/ladder_hold_weight.csv`; "stress" = exit_p 0.1, col_accept 1, establishment thresholds 0, hop 1, repair 0.5):

| ladder | W_hold/J | W_hold | runs | P(any colony) [95% CI] | open-path colonization checks | occupied-open edges after restabilization |
|---|---|---|---|---|---|---|
| native | 0 | 0.000 | 2,500 | 10.28% [9.12%, 11.54%] | 478 | 895,228 |
| native | 2 | 1.998 | 2,500 | 1.24% [0.84%, 1.76%] | 43 | 45,375 |
| native | 4 | 3.996 | 2,500 | 0.08% [0.01%, 0.29%] | 3 | 2,307 |
| native | 6 | 5.994 | 2,500 | 0.00% [0.00%, 0.15%] | 0 | 129 |
| native | 8 | 7.992 | 2,500 | 0.00% [0.00%, 0.15%] | 0 | 0 |
| native | 9 | 8.991 | 2,500 | 0.00% [0.00%, 0.15%] | 0 | 0 |
| stress | 0 | 0.000 | 2,500 | 90.84% [89.64%, 91.94%] | 7,116 | 830,856 |
| stress | 1 | 0.999 | 2,500 | 84.96% [83.50%, 86.34%] | 6,095 | 658,517 |
| stress | 2 | 1.998 | 2,500 | 41.60% [39.66%, 43.56%] | 1,779 | 49,728 |
| stress | 3 | 2.997 | 2,500 | 11.92% [10.68%, 13.25%] | 434 | 10,436 |
| stress | 4 | 3.996 | 2,500 | 3.00% [2.37%, 3.75%] | 100 | 2,405 |
| stress | 5 | 4.995 | 2,500 | 0.68% [0.40%, 1.09%] | 21 | 647 |
| stress | 6 | 5.994 | 2,500 | 0.16% [0.04%, 0.41%] | 7 | 146 |
| stress | 7 | 6.993 | 2,500 | 0.08% [0.01%, 0.29%] | 5 | 34 |
| stress | 8 | 7.992 | 2,500 | 0.04% [0.00%, 0.22%] | 1 | 6 |
| stress | 8.5 | 8.492 | 2,500 | 0.04% [0.00%, 0.22%] | 1 | 6 |
| stress | 8.9 | 8.891 | 2,500 | 0.04% [0.00%, 0.22%] | 1 | 6 |
| stress | 9 | 8.991 | 2,500 | 0.00% [0.00%, 0.15%] | 0 | 0 |
| stress | 10 | 9.990 | 2,500 | 0.00% [0.00%, 0.15%] | 0 | 0 |
| stress | 14.014 | 14.000 | 2,500 | 0.00% [0.00%, 0.15%] | 0 | 0 |

Empirically, the stress ladder first shows zero breaches at W_hold/J = 9.0. The largest weight with a breach was 8.9, so the exact bound is also the observed edge. With native parameters, colonies already stopped at a lower weight. This shows the worst-case pattern is rare, but only the exact value is a guarantee.

## 4. Verification (forward simulation, paired seeds = cancer seed × 1000 + k, Clopper–Pearson 95% CIs)
"open-path checks" counts committed waking cells that reached the colonization test on a locked edge. Zero means containment held at every check.

### Main

| Arm | id | runs | P(any colony) [95% CI] | overt/run | dormant/run | circulating/run | P(residual-free) [95% CI] | open-path checks | occupied-open after restab. | checks |
|---|---|---|---|---|---|---|---|---|---|---|
| native baseline (open loop) | `A0_native_baseline` | 10,000 | 9.42% [8.85%, 10.01%] | 0.102 | 6.46 | 2.25 | 0.02% [0.00%, 0.07%] | 1,849 | 0 | pass |
| S*: closed loop, W_hold = 8.991 | `A1_Sstar_closed_loop` | 10,000 | 0.00% [0.00%, 0.04%] | 0.000 | 6.54 | 2.25 | 0.02% [0.00%, 0.07%] | 0 | 0 | pass |
| S*: Oasis pinned at exactly 0.65 | `A1p_Sstar_pinned_0.65` | 10,000 | 0.00% [0.00%, 0.04%] | 0.000 | 10.59 | 2.20 | 0.00% [0.00%, 0.04%] | 0 | 0 | pass |
| stress settings, open loop | `A0s_stress_open_loop` | 10,000 | 92.39% [91.85%, 92.90%] | 2.956 | 4.62 | 2.19 | 0.02% [0.00%, 0.07%] | 29,563 | 0 | pass |
| S*: stress settings | `A1s_Sstar_stress` | 10,000 | 0.00% [0.00%, 0.04%] | 0.000 | 6.57 | 2.25 | 0.02% [0.00%, 0.07%] | 0 | 0 | pass |
| S*: stress + shedding x3 + exit 0.5 | `A1x_Sstar_stress_shed_x3` | 5,000 | 0.00% [0.00%, 0.07%] | 0.000 | 22.30 | 7.28 | 0.00% [0.00%, 0.07%] | 0 | 0 | pass |

### Levy weights

| Arm | id | runs | P(any colony) [95% CI] | overt/run | dormant/run | circulating/run | P(residual-free) [95% CI] | open-path checks | occupied-open after restab. | checks |
|---|---|---|---|---|---|---|---|---|---|---|
| S*, six native Levy weights = 0 | `A1w_Sstar_native_levy_weights_0` | 5,000 | 0.00% [0.00%, 0.07%] | 0.000 | 10.62 | 2.21 | 0.00% [0.00%, 0.07%] | 0 | 0 | pass |
| S*, stress, six native weights = 0 | `A1ws_Sstar_stress_native_levy_weights_0` | 5,000 | 0.00% [0.00%, 0.07%] | 0.000 | 10.62 | 2.21 | 0.00% [0.00%, 0.07%] | 0 | 0 | pass |
| open loop, six native weights = 0 | `A0w_open_native_levy_weights_0` | 5,000 | 18.14% [17.08%, 19.24%] | 0.206 | 10.46 | 2.21 | 0.00% [0.00%, 0.07%] | 1,959 | 0 | pass |

### Static weave (no reconcile loop)

| Arm | id | runs | P(any colony) [95% CI] | overt/run | dormant/run | circulating/run | P(residual-free) [95% CI] | open-path checks | occupied-open after restab. | checks |
|---|---|---|---|---|---|---|---|---|---|---|
| rim weave, bowl 0, escapes closed | `S1_static_rim_weave` | 10,000 | 0.00% [0.00%, 0.04%] | 0.000 | 6.54 | 2.25 | 0.02% [0.00%, 0.07%] | 0 | 0 | pass |
| same, stress | `S1s_static_rim_weave_stress` | 5,000 | 0.00% [0.00%, 0.07%] | 0.000 | 6.58 | 2.26 | 0.02% [0.00%, 0.11%] | 0 | 0 | pass |
| reopen: bowl 0.5 | `S1x_rim_weave_reopen_bowl0.5` | 2,500 | 72.92% [71.13%, 74.65%] | 1.433 | 5.55 | 2.24 | 0.04% [0.00%, 0.22%] | 3,583 | 0 | pass |
| reopen: hop 0.2 | `S1x_rim_weave_reopen_hop0.2` | 2,500 | 56.24% [54.27%, 58.20%] | 0.943 | 5.84 | 2.24 | 0.04% [0.00%, 0.22%] | 2,357 | 0 | pass |
| reopen: repair 0.08 | `S1x_rim_weave_reopen_repair0.08` | 2,500 | 54.60% [52.62%, 56.57%] | 1.075 | 5.71 | 2.24 | 0.04% [0.00%, 0.22%] | 2,687 | 0 | pass |
| reopen: AdaptOrDie | `S1x_rim_weave_reopen_adapt_on` | 2,500 | 46.84% [44.87%, 48.82%] | 0.718 | 6.01 | 2.25 | 0.04% [0.00%, 0.22%] | 1,794 | 0 | pass |
| native colouring, escapes closed | `S0_native_mesh_escapes_closed` | 2,500 | 48.72% [46.74%, 50.70%] | 0.682 | 6.04 | 2.25 | 0.04% [0.00%, 0.22%] | 1,706 | 0 | pass |
| all niches closed (degenerate) | `S2_closed_niche_degenerate` | 5,000 | 0.00% [0.00%, 0.07%] | 0.000 | 33.07 | 1.03 | 0.00% [0.00%, 0.07%] | 0 | 0 | pass |

### Parameter cuts (open loop)

| Arm | id | runs | P(any colony) [95% CI] | overt/run | dormant/run | circulating/run | P(residual-free) [95% CI] | open-path checks | occupied-open after restab. | checks |
|---|---|---|---|---|---|---|---|---|---|---|
| barrier 0.55 | `B_barrier_0.55` | 10,000 | 0.00% [0.00%, 0.04%] | 0.000 | 6.54 | 2.25 | 0.02% [0.00%, 0.07%] | 1,899 | 0 | pass |
| barrier 0.55, probe | `Bp_barrier_0.55_probe` | 5,000 | 0.00% [0.00%, 0.07%] | 0.000 | 6.58 | 2.26 | 0.02% [0.00%, 0.11%] | 24,707 | 0 | pass |
| barrier 0.53, probe | `Bp_barrier_0.53_probe` | 5,000 | 0.50% [0.32%, 0.74%] | 0.005 | 6.58 | 2.26 | 0.02% [0.00%, 0.11%] | 24,662 | 0 | pass |
| barrier 0.50, probe | `Bp_barrier_0.50_probe` | 5,000 | 2.68% [2.25%, 3.17%] | 0.028 | 6.56 | 2.26 | 0.02% [0.00%, 0.11%] | 24,357 | 0 | pass |
| dormancy maintenance 1.0 | `B_wake_maintenance_1.0` | 10,000 | 0.00% [0.00%, 0.04%] | 0.000 | 6.54 | 2.25 | 0.02% [0.00%, 0.07%] | 0 | 0 | pass |
| maintenance 0.99, probe | `Bp_wake_maintenance_0.99_probe` | 5,000 | 1.50% [1.18%, 1.88%] | 0.015 | 6.54 | 2.27 | 0.02% [0.00%, 0.11%] | 88 | 0 | pass |
| exit_p 0 | `B_exit_p_0` | 10,000 | 0.00% [0.00%, 0.04%] | 0.000 | 6.54 | 2.25 | 0.02% [0.00%, 0.07%] | 0 | 0 | pass |
| col_accept 0 | `B_col_accept_0` | 10,000 | 0.00% [0.00%, 0.04%] | 0.000 | 6.54 | 2.25 | 0.02% [0.00%, 0.07%] | 1,899 | 0 | pass |
| organ perm x0.352941 | `B_organ_perm_scale_0.3529` | 10,000 | 0.00% [0.00%, 0.04%] | 0.000 | 1.07 | 2.03 | 5.59% [5.15%, 6.06%] | 93 | 0 | pass |
| organ perm x0.352941, probe | `Bp_organ_perm_scale_0.3529_probe` | 5,000 | 0.00% [0.00%, 0.07%] | 0.000 | 1.05 | 2.06 | 5.84% [5.21%, 6.53%] | 997 | 0 | pass |
| organ perm x0.40, probe | `Bp_organ_perm_scale_0.40_probe` | 5,000 | 2.60% [2.18%, 3.08%] | 0.027 | 1.47 | 2.09 | 3.34% [2.86%, 3.88%] | 1,446 | 0 | pass |
| shedding 0 (degenerate) | `D_shed_0` | 10,000 | 0.00% [0.00%, 0.04%] | 0.000 | 0.00 | 0.00 | 100.00% [99.96%, 100.00%] | 0 | 0 | pass |
| seed threshold 0.85 (degenerate) | `D_seed_threshold_0.85` | 5,000 | 0.00% [0.00%, 0.07%] | 0.000 | 0.00 | 1.99 | 13.94% [12.99%, 14.93%] | 0 | 0 | pass |
| seed threshold 0.80, probe | `Dp_seed_threshold_0.80_probe` | 5,000 | 1.48% [1.16%, 1.85%] | 0.015 | 0.01 | 1.99 | 13.60% [12.66%, 14.58%] | 75 | 0 | pass |

### Timing of the closed loop

| Arm | id | runs | P(any colony) [95% CI] | overt/run | dormant/run | circulating/run | P(residual-free) [95% CI] | open-path checks | occupied-open after restab. | checks |
|---|---|---|---|---|---|---|---|---|---|---|
| start month 2 | `T_closed_start_2` | 5,000 | 0.00% [0.00%, 0.07%] | 0.000 | 6.55 | 2.27 | 0.02% [0.00%, 0.11%] | 0 | 9 | pass |
| start month 12 | `T_closed_start_12` | 5,000 | 0.10% [0.03%, 0.23%] | 0.001 | 6.55 | 2.27 | 0.02% [0.00%, 0.11%] | 9 | 116 | pass |
| start month 60 | `T_closed_start_60` | 5,000 | 2.42% [2.01%, 2.88%] | 0.024 | 6.53 | 2.27 | 0.02% [0.00%, 0.11%] | 225 | 473 | pass |
| start month 108 | `T_closed_start_108` | 5,000 | 7.54% [6.82%, 8.31%] | 0.081 | 6.49 | 2.27 | 0.02% [0.00%, 0.11%] | 722 | 752 | pass |
| start month 60, stress | `Ts_closed_start_60_stress` | 2,500 | 58.88% [56.92%, 60.82%] | 0.960 | 6.06 | 2.26 | 0.04% [0.00%, 0.22%] | 2,401 | 285 | pass |

Whole-system vs 4-part decomposition (first 4 seeds per cancer in every arm): 1358 of 1360 pairs are bit-identical; pairs that were not bit-identical: `L_stress_omega_3` (1 of 20; colonies whole 4 vs parts 3), `L_stress_omega_4` (1 of 20; colonies whole 1 vs parts 0) (`data/whole_vs_parts_all.csv`). Under the closed loop, instant restabilization can depend on the order in which parts are processed, so bit-identity is not guaranteed there. The S\* outcome (zero colonies, zero open-path checks) was the same in both modes in every pair checked.

Closed-loop bookkeeping in the main S\* arm (10,000 runs): on average 20.9 node flips and 5.57 repair reversals per run. At month 120, 58,764 of 58,764 occupied niche edges (summed over runs) were frustrated, and 58,728 of them lie on an odd cycle. The mean number of frustrated mesh edges at month 120 was 25.8 of 89 (native start: 32).

Column "occupied-open after restab." counts occupied open edges anywhere in the mesh just after each restabilization call, summed over calls. A call only re-colours the organs involved in that event, so in late-start arms it also counts cells that settled before the loop started. The decisive column is "open-path checks".

## 5. Phase 1: terminal inversion (t = 120 → 1)
`code/backward_solver.py` abstracts one month of `Part.step` (same stage order) into 11 transition predicates. Each is true if the transition has positive probability for some cell, using exact sup/inf: sup fo = organ permissiveness (not attained), sup Oasis score = 1.000, inf = 0.000. It then computes backward reachability V_t of "can still reach an overt colony by month 120". With all predicates native, V_t contains every state for every t: a cell shed in any month, even month 120, can colonize in its arrival month. So the condition at every t−1 is the same: *no dormant cell may sit on a locked edge at the colonization check of month t, and no hop, re-seat or repair may create one before that check.* No relaxed month exists near the end.

| configuration | colonization reachable | latest shed month that can still colonize by 120 | months from shedding to colony (min) |
|---|---|---|---|
| native_baseline (open loop, native colouring) | True | 120 | 1 |
| S* closed loop, omega = omega* | False | None | None |
| closed loop, omega = 4 (below omega*) | True | 120 | 1 |
| static rim weave, bowl 0, escapes closed | False | None | None |
| static rim weave, bowl 0, hop/repair 0, AdaptOrDie ON | True | 118 | 3 |
| barrier 0.55 (open loop) | False | None | None |
| barrier 0.54 (open loop) | True | 120 | 1 |

**All minimal cuts** (exhaustive over 2^11 predicate subsets): {shed}, {arrest}, {commit}, {seed}, {wake}, {establish}, {accept}, {land_locked, hop, adapt, repair}. Only the last one, {land on open edge, hop, AdaptOrDie, repair}, is containment by frustrated loops, and the closed loop at W ≥ W* switches all four off together. The rest remove a cascade step: shedding, arrest, gate commit, seeding, reawakening, establishment, acceptance. Under your constraints, (b) rules out the commit cut (the gate stays at 0.65 and the sup score is 1.0), and (a) rules out removing dormancy (shed, arrest, seed). The MILP (`scipy.optimize.milp`/HiGHS, smallest normalised change from the calibrated parameters) therefore returns, for the profile with your constraints (a)+(b)+(c): closed loop on, W_hold/J = 9.0, and every other parameter left at its calibrated value. Unconstrained, the closest solution is barrier = 0.55.

## 6. Phase 3: shedding, thresholds and reawakening as dependent variables
`code/phase3_monitor.py` reads the topology and occupancy at the end of every month (200 seeds × 5 cancers per configuration). It solves next month's required values: shedding must be 0 if a seedable landing edge is locked; reawakening must be 0 if a dormant cell on an open edge has fo > threshold; and the extra establishment threshold b_req is the largest open-edge gap fo − thr.

| configuration | run-months | shedding must be 0 | reawakening must be 0 | max b_req | max dormant cells on open edges |
|---|---|---|---|---|---|
| A0_native_baseline | 120,000 | 100.00% | 64.41% | 0.5427 | 18 |
| A1_Sstar_closed_loop | 120,000 | 0.00% | 0.00% | 0.0000 | 0 |
| S1_static_rim_weave | 120,000 | 0.00% | 0.00% | 0.0000 | 0 |

Native model: shedding is forced to 0 in 100.0% of run-months, reawakening to 0 in 64.4%, and the extra establishment threshold needed reaches 0.5427. Under S\*, no month constrains any of the three, so **they are not identifiable from the end-state topology: they are free**. In the static rim weave with bowl 0, the landing pool has no open edge, so shedding is also free.

## 7. Residual-free probability (target "= 1.0")
Closed loop on (colonization stays 0 in every arm below), shedding multiplier solved downwards:

| shedding multiplier | stronger clearance (circ ×1.65, dormant ×20) | runs | P(any colony) | dormant/run | circulating/run | P(residual-free) [95% CI] |
|---|---|---|---|---|---|---|
| 0 | no | 2,500 | 0.00% | 0.00 | 0.000 | 100.00% [99.85%, 100.00%] |
| 0.002 | no | 2,500 | 0.00% | 0.01 | 0.003 | 98.76% [98.24%, 99.16%] |
| 0.005 | no | 2,500 | 0.00% | 0.02 | 0.005 | 97.12% [96.39%, 97.74%] |
| 0.01 | no | 2,500 | 0.00% | 0.05 | 0.009 | 94.44% [93.47%, 95.31%] |
| 0.02 | no | 2,500 | 0.00% | 0.06 | 0.017 | 92.16% [91.04%, 93.18%] |
| 0.05 | no | 2,500 | 0.00% | 0.10 | 0.047 | 87.00% [85.62%, 88.29%] |
| 0 | yes | 2,500 | 0.00% | 0.00 | 0.000 | 100.00% [99.85%, 100.00%] |
| 0.002 | yes | 2,500 | 0.00% | 0.00 | 0.001 | 99.88% [99.65%, 99.98%] |
| 0.005 | yes | 2,500 | 0.00% | 0.00 | 0.003 | 99.64% [99.32%, 99.84%] |
| 0.01 | yes | 2,500 | 0.00% | 0.00 | 0.005 | 99.32% [98.91%, 99.60%] |
| 0.02 | yes | 2,500 | 0.00% | 0.00 | 0.008 | 98.92% [98.43%, 99.29%] |
| 0.05 | yes | 2,500 | 0.00% | 0.00 | 0.019 | 97.80% [97.15%, 98.34%] |

Exactly 1.0 needs shedding = 0. That is degenerate, and it is also how the forward study got its only 100% (`shed_mult=0.0`). With any shedding, clearance is capped at 0.99 per month (`oro_native.py` 278, 341), and buffered cells can stay in circulation, so residual cells keep a positive probability.

## 8. Levy weights: necessary and sufficient
- **Hold weight:** W_hold ≥ 8.991 (W*/J = 9) is necessary for the pattern-free guarantee: the witness pattern breaks it below 9, and the stress ladder shows a breach at 8.9. It is also sufficient (exact; 0 breaches in every arm at ≥ 9).
- **Six native weights (clear 1, detach 7, fail 2, colonize 14, exit 4, extract 4):** not needed. Setting all six to 0 kept S\* at zero colonies: 0.00% (95% CI 0.00%–0.07%), and under stress 0.00% (95% CI 0.00%–0.07%). Their minimum for S\* is therefore 0. They only scale the damper pulse, which is invariant to multiplying all weights by the same constant.
- Only the ratio W_hold/J matters. Absolute Levy units are not identifiable.

## 9. Caveats
1. The closed loop, the hold weight and the static rim weave are **new schematic mechanisms**. The original model had none of them. The result says what the mesh would have to do, not what it already did.
2. Containment keeps cells dormant: there were 6.54 dormant cells per run at month 120 under S\*, against 6.46 in the baseline. It is the opposite of the residual-free goal. The two targets cannot both be 1.0 unless shedding is 0.
3. As occupancy grows, restabilization frustrates more of the niche. That is how the weave holds cells, and no niche is closed in advance. The fully closed niche is reported separately as the degenerate reference.
4. The Oasis gate keeps the native rest bump and damper on top of 0.65 in the main S\* arm (effective range 0.650–1.834). The pinned arm holds it at exactly 0.65 and still gives zero colonies.
5. Zero colonies in N runs is backed by the exact backward proof. The CI is reported only as the sampling check.
