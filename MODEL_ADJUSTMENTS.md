# MODEL ADJUSTMENTS (inverse copy vs original)

**Speculative computational modeling only. No clinical claims, no medical advice, no treatment implications. Every number is a model output.**

All changes are in `/workspace/inverse-backwards-run/code/`. The originals were not edited. **With every new option off, the copy is bit-identical to the original:** 125/125 runs had an identical per-cell state signature, overt, dormant, circulating, Levy and repair counts (`data/preflight.json`).

| # | Change | File | Why |
|---|---|---|---|
| 1 | **Real reconcile()**: new `DeltaReconciler.reconcile(m)`, called every month after the native adaptive-niche step. Dictator 'hold' stream → Levy (W_hold) → exact niche restabilization of node charges → flag refresh → delta / inversion checks | `inverse_loop.py` (new); hook in `oro_native_inverse.py` `run()` | (c) closed-loop delta reconciliation that changes node state every t |
| 2 | **Instant restabilization hooks** after arrival seating, hop, AdaptOrDie re-seat and DNA re-anneal (the last is off by default) | `oro_native_inverse.py` `Part.step` | Phase 2: any spontaneous exit onto an open edge is re-frustrated before the colonization check |
| 3 | New Levy weight `hold` = 8.991 (exact minimum) + documentation | `params_inverse.json` (written through the redstone-torch `update_sequence.apply_update`, verified, 0 corrections) | minimum Levy weight for S* |
| 4 | New flags: `closed_loop`, `closed_loop_start`, `pin_threshold`, `static_weave` ('rim' / 'closed'), `adapt_or_die` (defaults reproduce the original) | `params_inverse.json`, `oro_native_inverse.py` | arms and tightness checks |
| 5 | `make_env(..., pin_threshold)`: optional effective Oasis threshold of exactly 0.65 (no rest bump, no pressure) | `oro_native_inverse.py` | (b) enforced at 0.65 |
| 6 | Counters: `open_at_check` (committed waking cells meeting an open path), `colonization_checks`; series of the Oasis threshold; closed-loop summary fields | `oro_native_inverse.py` | evidence that containment held at every check |
| 7 | Read-only per-month monitor hook `native['_monitor']` | `oro_native_inverse.py` | Phase 3 dependent-variable inversion |
| 8 | Identity label string in Genesis / IonicOrigin replaced with the neutral label `genesis_origin` (never used in a calculation) | `oro_native_inverse.py`, `oro_mesh.py` | science-only code |
| 9 | fixSyntax imports the local copy of `update_sequence.py` instead of the v4 folder | `fixsyntax.py` | the run never imports from an original folder |
| 10 | New solvers: `weave_solver.py` (exact niche enumeration, W*), `backward_solver.py` (Phase 1 backward reachability, minimal cuts, MILP), `phase3_monitor.py`, `verify_forward.py`, `analyze.py`, `charts.py`, `print_boundary_conditions.py`, `preflight.py` | new files | inverse optimization and verification |

Redstone torch / fixSyntax use: every arm's parameter set was built with `update_sequence.apply_obj` (quick fix → UPDATE ALL → undo → Timestamp → do it again → syntax/autocorrect). Log: `data/update_sequence_log.jsonl`, one verified record per arm, 0 value corrections. The arm spec `code/arms_spec.json5` is deliberately loose JSON. fixSyntax repaired it (15 events logged in `data/fixsyntax_events.jsonl`). Note: the torch treats `valuation_threshold` as a probability and would clamp values above 1. The forward study used 1.05 and 1.2; no value above 1 was used here.

## Diff: oro_native.py → oro_native_inverse.py
```diff
--- /workspace/inverse-backwards-run/source_copy/native_metastasis_original_copy/oro_native.py	2026-11-28 01:58:10.351601543 +0000
+++ /workspace/inverse-backwards-run/code/oro_native_inverse.py	2026-12-03 16:03:23.734892461 +0000
@@ -79,7 +79,7 @@
 
 # ----- Oroboro components (from oroboro-core.js / oro_cascade, no Math.random stub) -----
 class Genesis:
[label line: identity string replaced by a neutral label; not used in any calculation]
+    root_tag = "genesis_origin"  # [inverse copy] neutral label; not used in any calculation
     weight = float("inf")
     epi_origin = 0.5
     def mirror(self, cancer, seed):
@@ -234,6 +234,7 @@
         self.dna_reannealed = 0; self.organ_unzipped_overt = {}
         self.pg_score_mod = 0; self.pg_veto = 0; self.pg_proof = 0
         self.wbc_patrolled = 0; self.wbc_cleared = 0; self.rbc_passes = 0
+        self.open_at_check = 0; self.checks = 0   # [inverse copy] containment-breach counters
 
     def summary(self):
         a = (self.state == CIRC) | (self.state == DORM)
@@ -327,6 +328,8 @@
                             if len(good):
                                 st[good] = DORM; self.organ[good] = og; self.d[good] = P["dormancy"]["initial_depth"]
                                 self._seat_on_niche(good, og, mesh, meta, native, seed, m)
+                                _rc = native.get("_reconciler")
+                                if _rc is not None: _rc.restabilize(set(int(x) for x in og), "arrival", m)   # [inverse copy] instant restabilization
                                 if bc["zipper"]:
                                     sk = _mismatch(self, good, perm[og], bc, seed, m, 51) > bc["zip_tol"]
                                     self.skip[good] = sk; self.frust[good] = self.frust[good] | sk
@@ -373,6 +376,8 @@
                 ra = fr[U(seed, ids[fr], m, 56) < bc["dna_reanneal"]]
                 if len(ra):
                     self._reseat_lockable(ra, self.organ[ra].astype(int), mesh, meta, native)
+                    _rc = native.get("_reconciler")
+                    if _rc is not None: _rc.restabilize(set(int(x) for x in self.organ[ra]), "reanneal", m)   # [inverse copy]
                     self.dna_reannealed += int((~self.frust[ra]).sum())
         if len(di):
             mt = lev["dorm_maintenance"]
@@ -406,11 +411,14 @@
                         hop = self.frust[cm] & (U(seed, ids[cm], m, 16) < hop_p)
                         if hop.any():
                             self._reseat_lockable(cm[hop], self.organ[cm[hop]].astype(int), mesh, meta, native)
+                            _rc = native.get("_reconciler")
+                            if _rc is not None: _rc.restabilize(set(int(x) for x in self.organ[cm[hop]]), "hop", m)   # [inverse copy]
                     oc = self.organ[cm].astype(int)
                     fo = self.fit[cm] * perm[oc] * (P["fit_mix"][0] + P["fit_mix"][1] * self.epi[cm])
                     thr_c = np.where(oc == cfg["pref_idx"], P["col_threshold_pref"], P["col_threshold_other"]) + lev["colonization_barrier"]
                     # Native mesh rule: a frustrated odd-loop edge cannot lock, so it cannot colonize.
                     open_path = ~self.frust[cm]
+                    self.open_at_check += int(open_path.sum()); self.checks += int(len(cm))   # [inverse copy] breach counter
                     succ = (fo > thr_c) & (U(seed, ids[cm], m, 15) < P["col_accept"]) & open_path
                     s_i = cm[succ]
                     if len(s_i):
@@ -424,12 +432,14 @@
                     if len(f_i):
                         self.levy.add("fail", len(f_i)); self.col_fail += len(f_i)
                         self.d[f_i] = np.minimum(1.0, self.d[f_i] + P["dormancy"]["fail_gain"])
-                        if S_env.get("integrated", False) and S_env.get("principles", True):
+                        if S_env.get("integrated", False) and S_env.get("principles", True) and native.get("adapt_or_die", True):
                             # AdaptOrDie: repeated failure at the same niche forces adaptation (re-seat)
                             self.fails[f_i] = np.minimum(100, self.fails[f_i] + 1)
                             ad = f_i[(self.fails[f_i] >= 2) & self.frust[f_i]]
                             if len(ad):
                                 self._reseat_lockable(ad, self.organ[ad].astype(int), mesh, meta, native)
+                                _rc = native.get("_reconciler")
+                                if _rc is not None: _rc.restabilize(set(int(x) for x in self.organ[ad]), "adapt_or_die", m)   # [inverse copy]
                                 self.fails[ad] = 0; self.adapted += len(ad)
                         if record: self.events += [(m, "fail", int(ids[i]), int(self.organ[i])) for i in f_i]
 
@@ -835,13 +845,15 @@
     return dict(name=name, organs=organs, perm_eff=perm_eff, pref_idx=pref_idx, preferred=organs[pref_idx], seed=c["seed"])
 
 
-def make_env(S, P, lev, pressure=0.0, damper_on=True, nexus_state=None):
+def make_env(S, P, lev, pressure=0.0, damper_on=True, nexus_state=None, pin_threshold=False):
     n, s = S
     mean_epi = (s / n / 1e6) if n else Genesis.epi_origin
     rest = n > P["homeostasis"]["rest_load"]
     H = max(0.2, min(1.0, 1 - n / (2.0 * P["homeostasis"]["rest_load"])))
     vt = lev["valuation_threshold"] if lev["valuation_threshold"] is not None else P["salience"]["valuation_threshold"]
     thr = vt + (P["homeostasis"]["rest_bump"] if rest else 0.0)
+    if pin_threshold:   # [inverse copy] Oasis gate pinned at exactly vt (no rest bump, no pressure)
+        thr = vt; damper_on = False
     if damper_on:
         # Real damped feedback: niche pressure (from last month's occupancy delta) raises the
         # admission threshold, the same way launch dampers meter force spikes. Not cosmetic.
@@ -970,11 +982,22 @@
     n_edges = max(1, len(mesh.edges))
     nexus.register("state", dict(n_active=0, levy_pulse=0.0, frust_level=sum(1 for e in mesh.edges if not e.locked) / n_edges,
                                  pressure=0.0, principles=principles_on, genesis_closed=True))
-    frust_series = []; levy_pulses = []; pressure_series = []
+    frust_series = []; levy_pulses = []; pressure_series = []; thr_series = []
+    # [inverse copy] optional static weave (recolour niche nodes) and the closed-loop reconciler
+    if native.get("static_weave"):
+        import inverse_loop as _IL
+        _IL.apply_static_weave(mesh, meta, str(native["static_weave"]))
+    rc = None
+    if native.get("closed_loop", False):
+        import inverse_loop as _IL
+        rc = _IL.DeltaReconciler(mesh, meta, parts, P, native)
+        native["_reconciler"] = rc
     for m in range(1, P["months"] + 1):
         L = lever_at(base_lev, lev, m)
         env = make_env(S, P, L, pressure=pressure, damper_on=damper_on,
-                       nexus_state=(nexus.registry["state"] if integrated else None))
+                       nexus_state=(nexus.registry["state"] if integrated else None),
+                       pin_threshold=bool(native.get("pin_threshold", False)))
+        thr_series.append(float(env["thr"]))
         for p in parts: p.step(m, env, cfg, P, L, sd, mesh, meta, native, record)
         # Nexus recombination of the parts (state reduction -> whole)
         tot_n = tot_s = 0
@@ -1002,6 +1025,9 @@
         nexus.metrics["deltas"] += 1
         S = (tot_n, tot_s); nexus.telemeter(m, dict(n_active=S[0], sum_epi_int=S[1]))
         _adapt_niche(mesh, meta, parts, native, len(cfg["organs"]), m, sd)
+        if rc is not None: rc.reconcile(m)   # [inverse copy] real per-timestep delta reconciliation -> node state
+        _mon = native.get("_monitor")
+        if _mon is not None: _mon(m, parts, mesh, meta, cfg, P, L)   # [inverse copy] read-only per-month observer (Phase 3)
         n_unlocked = sum(1 for e in mesh.edges if not e.locked)
         frust_series.append(n_unlocked); levy_pulses.append(pulse); pressure_series.append(pressure)
         if integrated:
@@ -1034,6 +1060,11 @@
                dna_unzipped_overt=sum(sum(p.organ_unzipped_overt.values()) for p in parts),
                wbc_patrolled=sum(p.wbc_patrolled for p in parts), wbc_cleared=sum(p.wbc_cleared for p in parts),
                rbc_passes=sum(p.rbc_passes for p in parts))
+    res.update(open_at_check=sum(p.open_at_check for p in parts), colonization_checks=sum(p.checks for p in parts),
+               thr_min=float(min(thr_series)) if thr_series else float("nan"), thr_max=float(max(thr_series)) if thr_series else float("nan"),
+               closed_loop=bool(rc is not None), static_weave=str(native.get("static_weave") or ""))
+    if rc is not None: res.update(rc.summary())
+    native.pop("_reconciler", None)
     return res
 
 
```
## Diff: oro_mesh.py
```diff
--- /workspace/inverse-backwards-run/source_copy/native_metastasis_original_copy/oro_mesh.py	2026-11-27 23:17:02.337136206 +0000
+++ /workspace/inverse-backwards-run/code/oro_mesh.py	2026-12-03 15:59:00.471759395 +0000
@@ -25,7 +25,7 @@
     Na: int = +1
     Cl: int = -1
     weight: float = math.inf
[label line: identity string replaced by a neutral label; not used in any calculation]
+    root_tag: str = "genesis_origin"  # [inverse copy] neutral label; not used in any calculation
 
 
 @dataclass
```
## Diff: params.json → params_inverse.json
```diff
--- /workspace/inverse-backwards-run/source_copy/native_metastasis_original_copy/params.json	2026-11-27 23:15:33.900303337 +0000
+++ /workspace/inverse-backwards-run/code/params_inverse.json	2026-12-03 16:03:56.638784107 +0000
@@ -1,140 +1,148 @@
 {
-  "_note": "Speculative modeling only; no biological or clinical claims. Cascade rates are carried over from the original oro_cascade calibration. Native mesh, Oasis, damper, repair, tilt and Levy +4 reawakening pulse are documented here.",
-  "months": 120,
-  "levy_weights": {
-    "clear": 1,
-    "detach": 7,
-    "fail": 2,
-    "colonize": 14,
-    "exit": 4,
-    "extract": 4
-  },
-  "cell_init": {
-    "immune_evasion_lo": 0.3,
-    "immune_evasion_span": 0.4
-  },
-  "fit_mix": [
-    0.55,
-    0.45
+ "_note": "Speculative modeling only; no biological or clinical claims. Cascade rates are carried over from the original oro_cascade calibration. Native mesh, Oasis, damper, repair, tilt and Levy +4 reawakening pulse are documented here.",
+ "months": 120,
+ "levy_weights": {
+  "clear": 1,
+  "detach": 7,
+  "fail": 2,
+  "colonize": 14,
+  "exit": 4,
+  "extract": 4,
+  "hold": 8.991
+ },
+ "cell_init": {
+  "immune_evasion_lo": 0.3,
+  "immune_evasion_span": 0.4
+ },
+ "fit_mix": [
+  0.55,
+  0.45
+ ],
+ "shed_rate": 2.0,
+ "circ_clear_p": 0.6,
+ "arrest_p": 0.5,
+ "seed_threshold": 0.15,
+ "dorm_clear_p": 0.01,
+ "exit_p": 0.005,
+ "col_threshold_pref": 0.3,
+ "col_threshold_other": 0.42,
+ "col_accept": 0.65,
+ "dormancy": {
+  "initial_depth": 0.8,
+  "restore_rate": 0.25,
+  "exit_factor": 0.5,
+  "fail_gain": 0.2,
+  "high_cutoff": 0.5
+ },
+ "salience": {
+  "valuation_threshold": 0.65,
+  "weights": [
+   0.3,
+   0.25,
+   0.25,
+   0.2
   ],
-  "shed_rate": 2.0,
-  "circ_clear_p": 0.6,
-  "arrest_p": 0.5,
-  "seed_threshold": 0.15,
-  "dorm_clear_p": 0.01,
-  "exit_p": 0.005,
-  "col_threshold_pref": 0.3,
-  "col_threshold_other": 0.42,
-  "col_accept": 0.65,
-  "dormancy": {
-    "initial_depth": 0.8,
-    "restore_rate": 0.25,
-    "exit_factor": 0.5,
-    "fail_gain": 0.2,
-    "high_cutoff": 0.5
-  },
-  "salience": {
-    "valuation_threshold": 0.65,
-    "weights": [
-      0.3,
-      0.25,
-      0.25,
-      0.2
-    ],
-    "weights_tension": [
-      0.5,
-      0.25,
-      0.1,
-      0.2
-    ],
-    "tension_hi": 0.8
-  },
-  "homeostasis": {
-    "rest_load": 40,
-    "rest_bump": 0.2
-  },
-  "cancers": {
-    "Prostate": {
-      "seed": 17,
-      "organ_permissiveness": {
-        "bone": 0.85,
-        "lung": 0.25,
-        "liver": 0.18,
-        "lymph": 0.3
-      }
-    },
-    "ER+ Breast": {
-      "seed": 42,
-      "organ_permissiveness": {
-        "bone": 0.7,
-        "lung": 0.4,
-        "liver": 0.35,
-        "brain": 0.2
-      }
-    },
-    "Lung": {
-      "seed": 99,
-      "organ_permissiveness": {
-        "lung": 0.6,
-        "bone": 0.45,
-        "liver": 0.4,
-        "brain": 0.5
-      }
-    },
-    "Melanoma": {
-      "seed": 123,
-      "organ_permissiveness": {
-        "lung": 0.55,
-        "skin": 0.5,
-        "liver": 0.4,
-        "brain": 0.45
-      }
-    },
-    "Colorectal": {
-      "seed": 77,
-      "organ_permissiveness": {
-        "liver": 0.75,
-        "lung": 0.4,
-        "bone": 0.25,
-        "peritoneum": 0.35
-      }
-    }
-  },
-  "native": {
-    "hoop_n": 8,
-    "bowl_depth": 0.5,
-    "repair_rate": 0.08,
-    "rebuild_rate": 0.04,
-    "melt_lo": 0.15,
-    "melt_hi": 0.85,
-    "heat_decay": 0.15,
-    "damper_gain": 0.08,
-    "damper_alpha": 0.35,
-    "tilt": 0.0,
-    "torque_phase": 0.0,
-    "hop_from_frustrated": 0.2,
-    "include_loops": true,
-    "adaptive_niche": true,
-    "damped_reconcile": true,
-    "circulation_nodes": 8,
-    "integrated": true,
-    "principles_gate": true,
-    "levy_feedback": true,
-    "levy_gain": 1.0,
-    "light": false,
-    "light_mode": "off",
-    "light_strength": 0.0,
-    "light_timing": "upstream",
-    "extraction": false
-  },
-  "levy_weight_documentation": {
-    "clear": "circulation, dormancy or Oasis-recycle clearance pulse",
-    "detach": "Genesis shed / magnetic detach pulse into circulation",
-    "fail": "failed seeding or failed colonization after a reawakening pulse",
-    "colonize": "successful lock on a lockable niche path (overt colony)",
-    "exit": "DOCUMENTED Levy-weighted reawakening / origami-unfold pulse (+4). Not an undocumented constant.",
-    "extract": "DOCUMENTED directed-transport pulse to the extraction / collection node. Recycles the same Levy +4 weight as the reawakening / origami-unfold exit pulse; not a new invented constant. Counts a successful move, not a clearance or a kill."
-  },
-  "_note_integration": "2026-11-27: conjunctive pipeline on by default (integrated, principles_gate, levy_feedback). Set integrated=false to reproduce the pre-integration native run.",
-  "_note_light": "2026-11-27: optional light-transport extraction node. Off by default so the calibrated conjunctive baseline is unchanged. When light=true, an extraction branch is added to the polarity mesh and Oasis-gated directed moves run on the same monthly loop (Dictator -> Transcriber -> Levy -> damper -> Nexus)."
-}
+  "weights_tension": [
+   0.5,
+   0.25,
+   0.1,
+   0.2
+  ],
+  "tension_hi": 0.8
+ },
+ "homeostasis": {
+  "rest_load": 40,
+  "rest_bump": 0.2
+ },
+ "cancers": {
+  "Prostate": {
+   "seed": 17,
+   "organ_permissiveness": {
+    "bone": 0.85,
+    "lung": 0.25,
+    "liver": 0.18,
+    "lymph": 0.3
+   }
+  },
+  "ER+ Breast": {
+   "seed": 42,
+   "organ_permissiveness": {
+    "bone": 0.7,
+    "lung": 0.4,
+    "liver": 0.35,
+    "brain": 0.2
+   }
+  },
+  "Lung": {
+   "seed": 99,
+   "organ_permissiveness": {
+    "lung": 0.6,
+    "bone": 0.45,
+    "liver": 0.4,
+    "brain": 0.5
+   }
+  },
+  "Melanoma": {
+   "seed": 123,
+   "organ_permissiveness": {
+    "lung": 0.55,
+    "skin": 0.5,
+    "liver": 0.4,
+    "brain": 0.45
+   }
+  },
+  "Colorectal": {
+   "seed": 77,
+   "organ_permissiveness": {
+    "liver": 0.75,
+    "lung": 0.4,
+    "bone": 0.25,
+    "peritoneum": 0.35
+   }
+  }
+ },
+ "native": {
+  "hoop_n": 8,
+  "bowl_depth": 0.5,
+  "repair_rate": 0.08,
+  "rebuild_rate": 0.04,
+  "melt_lo": 0.15,
+  "melt_hi": 0.85,
+  "heat_decay": 0.15,
+  "damper_gain": 0.08,
+  "damper_alpha": 0.35,
+  "tilt": 0.0,
+  "torque_phase": 0.0,
+  "hop_from_frustrated": 0.2,
+  "include_loops": true,
+  "adaptive_niche": true,
+  "damped_reconcile": true,
+  "circulation_nodes": 8,
+  "integrated": true,
+  "principles_gate": true,
+  "levy_feedback": true,
+  "levy_gain": 1.0,
+  "light": false,
+  "light_mode": "off",
+  "light_strength": 0.0,
+  "light_timing": "upstream",
+  "extraction": false,
+  "closed_loop": false,
+  "closed_loop_start": 1,
+  "pin_threshold": false,
+  "static_weave": "",
+  "adapt_or_die": true
+ },
+ "levy_weight_documentation": {
+  "clear": "circulation, dormancy or Oasis-recycle clearance pulse",
+  "detach": "Genesis shed / magnetic detach pulse into circulation",
+  "fail": "failed seeding or failed colonization after a reawakening pulse",
+  "colonize": "successful lock on a lockable niche path (overt colony)",
+  "exit": "DOCUMENTED Levy-weighted reawakening / origami-unfold pulse (+4). Not an undocumented constant.",
+  "extract": "DOCUMENTED directed-transport pulse to the extraction / collection node. Recycles the same Levy +4 weight as the reawakening / origami-unfold exit pulse; not a new invented constant. Counts a successful move, not a clearance or a kill.",
+  "hold": "NEW (inverse copy, schematic): Levy weight of a Dictator 'hold' entry, one per dormant occupant of a niche edge; sets the containment field used by the closed-loop restabilization. Value = exact minimum W*/J x J from weave_solver.py (worst-case occupancy)."
+ },
+ "_note_integration": "2026-11-27: conjunctive pipeline on by default (integrated, principles_gate, levy_feedback). Set integrated=false to reproduce the pre-integration native run.",
+ "_note_light": "2026-11-27: optional light-transport extraction node. Off by default so the calibrated conjunctive baseline is unchanged. When light=true, an extraction branch is added to the polarity mesh and Oasis-gated directed moves run on the same monthly loop (Dictator -> Transcriber -> Levy -> damper -> Nexus).",
+ "_note_inverse": "2026-12-03 inverse copy: new keys only; with closed_loop false and the other new keys at defaults the model is bit-identical to the original."
+}
\ No newline at end of file
```
## Diff: fixsyntax.py (wall copy → this copy)
```diff
--- /workspace/oroboro-metastasis-wall/code/fixsyntax.py	2026-11-28 23:07:00.595647604 +0000
+++ /workspace/inverse-backwards-run/code/fixsyntax.py	2026-12-03 16:03:23.734892461 +0000
@@ -16,7 +16,7 @@
 """
 import re, json, math, os, sys
 HERE = os.path.dirname(os.path.abspath(__file__))
-V4 = os.path.abspath(os.path.join(HERE, "..", "..", "oroboro-multidb-sim-v4", "code"))
+V4 = HERE   # [inverse copy] use the local copy of update_sequence.py (copied unchanged from oroboro-multidb-sim-v4/code)
 if V4 not in sys.path: sys.path.insert(0, V4)
 import update_sequence as US4   # the v4 update-sequence module (read-only use; torch(..., log_path=False) never writes into v4)
 
```
