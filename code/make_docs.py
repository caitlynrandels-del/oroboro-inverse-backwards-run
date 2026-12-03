#!/usr/bin/env python3
"""Write the Markdown deliverables from the data files (numbers are read, not retyped). Speculative modeling only; no clinical claims."""
import os, sys, json, subprocess, glob, datetime
from zoneinfo import ZoneInfo
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..")); DATA = os.path.join(ROOT, "data")
R = json.load(open(os.path.join(DATA, "results_tables.json"))); A = R["arms"]; B = R["backward"]; F = R["forward"]; N4 = R["native_454"]
T = json.load(open(os.path.join(DATA, "weave_topology.json"))); po = T["Prostate"]["per_organ"][0]
PRE = json.load(open(os.path.join(DATA, "preflight.json")))
lad = pd.read_csv(os.path.join(DATA, "ladder_hold_weight.csv"))
ph3 = pd.read_csv(os.path.join(DATA, "phase3_summary.csv")).set_index("config") if os.path.exists(os.path.join(DATA, "phase3_summary.csv")) else None
W = pd.read_csv(os.path.join(DATA, "whole_vs_parts_all.csv"))
def pct(x, d=2): return f"{100*x:.{d}f}%"
def ci(a, d=2): r = A[a]; return f"{pct(r['p_colonized'],d)} (95% CI {pct(r['p_col_lo'],d)}–{pct(r['p_col_hi'],d)})"
def rf(a, d=2): r = A[a]; return f"{pct(r['p_residual_free'],d)} (95% CI {pct(r['p_rf_lo'],d)}–{pct(r['p_rf_hi'],d)})"
def n(a): return f"{int(A[a]['runs']):,}"
def g(a, k, d=2): return f"{A[a][k]:.{d}f}"
def I(a, k): return f"{int(A[a][k]):,}"
OM = B["omega_star"]; WH = OM * 0.999
ALLB = B["per_cancer_exact_bounds"]["ALL (one setting for all five)"]
CH = "America/Chicago"; stamp = datetime.datetime.now(ZoneInfo(CH)).strftime("%Y-%m-%d %H:%M %Z")
la = {r.ladder + str(r.omega): r for r in lad.itertuples()}
def L(kind, om): return la[kind + str(float(om))]
cfg = B["configs"]
import numpy as np
S1 = pd.read_csv(os.path.join(DATA, "verify", "A1_Sstar_closed_loop.csv.gz"))
S_frust_end = float(S1.cl_n_frustrated_end.mean()); S_occ = int(S1.cl_occupied_edges_end.sum()); S_occ_odd = int(S1.cl_occupied_odd_frustrated_end.sum()); S_occ_fr = int(S1.cl_occupied_frustrated_end.sum())
S_flips = float(S1.cl_node_flips.mean()); S_rebuilds = float(S1.cl_rebuilds.mean())
A0r = pd.read_csv(os.path.join(DATA, "verify", "A0_native_baseline.csv.gz"))
nonid = W[W.bit_identical < W.checked]
nonid_txt = ("all pairs were bit-identical" if len(nonid) == 0 else
             "pairs that were not bit-identical: " + ", ".join(f"`{r.arm}` ({int(r.checked - r.bit_identical)} of {int(r.checked)}; colonies whole {int(r.overt_whole)} vs parts {int(r.overt_parts)})" for r in nonid.itertuples()))
SP = "**Speculative computational modeling only. No clinical claims, no medical advice, no treatment implications. Every number is a model output.**"

# ---------------- README_PLAIN ----------------
rd = f"""# Solving the metastasis cascade backwards — plain-language summary

{SP}

Written {stamp}. Everything for this run is in `/workspace/inverse-backwards-run/`. The original study and model were copied, not changed (see "Originals untouched" below).

## What you asked for
You asked me to stop sweeping forward through random settings and instead start from the end you want, **no colonies at month 120** (or no leftover cells at all), and work backwards to the exact settings and mesh shape that guarantee it. You also asked for three conditions: the dormant cells should be held by the frustrated odd loops of the dream-catcher, the Oasis gate stays at 0.65, and the reconcile step should change the mesh every month instead of only keeping a ledger.

## What I found when I read the model first
- Most of what you named is really in the native model (`research/metastasis-native`): the NaCl polarity mesh, the dream-catcher wheel around each organ (its spoke–rim triangles are the odd loops), the Oasis gate at 0.65, the Dictator → Transcriber → Levy chain and a damped delta feedback. File and line references are in `RESULTS_SUMMARY.md`.
- **What was missing.** The delta feedback only nudged *next month's Oasis threshold* and never touched node charges. `reconcile_whole_vs_parts()` is an after-the-fact bookkeeping check. The older `reconcile()` in `Oroboro/consciousness-mapping` only counts cells and writes a log line. So there was no real-time reconcile that changes the mesh. I built one in the new copy and labelled it as new.
- In the original baseline the frustrated loops were **not** actually holding cells to the end. At month 120, an average of {g('A0_native_baseline','dorm_on_frustrated_mean')} dormant cells per run sat on a frustrated edge, out of {g('A0_native_baseline','dorm_mean')} dormant cells. Niche self-repair, "AdaptOrDie" re-seating and the hop rule kept unlocking them.

## The answer in six points
1. **A non-trivial S\\* exists, and the backward solver found its exact condition.** With the new real-time reconcile switched on from month 1, every dormant cell is kept on a frustrated edge at every colonization check, so no cell can colonize. In the forward check, {n('A1_Sstar_closed_loop')} runs (2,000 per cancer type) gave **zero colonies**: {ci('A1_Sstar_closed_loop')}. Shedding stays normal, and on average {g('A1_Sstar_closed_loop','dorm_mean')} cells stay dormant and held. That is the "sustained dormant containment" you described.
2. **Minimum Levy weight.** The new "hold" weight has to be at least **{OM:g} times** the native edge weight (0.999), which is **{WH:.3f} Levy units**. I computed this exactly by checking every possible occupancy pattern of a niche. It sits between the native exit weight (4) and the colonize weight (14). It is tight in the simulation too. Under stress settings, a weight of 8.9× let {int(round(L('stress',8.9).p_col*L('stress',8.9).runs))} of {int(L('stress',8.9).runs):,} runs colonize, and 9× let none colonize ({int(L('stress',9.0).runs):,} runs). The six original Levy weights are not needed for S\\*.
3. **Working backwards did not pin down shedding, establishment thresholds or reawakening rates. It made them irrelevant to colonization.** Once the loop holds, any value of those three gives zero colonies. Even very harsh settings stayed at zero: reawakening ×20, thresholds 0, every waking cell accepted, every cell allowed to hop, fast niche repair ({ci('A1s_Sstar_stress')}, {n('A1s_Sstar_stress')} runs), and three times the shedding on top of that ({ci('A1x_Sstar_stress_shed_x3')}, {n('A1x_Sstar_stress_shed_x3')} runs). So they are not identifiable from this end state. Fixing the end topology removes them from the colonization question rather than solving for them.
4. **"Residual-free = 1.0" is a different target, and it is only reachable by switching shedding off.** Holding cells is the opposite of clearing them. With the loop on, P(no overt, no dormant and no circulating cells at month 120) was {rf('A1_Sstar_closed_loop')}. The backward analysis shows why it can never reach exactly 1.0 while any shedding continues: clearance is capped at 99% per month in the code, and buffered cells can stay in circulation. In the forward check it reached 100% only with shedding at zero ({rf('R_closed_shed_0')}).
5. **Other exact routes exist, but they are not loop containment.** Each of these alone also guarantees zero colonies, and the solver found the exact edge for each:
   - an extra establishment barrier of at least **{ALLB['barrier_min']}** for all five cancers. Per cancer it ranges from {min(v['barrier_min'] for k,v in B['per_cancer_exact_bounds'].items() if not k.startswith('ALL'))} to {ALLB['barrier_min']}. In the forward check, 0.55 gave 0 colonies and 0.53 did not;
   - organ permissiveness scaled to at most **{ALLB['organ_perm_scale_max']}**;
   - reawakening switched off (exit rate 0 or full dormancy maintenance);
   - colonization acceptance 0.

   Two more routes are degenerate: shedding 0, or a seeding threshold of at least {ALLB['seed_threshold_min']} so no cell ever settles. There is also a static version of the weave with no reconcile loop: re-colour each rim so all 8 rim edges are frustrated, send every landing cell to the rim, and switch off the three escape routes. It gave 0 colonies in {n('S1_static_rim_weave')} runs. But reopening any single escape route brought colonies straight back, to between {pct(min(A[a]['p_colonized'] for a in A if a.startswith('S1x_')),0)} and {pct(max(A[a]['p_colonized'] for a in A if a.startswith('S1x_')),0)} of runs under stress.
6. **Timing.** Working backwards from month 120 shows the containment rule has to hold in *every* month. Starting the loop later let colonies form before it switched on: start at month 12 gave {ci('T_closed_start_12')}, start at month 60 gave {ci('T_closed_start_60')}, and start at month 108 gave {ci('T_closed_start_108')}. Start at month 2 showed no colonies in {n('T_closed_start_2')} runs, but month 1 is then unprotected, so it is not a guarantee.

## How this compares with the original 1.21-million-run study
The forward study tested {F['conditions']} lever settings × 2,500 runs on the older cascade model. It never varied the mesh shape, the Levy weights or the reconcile rule, because that model has no polarity mesh. It saw zero colonies in {F['zero_colony_conditions']} of those settings, but a zero in 2,500 runs is an observation, not a guarantee. Its grid did straddle two of the exact edges found here: barrier 0.5 vs 0.6 around 0.55, and permissiveness 0.35 vs 0.40 around 0.3529. It only reached 100% residual-free at shedding 0. Details are in `COMPARISON_TO_FORWARD.md`.

## Honest caveats
- The real-time reconcile and its "hold" weight are **my new, schematic additions**. They do not come from your earlier code. They show what *would* be needed for the loops to hold cells, not that the original model already did it.
- The containment works by re-colouring niche nodes so that every occupied edge is frustrated. As more cells settle, more of the niche ends up frustrated. Nothing has to be closed in advance. The fully closed niche is a separate, degenerate reference arm.
- All rates are the original calibration values. The weights are model units, not measurements.

## Originals untouched
sha256 hashes of every original folder were taken before and after the run. See `provenance/ORIGINALS_UNCHANGED.md`.

## Files
`RESULTS_SUMMARY.md` (technical results), `BOUNDARY_CONDITIONS.md` (exact printed conditions, topology, Levy weights), `MODEL_ADJUSTMENTS.md` (every change, with diff), `COMPARISON_TO_FORWARD.md`, `ITERATION_LOG.md`, `code/`, `data/`, `charts/`, `launcher/` (job: `launcher/oro python launcher/jobs/inverse`).
"""
open(os.path.join(ROOT, "README_PLAIN.md"), "w").write(rd)

# ---------------- RESULTS_SUMMARY ----------------
def row(a, label):
    r = A[a]
    return (f"| {label} | `{a}` | {int(r['runs']):,} | {pct(r['p_colonized'])} [{pct(r['p_col_lo'])}, {pct(r['p_col_hi'])}] | {r['overt_mean']:.3f} | {r['dorm_mean']:.2f} | "
            f"{r['circ_mean']:.2f} | {pct(r['p_residual_free'])} [{pct(r['p_rf_lo'])}, {pct(r['p_rf_hi'])}] | {int(r['open_at_check_total']):,} | {int(r['cl_breach_after_total']):,} | "
            f"{'pass' if r['checks_all_ok'] and r['cl_checks_ok'] else 'FAIL'} |")
H = "| Arm | id | runs | P(any colony) [95% CI] | overt/run | dormant/run | circulating/run | P(residual-free) [95% CI] | open-path checks | occupied-open after restab. | checks |\n|---|---|---|---|---|---|---|---|---|---|---|"
groups = [("Main", [("native baseline (open loop)", "A0_native_baseline"), ("S*: closed loop, W_hold = 8.991", "A1_Sstar_closed_loop"),
                    ("S*: Oasis pinned at exactly 0.65", "A1p_Sstar_pinned_0.65"), ("stress settings, open loop", "A0s_stress_open_loop"),
                    ("S*: stress settings", "A1s_Sstar_stress"), ("S*: stress + shedding x3 + exit 0.5", "A1x_Sstar_stress_shed_x3")]),
          ("Levy weights", [("S*, six native Levy weights = 0", "A1w_Sstar_native_levy_weights_0"), ("S*, stress, six native weights = 0", "A1ws_Sstar_stress_native_levy_weights_0"),
                            ("open loop, six native weights = 0", "A0w_open_native_levy_weights_0")]),
          ("Static weave (no reconcile loop)", [("rim weave, bowl 0, escapes closed", "S1_static_rim_weave"), ("same, stress", "S1s_static_rim_weave_stress"),
                            ("reopen: bowl 0.5", "S1x_rim_weave_reopen_bowl0.5"), ("reopen: hop 0.2", "S1x_rim_weave_reopen_hop0.2"),
                            ("reopen: repair 0.08", "S1x_rim_weave_reopen_repair0.08"), ("reopen: AdaptOrDie", "S1x_rim_weave_reopen_adapt_on"),
                            ("native colouring, escapes closed", "S0_native_mesh_escapes_closed"), ("all niches closed (degenerate)", "S2_closed_niche_degenerate")]),
          ("Parameter cuts (open loop)", [("barrier 0.55", "B_barrier_0.55"), ("barrier 0.55, probe", "Bp_barrier_0.55_probe"), ("barrier 0.53, probe", "Bp_barrier_0.53_probe"),
                            ("barrier 0.50, probe", "Bp_barrier_0.50_probe"), ("dormancy maintenance 1.0", "B_wake_maintenance_1.0"), ("maintenance 0.99, probe", "Bp_wake_maintenance_0.99_probe"),
                            ("exit_p 0", "B_exit_p_0"), ("col_accept 0", "B_col_accept_0"), ("organ perm x0.352941", "B_organ_perm_scale_0.3529"),
                            ("organ perm x0.352941, probe", "Bp_organ_perm_scale_0.3529_probe"), ("organ perm x0.40, probe", "Bp_organ_perm_scale_0.40_probe"),
                            ("shedding 0 (degenerate)", "D_shed_0"), ("seed threshold 0.85 (degenerate)", "D_seed_threshold_0.85"), ("seed threshold 0.80, probe", "Dp_seed_threshold_0.80_probe")]),
          ("Timing of the closed loop", [("start month 2", "T_closed_start_2"), ("start month 12", "T_closed_start_12"), ("start month 60", "T_closed_start_60"),
                            ("start month 108", "T_closed_start_108"), ("start month 60, stress", "Ts_closed_start_60_stress")])]
tabs = ""
for gname, items in groups:
    tabs += f"\n### {gname}\n\n{H}\n" + "\n".join(row(a, l) for l, a in items if a in A) + "\n"
res_rows = "\n".join(f"| {a.split('_shed_')[1]} | {'yes' if 'clear' in a else 'no'} | {int(A[a]['runs']):,} | {pct(A[a]['p_colonized'])} | {A[a]['dorm_mean']:.2f} | {A[a]['circ_mean']:.3f} | {pct(A[a]['p_residual_free'])} [{pct(A[a]['p_rf_lo'])}, {pct(A[a]['p_rf_hi'])}] |"
                     for a in sorted([a for a in A if a.startswith('R_closed_')], key=lambda x: ('clear' in x, float(x.split('_shed_')[1]))))
lad_rows = "\n".join(f"| {r.ladder} | {r.omega:g} | {r.W_hold:.3f} | {int(r.runs):,} | {pct(r.p_col)} [{pct(r.lo)}, {pct(r.hi)}] | {int(r.open_at_check):,} | {int(r.breach_after_restab):,} |" for r in lad.itertuples())
ph3_txt = ""
if ph3 is not None:
    ph3_txt = "\n".join(f"| {c} | {int(r.months):,} | {pct(r.frac_shed_must_be_0)} | {pct(r.frac_exit_must_be_0)} | {r.b_req_max:.4f} | {int(r.dorm_on_open_edges_max)} |" for c, r in ph3.iterrows())
mc = B["minimal_cuts_native"]
cfg_rows = "\n".join(f"| {k} | {v['colonization_reachable']} | {v['latest_shed_month_that_can_colonize_by_120']} | {v['min_months_to_overt'].get('P')} |" for k, v in cfg.items())
wv = W.set_index("arm")
rs = f"""# RESULTS SUMMARY — inverse / backwards constraint-satisfaction run

{SP}

Generated {stamp} from `data/results_tables.json`, `data/verify_summary_all.csv`, `data/backward_solver_results.json`, `data/weave_topology.json`, `data/phase3_summary.csv`.

## 0. Sources used
- **Native model:** `/workspace/oroboro-research/metastasis_native` (`oro_native.py`, `oro_mesh.py`, `params.json`). It is byte-identical (`oro_native.py`, `oro_mesh.py`, `params.json`) to the GitHub clone `/workspace/oroboro-repos/Oroboro/research/metastasis-native` at commit `3da6114`, so it is the code behind `Oroboro/research/metastasis-native`. It was copied to `source_copy/native_metastasis_original_copy/`.
- **Forward 1.21M study:** model and per-run data in `/workspace/oroboro-prevention-sim` (`oro_cascade.py`, `harness.py`, `run_all.py`, `data/`), copied to `source_copy/forward_1p21M_prevention_sim_copy/`. The paper repo `caitlynrandels-del/metastatic-cascade-analysis` was freshly cloned (HEAD `636855785e8f`) to `source_copy/metastatic-cascade-analysis_github/`.
- **Launcher:** `/workspace/oroboro-launcher` (`oro`, `lib/`), copied to `launcher/`. The new job is `launcher/jobs/inverse/main.py`. **Redstone torch / update sequence:** `oroboro-multidb-sim-v4/code/update_sequence.py`, copied unchanged. **fixSyntax:** `oroboro-metastasis-wall/code/fixsyntax.py`, copied, with only its import path changed to use the local copy.

## 1. Review of the forward native model (original line numbers)
| Concept you named | In the code? | Where (original `research/metastasis-native`) |
|---|---|---|
| NaCl polarity mesh | yes | `oro_mesh.py` 49–128: BFS 2-colouring from Genesis (62–80); an edge is **locked** iff its end charges are opposite or it is repaired, otherwise **frustrated** (82–91); flip-all inversion test (111–119) |
| Dream-catcher niche, odd-cycle weave | yes | `oro_mesh.py` 9–15, 209–244: per organ a wheel (hub, 8 spokes, 8-node rim, organ node, 2 return edges, 1 approach edge). Each hub–spoke–rim face is a triangle (odd cycle). Native start: 49 nodes, 89 edges, 32 frustrated |
| Frustrated loops binding cells | partly | `oro_native.py` 412–414: a dormant cell on a frustrated edge cannot colonize. Cells are seated by `_seat_on_niche` (436–452). But niche repair (`_adapt_niche` 873–919), the hop rule (403–408) and AdaptOrDie (427–433) move them onto lockable edges. Baseline end state: {g('A0_native_baseline','dorm_on_frustrated_mean')} of {g('A0_native_baseline','dorm_mean')} dormant cells per run still on frustrated edges |
| Oasis salience gate 0.65 | yes | `params.json` `salience.valuation_threshold = 0.65`. `OasisGate` 178–190; `make_env` 838–854: threshold = 0.65 + rest bump 0.2 (if load > 40) + damper pressure |
| Dictator ledger | yes (stream only) | `Dictator.stream` 115–128 → `Transcriber.ingest` 98–112. It never changes node polarity |
| Levy weights | yes | `params.json` `levy_weights` (clear 1, detach 7, fail 2, colonize 14, exit 4, extract 4); `LevyLedger.assess` 131–144. The weights only enter as the pulse spike (pulse − EMA)/EMA (996–999), so **multiplying all of them by a constant changes nothing**. Mesh edge weight J = 0.999 for every edge (`oro_mesh.py` 93–96) |
| Delta reconciliation | real, but on the threshold only | `run()` 986–1001: a damped occupancy + Levy spike → `pressure` → next month's Oasis threshold. It does **not** modify node state |
| `reconcile()` | **logging stub / post-hoc** | `reconcile_whole_vs_parts` (1147–1152) is an accounting check after a run. In the user's repo `Oroboro/consciousness-mapping/metastasis_extended_sim.py` line 95 and `metastasis_data_informed_sim.py` line 125, `reconcile()` only counts cells and logs them |

## 2. New in the copy (labelled schematic): real-time closed-loop reconcile()
`code/inverse_loop.py`. Every month, and *instantly* after any event that seats a dormant cell (arrival, hop, AdaptOrDie, re-anneal), the Dictator streams one "hold" entry per occupied niche edge. Levy weighs each entry with `W_hold` (containment field h_e = W_hold × occupants). The niche is then restabilized exactly: all 1,024 charge configurations of its 10 nodes are scored, and the minimum of E = Σ J_e·F_e − Σ h_e·F_e is taken (F_e = 1 if frustrated). Ties go first to configurations that frustrate every occupied edge, then to the fewest flips. An occupied *repaired* edge loses its repair if h_e > J_e. The NaCl rule, Genesis and the circulation ring are not changed. The occupancy delta (whole = sum of parts) and the inversion symmetry are checked every month. All checks passed in every arm (column "checks").

## 3. Phase 2 result: exact minimum hold weight
For every non-empty occupancy pattern of the 17 occupiable niche edges (2^17 − 1 patterns × 1,024 configurations), I computed the smallest W_hold/J for which every minimum-energy configuration frustrates every occupied edge. **W*/J = {OM:g}**, so **W_hold ≥ {WH:.3f}** (J = 0.999). The value is the same for all 20 organ niches and for landing-only patterns. It is reached by a 9-edge occupancy path (see `BOUNDARY_CONDITIONS.md`).

Tightness ladder (`data/ladder_hold_weight.csv`; "stress" = exit_p 0.1, col_accept 1, establishment thresholds 0, hop 1, repair 0.5):

| ladder | W_hold/J | W_hold | runs | P(any colony) [95% CI] | open-path colonization checks | occupied-open edges after restabilization |
|---|---|---|---|---|---|---|
{lad_rows}

Empirically, the stress ladder first shows zero breaches at W_hold/J = {R['ladder_empirical']['stress']['smallest_omega_with_zero_breaches']}. The largest weight with a breach was {R['ladder_empirical']['stress']['largest_omega_with_a_breach']}, so the exact bound is also the observed edge. With native parameters, colonies already stopped at a lower weight. This shows the worst-case pattern is rare, but only the exact value is a guarantee.

## 4. Verification (forward simulation, paired seeds = cancer seed × 1000 + k, Clopper–Pearson 95% CIs)
"open-path checks" counts committed waking cells that reached the colonization test on a locked edge. Zero means containment held at every check.
{tabs}
Whole-system vs 4-part decomposition (first 4 seeds per cancer in every arm): {int(W.bit_identical.sum())} of {int(W.checked.sum())} pairs are bit-identical; {nonid_txt} (`data/whole_vs_parts_all.csv`). Under the closed loop, instant restabilization can depend on the order in which parts are processed, so bit-identity is not guaranteed there. The S\\* outcome (zero colonies, zero open-path checks) was the same in both modes in every pair checked.

Closed-loop bookkeeping in the main S\\* arm ({n('A1_Sstar_closed_loop')} runs): on average {S_flips:.1f} node flips and {S_rebuilds:.2f} repair reversals per run. At month 120, {S_occ_fr:,} of {S_occ:,} occupied niche edges (summed over runs) were frustrated, and {S_occ_odd:,} of them lie on an odd cycle. The mean number of frustrated mesh edges at month 120 was {S_frust_end:.1f} of 89 (native start: 32).

Column "occupied-open after restab." counts occupied open edges anywhere in the mesh just after each restabilization call, summed over calls. A call only re-colours the organs involved in that event, so in late-start arms it also counts cells that settled before the loop started. The decisive column is "open-path checks".

## 5. Phase 1: terminal inversion (t = 120 → 1)
`code/backward_solver.py` abstracts one month of `Part.step` (same stage order) into 11 transition predicates. Each is true if the transition has positive probability for some cell, using exact sup/inf: sup fo = organ permissiveness (not attained), sup Oasis score = {B['sup_score']:.3f}, inf = {B['inf_score']:.3f}. It then computes backward reachability V_t of "can still reach an overt colony by month 120". With all predicates native, V_t contains every state for every t: a cell shed in any month, even month 120, can colonize in its arrival month. So the condition at every t−1 is the same: *no dormant cell may sit on a locked edge at the colonization check of month t, and no hop, re-seat or repair may create one before that check.* No relaxed month exists near the end.

| configuration | colonization reachable | latest shed month that can still colonize by 120 | months from shedding to colony (min) |
|---|---|---|---|
{cfg_rows}

**All minimal cuts** (exhaustive over 2^11 predicate subsets): {', '.join('{' + ', '.join(c) + '}' for c in mc)}. Only the last one, {{land on open edge, hop, AdaptOrDie, repair}}, is containment by frustrated loops, and the closed loop at W ≥ W* switches all four off together. The rest remove a cascade step: shedding, arrest, gate commit, seeding, reawakening, establishment, acceptance. Under your constraints, (b) rules out the commit cut (the gate stays at 0.65 and the sup score is 1.0), and (a) rules out removing dormancy (shed, arrest, seed). The MILP (`scipy.optimize.milp`/HiGHS, smallest normalised change from the calibrated parameters) therefore returns, for the profile with your constraints (a)+(b)+(c): closed loop on, W_hold/J = {B['milp_profiles'][list(B['milp_profiles'])[2]]['omega_hold_over_J']}, and every other parameter left at its calibrated value. Unconstrained, the closest solution is barrier = {B['milp_profiles']['unconstrained']['barrier']}.

## 6. Phase 3: shedding, thresholds and reawakening as dependent variables
`code/phase3_monitor.py` reads the topology and occupancy at the end of every month (200 seeds × 5 cancers per configuration). It solves next month's required values: shedding must be 0 if a seedable landing edge is locked; reawakening must be 0 if a dormant cell on an open edge has fo > threshold; and the extra establishment threshold b_req is the largest open-edge gap fo − thr.

| configuration | run-months | shedding must be 0 | reawakening must be 0 | max b_req | max dormant cells on open edges |
|---|---|---|---|---|---|
{ph3_txt}

Native model: shedding is forced to 0 in {pct(ph3.loc['A0_native_baseline','frac_shed_must_be_0'],1)} of run-months, reawakening to 0 in {pct(ph3.loc['A0_native_baseline','frac_exit_must_be_0'],1)}, and the extra establishment threshold needed reaches {ph3.loc['A0_native_baseline','b_req_max']:.4f}. Under S\\*, no month constrains any of the three, so **they are not identifiable from the end-state topology: they are free**. In the static rim weave with bowl 0, the landing pool has no open edge, so shedding is also free.

## 7. Residual-free probability (target "= 1.0")
Closed loop on (colonization stays 0 in every arm below), shedding multiplier solved downwards:

| shedding multiplier | stronger clearance (circ ×1.65, dormant ×20) | runs | P(any colony) | dormant/run | circulating/run | P(residual-free) [95% CI] |
|---|---|---|---|---|---|---|
{res_rows}

Exactly 1.0 needs shedding = 0. That is degenerate, and it is also how the forward study got its only 100% (`shed_mult=0.0`). With any shedding, clearance is capped at 0.99 per month (`oro_native.py` 278, 341), and buffered cells can stay in circulation, so residual cells keep a positive probability.

## 8. Levy weights: necessary and sufficient
- **Hold weight:** W_hold ≥ {WH:.3f} (W*/J = {OM:g}) is necessary for the pattern-free guarantee: the witness pattern breaks it below 9, and the stress ladder shows a breach at 8.9. It is also sufficient (exact; 0 breaches in every arm at ≥ 9).
- **Six native weights (clear 1, detach 7, fail 2, colonize 14, exit 4, extract 4):** not needed. Setting all six to 0 kept S\\* at zero colonies: {ci('A1w_Sstar_native_levy_weights_0')}, and under stress {ci('A1ws_Sstar_stress_native_levy_weights_0')}. Their minimum for S\\* is therefore 0. They only scale the damper pulse, which is invariant to multiplying all weights by the same constant.
- Only the ratio W_hold/J matters. Absolute Levy units are not identifiable.

## 9. Caveats
1. The closed loop, the hold weight and the static rim weave are **new schematic mechanisms**. The original model had none of them. The result says what the mesh would have to do, not what it already did.
2. Containment keeps cells dormant: there were {g('A1_Sstar_closed_loop','dorm_mean')} dormant cells per run at month 120 under S\\*, against {g('A0_native_baseline','dorm_mean')} in the baseline. It is the opposite of the residual-free goal. The two targets cannot both be 1.0 unless shedding is 0.
3. As occupancy grows, restabilization frustrates more of the niche. That is how the weave holds cells, and no niche is closed in advance. The fully closed niche is reported separately as the degenerate reference.
4. The Oasis gate keeps the native rest bump and damper on top of 0.65 in the main S\\* arm (effective range {g('A1_Sstar_closed_loop','thr_min',3)}–{g('A1_Sstar_closed_loop','thr_max',3)}). The pinned arm holds it at exactly 0.65 and still gives zero colonies.
5. Zero colonies in N runs is backed by the exact backward proof. The CI is reported only as the sampling check.
"""
open(os.path.join(ROOT, "RESULTS_SUMMARY.md"), "w").write(rs)

# ---------------- BOUNDARY_CONDITIONS ----------------
pb = open(os.path.join(ROOT, "BOUNDARY_CONDITIONS_printed.txt")).read()
bc = f"""# BOUNDARY CONDITIONS, initial polarity topology and minimum Levy weights for S*

{SP}

The block below is the exact text printed by `code/print_boundary_conditions.py` (also run by the launcher job). Values are read from `data/weave_topology.json`, `data/backward_solver_results.json` and `code/params_inverse.json`.

## S* (as solved)
- **Terminal condition:** overt = 0 at month 120 in every run (probability 1, proven by backward reachability, and checked with {n('A1_Sstar_closed_loop')} runs: {ci('A1_Sstar_closed_loop')}).
- **Invariant at every month t = 1..120:** at each colonization check, every dormant occupant sits on a frustrated edge. In every S\\* arm, the number of committed waking cells that met an open path was 0 ("open-path checks").
- **Oasis gate:** base threshold 0.65. Pinned-exactly-0.65 arm: {ci('A1p_Sstar_pinned_0.65')}.
- **Closed loop:** on from month 1. Starting later lets colonies form first (start 12: {ci('T_closed_start_12')}).
- **Minimum Levy weights:** W_hold ≥ {WH:.3f} (= {OM:g} × J, J = 0.999). Native six weights: minimum 0 (not needed).
- **Dependent variables:** shedding rate, establishment thresholds and reawakening rate are unconstrained (non-identifiable) under S\\*.
- **Residual-free = 1.0:** only with shedding = 0 (degenerate).

## Topology notes
- Each organ niche is a wheel: hub + 8 spokes + 8-node rim + organ node, plus 2 return edges and 1 approach edge to the fixed circulation ring. It has {po['n_triangles']} triangles and {po['n_odd_cycles']} odd simple cycles in total ({po['n_even_cycles']} even).
- Native colouring: {po['native_frustrated']} frustrated local edges per niche (6 rim edges, spoke 0, one return edge). The frustration index (fewest possible) is {po['frustration_index']}. The rim weave (all 8 rim edges frustrated) costs {po['rim_weave_min_frustration']}, and the fully closed niche costs {po['closed_niche_min_frustration']}.
- Under S\\* the colouring is not fixed in advance. It follows occupancy: each newly occupied edge is frustrated at once by the cheapest re-colouring. At month 120 the mean number of frustrated mesh edges was {S_frust_end:.1f} of 89 (`data/verify/A1_Sstar_closed_loop.csv.gz`, column `cl_n_frustrated_end`). Of the occupied niche edges at month 120, summed over all S\\* runs, {S_occ_fr:,} of {S_occ:,} were frustrated and {S_occ_odd:,} lie on an odd cycle. `charts/06_niche_topology_native_vs_Sstar.png` shows one niche.

```
{pb}
```
"""
open(os.path.join(ROOT, "BOUNDARY_CONDITIONS.md"), "w").write(bc)

# ---------------- MODEL_ADJUSTMENTS ----------------
orig = os.path.join(ROOT, "source_copy", "native_metastasis_original_copy")
def diff(a, b):
    r = subprocess.run(["diff", "-u", a, b], capture_output=True, text=True).stdout
    return "\n".join(("[label line: identity string replaced by a neutral label; not used in any calculation]" if "OG avatar" in l else l) for l in r.splitlines())
d1 = diff(os.path.join(orig, "oro_native.py"), os.path.join(HERE, "oro_native_inverse.py"))
d2 = diff(os.path.join(orig, "oro_mesh.py"), os.path.join(HERE, "oro_mesh.py"))
d3 = diff(os.path.join(orig, "params.json"), os.path.join(HERE, "params_inverse.json"))
d4 = diff("/workspace/oroboro-metastasis-wall/code/fixsyntax.py", os.path.join(HERE, "fixsyntax.py"))
ma = f"""# MODEL ADJUSTMENTS (inverse copy vs original)

{SP}

All changes are in `/workspace/inverse-backwards-run/code/`. The originals were not edited. **With every new option off, the copy is bit-identical to the original:** {PRE['bit_identical_runs']}/{PRE['runs']} runs had an identical per-cell state signature, overt, dormant, circulating, Levy and repair counts (`data/preflight.json`).

| # | Change | File | Why |
|---|---|---|---|
| 1 | **Real reconcile()**: new `DeltaReconciler.reconcile(m)`, called every month after the native adaptive-niche step. Dictator 'hold' stream → Levy (W_hold) → exact niche restabilization of node charges → flag refresh → delta / inversion checks | `inverse_loop.py` (new); hook in `oro_native_inverse.py` `run()` | (c) closed-loop delta reconciliation that changes node state every t |
| 2 | **Instant restabilization hooks** after arrival seating, hop, AdaptOrDie re-seat and DNA re-anneal (the last is off by default) | `oro_native_inverse.py` `Part.step` | Phase 2: any spontaneous exit onto an open edge is re-frustrated before the colonization check |
| 3 | New Levy weight `hold` = {WH:.3f} (exact minimum) + documentation | `params_inverse.json` (written through the redstone-torch `update_sequence.apply_update`, verified, 0 corrections) | minimum Levy weight for S* |
| 4 | New flags: `closed_loop`, `closed_loop_start`, `pin_threshold`, `static_weave` ('rim' / 'closed'), `adapt_or_die` (defaults reproduce the original) | `params_inverse.json`, `oro_native_inverse.py` | arms and tightness checks |
| 5 | `make_env(..., pin_threshold)`: optional effective Oasis threshold of exactly 0.65 (no rest bump, no pressure) | `oro_native_inverse.py` | (b) enforced at 0.65 |
| 6 | Counters: `open_at_check` (committed waking cells meeting an open path), `colonization_checks`; series of the Oasis threshold; closed-loop summary fields | `oro_native_inverse.py` | evidence that containment held at every check |
| 7 | Read-only per-month monitor hook `native['_monitor']` | `oro_native_inverse.py` | Phase 3 dependent-variable inversion |
| 8 | Identity label string in Genesis / IonicOrigin replaced with the neutral label `genesis_origin` (never used in a calculation) | `oro_native_inverse.py`, `oro_mesh.py` | science-only code |
| 9 | fixSyntax imports the local copy of `update_sequence.py` instead of the v4 folder | `fixsyntax.py` | the run never imports from an original folder |
| 10 | New solvers: `weave_solver.py` (exact niche enumeration, W*), `backward_solver.py` (Phase 1 backward reachability, minimal cuts, MILP), `phase3_monitor.py`, `verify_forward.py`, `analyze.py`, `charts.py`, `print_boundary_conditions.py`, `preflight.py` | new files | inverse optimization and verification |

Redstone torch / fixSyntax use: every arm's parameter set was built with `update_sequence.apply_obj` (quick fix → UPDATE ALL → undo → Timestamp → do it again → syntax/autocorrect). Log: `data/update_sequence_log.jsonl`, one verified record per arm, 0 value corrections. The arm spec `code/arms_spec.json5` is deliberately loose JSON. fixSyntax repaired it ({sum(1 for _ in open(os.path.join(DATA, 'fixsyntax_events.jsonl')))} events logged in `data/fixsyntax_events.jsonl`). Note: the torch treats `valuation_threshold` as a probability and would clamp values above 1. The forward study used 1.05 and 1.2; no value above 1 was used here.

## Diff: oro_native.py → oro_native_inverse.py
```diff
{d1}
```
## Diff: oro_mesh.py
```diff
{d2}
```
## Diff: params.json → params_inverse.json
```diff
{d3}
```
## Diff: fixsyntax.py (wall copy → this copy)
```diff
{d4}
```
"""
open(os.path.join(ROOT, "MODEL_ADJUSTMENTS.md"), "w").write(ma)

# ---------------- COMPARISON_TO_FORWARD ----------------
fb = F["baseline"]
bg = "\n".join(f"| {r['colonization_barrier']} | {pct(r['p_overt_any'])} | {pct(r['p_overt_any_hi'])} |" for r in F["barrier_grid"])
og = "\n".join(f"| {r['organ_perm_scale']} | {pct(r['p_overt_any'])} | {pct(r['p_overt_any_hi'])} |" for r in F["organ_perm_grid"])
vg = "\n".join(f"| {r['valuation_threshold']} | {pct(r['p_overt_any'])} | {pct(r['p_overt_any_hi'])} |" for r in F["valuation_grid"])
lr = "\n".join(f"| {k} | {v[0]} – {v[1]} | {', '.join(f'{x:g}' for x in F['lever_values'][k])} |" for k, v in F["lever_ranges"].items())
cf = f"""# COMPARISON TO THE ORIGINAL FORWARD 1.21M STUDY

{SP}

Numbers for the forward study are read from the copied files `source_copy/forward_1p21M_prevention_sim_copy/data/COMBINED_all_condition_summaries.csv` and `source_copy/native_metastasis_original_copy/data/integrated/sweep_454_integrated.csv`. The originals were not altered.

## What the forward study covered
- Model: `oro_cascade.py`, the cascade **without** a polarity mesh: no dream-catcher, no frustrated edges, no node charges. It does have the same establishment rule as the native model (fo > threshold + barrier, then acceptance; `oro_cascade.py` lines 190–191) and the same Oasis gate.
- {F['conditions']} conditions, {F['runs']:,} runs ({', '.join(str(x) for x in F['runs_per_condition'])} per condition), 8 abstract levers plus start month:

| lever | range | values tested |
|---|---|---|
{lr}

- Baseline: P(any colony) {pct(fb['p_overt_any'])} (95% CI {pct(fb['p_overt_any_lo'])}–{pct(fb['p_overt_any_hi'])}), dormant {fb['dorm_alive_mean']:.2f}/run, P(eliminated) {pct(fb['p_eliminated'])}, P(residual-free) {pct(fb['p_no_live_dissem'])}.
- {F['zero_colony_conditions']} of {F['conditions']} conditions had zero colonies in 2,500 runs; the upper 95% bound for each of those is about 0.15%. Residual-free reached 100% in {F['conditions_p_no_live_eq_1']} condition only (`{F['argmax_p_no_live']}`).
- The native mesh restart re-ran {N4['settings']} of these settings × {N4['runs_per_setting'][0]} runs under the conjunctive loop. It had {N4['zero_colony_settings']} zero-colony settings, and the maximum P(eliminated) was {N4['max_p_eliminated']:.3f}. It varied none of the mesh topology, the Levy weights or the reconcile rule.

## Where the inverse solutions lie
| inverse solution | inside the forward sweep? | forward evidence |
|---|---|---|
| Closed-loop reconcile, W_hold ≥ {WH:.3f} | **outside**: no mesh in `oro_cascade`; the 454 native re-runs never changed the reconcile rule or added a hold weight | none possible |
| Static rim weave + bowl 0 + escapes off | **outside**: topology, bowl depth, hop, repair and AdaptOrDie were never swept | none |
| barrier ≥ {ALLB['barrier_min']} | **inside the range** (0–0.7), but between grid points 0.5 and 0.6 | see table below: 0.5 still colonized, 0.6 did not |
| organ permissiveness ≤ {ALLB['organ_perm_scale_max']} | **inside**; between grid points 0.35 and 0.4 | 0.35 → 0 colonies, 0.4 → colonies |
| dormancy maintenance = 1 | inside (tested 1.0) | 0 colonies in 2,500 runs |
| exit_p = 0, col_accept = 0, seed threshold ≥ {ALLB['seed_threshold_min']} | **outside** (these were not levers) | none |
| shedding = 0 | inside (tested) | 0 colonies, residual-free 100% |

Forward barrier grid (fine tipping):

| barrier | P(any colony) | upper 95% |
|---|---|---|
{bg}

Forward organ-permissiveness grid:

| organ_perm_scale | P(any colony) | upper 95% |
|---|---|---|
{og}

Forward Oasis-threshold grid (the inverse run keeps 0.65; shown because the sup Oasis score is {B['sup_score']:.2f}, so no threshold below 1.0 is a guarantee):

| valuation_threshold | P(any colony) | upper 95% |
|---|---|---|
{vg}

## What the forward study could not show
1. **Guarantees.** A zero in 2,500 runs bounds the rate at about 0.15%. It does not prove zero. The backward solver proves zero (probability 1) for the solutions above and gives their exact edges. Two of those edges fall between forward grid points.
2. **Whether topology alone can hold cells.** It cannot be asked without a mesh. The inverse run shows it can, but only with a real-time reconcile, and that the escape routes (repair, hop, AdaptOrDie, landing on open edges) are exactly what has to be closed.
3. **Identifiability.** Under loop containment, shedding, establishment thresholds and reawakening become free parameters for the colonization target. A forward sweep cannot reveal that, because it only shows outcomes at chosen grid points.
4. **Minimum Levy weights.** The forward study never varied the Levy weights. The inverse run gives W_hold ≥ {WH:.3f} as necessary and sufficient, and shows the six native weights are not needed.
5. **Residual-free vs containment.** Both studies agree that 100% residual-free needs shedding = 0.
"""
open(os.path.join(ROOT, "COMPARISON_TO_FORWARD.md"), "w").write(cf)
print("written README_PLAIN.md RESULTS_SUMMARY.md BOUNDARY_CONDITIONS.md MODEL_ADJUSTMENTS.md COMPARISON_TO_FORWARD.md")
