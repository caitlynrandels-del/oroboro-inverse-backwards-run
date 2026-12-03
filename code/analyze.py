#!/usr/bin/env python3
"""Collect verification summaries, tightness ladders, families, residual-free and timing tables, and forward-study comparison numbers.
All numbers written here are read from data files (no retyping). Speculative modeling only."""
import os, sys, json, glob
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); DATA = os.path.join(ROOT, "data"); V = os.path.join(DATA, "verify")
FWD = os.path.join(ROOT, "source_copy", "forward_1p21M_prevention_sim_copy", "data")
NAT = os.path.join(ROOT, "source_copy", "native_metastasis_original_copy", "data")
S = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(V, "*_summary.csv")))], ignore_index=True)
S.to_csv(os.path.join(DATA, "verify_summary_all.csv"), index=False)
A = S[S.cancer == "ALL"].set_index("arm")
wvp = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(V, "*_whole_vs_parts.csv")))], ignore_index=True)
W = wvp.groupby("arm").agg(checked=("k", "size"), bit_identical=("bit_identical", "sum"), overt_whole=("overt_whole", "sum"), overt_parts=("overt_parts", "sum"),
                           breach_whole=("breach_whole", "sum"), breach_parts=("breach_parts", "sum")).reset_index()
W.to_csv(os.path.join(DATA, "whole_vs_parts_all.csv"), index=False)
out = dict(arms={a: {k: (None if (isinstance(v, float) and np.isnan(v)) else v) for k, v in r.items()} for a, r in A.to_dict("index").items()})
# ladders
lad = []
for a, r in A.iterrows():
    if a.startswith("L_"):
        kind = "stress" if a.startswith("L_stress") else "native"; om = float(a.split("_omega_")[1])
        lad.append(dict(ladder=kind, omega=om, W_hold=round(om * 0.999, 6), p_col=r.p_colonized, lo=r.p_col_lo, hi=r.p_col_hi, runs=r.runs,
                        open_at_check=r.open_at_check_total, breach_after_restab=r.cl_breach_after_total, dorm_mean=r.dorm_mean))
lad = pd.DataFrame(lad).sort_values(["ladder", "omega"]); lad.to_csv(os.path.join(DATA, "ladder_hold_weight.csv"), index=False)
emp = {}
for kind, g in lad.groupby("ladder"):
    ok = g[(g.open_at_check == 0) & (g.breach_after_restab == 0)]
    emp[kind] = dict(smallest_omega_with_zero_breaches=float(ok.omega.min()) if len(ok) else None,
                     largest_omega_with_a_breach=float(g[(g.open_at_check > 0) | (g.breach_after_restab > 0)].omega.max()) if ((g.open_at_check > 0) | (g.breach_after_restab > 0)).any() else None,
                     smallest_omega_with_zero_colonized=float(g[g.p_col == 0].omega.min()) if (g.p_col == 0).any() else None)
out["ladder_empirical"] = emp
# forward study numbers (read from the copied forward files)
F = pd.read_csv(os.path.join(FWD, "COMBINED_all_condition_summaries.csv"))
lev = ["shed_mult", "circ_clear_mult", "dorm_clear_mult", "dorm_maintenance", "organ_perm_scale", "pref_perm_scale", "valuation_threshold", "colonization_barrier", "start_month"]
out["forward"] = dict(conditions=int(len(F)), runs=int(F.runs.sum()), runs_per_condition=sorted(F.runs.unique().tolist()),
                      lever_ranges={l: [float(F[l].min()), float(F[l].max())] for l in lev},
                      lever_values={l: sorted(map(float, F[l].unique())) for l in lev},
                      zero_colony_conditions=int((F.p_overt_any == 0).sum()),
                      max_p_no_live_dissem=float(F.p_no_live_dissem.max()), argmax_p_no_live=str(F.loc[F.p_no_live_dissem.idxmax(), "condition"]),
                      conditions_p_no_live_eq_1=int((F.p_no_live_dissem == 1).sum()),
                      baseline=F[(F.experiment == "00_baseline")].iloc[0][["p_overt_any", "p_overt_any_lo", "p_overt_any_hi", "dorm_alive_mean", "p_eliminated", "p_no_live_dissem"]].to_dict())
fine = F[F.experiment == "02_fine_tipping"]
out["forward"]["barrier_grid"] = fine[fine.colonization_barrier > 0][["colonization_barrier", "p_overt_any", "p_overt_any_hi"]].to_dict("records")
out["forward"]["organ_perm_grid"] = fine[fine.organ_perm_scale < 1][["organ_perm_scale", "p_overt_any", "p_overt_any_hi"]].to_dict("records")
out["forward"]["maintenance_grid"] = fine[fine.dorm_maintenance > 0][["dorm_maintenance", "p_overt_any", "p_overt_any_hi"]].to_dict("records")
out["forward"]["valuation_grid"] = fine[fine.valuation_threshold != 0.65][["valuation_threshold", "p_overt_any", "p_overt_any_hi"]].to_dict("records")
out["forward"]["shed_grid"] = fine[fine.shed_mult < 1][["shed_mult", "p_overt_any", "p_no_live_dissem"]].to_dict("records")
N4 = pd.read_csv(os.path.join(NAT, "integrated", "sweep_454_integrated.csv"))
out["native_454"] = dict(settings=int(len(N4)), runs_per_setting=sorted(N4.runs.unique().tolist()), zero_colony_settings=int((N4.p_overt_any == 0).sum()),
                         max_p_eliminated=float(N4.p_eliminated.max()), baseline_p_overt=float(N4[N4.condition == "baseline"].p_overt_any.iloc[0]))
B = json.load(open(os.path.join(DATA, "backward_solver_results.json"))); out["backward"] = B
if os.path.exists(os.path.join(DATA, "phase3_summary.csv")): out["phase3"] = pd.read_csv(os.path.join(DATA, "phase3_summary.csv")).to_dict("records")
out["whole_vs_parts"] = W.to_dict("records")
json.dump(out, open(os.path.join(DATA, "results_tables.json"), "w"), indent=1, default=float)
pd.set_option("display.width", 250)
print(A[["runs", "p_colonized", "p_col_lo", "p_col_hi", "dorm_mean", "circ_mean", "p_residual_free", "p_rf_lo", "p_rf_hi", "open_at_check_total", "cl_breach_after_total", "checks_all_ok", "cl_checks_ok", "thr_min", "thr_max"]].to_string())
print(lad.to_string()); print(emp); print("written data/results_tables.json")
