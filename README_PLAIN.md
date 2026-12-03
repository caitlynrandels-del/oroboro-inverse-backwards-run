# Solving the metastasis cascade backwards — plain-language summary

**Speculative computational modeling only. No clinical claims, no medical advice, no treatment implications. Every number is a model output.**

Written 2026-12-03 10:40 CST. Everything for this run is in `/workspace/inverse-backwards-run/`. The original study and model were copied, not changed (see "Originals untouched" below).

## What you asked for
You asked me to stop sweeping forward through random settings and instead start from the end you want, **no colonies at month 120** (or no leftover cells at all), and work backwards to the exact settings and mesh shape that guarantee it. You also asked for three conditions: the dormant cells should be held by the frustrated odd loops of the dream-catcher, the Oasis gate stays at 0.65, and the reconcile step should change the mesh every month instead of only keeping a ledger.

## What I found when I read the model first
- Most of what you named is really in the native model (`research/metastasis-native`): the NaCl polarity mesh, the dream-catcher wheel around each organ (its spoke–rim triangles are the odd loops), the Oasis gate at 0.65, the Dictator → Transcriber → Levy chain and a damped delta feedback. File and line references are in `RESULTS_SUMMARY.md`.
- **What was missing.** The delta feedback only nudged *next month's Oasis threshold* and never touched node charges. `reconcile_whole_vs_parts()` is an after-the-fact bookkeeping check. The older `reconcile()` in `Oroboro/consciousness-mapping` only counts cells and writes a log line. So there was no real-time reconcile that changes the mesh. I built one in the new copy and labelled it as new.
- In the original baseline the frustrated loops were **not** actually holding cells to the end. At month 120, an average of 1.40 dormant cells per run sat on a frustrated edge, out of 6.46 dormant cells. Niche self-repair, "AdaptOrDie" re-seating and the hop rule kept unlocking them.

## The answer in six points
1. **A non-trivial S\* exists, and the backward solver found its exact condition.** With the new real-time reconcile switched on from month 1, every dormant cell is kept on a frustrated edge at every colonization check, so no cell can colonize. In the forward check, 10,000 runs (2,000 per cancer type) gave **zero colonies**: 0.00% (95% CI 0.00%–0.04%). Shedding stays normal, and on average 6.54 cells stay dormant and held. That is the "sustained dormant containment" you described.
2. **Minimum Levy weight.** The new "hold" weight has to be at least **9 times** the native edge weight (0.999), which is **8.991 Levy units**. I computed this exactly by checking every possible occupancy pattern of a niche. It sits between the native exit weight (4) and the colonize weight (14). It is tight in the simulation too. Under stress settings, a weight of 8.9× let 1 of 2,500 runs colonize, and 9× let none colonize (2,500 runs). The six original Levy weights are not needed for S\*.
3. **Working backwards did not pin down shedding, establishment thresholds or reawakening rates. It made them irrelevant to colonization.** Once the loop holds, any value of those three gives zero colonies. Even very harsh settings stayed at zero: reawakening ×20, thresholds 0, every waking cell accepted, every cell allowed to hop, fast niche repair (0.00% (95% CI 0.00%–0.04%), 10,000 runs), and three times the shedding on top of that (0.00% (95% CI 0.00%–0.07%), 5,000 runs). So they are not identifiable from this end state. Fixing the end topology removes them from the colonization question rather than solving for them.
4. **"Residual-free = 1.0" is a different target, and it is only reachable by switching shedding off.** Holding cells is the opposite of clearing them. With the loop on, P(no overt, no dormant and no circulating cells at month 120) was 0.02% (95% CI 0.00%–0.07%). The backward analysis shows why it can never reach exactly 1.0 while any shedding continues: clearance is capped at 99% per month in the code, and buffered cells can stay in circulation. In the forward check it reached 100% only with shedding at zero (100.00% (95% CI 99.85%–100.00%)).
5. **Other exact routes exist, but they are not loop containment.** Each of these alone also guarantees zero colonies, and the solver found the exact edge for each:
   - an extra establishment barrier of at least **0.55** for all five cancers. Per cancer it ranges from 0.25 to 0.55. In the forward check, 0.55 gave 0 colonies and 0.53 did not;
   - organ permissiveness scaled to at most **0.352941**;
   - reawakening switched off (exit rate 0 or full dormancy maintenance);
   - colonization acceptance 0.

   Two more routes are degenerate: shedding 0, or a seeding threshold of at least 0.85 so no cell ever settles. There is also a static version of the weave with no reconcile loop: re-colour each rim so all 8 rim edges are frustrated, send every landing cell to the rim, and switch off the three escape routes. It gave 0 colonies in 10,000 runs. But reopening any single escape route brought colonies straight back, to between 47% and 73% of runs under stress.
6. **Timing.** Working backwards from month 120 shows the containment rule has to hold in *every* month. Starting the loop later let colonies form before it switched on: start at month 12 gave 0.10% (95% CI 0.03%–0.23%), start at month 60 gave 2.42% (95% CI 2.01%–2.88%), and start at month 108 gave 7.54% (95% CI 6.82%–8.31%). Start at month 2 showed no colonies in 5,000 runs, but month 1 is then unprotected, so it is not a guarantee.

## How this compares with the original 1.21-million-run study
The forward study tested 484 lever settings × 2,500 runs on the older cascade model. It never varied the mesh shape, the Levy weights or the reconcile rule, because that model has no polarity mesh. It saw zero colonies in 195 of those settings, but a zero in 2,500 runs is an observation, not a guarantee. Its grid did straddle two of the exact edges found here: barrier 0.5 vs 0.6 around 0.55, and permissiveness 0.35 vs 0.40 around 0.3529. It only reached 100% residual-free at shedding 0. Details are in `COMPARISON_TO_FORWARD.md`.

## Honest caveats
- The real-time reconcile and its "hold" weight are **my new, schematic additions**. They do not come from your earlier code. They show what *would* be needed for the loops to hold cells, not that the original model already did it.
- The containment works by re-colouring niche nodes so that every occupied edge is frustrated. As more cells settle, more of the niche ends up frustrated. Nothing has to be closed in advance. The fully closed niche is a separate, degenerate reference arm.
- All rates are the original calibration values. The weights are model units, not measurements.

## Originals untouched
sha256 hashes of every original folder were taken before and after the run. See `provenance/ORIGINALS_UNCHANGED.md`.

## Files
`RESULTS_SUMMARY.md` (technical results), `BOUNDARY_CONDITIONS.md` (exact printed conditions, topology, Levy weights), `MODEL_ADJUSTMENTS.md` (every change, with diff), `COMPARISON_TO_FORWARD.md`, `ITERATION_LOG.md`, `code/`, `data/`, `charts/`, `launcher/` (job: `launcher/oro python launcher/jobs/inverse`).
