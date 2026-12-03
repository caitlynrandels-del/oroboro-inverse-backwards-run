#!/usr/bin/env python3
"""PREFLIGHT: (1) the inverse copy with every new option off is bit-identical to the ORIGINAL native model (imported read-only from the
source_copy folder) on 25 seeds x 5 cancers, (2) the closed loop smoke run passes all native checks. Speculative modeling only."""
import os, sys, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import oro_native_inverse as NI
ORIG = os.path.join(HERE, "..", "source_copy", "native_metastasis_original_copy")
sys.path.insert(1, ORIG)
spec = importlib.util.spec_from_file_location("oro_native_original", os.path.join(ORIG, "oro_native.py")); O = importlib.util.module_from_spec(spec); spec.loader.exec_module(O)
P0 = O.load_params(os.path.join(ORIG, "params.json")); P1 = NI.load_params(os.path.join(HERE, "params_inverse.json")) if os.path.exists(os.path.join(HERE, "params_inverse.json")) else P0
bad = 0; n = 0
for cn, c in P0["cancers"].items():
    for k in range(25):
        a = O.run(cn, c["seed"] * 1000 + k, P0, sig=True); b = NI.run(cn, c["seed"] * 1000 + k, P1, sig=True); n += 1
        if a["_sig"] != b["_sig"] or any(a[x] != b[x] for x in ("overt", "dorm_alive", "circ_alive", "levy", "n_repaired")): bad += 1
r = NI.run("Prostate", 17000, P1, native_overrides=dict(closed_loop=True))
ok = bad == 0 and r["census_ok"] and r["levy_ok"] and r["consensus_ok"] and r["pipeline_levy_ok"] and r["cl_inversion_ok"] and r["cl_delta_ok"]
json.dump(dict(bit_identical_runs=n - bad, runs=n, closed_loop_smoke={k: v for k, v in r.items() if not k.startswith("_")}, ok=bool(ok)),
          open(os.path.join(HERE, "..", "data", "preflight.json"), "w"), indent=1, default=str)
print(f"PREFLIGHT bit-identical {n-bad}/{n} (new options off vs original); closed-loop smoke checks ok={ok}")
sys.exit(0 if ok else 1)
