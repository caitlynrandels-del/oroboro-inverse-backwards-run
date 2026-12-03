#!/usr/bin/env python3
"""Create params_inverse.json from the copied native params through the redstone-torch update sequence (update_sequence.apply_update).
Adds only NEW keys (defaults keep the native behaviour): levy_weights.hold and native.{closed_loop, closed_loop_start, pin_threshold,
static_weave, adapt_or_die}. Speculative modeling only."""
import os, json, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import update_sequence as US
src = os.path.join(HERE, "params_native_original.json"); dst = os.path.join(HERE, "params_inverse.json")
if not os.path.exists(dst): shutil.copyfile(src, dst)
W = json.load(open(os.path.join(HERE, "..", "data", "weave_topology.json")))
omega = max(po["W_star_over_J"] for c in W.values() for po in c["per_organ"])
J = 0.999
def fn(p):
    p["levy_weights"]["hold"] = round(omega * J, 6)
    p["levy_weight_documentation"]["hold"] = ("NEW (inverse copy, schematic): Levy weight of a Dictator 'hold' entry, one per dormant occupant of a niche edge; "
        "sets the containment field used by the closed-loop restabilization. Value = exact minimum W*/J x J from weave_solver.py (worst-case occupancy).")
    n = p["native"]; n.setdefault("closed_loop", False); n.setdefault("closed_loop_start", 1); n.setdefault("pin_threshold", False)
    n.setdefault("static_weave", ""); n.setdefault("adapt_or_die", True)
    p["_note_inverse"] = "2026-12-03 inverse copy: new keys only; with closed_loop false and the other new keys at defaults the model is bit-identical to the original."
    return p
rec = US.apply_update(dst, fn, context="inverse copy: add hold weight and closed-loop flags")
print("verified", rec["verified"], "committed", rec["committed"], "corrections", rec["steps"]["autocorrect"]["n_corrections"], "omega*", omega)
