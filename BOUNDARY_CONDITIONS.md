# BOUNDARY CONDITIONS, initial polarity topology and minimum Levy weights for S*

**Speculative computational modeling only. No clinical claims, no medical advice, no treatment implications. Every number is a model output.**

The block below is the exact text printed by `code/print_boundary_conditions.py` (also run by the launcher job). Values are read from `data/weave_topology.json`, `data/backward_solver_results.json` and `code/params_inverse.json`.

## S* (as solved)
- **Terminal condition:** overt = 0 at month 120 in every run (probability 1, proven by backward reachability, and checked with 10,000 runs: 0.00% (95% CI 0.00%–0.04%)).
- **Invariant at every month t = 1..120:** at each colonization check, every dormant occupant sits on a frustrated edge. In every S\* arm, the number of committed waking cells that met an open path was 0 ("open-path checks").
- **Oasis gate:** base threshold 0.65. Pinned-exactly-0.65 arm: 0.00% (95% CI 0.00%–0.04%).
- **Closed loop:** on from month 1. Starting later lets colonies form first (start 12: 0.10% (95% CI 0.03%–0.23%)).
- **Minimum Levy weights:** W_hold ≥ 8.991 (= 9 × J, J = 0.999). Native six weights: minimum 0 (not needed).
- **Dependent variables:** shedding rate, establishment thresholds and reawakening rate are unconstrained (non-identifiable) under S\*.
- **Residual-free = 1.0:** only with shedding = 0 (degenerate).

## Topology notes
- Each organ niche is a wheel: hub + 8 spokes + 8-node rim + organ node, plus 2 return edges and 1 approach edge to the fixed circulation ring. It has 10 triangles and 48 odd simple cycles in total (40 even).
- Native colouring: 8 frustrated local edges per niche (6 rim edges, spoke 0, one return edge). The frustration index (fewest possible) is 5. The rim weave (all 8 rim edges frustrated) costs 9, and the fully closed niche costs 18.
- Under S\* the colouring is not fixed in advance. It follows occupancy: each newly occupied edge is frustrated at once by the cheapest re-colouring. At month 120 the mean number of frustrated mesh edges was 25.8 of 89 (`data/verify/A1_Sstar_closed_loop.csv.gz`, column `cl_n_frustrated_end`). Of the occupied niche edges at month 120, summed over all S\* runs, 58,764 of 58,764 were frustrated and 58,728 lie on an odd cycle. `charts/06_niche_topology_native_vs_Sstar.png` shows one niche.

```
S* BOUNDARY CONDITIONS (inverse copy of the native Oroboro metastasis cascade; speculative modeling only)
====================================================================================================
Terminal condition (t = 120):  overt colonies = 0 in every run, for every seed (probability-1 target, not a sample frequency).
Containment condition:          every dormant cell sits on a FRUSTRATED niche edge at every colonization check, t = 1..120.
Oasis gate:                     valuation_threshold = 0.65 (base); variant arm pins the effective threshold at exactly 0.65.
Closed loop:                    native.closed_loop = true from month 1 (start month 1 is required; see Phase 1).
Minimum hold weight:            W_hold / J >= 9.0  ->  W_hold >= 8.991 Levy units (J = 0.999, native apply_levy edge weight)
Native Levy weights:            clear 1, detach 7, fail 2, colonize 14, exit 4, extract 4  (all six set to 0: colonized 0.0000 of 5000 runs; under stress 0.0000 of 5000 -> minimum for S* = 0)
Initial state (t = 0):          no cells; mesh = native BFS 2-colouring from Genesis (charge +1).
Parameters treated as dependent variables (shed rate s, establishment thresholds, reawakening rate): UNCONSTRAINED under the closed loop
  (proof: none of them appears in the containment cut; checked forward at native values, at stress exit_p 0.1 / col_accept 1 / thresholds 0 / hop 1 / repair 0.5,
   and at stress + shed_rate 6 + exit_p 0.5: A1_Sstar_closed_loop: 0.0000 colonized of 10000, A1s_Sstar_stress: 0.0000 colonized of 10000, A1x_Sstar_stress_shed_x3: 0.0000 colonized of 5000)

INITIAL POLARITY GRAPH (same structure for every cancer; organ names differ): 49 nodes, 89 edges, 32 frustrated, 57 locked; inversion symmetry holds = True
Node charges (Na = +1, Cl = -1):
  genesis:+1, circ0:-1, circ1:+1, circ2:-1, circ3:+1, circ4:-1, circ5:+1, circ6:-1, circ7:+1, organ:bone:-1, hub:bone:+1, hoop:bone:0:+1, hoop:bone:1:-1, hoop:bone:2:-1, hoop:bone:3:-1, hoop:bone:4:-1, hoop:bone:5:-1, hoop:bone:6:-1, hoop:bone:7:-1, organ:lung:+1, hub:lung:-1, hoop:lung:0:-1, hoop:lung:1:+1, hoop:lung:2:+1, hoop:lung:3:+1, hoop:lung:4:+1, hoop:lung:5:+1, hoop:lung:6:+1, hoop:lung:7:+1, organ:liver:-1, hub:liver:+1, hoop:liver:0:+1, hoop:liver:1:-1, hoop:liver:2:-1, hoop:liver:3:-1, hoop:liver:4:-1, hoop:liver:5:-1, hoop:liver:6:-1, hoop:liver:7:-1, organ:lymph:+1, hub:lymph:-1, hoop:lymph:0:-1, hoop:lymph:1:+1, hoop:lymph:2:+1, hoop:lymph:3:+1, hoop:lymph:4:+1, hoop:lymph:5:+1, hoop:lymph:6:+1, hoop:lymph:7:+1
Edges (index: a -- b, kind, state, J):
   0: genesis -- circ0  [shed]  LOCKED  J=0.999
   1: circ0 -- circ1  [circ]  LOCKED  J=0.999
   2: circ1 -- circ2  [circ]  LOCKED  J=0.999
   3: circ2 -- circ3  [circ]  LOCKED  J=0.999
   4: circ3 -- circ4  [circ]  LOCKED  J=0.999
   5: circ4 -- circ5  [circ]  LOCKED  J=0.999
   6: circ5 -- circ6  [circ]  LOCKED  J=0.999
   7: circ6 -- circ7  [circ]  LOCKED  J=0.999
   8: circ7 -- circ0  [circ]  LOCKED  J=0.999
   9: organ:bone -- hub:bone  [organ_hub]  LOCKED  J=0.999
  10: hub:bone -- hoop:bone:0  [spoke]  FRUSTRATED  J=0.999
  11: hub:bone -- hoop:bone:1  [spoke]  LOCKED  J=0.999
  12: hub:bone -- hoop:bone:2  [spoke]  LOCKED  J=0.999
  13: hub:bone -- hoop:bone:3  [spoke]  LOCKED  J=0.999
  14: hub:bone -- hoop:bone:4  [spoke]  LOCKED  J=0.999
  15: hub:bone -- hoop:bone:5  [spoke]  LOCKED  J=0.999
  16: hub:bone -- hoop:bone:6  [spoke]  LOCKED  J=0.999
  17: hub:bone -- hoop:bone:7  [spoke]  LOCKED  J=0.999
  18: hoop:bone:0 -- hoop:bone:1  [hoop]  LOCKED  J=0.999
  19: hoop:bone:1 -- hoop:bone:2  [hoop]  FRUSTRATED  J=0.999
  20: hoop:bone:2 -- hoop:bone:3  [hoop]  FRUSTRATED  J=0.999
  21: hoop:bone:3 -- hoop:bone:4  [hoop]  FRUSTRATED  J=0.999
  22: hoop:bone:4 -- hoop:bone:5  [hoop]  FRUSTRATED  J=0.999
  23: hoop:bone:5 -- hoop:bone:6  [hoop]  FRUSTRATED  J=0.999
  24: hoop:bone:6 -- hoop:bone:7  [hoop]  FRUSTRATED  J=0.999
  25: hoop:bone:7 -- hoop:bone:0  [hoop]  LOCKED  J=0.999
  26: hub:bone -- circ0  [return]  LOCKED  J=0.999
  27: hoop:bone:0 -- circ1  [return]  FRUSTRATED  J=0.999
  28: circ0 -- hoop:bone:0  [approach]  LOCKED  J=0.999
  29: organ:lung -- hub:lung  [organ_hub]  LOCKED  J=0.999
  30: hub:lung -- hoop:lung:0  [spoke]  FRUSTRATED  J=0.999
  31: hub:lung -- hoop:lung:1  [spoke]  LOCKED  J=0.999
  32: hub:lung -- hoop:lung:2  [spoke]  LOCKED  J=0.999
  33: hub:lung -- hoop:lung:3  [spoke]  LOCKED  J=0.999
  34: hub:lung -- hoop:lung:4  [spoke]  LOCKED  J=0.999
  35: hub:lung -- hoop:lung:5  [spoke]  LOCKED  J=0.999
  36: hub:lung -- hoop:lung:6  [spoke]  LOCKED  J=0.999
  37: hub:lung -- hoop:lung:7  [spoke]  LOCKED  J=0.999
  38: hoop:lung:0 -- hoop:lung:1  [hoop]  LOCKED  J=0.999
  39: hoop:lung:1 -- hoop:lung:2  [hoop]  FRUSTRATED  J=0.999
  40: hoop:lung:2 -- hoop:lung:3  [hoop]  FRUSTRATED  J=0.999
  41: hoop:lung:3 -- hoop:lung:4  [hoop]  FRUSTRATED  J=0.999
  42: hoop:lung:4 -- hoop:lung:5  [hoop]  FRUSTRATED  J=0.999
  43: hoop:lung:5 -- hoop:lung:6  [hoop]  FRUSTRATED  J=0.999
  44: hoop:lung:6 -- hoop:lung:7  [hoop]  FRUSTRATED  J=0.999
  45: hoop:lung:7 -- hoop:lung:0  [hoop]  LOCKED  J=0.999
  46: hub:lung -- circ1  [return]  LOCKED  J=0.999
  47: hoop:lung:0 -- circ2  [return]  FRUSTRATED  J=0.999
  48: circ1 -- hoop:lung:0  [approach]  LOCKED  J=0.999
  49: organ:liver -- hub:liver  [organ_hub]  LOCKED  J=0.999
  50: hub:liver -- hoop:liver:0  [spoke]  FRUSTRATED  J=0.999
  51: hub:liver -- hoop:liver:1  [spoke]  LOCKED  J=0.999
  52: hub:liver -- hoop:liver:2  [spoke]  LOCKED  J=0.999
  53: hub:liver -- hoop:liver:3  [spoke]  LOCKED  J=0.999
  54: hub:liver -- hoop:liver:4  [spoke]  LOCKED  J=0.999
  55: hub:liver -- hoop:liver:5  [spoke]  LOCKED  J=0.999
  56: hub:liver -- hoop:liver:6  [spoke]  LOCKED  J=0.999
  57: hub:liver -- hoop:liver:7  [spoke]  LOCKED  J=0.999
  58: hoop:liver:0 -- hoop:liver:1  [hoop]  LOCKED  J=0.999
  59: hoop:liver:1 -- hoop:liver:2  [hoop]  FRUSTRATED  J=0.999
  60: hoop:liver:2 -- hoop:liver:3  [hoop]  FRUSTRATED  J=0.999
  61: hoop:liver:3 -- hoop:liver:4  [hoop]  FRUSTRATED  J=0.999
  62: hoop:liver:4 -- hoop:liver:5  [hoop]  FRUSTRATED  J=0.999
  63: hoop:liver:5 -- hoop:liver:6  [hoop]  FRUSTRATED  J=0.999
  64: hoop:liver:6 -- hoop:liver:7  [hoop]  FRUSTRATED  J=0.999
  65: hoop:liver:7 -- hoop:liver:0  [hoop]  LOCKED  J=0.999
  66: hub:liver -- circ2  [return]  LOCKED  J=0.999
  67: hoop:liver:0 -- circ3  [return]  FRUSTRATED  J=0.999
  68: circ2 -- hoop:liver:0  [approach]  LOCKED  J=0.999
  69: organ:lymph -- hub:lymph  [organ_hub]  LOCKED  J=0.999
  70: hub:lymph -- hoop:lymph:0  [spoke]  FRUSTRATED  J=0.999
  71: hub:lymph -- hoop:lymph:1  [spoke]  LOCKED  J=0.999
  72: hub:lymph -- hoop:lymph:2  [spoke]  LOCKED  J=0.999
  73: hub:lymph -- hoop:lymph:3  [spoke]  LOCKED  J=0.999
  74: hub:lymph -- hoop:lymph:4  [spoke]  LOCKED  J=0.999
  75: hub:lymph -- hoop:lymph:5  [spoke]  LOCKED  J=0.999
  76: hub:lymph -- hoop:lymph:6  [spoke]  LOCKED  J=0.999
  77: hub:lymph -- hoop:lymph:7  [spoke]  LOCKED  J=0.999
  78: hoop:lymph:0 -- hoop:lymph:1  [hoop]  LOCKED  J=0.999
  79: hoop:lymph:1 -- hoop:lymph:2  [hoop]  FRUSTRATED  J=0.999
  80: hoop:lymph:2 -- hoop:lymph:3  [hoop]  FRUSTRATED  J=0.999
  81: hoop:lymph:3 -- hoop:lymph:4  [hoop]  FRUSTRATED  J=0.999
  82: hoop:lymph:4 -- hoop:lymph:5  [hoop]  FRUSTRATED  J=0.999
  83: hoop:lymph:5 -- hoop:lymph:6  [hoop]  FRUSTRATED  J=0.999
  84: hoop:lymph:6 -- hoop:lymph:7  [hoop]  FRUSTRATED  J=0.999
  85: hoop:lymph:7 -- hoop:lymph:0  [hoop]  LOCKED  J=0.999
  86: hub:lymph -- circ3  [return]  LOCKED  J=0.999
  87: hoop:lymph:0 -- circ4  [return]  FRUSTRATED  J=0.999
  88: circ3 -- hoop:lymph:0  [approach]  LOCKED  J=0.999

PER-ORGAN DREAM-CATCHER NICHE (identical for all 20 organ niches):
  native_frustrated: 8
  native_frustrated_occupiable: 7
  frustration_index: 5
  n_ground_states: 2
  rim_weave_min_frustration: 9
  closed_niche_min_frustration: 18
  n_triangles: 10
  n_odd_cycles: 48
  n_even_cycles: 40
  W_star_over_J: 9.0
  W_star_over_J_landing_only: 9.0
  simple-cycle length counts (local niche incl. the 2 attached circulation nodes): {'3': 10, '4': 11, '5': 12, '6': 12, '7': 12, '8': 13, '9': 12, '10': 4, '11': 2}
  Worst-case occupancy pattern that forces W*/J = 9 (occupied edges): organ:bone--hub:bone; hub:bone--hoop:bone:0; hub:bone--hoop:bone:7; hoop:bone:0--hoop:bone:1; hoop:bone:1--hoop:bone:2; hoop:bone:2--hoop:bone:3; hoop:bone:3--hoop:bone:4; hoop:bone:4--hoop:bone:5; hoop:bone:5--hoop:bone:6
    covering it costs 18 frustrated edges; the best configuration leaving one occupied edge open costs 9: (18 - 9) / 1 = 9.

EXACT PARAMETER CUTS FOUND BY THE BACKWARD SOLVER (each alone guarantees colonization = 0; not loop containment):
  Prostate: colonization_barrier >= 0.55; organ_perm_scale <= 0.352941; seed_threshold >= 0.85 (degenerate)
  ER+ Breast: colonization_barrier >= 0.4; organ_perm_scale <= 0.428571; seed_threshold >= 0.7 (degenerate)
  Lung: colonization_barrier >= 0.3; organ_perm_scale <= 0.5; seed_threshold >= 0.6 (degenerate)
  Melanoma: colonization_barrier >= 0.25; organ_perm_scale <= 0.545455; seed_threshold >= 0.55 (degenerate)
  Colorectal: colonization_barrier >= 0.45; organ_perm_scale <= 0.4; seed_threshold >= 0.75 (degenerate)
  ALL (one setting for all five): colonization_barrier >= 0.55; organ_perm_scale <= 0.352941; seed_threshold >= 0.85 (degenerate)
  reawakening off: exit_p = 0 or dorm_maintenance = 1;  col_accept = 0;  shedding = 0 (degenerate).
  minimal cuts over the 11 transition predicates: [['shed'], ['arrest'], ['commit'], ['seed'], ['wake'], ['establish'], ['accept'], ['land_locked', 'hop', 'adapt', 'repair']]

```
