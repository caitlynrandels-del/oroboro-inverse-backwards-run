# COMPARISON TO THE ORIGINAL FORWARD 1.21M STUDY

**Speculative computational modeling only. No clinical claims, no medical advice, no treatment implications. Every number is a model output.**

Numbers for the forward study are read from the copied files `source_copy/forward_1p21M_prevention_sim_copy/data/COMBINED_all_condition_summaries.csv` and `source_copy/native_metastasis_original_copy/data/integrated/sweep_454_integrated.csv`. The originals were not altered.

## What the forward study covered
- Model: `oro_cascade.py`, the cascade **without** a polarity mesh: no dream-catcher, no frustrated edges, no node charges. It does have the same establishment rule as the native model (fo > threshold + barrier, then acceptance; `oro_cascade.py` lines 190–191) and the same Oasis gate.
- 484 conditions, 1,210,000 runs (2500 per condition), 8 abstract levers plus start month:

| lever | range | values tested |
|---|---|---|
| shed_mult | 0.0 – 1.0 | 0, 0.01, 0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2, 0.25, 0.35, 0.5, 0.75, 1 |
| circ_clear_mult | 1.0 – 1.65 | 1, 1.1, 1.2, 1.3, 1.4, 1.5, 1.65 |
| dorm_clear_mult | 1.0 – 100.0 | 1, 2, 5, 10, 20, 30, 40, 50, 75, 100 |
| dorm_maintenance | 0.0 – 1.0 | 0, 0.2, 0.4, 0.5, 0.6, 0.8, 0.9, 0.92, 0.94, 0.95, 0.96, 0.98, 1 |
| organ_perm_scale | 0.1 – 1.0 | 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7, 0.8, 0.9, 1 |
| pref_perm_scale | 0.2 – 1.0 | 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1 |
| valuation_threshold | 0.65 – 1.2 | 0.65, 0.675, 0.7, 0.725, 0.75, 0.775, 0.8, 0.825, 0.85, 0.875, 0.9, 0.95, 1.05, 1.2 |
| colonization_barrier | 0.0 – 0.7 | 0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7 |
| start_month | 1.0 – 108.0 | 1, 6, 12, 24, 36, 60, 84, 108 |

- Baseline: P(any colony) 21.72% (95% CI 20.15%–23.38%), dormant 10.38/run, P(eliminated) 0.00%, P(residual-free) 0.00%.
- 195 of 484 conditions had zero colonies in 2,500 runs; the upper 95% bound for each of those is about 0.15%. Residual-free reached 100% in 1 condition only (`shed_mult=0.0`).
- The native mesh restart re-ran 454 of these settings × 200 runs under the conjunctive loop. It had 318 zero-colony settings, and the maximum P(eliminated) was 1.000. It varied none of the mesh topology, the Levy weights or the reconcile rule.

## Where the inverse solutions lie
| inverse solution | inside the forward sweep? | forward evidence |
|---|---|---|
| Closed-loop reconcile, W_hold ≥ 8.991 | **outside**: no mesh in `oro_cascade`; the 454 native re-runs never changed the reconcile rule or added a hold weight | none possible |
| Static rim weave + bowl 0 + escapes off | **outside**: topology, bowl depth, hop, repair and AdaptOrDie were never swept | none |
| barrier ≥ 0.55 | **inside the range** (0–0.7), but between grid points 0.5 and 0.6 | see table below: 0.5 still colonized, 0.6 did not |
| organ permissiveness ≤ 0.352941 | **inside**; between grid points 0.35 and 0.4 | 0.35 → 0 colonies, 0.4 → colonies |
| dormancy maintenance = 1 | inside (tested 1.0) | 0 colonies in 2,500 runs |
| exit_p = 0, col_accept = 0, seed threshold ≥ 0.85 | **outside** (these were not levers) | none |
| shedding = 0 | inside (tested) | 0 colonies, residual-free 100% |

Forward barrier grid (fine tipping):

| barrier | P(any colony) | upper 95% |
|---|---|---|
| 0.3 | 7.92% | 9.04% |
| 0.35 | 4.76% | 5.67% |
| 0.4 | 2.76% | 3.48% |
| 0.45 | 1.24% | 1.75% |
| 0.5 | 0.56% | 0.94% |
| 0.6 | 0.00% | 0.15% |
| 0.7 | 0.00% | 0.15% |

Forward organ-permissiveness grid:

| organ_perm_scale | P(any colony) | upper 95% |
|---|---|---|
| 0.5 | 2.08% | 2.72% |
| 0.45 | 0.84% | 1.28% |
| 0.4 | 0.24% | 0.52% |
| 0.35 | 0.00% | 0.15% |
| 0.3 | 0.00% | 0.15% |
| 0.25 | 0.00% | 0.15% |
| 0.2 | 0.00% | 0.15% |
| 0.15 | 0.00% | 0.15% |
| 0.1 | 0.00% | 0.15% |

Forward Oasis-threshold grid (the inverse run keeps 0.65; shown because the sup Oasis score is 1.00, so no threshold below 1.0 is a guarantee):

| valuation_threshold | P(any colony) | upper 95% |
|---|---|---|
| 0.675 | 13.28% | 14.67% |
| 0.7 | 7.28% | 8.37% |
| 0.725 | 3.48% | 4.27% |
| 0.75 | 1.08% | 1.57% |
| 0.775 | 0.40% | 0.73% |
| 0.8 | 0.08% | 0.29% |
| 0.825 | 0.00% | 0.15% |
| 0.85 | 0.00% | 0.15% |
| 0.875 | 0.00% | 0.15% |
| 0.9 | 0.00% | 0.15% |

## What the forward study could not show
1. **Guarantees.** A zero in 2,500 runs bounds the rate at about 0.15%. It does not prove zero. The backward solver proves zero (probability 1) for the solutions above and gives their exact edges. Two of those edges fall between forward grid points.
2. **Whether topology alone can hold cells.** It cannot be asked without a mesh. The inverse run shows it can, but only with a real-time reconcile, and that the escape routes (repair, hop, AdaptOrDie, landing on open edges) are exactly what has to be closed.
3. **Identifiability.** Under loop containment, shedding, establishment thresholds and reawakening become free parameters for the colonization target. A forward sweep cannot reveal that, because it only shows outcomes at chosen grid points.
4. **Minimum Levy weights.** The forward study never varied the Levy weights. The inverse run gives W_hold ≥ 8.991 as necessary and sufficient, and shows the six native weights are not needed.
5. **Residual-free vs containment.** Both studies agree that 100% residual-free needs shedding = 0.
