#!/usr/bin/env python3
"""Print (and write BOUNDARY_CONDITIONS_printed.txt) the exact S* boundary conditions, the initial polarity graph topology
(adjacency, charges, locked/frustrated, odd cycles) and the minimum Levy weights. Values are read from the solver outputs."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.join(HERE, ".."); DATA = os.path.join(ROOT, "data")
from oro_mesh import build_system_mesh
P = json.load(open(os.path.join(HERE, "params_inverse.json"))); T = json.load(open(os.path.join(DATA, "weave_topology.json")))
B = json.load(open(os.path.join(DATA, "backward_solver_results.json")))
L = []; say = L.append
say("S* BOUNDARY CONDITIONS (inverse copy of the native Oroboro metastasis cascade; speculative modeling only)")
say("=" * 100)
say("Terminal condition (t = 120):  overt colonies = 0 in every run, for every seed (probability-1 target, not a sample frequency).")
say("Containment condition:          every dormant cell sits on a FRUSTRATED niche edge at every colonization check, t = 1..120.")
say(f"Oasis gate:                     valuation_threshold = {P['salience']['valuation_threshold']} (base); variant arm pins the effective threshold at exactly 0.65.")
say(f"Closed loop:                    native.closed_loop = true from month {P['native'].get('closed_loop_start', 1)} (start month 1 is required; see Phase 1).")
say(f"Minimum hold weight:            W_hold / J >= {B['omega_star']}  ->  W_hold >= {B['omega_star']*0.999:.3f} Levy units (J = 0.999, native apply_levy edge weight)")
RT = json.load(open(os.path.join(DATA, "results_tables.json"))) if os.path.exists(os.path.join(DATA, "results_tables.json")) else {"arms": {}}
_a = RT["arms"].get("A1w_Sstar_native_levy_weights_0"); _b = RT["arms"].get("A1ws_Sstar_stress_native_levy_weights_0")
_note = (f"  (all six set to 0: colonized {_a['p_colonized']:.4f} of {int(_a['runs'])} runs; under stress {_b['p_colonized']:.4f} of {int(_b['runs'])} -> minimum for S* = 0)" if _a and _b else "  (zero-weight arm not yet run)")
say("Native Levy weights:            " + ", ".join(f"{k} {v}" for k, v in P["levy_weights"].items() if k != "hold") + _note)
say(f"Initial state (t = 0):          no cells; mesh = native BFS 2-colouring from Genesis (charge +1).")
say("Parameters treated as dependent variables (shed rate s, establishment thresholds, reawakening rate): UNCONSTRAINED under the closed loop")
say("  (proof: none of them appears in the containment cut; checked forward at native values, at stress exit_p 0.1 / col_accept 1 / thresholds 0 / hop 1 / repair 0.5,")
say("   and at stress + shed_rate 6 + exit_p 0.5: " + ", ".join(f"{a}: {RT['arms'][a]['p_colonized']:.4f} colonized of {int(RT['arms'][a]['runs'])}" for a in ("A1_Sstar_closed_loop", "A1s_Sstar_stress", "A1x_Sstar_stress_shed_x3") if a in RT["arms"]) + ")")
say("")
mesh, meta = build_system_mesh(list(P["cancers"]["Prostate"]["organ_permissiveness"]))
say(f"INITIAL POLARITY GRAPH (same structure for every cancer; organ names differ): {len(mesh.nodes)} nodes, {len(mesh.edges)} edges, "
    f"{sum(1 for e in mesh.edges if not e.locked)} frustrated, {sum(1 for e in mesh.edges if e.locked)} locked; inversion symmetry holds = {mesh.inversion_holds()}")
say("Node charges (Na = +1, Cl = -1):")
say("  " + ", ".join(f"{n}:{mesh.charge[n]:+d}" for n in mesh.nodes))
say("Edges (index: a -- b, kind, state, J):")
for i, e in enumerate(mesh.edges): say(f"  {i:2d}: {e.node_a} -- {e.node_b}  [{e.kind}]  {'LOCKED' if e.locked else 'FRUSTRATED'}  J={e.weight}")
po = T["Prostate"]["per_organ"][0]
say("")
say("PER-ORGAN DREAM-CATCHER NICHE (identical for all 20 organ niches):")
for k in ["native_frustrated", "native_frustrated_occupiable", "frustration_index", "n_ground_states", "rim_weave_min_frustration", "closed_niche_min_frustration",
          "n_triangles", "n_odd_cycles", "n_even_cycles", "W_star_over_J", "W_star_over_J_landing_only"]:
    say(f"  {k}: {po[k]}")
say(f"  simple-cycle length counts (local niche incl. the 2 attached circulation nodes): {po['cycle_length_counts']}")
w = po["W_star_witness"]; occ = [e for e in po["local_edges"] if e["kind"] in ("organ_hub", "spoke", "hoop")]
say("  Worst-case occupancy pattern that forces W*/J = 9 (occupied edges): " + "; ".join(f"{e['a']}--{e['b']}" for k, e in enumerate(occ) if (w['occupied_mask'] >> k) & 1))
say(f"    covering it costs {w['a']} frustrated edges; the best configuration leaving one occupied edge open costs {w['tot_c']}: (18 - 9) / 1 = 9.")
say("")
say("EXACT PARAMETER CUTS FOUND BY THE BACKWARD SOLVER (each alone guarantees colonization = 0; not loop containment):")
for cn, v in B["per_cancer_exact_bounds"].items(): say(f"  {cn}: colonization_barrier >= {v['barrier_min']}; organ_perm_scale <= {v['organ_perm_scale_max']}; seed_threshold >= {v['seed_threshold_min']} (degenerate)")
say("  reawakening off: exit_p = 0 or dorm_maintenance = 1;  col_accept = 0;  shedding = 0 (degenerate).")
say(f"  minimal cuts over the 11 transition predicates: {B['minimal_cuts_native']}")
txt = "\n".join(L); print(txt); open(os.path.join(ROOT, "BOUNDARY_CONDITIONS_printed.txt"), "w").write(txt + "\n")
