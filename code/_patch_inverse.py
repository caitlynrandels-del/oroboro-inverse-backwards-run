"""One-off patcher: applies the documented inverse-copy changes to oro_native_inverse.py (a copy). Asserts each anchor exists once."""
import re
p = "oro_native_inverse.py"; s = open(p).read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, old[:80]); s = s.replace(old, new)

# (1) arrival hook: restabilize right after cells are seated on a niche edge
rep("""                                self._seat_on_niche(good, og, mesh, meta, native, seed, m)
""", """                                self._seat_on_niche(good, og, mesh, meta, native, seed, m)
                                _rc = native.get("_reconciler")
                                if _rc is not None: _rc.restabilize(set(int(x) for x in og), "arrival", m)   # [inverse copy] instant restabilization
""")
# (2) dna re-anneal reseat hook (bio toggle, off by default)
rep("""                    self._reseat_lockable(ra, self.organ[ra].astype(int), mesh, meta, native)
                    self.dna_reannealed += int((~self.frust[ra]).sum())
""", """                    self._reseat_lockable(ra, self.organ[ra].astype(int), mesh, meta, native)
                    _rc = native.get("_reconciler")
                    if _rc is not None: _rc.restabilize(set(int(x) for x in self.organ[ra]), "reanneal", m)   # [inverse copy]
                    self.dna_reannealed += int((~self.frust[ra]).sum())
""")
# (3) hop-from-frustrated reseat hook (happens BEFORE the colonization check in the same month)
rep("""                            self._reseat_lockable(cm[hop], self.organ[cm[hop]].astype(int), mesh, meta, native)
""", """                            self._reseat_lockable(cm[hop], self.organ[cm[hop]].astype(int), mesh, meta, native)
                            _rc = native.get("_reconciler")
                            if _rc is not None: _rc.restabilize(set(int(x) for x in self.organ[cm[hop]]), "hop", m)   # [inverse copy]
""")
# (4) count committed waking cells that reach the colonization check on an OPEN (locked) path = containment breaches
rep("""                    open_path = ~self.frust[cm]
""", """                    open_path = ~self.frust[cm]
                    self.open_at_check += int(open_path.sum()); self.checks += int(len(cm))   # [inverse copy] breach counter
""")
# (5) AdaptOrDie can be switched off for the static-weave family; hook after its reseat
rep("""                        if S_env.get("integrated", False) and S_env.get("principles", True):
                            # AdaptOrDie""", """                        if S_env.get("integrated", False) and S_env.get("principles", True) and native.get("adapt_or_die", True):
                            # AdaptOrDie""")
rep("""                                self._reseat_lockable(ad, self.organ[ad].astype(int), mesh, meta, native)
                                self.fails[ad] = 0; self.adapted += len(ad)
""", """                                self._reseat_lockable(ad, self.organ[ad].astype(int), mesh, meta, native)
                                _rc = native.get("_reconciler")
                                if _rc is not None: _rc.restabilize(set(int(x) for x in self.organ[ad]), "adapt_or_die", m)   # [inverse copy]
                                self.fails[ad] = 0; self.adapted += len(ad)
""")
# (6) counters
rep("""        self.wbc_patrolled = 0; self.wbc_cleared = 0; self.rbc_passes = 0
""", """        self.wbc_patrolled = 0; self.wbc_cleared = 0; self.rbc_passes = 0
        self.open_at_check = 0; self.checks = 0   # [inverse copy] containment-breach counters
""")
# (7) pinned Oasis threshold option
rep("""def make_env(S, P, lev, pressure=0.0, damper_on=True, nexus_state=None):""",
    """def make_env(S, P, lev, pressure=0.0, damper_on=True, nexus_state=None, pin_threshold=False):""")
rep("""    thr = vt + (P["homeostasis"]["rest_bump"] if rest else 0.0)
    if damper_on:""", """    thr = vt + (P["homeostasis"]["rest_bump"] if rest else 0.0)
    if pin_threshold:   # [inverse copy] Oasis gate pinned at exactly vt (no rest bump, no pressure)
        thr = vt; damper_on = False
    if damper_on:""")
rep("""        env = make_env(S, P, L, pressure=pressure, damper_on=damper_on,
                       nexus_state=(nexus.registry["state"] if integrated else None))""",
    """        env = make_env(S, P, L, pressure=pressure, damper_on=damper_on,
                       nexus_state=(nexus.registry["state"] if integrated else None),
                       pin_threshold=bool(native.get("pin_threshold", False)))
        thr_series.append(float(env["thr"]))""")
rep("""    frust_series = []; levy_pulses = []; pressure_series = []
""", """    frust_series = []; levy_pulses = []; pressure_series = []; thr_series = []
    # [inverse copy] optional static weave (recolour niche nodes) and the closed-loop reconciler
    if native.get("static_weave"):
        import inverse_loop as _IL
        _IL.apply_static_weave(mesh, meta, str(native["static_weave"]))
    rc = None
    if native.get("closed_loop", False):
        import inverse_loop as _IL
        rc = _IL.DeltaReconciler(mesh, meta, parts, P, native)
        native["_reconciler"] = rc
""")
# (8) per-month real reconcile() after the native adaptive-niche step
rep("""        _adapt_niche(mesh, meta, parts, native, len(cfg["organs"]), m, sd)
""", """        _adapt_niche(mesh, meta, parts, native, len(cfg["organs"]), m, sd)
        if rc is not None: rc.reconcile(m)   # [inverse copy] real per-timestep delta reconciliation -> node state
""")
# (9) results
rep("""               rbc_passes=sum(p.rbc_passes for p in parts))
    return res""", """               rbc_passes=sum(p.rbc_passes for p in parts))
    res.update(open_at_check=sum(p.open_at_check for p in parts), colonization_checks=sum(p.checks for p in parts),
               thr_min=float(min(thr_series)) if thr_series else float("nan"), thr_max=float(max(thr_series)) if thr_series else float("nan"),
               closed_loop=bool(rc is not None), static_weave=str(native.get("static_weave") or ""))
    if rc is not None: res.update(rc.summary())
    native.pop("_reconciler", None)
    return res""")
open(p, "w").write(s); print("patched")
