#!/usr/bin/env python3
"""Phase 1 (terminal inversion, t = 120 -> 0) and Phase 3 (parameter inversion as MILP) for the native cascade (inverse copy).
Speculative modeling only; no clinical claims.

Method
  * Exact sup/inf of the quantities the transitions test (fo = fit*perm*(0.55+0.45*epi); Oasis salience score) over the cell box.
  * Boolean abstraction of one month of oro_native_inverse.Part.step (same stage order as the code): predicates such as 'a newly
    arrested cell can land on a LOCKED niche edge', 'a dormant cell can wake and pass the gate', 'establishment test fo > thr can pass'.
    Each predicate is TRUE if the corresponding transition has positive probability for some cell under the parameters.
  * Backward reachability V_t(s) = 'state s at the start of month t can reach OVERT by the end of month 120', computed for
    t = 120, 119, ..., 1 (terminal condition: colonization = 0 at 120 means the shed state must not be in V_t for any t).
  * Exhaustive enumeration of predicate subsets (2^11) -> all MINIMAL CUTS (sets of predicates whose falsity guarantees S*).
  * MILP (scipy.optimize.milp / HiGHS) over the concrete parameters: smallest normalised change from the calibrated parameters that
    makes at least one minimal cut true, under constraint profiles (unconstrained; the user's S* constraints a+b+c).
"""
import os, sys, json, itertools, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = os.path.join(HERE, ".."); DATA = os.path.join(ROOT, "data")
P = json.load(open(os.path.join(HERE, "params_inverse.json")))
TOPO = json.load(open(os.path.join(DATA, "weave_topology.json")))
OMEGA_STAR = max(po["W_star_over_J"] for c in TOPO.values() for po in c["per_organ"])
MONTHS = P["months"]

# ---------------- exact sups ----------------
def sup_fo(perm): return float(perm)  # fit<1, epi<1 -> fo < perm, supremum = perm (not attained)

def score_extrema():
    """Sup and inf of the Oasis score over epi, fit in [0,1], perm in [0,1], mean_epi in [0,1], H in [0.2,1], both weight sets,
    with and without the PrinciplesGate clamp/reroute. Dense grid (the score is piecewise linear; grid includes all kinks at 0, .5, 1)."""
    g = np.linspace(0, 1, 41); best = -1; worst = 9; arg = None
    for wset in ("weights", "weights_tension"):
        w = np.array(P["salience"][wset], float); w = w / w.sum()
        E, F, M = np.meshgrid(g, g, g, indexing="ij")
        for H in np.linspace(0.2, 1, 17):
            for perm in (0.0, 1.0):
                nov = np.minimum(1, 2 * np.abs(E - M)); ten = 1 - np.abs(F - H); coh = 0.5 * F + 0.5 * perm; res = 1 - 2 * np.abs(E - 0.5)
                s = w[0] * nov + w[1] * ten + w[2] * coh + w[3] * res
                if s.max() > best: best = float(s.max()); i = np.unravel_index(s.argmax(), s.shape); arg = dict(weights=wset, epi=g[i[0]], fit=g[i[1]], mean_epi=g[i[2]], H=float(H), perm=perm)
                worst = min(worst, float(s.min()))
    return best, worst, arg

SUP_SCORE, INF_SCORE, SUP_ARG = score_extrema()

def thr_c(cancer, o):
    org = list(P["cancers"][cancer]["organ_permissiveness"]); perm = np.array(list(P["cancers"][cancer]["organ_permissiveness"].values()))
    return P["col_threshold_pref"] if o == int(np.argmax(perm)) else P["col_threshold_other"]

# ---------------- predicates from concrete parameters ----------------
PRED = ["shed", "arrest", "commit", "seed", "land_locked", "wake", "establish", "accept", "hop", "adapt", "repair"]

def predicates(par):
    """par: dict of concrete parameters (see BASE_PAR). Returns dict predicate -> bool (positive-probability transition exists)."""
    q = {}
    q["shed"] = par["shed_rate"] * par["shed_mult"] > 0
    q["arrest"] = par["arrest_p"] > 0
    vt = par["valuation_threshold"]
    q["commit"] = SUP_SCORE >= vt or (par["principles"] and SUP_SCORE + 0.3 >= vt)
    perms = [(cn, o, p * par["organ_perm_scale"]) for cn, c in P["cancers"].items() for o, p in enumerate(c["organ_permissiveness"].values())]
    q["seed"] = any(min(p, 1.0) > par["seed_threshold"] for _, _, p in perms)
    cl_safe = par["closed_loop"] and par["omega"] >= OMEGA_STAR
    # landing pools: spokes with prob bowl, hoop otherwise. Native colouring: 7 of 8 spokes locked, 2 of 8 hoop edges locked.
    if par["weave"] == "native": lockable_land = (par["bowl"] > 0) or True   # hoop has 2 locked edges in the native colouring
    elif par["weave"] == "rim": lockable_land = par["bowl"] > 0               # rim weave: all hoop edges frustrated, spokes locked
    elif par["weave"] == "closed": lockable_land = False
    q["land_locked"] = lockable_land and not cl_safe
    lockable_exists = par["weave"] != "closed"
    q["wake"] = par["exit_p"] > 0 and par["dorm_maintenance"] < 1
    q["establish"] = any(min(p, 1.0) > thr_c(cn, o) + par["barrier"] for cn, o, p in perms)
    q["accept"] = par["col_accept"] > 0
    q["hop"] = par["hop"] > 0 and lockable_exists and not cl_safe
    q["adapt"] = par["principles"] and par["adapt_or_die"] and lockable_exists and not cl_safe
    q["repair"] = par["adaptive"] and par["repair_rate"] > 0 and not cl_safe
    return q

BASE_PAR = dict(shed_rate=P["shed_rate"], shed_mult=1.0, arrest_p=P["arrest_p"], valuation_threshold=P["salience"]["valuation_threshold"],
                principles=True, seed_threshold=P["seed_threshold"], organ_perm_scale=1.0, closed_loop=False, omega=0.0, weave="native",
                bowl=P["native"]["bowl_depth"], exit_p=P["exit_p"], dorm_maintenance=0.0, barrier=0.0, col_accept=P["col_accept"],
                hop=P["native"]["hop_from_frustrated"], adapt_or_die=True, adaptive=True, repair_rate=P["native"]["repair_rate"])

# ---------------- one-month abstract transition (same order as Part.step) ----------------
STATES = ["C", "Df0", "Df1", "Df2", "Dl", "O"]

def month_step(q, s, shed_now=False):
    """Return set of end-of-month states reachable from s in one month ('O' if colonized this month)."""
    out = set(); front = []
    if s == "P":
        if not (shed_now and q["shed"]): return {"P"}
        s = "C"
    if s == "O": return {"O"}
    dorm_starts = []
    if s == "C":
        out.add("C")                                               # survives clearance (cap 0.99) and is not arrested / is buffered
        if q["arrest"] and q["commit"] and q["seed"]:
            dorm_starts.append("Df0")                              # landing on a frustrated edge is always possible (hoop has frustrated edges)
            if q["land_locked"]: dorm_starts.append("Dl")
    else:
        dorm_starts.append(s)
    for d in dorm_starts:
        out.add(d)                                                 # no wake this month
        if q["wake"] and q["commit"]:
            onlock = {d} if d == "Dl" else set()
            if d != "Dl" and q["hop"]: onlock.add("Dl")            # hop happens BEFORE the colonization check (same month)
            if "Dl" in onlock and q["establish"] and q["accept"]: out.add("O")
            # failure path (counts a fail; frustrated cells always fail)
            if d == "Dl": out.add("Dl")
            else:
                k = min(2, int(d[2]) + 1); nd = f"Df{k}"; out.add(nd)
                if k >= 2 and q["adapt"]: out.add("Dl")           # AdaptOrDie re-seat happens AFTER the check
                if q["hop"]: out.add("Dl")
    # end of month: adaptive-niche repair can turn an occupied frustrated edge lockable
    if q["repair"]:
        for x in list(out):
            if x.startswith("Df"): out.add("Dl")
    return out

def backward(q):
    """V[t][s] for t = MONTHS+1 .. 1. Shed state 'P@t' means a cell shed in month t."""
    V = {MONTHS + 1: {s: (s == "O") for s in STATES}}
    shedV = {}
    for t in range(MONTHS, 0, -1):
        V[t] = {}
        for s in STATES:
            nxt = month_step(q, s)
            V[t][s] = ("O" in nxt) or any(V[t + 1][x] for x in nxt)
        nxt = month_step(q, "P", shed_now=True)
        shedV[t] = ("O" in nxt) or any(V[t + 1][x] for x in nxt if x != "P")
    return V, shedV

def min_months_to_O(q):
    """Shortest number of months from each state to OVERT (inf if unreachable) - BFS over the month relation."""
    dist = {s: math.inf for s in STATES + ["P"]}; dist["O"] = 0
    for _ in range(10):
        for s in STATES + ["P"]:
            nxt = month_step(q, s, shed_now=True)
            if "O" in nxt and s != "O": dist[s] = min(dist[s], 1)
            for x in nxt:
                if x not in ("O", "P") and dist[x] < math.inf and x != s: dist[s] = min(dist[s], 1 + dist[x])
    return dist

def reachable(q):
    V, shedV = backward(q); return any(shedV.values())

def minimal_cuts(base_q):
    on = [k for k in PRED if base_q[k]]; cuts = []
    for r in range(1, len(on) + 1):
        for T in itertools.combinations(on, r):
            if any(set(c) <= set(T) for c in cuts): continue
            q = dict(base_q); q.update({k: False for k in T})
            if not reachable(q): cuts.append(T)
    return cuts

# ---------------- MILP inverse optimisation ----------------
def milp_inverse():
    from scipy.optimize import milp, LinearConstraint, Bounds
    perms = [(cn, o, p) for cn, c in P["cancers"].items() for o, p in enumerate(c["organ_permissiveness"].values())]
    # variables: 0 b, 1 mt, 2 xe(exit multiplier), 3 ca, 4 sm, 5 st, 6 ops, 7 omega, binaries: 8 z_est, 9 z_wx, 10 z_wm, 11 z_acc,
    #            12 z_shed, 13 z_seed, 14 y_CL, 15 y_SW ; abs-dev helpers: 16 d_ops (1-ops), 17 d_st (st-0.15)
    nv = 19; M = 10.0   # 18 = d_ca >= |ca - col_accept0|
    lo = np.zeros(nv); hi = np.ones(nv); hi[7] = 20.0; hi[16] = 1; hi[17] = 1; hi[18] = 1
    integ = np.zeros(nv); integ[8:16] = 1
    A = []; lb = []; ub = []
    def row(c, l, u): A.append(c); lb.append(l); ub.append(u)
    for cn, o, p in perms:
        tc = thr_c(cn, o)
        c = np.zeros(nv); c[6] = p; c[0] = -1; c[8] = M; row(c, -np.inf, tc + M)          # z_est -> p*ops - b <= thr_c
        c = np.zeros(nv); c[6] = p; c[5] = -1; c[13] = M; row(c, -np.inf, M)               # z_seed -> p*ops <= st
    c = np.zeros(nv); c[2] = 1; c[9] = 1; row(c, -np.inf, 1)                               # z_wx -> xe = 0
    c = np.zeros(nv); c[1] = 1; c[10] = -1; row(c, 0, np.inf)                              # z_wm -> mt >= 1
    c = np.zeros(nv); c[3] = 1; c[11] = 1; row(c, -np.inf, 1)                              # z_acc -> ca = 0
    c = np.zeros(nv); c[4] = 1; c[12] = 1; row(c, -np.inf, 1)                              # z_shed -> sm = 0
    c = np.zeros(nv); c[7] = 1; c[14] = -OMEGA_STAR; row(c, 0, np.inf)                     # y_CL -> omega >= omega*
    c = np.zeros(nv); c[16] = 1; c[6] = 1; row(c, 1, 1)                                    # d_ops = 1 - ops
    c = np.zeros(nv); c[17] = 1; c[5] = -1; row(c, -P["seed_threshold"], -P["seed_threshold"])  # d_st = st - 0.15
    c = np.zeros(nv); c[18] = 1; c[3] = -1; row(c, -P["col_accept"], np.inf)               # d_ca >= ca - ca0
    c = np.zeros(nv); c[18] = 1; c[3] = 1; row(c, P["col_accept"], np.inf)                 # d_ca >= ca0 - ca
    c = np.zeros(nv); c[[8, 9, 10, 11, 12, 13, 14, 15]] = 1; row(c, 1, np.inf)            # at least one sufficient cut
    base = [(0, 0.0), (1, 0.0), (2, 1.0), (3, P["col_accept"]), (4, 1.0), (5, P["seed_threshold"]), (6, 1.0), (7, 0.0)]
    # objective: normalised L1 distance from calibrated values + 1 per structural switch (closed loop / static weave)
    obj = np.zeros(nv); obj[0] = 1; obj[1] = 1; obj[2] = -1; obj[18] = 1 / P["col_accept"]; obj[4] = -1; obj[17] = 1 / (1 - P["seed_threshold"]); obj[16] = 1
    obj[7] = 1 / 20.0; obj[14] = 1.0; obj[15] = 5.0   # static weave = 5 structural edits (recolour, bowl 0, hop 0, repair 0, AdaptOrDie off)
    const = 1 + 1   # |1-xe| = 1-xe and |1-sm| = 1-sm constants
    profiles = {
        "unconstrained": {},
        "no_degenerate (shedding and seeding kept)": {12: (0, 0), 13: (0, 0)},
        "user_S* (a) containment by frustrated loops + (b) Oasis 0.65 + (c) closed-loop reconciliation": {14: (1, 1), 12: (0, 0), 13: (0, 0)},
    }
    forced = {"barrier": 8, "no_wake_exit0": 9, "no_wake_maintenance1": 10, "accept0": 11, "shed0": 12, "seed_block": 13, "closed_loop": 14, "static_weave": 15}
    out = {}
    def solve(fix):
        l2 = lo.copy(); h2 = hi.copy()
        for k, (a, b) in fix.items(): l2[k] = a; h2[k] = b
        r = milp(obj, constraints=LinearConstraint(np.array(A), lb, ub), integrality=integ, bounds=Bounds(l2, h2))
        if not r.success: return dict(status=r.message)
        x = r.x; names = ["barrier", "dorm_maintenance", "exit_p_multiplier", "col_accept", "shed_mult", "seed_threshold", "organ_perm_scale", "omega_hold_over_J",
                          "cut_establish", "cut_exit0", "cut_maintenance1", "cut_accept0", "cut_shed0", "cut_seed", "closed_loop", "static_weave"]
        return dict(objective=float(r.fun + const), **{n: round(float(x[i]), 6) for i, n in enumerate(names)})
    for nm, fx in profiles.items(): out[nm] = solve(fx)
    fam = {}
    for nm, k in forced.items():
        fx = {kk: (0, 0) for kk in forced.values() if kk != k}; fx[k] = (1, 1); fam[nm] = solve(fx)
    return out, fam

if __name__ == "__main__":
    res = dict(sup_score=SUP_SCORE, inf_score=INF_SCORE, sup_score_argmax=SUP_ARG, omega_star=OMEGA_STAR,
               sup_fo_by_organ={cn: {o: p for o, p in c["organ_permissiveness"].items()} for cn, c in P["cancers"].items()})
    configs = {
        "native_baseline (open loop, native colouring)": dict(BASE_PAR),
        "S* closed loop, omega = omega*": dict(BASE_PAR, closed_loop=True, omega=OMEGA_STAR),
        "closed loop, omega = 4 (below omega*)": dict(BASE_PAR, closed_loop=True, omega=4.0),
        "static rim weave, bowl 0, escapes closed": dict(BASE_PAR, weave="rim", bowl=0.0, hop=0.0, repair_rate=0.0, adapt_or_die=False),
        "static rim weave, bowl 0, hop/repair 0, AdaptOrDie ON": dict(BASE_PAR, weave="rim", bowl=0.0, hop=0.0, repair_rate=0.0),
        "barrier 0.55 (open loop)": dict(BASE_PAR, barrier=0.55),
        "barrier 0.54 (open loop)": dict(BASE_PAR, barrier=0.54),
    }
    per = {}
    for cn, c in P["cancers"].items():
        pv = list(c["organ_permissiveness"].values())
        per[cn] = dict(barrier_min=round(max(p - thr_c(cn, o) for o, p in enumerate(pv)), 6),
                       organ_perm_scale_max=round(min(thr_c(cn, o) / p for o, p in enumerate(pv)), 6),
                       seed_threshold_min=round(max(pv), 6))
    per["ALL (one setting for all five)"] = dict(barrier_min=max(v["barrier_min"] for v in per.values()),
                                                organ_perm_scale_max=min(v["organ_perm_scale_max"] for v in per.values()),
                                                seed_threshold_min=max(v["seed_threshold_min"] for v in per.values()))
    res["per_cancer_exact_bounds"] = per; print("per-cancer exact bounds", per)
    rows = []; res["configs"] = {}
    for nm, par in configs.items():
        q = predicates(par); V, shedV = backward(q); d = min_months_to_O(q)
        last_shed = max([t for t, v in shedV.items() if v], default=None)
        res["configs"][nm] = dict(predicates=q, colonization_reachable=any(shedV.values()), latest_shed_month_that_can_colonize_by_120=last_shed,
                                  min_months_to_overt={k: (None if v == math.inf else int(v)) for k, v in d.items()})
        for t in range(MONTHS, 0, -1):
            rows.append(dict(config=nm, t=t, shed_cell_can_colonize=shedV[t], **{f"V[{s}]": V[t][s] for s in STATES}))
        print(f"{nm}: reachable={any(shedV.values())} latest shed month={last_shed} min months {res['configs'][nm]['min_months_to_overt']}")
    import pandas as pd
    pd.DataFrame(rows).to_csv(os.path.join(DATA, "phase1_backward_sets.csv"), index=False)
    cuts = minimal_cuts(predicates(BASE_PAR)); res["minimal_cuts_native"] = cuts
    print("minimal cuts (native predicates all true):", cuts)
    milp_out, fam = milp_inverse(); res["milp_profiles"] = milp_out; res["milp_families"] = fam
    for k, v in milp_out.items(): print("MILP", k, v)
    for k, v in fam.items(): print("FAMILY", k, v)
    json.dump(res, open(os.path.join(DATA, "backward_solver_results.json"), "w"), indent=1, default=str)
    print("written data/backward_solver_results.json, data/phase1_backward_sets.csv; W* omega", OMEGA_STAR)
