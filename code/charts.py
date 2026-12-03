#!/usr/bin/env python3
"""Charts for the inverse run (PNG). Speculative modeling only; no clinical claims."""
import os, sys, json, math
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.join(HERE, ".."); DATA = os.path.join(ROOT, "data"); CH = os.path.join(ROOT, "charts")
os.makedirs(CH, exist_ok=True)
R = json.load(open(os.path.join(DATA, "results_tables.json"))); A = R["arms"]
plt.rcParams.update({"font.size": 10, "figure.dpi": 130})

# 1 hold-weight ladder
lad = pd.read_csv(os.path.join(DATA, "ladder_hold_weight.csv"))
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
for kind, g in lad.groupby("ladder"):
    ax[0].errorbar(g.omega, g.p_col, yerr=[g.p_col - g.lo, g.hi - g.p_col], marker="o", capsize=3, label=f"{kind} parameters")
    ax[1].plot(g.omega, g.open_at_check, marker="o", label=f"{kind}: occupied open edge at a colonization check")
ax[0].axvline(9.0, ls="--", c="k"); ax[0].text(9.1, ax[0].get_ylim()[1] * 0.8, "exact W*/J = 9", fontsize=9)
ax[0].set_xlabel("hold weight / edge weight  (W_hold / J)"); ax[0].set_ylabel("share of runs with any colony (95% CI)"); ax[0].legend(); ax[0].set_title("Closed loop: colonization vs hold weight")
ax[1].axvline(9.0, ls="--", c="k"); ax[1].set_yscale("symlog"); ax[1].set_xlabel("W_hold / J"); ax[1].set_ylabel("count, all runs"); ax[1].legend(fontsize=8); ax[1].set_title("Containment breaches")
fig.tight_layout(); fig.savefig(os.path.join(CH, "01_hold_weight_ladder.png")); plt.close(fig)

# 2 solution families at the bound and just outside
fam = [("A0_native_baseline", "native baseline"), ("A1_Sstar_closed_loop", "S*: closed loop W*"), ("A1p_Sstar_pinned_0.65", "S*: Oasis pinned 0.65"),
       ("A1s_Sstar_stress", "S*: stress params"), ("A0s_stress_open_loop", "stress, open loop"), ("S1_static_rim_weave", "static rim weave"),
       ("S1s_static_rim_weave_stress", "rim weave, stress"), ("S2_closed_niche_degenerate", "all niches closed (degenerate)"),
       ("B_barrier_0.55", "barrier 0.55"), ("Bp_barrier_0.53_probe", "barrier 0.53 (probe)"), ("B_wake_maintenance_1.0", "maintenance 1.0"),
       ("Bp_wake_maintenance_0.99_probe", "maintenance 0.99 (probe)"), ("B_exit_p_0", "exit_p 0"), ("B_col_accept_0", "col_accept 0"),
       ("B_organ_perm_scale_0.3529", "organ perm x0.3529"), ("Bp_organ_perm_scale_0.40_probe", "organ perm x0.40 (probe)"),
       ("D_shed_0", "shedding 0 (degenerate)"), ("D_seed_threshold_0.85", "seed thr 0.85 (degenerate)")]
fam = [(a, l) for a, l in fam if a in A]
fig, ax = plt.subplots(figsize=(9, 6))
y = np.arange(len(fam)); p = [A[a]["p_colonized"] for a, _ in fam]; hi = [A[a]["p_col_hi"] for a, _ in fam]
ax.barh(y, p, color=["#c44" if v > 0 else "#4a4" for v in p]); ax.errorbar(hi, y, fmt="|", c="k", ms=12)
ax.set_yticks(y); ax.set_yticklabels([l for _, l in fam]); ax.invert_yaxis(); ax.set_xscale("symlog", linthresh=1e-3)
ax.set_xlabel("share of runs with any colony (bar) and 95% upper bound (tick)"); ax.set_title("Inverse solutions verified forward (green = 0 observed)")
fig.tight_layout(); fig.savefig(os.path.join(CH, "02_solution_families.png")); plt.close(fig)

# 3 residual-free vs shedding
rows = []
for a, r in A.items():
    if a.startswith("R_closed_"):
        clear = "clear" in a; s = float(a.split("_shed_")[1]); rows.append((clear, s, r["p_residual_free"], r["p_rf_lo"], r["p_rf_hi"], r["p_colonized"]))
if rows:
    d = pd.DataFrame(rows, columns=["clear", "shed", "rf", "lo", "hi", "col"]).sort_values("shed")
    fig, ax = plt.subplots(figsize=(7, 4))
    for c, g in d.groupby("clear"):
        ax.errorbar(g.shed, g.rf, yerr=[g.rf - g.lo, g.hi - g.rf], marker="o", capsize=3, label="closed loop + stronger clearance" if c else "closed loop")
    ax.set_xscale("symlog", linthresh=0.002); ax.set_xlabel("shedding multiplier"); ax.set_ylabel("P(residual-free at month 120), 95% CI")
    ax.set_title("Residual-free needs shedding near zero (colonization already 0)"); ax.legend(); fig.tight_layout(); fig.savefig(os.path.join(CH, "03_residual_free_vs_shedding.png")); plt.close(fig)

# 4 Phase 1 backward sets
B = pd.read_csv(os.path.join(DATA, "phase1_backward_sets.csv"))
cfgs = list(dict.fromkeys(B.config)); states = ["shed_cell_can_colonize", "V[C]", "V[Df0]", "V[Df1]", "V[Df2]", "V[Dl]"]
fig, axs = plt.subplots(len(cfgs), 1, figsize=(10, 1.1 * len(cfgs) + 1), sharex=True)
for ax, c in zip(axs, cfgs):
    g = B[B.config == c].sort_values("t"); M = g[states].astype(int).values.T
    ax.imshow(M, aspect="auto", cmap="RdYlGn_r", vmin=0, vmax=1, extent=[0.5, 120.5, len(states), 0])
    ax.set_yticks(np.arange(len(states)) + 0.5); ax.set_yticklabels(["new cell", "circulating", "dorm frust f0", "f1", "f2+", "dorm on open edge"], fontsize=6)
    ax.set_title(c, fontsize=8, loc="left")
axs[-1].set_xlabel("month t (red = can still reach a colony by month 120; computed backward from 120)")
fig.tight_layout(); fig.savefig(os.path.join(CH, "04_phase1_backward_sets.png")); plt.close(fig)

# 5 Phase 3 dependent variables
f3 = os.path.join(DATA, "phase3_dependent_variables_by_month.csv")
if os.path.exists(f3):
    D = pd.read_csv(f3); fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for c, g in D.groupby("config"):
        ax[0].plot(g.month_end + 1, g.frac_shed_must_be_0, label=c); ax[1].plot(g.month_end + 1, g.b_req_p95, label=c)
    ax[0].set_xlabel("month"); ax[0].set_ylabel("share of runs where shedding must be 0 next month"); ax[0].legend(fontsize=7)
    ax[1].set_xlabel("month"); ax[1].set_ylabel("95th pct of required extra establishment threshold"); ax[1].legend(fontsize=7)
    fig.suptitle("Phase 3: dependent variables solved against each month's topology"); fig.tight_layout(); fig.savefig(os.path.join(CH, "05_phase3_dependent_variables.png")); plt.close(fig)

# 6 niche topology: native colouring vs S* end state (one run), organ 0 of Prostate
import oro_native_inverse as NI
P = NI.load_params(os.path.join(HERE, "params_inverse.json"))
def capture(over):
    snap = {}
    def mon(m, parts, mesh, meta, cfg, P_, L):
        if m == 120 or m == 1:
            occ = np.zeros(len(mesh.edges), int)
            for p in parts:
                sel = (p.state == NI.DORM) & (p.edge >= 0)
                for e in p.edge[sel]: occ[int(e)] += 1
            snap[m] = dict(charge=dict(mesh.charge), locked=[e.locked for e in mesh.edges], occ=occ.tolist(), edges=[(e.node_a, e.node_b, e.kind, e.organ) for e in mesh.edges])
    n = dict(P["native"]); n.update(over); n["_monitor"] = mon
    NI.run("Prostate", 17003, P, native_overrides=n); return snap
fig, axs = plt.subplots(1, 3, figsize=(13, 4.6))
for ax, (title, over, m) in zip(axs, [("native colouring, month 1", {}, 1), ("native open loop, month 120", {}, 120), ("S* closed loop, month 120", dict(closed_loop=True), 120)]):
    sn = capture(over)[m]; pos = {"hub:bone": (0, 0), "organ:bone": (0, -1.6)}
    for i in range(8): pos[f"hoop:bone:{i}"] = (math.cos(2 * math.pi * i / 8), math.sin(2 * math.pi * i / 8))
    pos["circ0"] = (-1.9, 1.3); pos["circ1"] = (1.9, 1.3)
    for (a, b, k, o), lk, oc in zip(sn["edges"], sn["locked"], sn["occ"]):
        if a in pos and b in pos and (o == 0 or k == "circ"):
            xa, ya = pos[a]; xb, yb = pos[b]
            ax.plot([xa, xb], [ya, yb], ls="-" if lk else "--", c=("#2a7" if lk else "#d33"), lw=1 + 1.2 * min(oc, 4))
            if oc: ax.text((xa + xb) / 2, (ya + yb) / 2, str(oc), fontsize=8, ha="center", bbox=dict(fc="w", ec="none", pad=0.5))
    for v, (x, y_) in pos.items():
        ch = sn["charge"].get(v, 0); ax.scatter([x], [y_], s=110, c=("#36c" if ch > 0 else "#e90"), edgecolors="k", zorder=3)
    ax.set_title(title, fontsize=9); ax.axis("off"); ax.set_aspect("equal")
fig.suptitle("Prostate, bone niche (dream-catcher wheel). Green solid = locked (open path), red dashed = frustrated; numbers = dormant occupants;\nblue/orange = +/- node charge", fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(CH, "06_niche_topology_native_vs_Sstar.png")); plt.close(fig)

# 7 forward coverage vs exact boundaries
F = R["forward"]; bb = R["backward"]["per_cancer_exact_bounds"]["ALL (one setting for all five)"]
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
g = pd.DataFrame(F["barrier_grid"]); ax[0].plot(g.colonization_barrier, g.p_overt_any, "o-", label="forward 1.21M (oro_cascade), observed")
ax[0].axvline(bb["barrier_min"], ls="--", c="k", label=f"exact bound {bb['barrier_min']}"); ax[0].set_xlabel("colonization barrier"); ax[0].set_ylabel("P(any colony)"); ax[0].legend(fontsize=8)
g = pd.DataFrame(F["organ_perm_grid"]); ax[1].plot(g.organ_perm_scale, g.p_overt_any, "o-", label="forward 1.21M, observed")
ax[1].axvline(bb["organ_perm_scale_max"], ls="--", c="k", label=f"exact bound {bb['organ_perm_scale_max']}"); ax[1].set_xlabel("organ permissiveness scale"); ax[1].legend(fontsize=8)
fig.suptitle("Forward sweep grid points vs exact boundaries from the backward solver"); fig.tight_layout(); fig.savefig(os.path.join(CH, "07_forward_grid_vs_exact_bounds.png")); plt.close(fig)
print("written charts:", sorted(os.listdir(CH)))
