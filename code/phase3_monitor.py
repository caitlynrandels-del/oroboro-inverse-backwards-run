#!/usr/bin/env python3
"""Phase 3: shedding s, establishment threshold and reawakening rate as DEPENDENT variables solved against the mesh topology each month.
At the end of every month (after the native adaptive-niche step and, in S*, after reconcile()), a read-only monitor reads the
realised topology and occupancy and solves, for the NEXT month:
  b_req(t)   = max over dormant cells sitting on a LOCKED (open) niche edge of [fo - thr_c(organ)]  -> smallest extra establishment
               threshold that blocks every establishment that is possible next month (0 if none needed);
  exit_req   = 'reawakening must be 0' iff some dormant cell on a locked edge has fo > thr_c;
  s_req      = 'shedding must be 0' iff some landing edge of a seedable organ is locked (a new cell could land on an open path
               and colonize in its arrival month), otherwise unconstrained.
Speculative modeling only."""
import os, sys, json
import numpy as np, pandas as pd
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import oro_native_inverse as NI
ROOT = os.path.join(HERE, ".."); DATA = os.path.join(ROOT, "data")
P = NI.load_params(os.path.join(HERE, "params_inverse.json")); CANCERS = list(P["cancers"])
CONFIGS = {"A0_native_baseline": {}, "A1_Sstar_closed_loop": dict(closed_loop=True),
           "S1_static_rim_weave": dict(static_weave="rim", bowl_depth=0.0, hop_from_frustrated=0.0, repair_rate=0.0, adapt_or_die=False)}
N = 200

def task(a):
    cfgname, cancer, k0, k1 = a; rows = []
    for k in range(k0, k1):
        rec = []
        def mon(m, parts, mesh, meta, cfg, P_, L):
            perm = cfg["perm_eff"](L); locked = np.array([e.locked for e in mesh.edges])
            breq = 0.0; n_dl = 0; any_exit_req = False
            for p in parts:
                sel = (p.state == NI.DORM) & (p.edge >= 0)
                if not sel.any(): continue
                idx = np.nonzero(sel)[0]; open_ = ~p.frust[idx]
                if open_.any():
                    ii = idx[open_]; o = p.organ[ii].astype(int)
                    fo = p.fit[ii] * perm[o] * (P_["fit_mix"][0] + P_["fit_mix"][1] * p.epi[ii])
                    tc = np.where(o == cfg["pref_idx"], P_["col_threshold_pref"], P_["col_threshold_other"]) + L["colonization_barrier"]
                    n_dl += len(ii); gap = fo - tc
                    breq = max(breq, float(gap.max())); any_exit_req |= bool((gap > 0).any())
            land_locked = False
            for o in range(len(cfg["organs"])):
                if perm[o] <= P_["seed_threshold"]: continue
                b = float(native.get("bowl_depth", 0.5))
                pool = (meta["spoke_idx"][o] if b > 0 else []) + (meta["hoop_idx"][o] if b < 1 else [])
                if any(locked[i] for i in pool) and native.get("closed_loop", False) is False: land_locked = True
            rec.append((m, n_dl, max(0.0, breq), any_exit_req, land_locked))
        native = dict(P["native"]); native.update(CONFIGS[cfgname]); native["_monitor"] = mon
        r = NI.run(cancer, P["cancers"][cancer]["seed"] * 1000 + k, P, native_overrides=native)
        for m, n_dl, b, ex, ll in rec:
            rows.append(dict(config=cfgname, cancer=cancer, k=k, month_end=m, dorm_on_open_edges=n_dl, b_req_next=b, exit_must_be_0_next=ex, shed_must_be_0_next=ll,
                             overt_final=r["overt"]))
    return rows

if __name__ == "__main__":
    tasks = [(c, cn, k0, k0 + 25) for c in CONFIGS for cn in CANCERS for k0 in range(0, N, 25)]
    with Pool(8) as pool: out = pool.map(task, tasks, chunksize=1)
    df = pd.DataFrame([r for rr in out for r in rr])
    df.to_csv(os.path.join(DATA, "phase3_monitor_rows.csv.gz"), index=False, compression="gzip")
    g = df.groupby(["config", "month_end"]).agg(runs=("k", "size"), frac_shed_must_be_0=("shed_must_be_0_next", "mean"),
                                                frac_exit_must_be_0=("exit_must_be_0_next", "mean"), b_req_median=("b_req_next", "median"),
                                                b_req_p95=("b_req_next", lambda x: float(np.quantile(x, 0.95))), b_req_max=("b_req_next", "max"),
                                                dorm_on_open_edges_mean=("dorm_on_open_edges", "mean"), dorm_on_open_edges_max=("dorm_on_open_edges", "max")).reset_index()
    g.to_csv(os.path.join(DATA, "phase3_dependent_variables_by_month.csv"), index=False)
    s = df.groupby("config").agg(months=("month_end", "size"), frac_shed_must_be_0=("shed_must_be_0_next", "mean"), frac_exit_must_be_0=("exit_must_be_0_next", "mean"),
                                 b_req_max=("b_req_next", "max"), dorm_on_open_edges_max=("dorm_on_open_edges", "max")).reset_index()
    s.to_csv(os.path.join(DATA, "phase3_summary.csv"), index=False); print(s.to_string()); print("written phase3 files")
