#!/usr/bin/env python3
"""Forward verification of inverse solutions through the inverse-copy native model, many paired seeds, exact CIs.
Speculative modeling only; no clinical claims.
Usage: verify_forward.py SPEC [SPEC...]   (arms whose output exists are skipped -> resumable)
Each arm's parameter set is built from params_inverse.json with update_sequence.apply_obj (redstone torch: validate/autocorrect,
logged to data/update_sequence_log.jsonl); spec text is read through fixSyntax.repair_text (logged)."""
import os, sys, json, copy, time, math, gzip
import numpy as np, pandas as pd
from multiprocessing import Pool
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import oro_native_inverse as NI, update_sequence as US, fixsyntax as FX
from scipy.stats import beta
ROOT = os.path.join(HERE, ".."); OUT = os.path.join(ROOT, "data", "verify"); os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(ROOT, "data", "arm_params"), exist_ok=True)
BASE = NI.load_params(os.path.join(HERE, "params_inverse.json")); CANCERS = list(BASE["cancers"])
FIX_LOG = os.path.join(ROOT, "data", "fixsyntax_events.jsonl")

def setp(d, path, v):
    ks = path.split("."); x = d
    for k in ks[:-1]: x = x[k]
    x[ks[-1]] = v

def load_spec(path):
    ev = []; raw = open(path).read()
    try: obj = json.loads(raw)
    except json.JSONDecodeError as e:
        ev.append(dict(kind="fixSyntax", rule="strict JSON parse failed -> text repair", path=os.path.basename(path), detail=str(e)[:100]))
        obj = json.loads(FX.repair_text(raw, ev, os.path.basename(path)))
    with open(FIX_LOG, "a") as f:
        for e in ev: f.write(json.dumps(dict(spec=os.path.basename(path), **e)) + "\n")
    return obj, ev

def arm_params(arm, stress):
    edits = dict(stress) if arm.get("stress") else {}
    edits.update(arm.get("P", {}))
    def fn(p):
        for k, v in edits.items(): setp(p, k, v)
        return p
    return US.apply_obj(BASE, fn, context=f"arm {arm['name']}", mirror_path=os.path.join(ROOT, "data", "arm_params", arm["name"] + ".json"))

KEEP = ["cancer", "seed", "shed", "cleared", "lost_failed_seeding", "circ_alive", "dorm_alive", "dorm_high", "overt", "overt_preferred", "levy",
        "ev_exit", "ev_colonize", "ev_fail", "gate_commit", "gate_buffer", "gate_recycle", "census_ok", "levy_ok", "consensus_ok", "pipeline_levy_ok",
        "genesis_closed", "inversion_holds", "n_repaired", "n_frustrated", "n_frustrated_mean", "dorm_on_frustrated", "adapted", "open_at_check",
        "colonization_checks", "thr_min", "thr_max", "pressure_mean", "cl_restab_calls", "cl_node_flips", "cl_breach_before", "cl_breach_after",
        "cl_rebuilds", "cl_hold_levy", "cl_inversion_ok", "cl_delta_ok", "cl_occupied_edges_end", "cl_occupied_frustrated_end",
        "cl_occupied_odd_frustrated_end", "cl_occupied_locked_monthmax", "cl_n_frustrated_end"]

def _task(a):
    P, lever, cancer, k0, k1, nverify = a
    rows = []; ver = []
    cs = P["cancers"][cancer]["seed"]
    for k in range(k0, k1):
        seed = cs * 1000 + k
        r = NI.run(cancer, seed, P, lever=lever, sig=(k < nverify))
        row = {x: r.get(x) for x in KEEP}; row["k"] = k; rows.append(row)
        if k < nverify:
            b = NI.run(cancer, seed, P, lever=lever, mode="decomposed", sig=True)
            d = NI.reconcile_whole_vs_parts(r, b)
            ver.append(dict(cancer=cancer, k=k, bit_identical=bool(d["consistent"]), overt_whole=r["overt"], overt_parts=b["overt"],
                            breach_whole=r.get("open_at_check", 0), breach_parts=b.get("open_at_check", 0)))
    return rows, ver

def cp(x, n, a=0.05):
    lo = 0.0 if x == 0 else beta.ppf(a / 2, x, n - x + 1); hi = 1.0 if x == n else beta.ppf(1 - a / 2, x + 1, n - x)
    return float(lo), float(hi)

def summarize(df, name):
    out = []
    for cn, sub in [("ALL", df)] + [(c, df[df.cancer == c]) for c in CANCERS]:
        n = len(sub); col = int((sub.overt > 0).sum()); rf = int(((sub.overt == 0) & (sub.dorm_alive == 0) & (sub.circ_alive == 0)).sum())
        el = int(((sub.overt == 0) & (sub.dorm_alive == 0)).sum())
        lo, hi = cp(col, n); rlo, rhi = cp(rf, n); elo, ehi = cp(el, n)
        out.append(dict(arm=name, cancer=cn, runs=n, p_colonized=col / n, p_col_lo=lo, p_col_hi=hi, overt_mean=sub.overt.mean(),
                        dorm_mean=sub.dorm_alive.mean(), circ_mean=sub.circ_alive.mean(), p_residual_free=rf / n, p_rf_lo=rlo, p_rf_hi=rhi,
                        p_eliminated=el / n, p_el_lo=elo, p_el_hi=ehi, open_at_check_total=int(sub.open_at_check.sum()),
                        cl_breach_after_total=int(sub.cl_breach_after.fillna(0).sum()), exit_mean=sub.ev_exit.mean(),
                        dorm_on_frustrated_mean=sub.dorm_on_frustrated.mean(), thr_min=sub.thr_min.min(), thr_max=sub.thr_max.max(),
                        checks_all_ok=bool(sub.census_ok.all() and sub.levy_ok.all() and sub.consensus_ok.all() and sub.pipeline_levy_ok.all()
                                           and sub.genesis_closed.all() and sub.inversion_holds.all()),
                        cl_checks_ok=bool(sub.cl_inversion_ok.fillna(True).all() and sub.cl_delta_ok.fillna(True).all())))
    return out

if __name__ == "__main__":
    specs = sys.argv[1:]; pool = Pool(8)
    for sp in specs:
        obj, ev = load_spec(sp); print(f"spec {os.path.basename(sp)}: {len(obj['arms'])} arms, {len(ev)} fixSyntax events", flush=True)
        for arm in obj["arms"]:
            fo = os.path.join(OUT, arm["name"] + ".csv.gz")
            if os.path.exists(fo): print("skip (exists)", arm["name"], flush=True); continue
            P = arm_params(arm, obj.get("stress", {})); lever = arm.get("lever", {})
            n = int(arm["n"]); t0 = time.time(); tasks = []
            for cn in CANCERS:
                for k0 in range(0, n, 50): tasks.append((P, lever, cn, k0, min(n, k0 + 50), int(arm.get("nverify", 4))))
            res = pool.map(_task, tasks, chunksize=1)
            rows = [r for rr, _ in res for r in rr]; ver = [v for _, vv in res for v in vv]
            df = pd.DataFrame(rows); df["arm"] = arm["name"]; df["group"] = arm.get("group", "")
            df.to_csv(fo, index=False, compression="gzip")
            pd.DataFrame(ver).assign(arm=arm["name"]).to_csv(os.path.join(OUT, arm["name"] + "_whole_vs_parts.csv"), index=False)
            S = pd.DataFrame(summarize(df, arm["name"])); S["group"] = arm.get("group", ""); S["spec"] = os.path.basename(sp)
            S.to_csv(os.path.join(OUT, arm["name"] + "_summary.csv"), index=False)
            a = S.iloc[0]
            print(f"DONE {arm['name']}: runs {a.runs} p_col {a.p_colonized:.4f} [{a.p_col_lo:.4f},{a.p_col_hi:.4f}] overt {a.overt_mean:.3f} dorm {a.dorm_mean:.2f} "
                  f"RF {a.p_residual_free:.4f} breaches {a.open_at_check_total} cl_after {a.cl_breach_after_total} ok {a.checks_all_ok}/{a.cl_checks_ok} "
                  f"w-v-p identical {sum(v['bit_identical'] for v in ver)}/{len(ver)} ({time.time()-t0:.0f}s)", flush=True)
