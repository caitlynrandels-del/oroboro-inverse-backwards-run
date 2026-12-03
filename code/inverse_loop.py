#!/usr/bin/env python3
"""Closed-loop Delta Reconciliation for the native polarity mesh (inverse copy). Speculative modeling only; no clinical claims.

SCHEMATIC, NEW (clearly labelled): the original native model has (a) a damped delta feedback that only raises next month's
Oasis threshold (oro_native.py run(), lines 986-1001) and (b) reconcile_whole_vs_parts(), a post-hoc accounting check
(line 1147). Neither changes node polarity. This module adds a real reconcile() that changes NODE STATE every month and
instantly after every event that seats a dormant cell on a niche edge (arrival, hop, AdaptOrDie, re-anneal):

  Dictator  -> streams one 'hold' entry per occupied niche edge (n = dormant occupants) to its own Transcriber
  Levy      -> assesses the entries with weight W_hold  => containment field  h_e = W_hold * occ_e
  Mesh      -> exact restabilization of each organ's niche (10 flippable nodes, 1024 charge configurations):
                   E(c) = sum_e J_e * F_e(c)  -  sum_e h_e * F_e(c)
               J_e = native Levy edge weight (PolarityMesh.apply_levy, 0.999); F_e = 1 if edge frustrated (NaCl rule).
               Minimum-energy configuration; ties -> prefer the one that frustrates every occupied edge, then fewest node flips.
               A repaired (forced-lockable) edge that is occupied is un-repaired when h_e > J_e (native 'rebuild' channel).
  Delta     -> occupancy delta (whole == sum of parts), breaches before/after, node flips; logged every month.
The NaCl lock rule, the Genesis anchor and the circulation ring are untouched (ring and Genesis are not flippable).
"""
import numpy as np
import weave_solver as WS

DORM = 1

class _Ledger:
    def __init__(self, W_hold):
        self.W = float(W_hold); self.total = 0.0; self.entries = 0
    def assess(self, entries):
        out = {}
        for e in entries:
            w = self.W * e["n"]; e["weight"] = w; out[e["edge"]] = w; self.total += w; self.entries += 1
        return out

class _Dictator:
    def __init__(self): self.chronicle = []
    def stream(self, m, occ_edges, trigger):
        ents = [dict(text=f"[Dictator t={m:03d}] HOLD edge {ei} x{n} ({trigger})", kind="hold", edge=int(ei), n=int(n), month=m)
                for ei, n in occ_edges]
        self.chronicle.append((m, trigger, len(ents)))
        return ents

def apply_static_weave(mesh, meta, mode):
    """Recolour each organ's niche to a static weave. 'rim' = every hoop (rim) edge frustrated with the least total frustration,
    closest to the native colouring; 'closed' = every occupiable edge frustrated (all niches closed; degenerate reference)."""
    for o in range(len(meta["organs"])):
        flip, loc, occ_ok, land = WS.organ_niche(mesh, meta, o)
        F, ch, native = WS.config_table(mesh, flip, loc)
        tot = F.sum(1)
        if mode == "rim": cols = [loc.index(i) for i in meta["hoop_idx"][o]]
        elif mode == "closed": cols = [loc.index(i) for i in occ_ok]
        else: raise ValueError(mode)
        ok = np.nonzero(F[:, cols].all(1))[0]
        ham = np.array([bin(int(c) ^ int(native)).count("1") for c in ok])
        key = np.lexsort((ok, ham, tot[ok])); c = int(ok[key[0]])
        for k, v in enumerate(flip): mesh.charge[v] = int(ch[c, k])
    mesh.process_polarities()

class DeltaReconciler:
    def __init__(self, mesh, meta, parts, P, native):
        self.mesh, self.meta, self.parts = mesh, meta, parts
        self.W_hold = float(native.get("hold_weight", P["levy_weights"].get("hold", 0.0)))
        self.ledger = _Ledger(self.W_hold); self.dictator = _Dictator()
        self.org = []
        for o in range(len(meta["organs"])):
            flip, loc, occ_ok, land = WS.organ_niche(mesh, meta, o)
            F, ch, _ = WS.config_table(mesh, flip, loc)
            J = np.array([mesh.edges[i].weight for i in loc], dtype=float)
            self.org.append(dict(flip=flip, loc=np.array(loc), F=F.astype(float), Fb=F.astype(bool), ch=ch, J=J,
                                 occ_ok=np.array(occ_ok), bits=np.arange(F.shape[0])))
        self.n_edges = len(mesh.edges)
        self.odd_edge = self._odd_cycle_edges()
        self.calls = 0; self.flips = 0; self.breach_before = 0; self.breach_after = 0; self.rebuilds = 0
        self.inversion_ok = True; self.delta_ok = True; self.prev_occ_total = 0
        self.series = []   # per month: (m, occupied_edges, occupied_frustrated, occupied_on_odd_frustrated, breach_after, flips_cum, n_frustrated)
        self.trigger_counts = {}
        self.start = int(native.get("closed_loop_start", 1))

    _ODD_CACHE = {}
    def _odd_cycle_edges(self):
        key = tuple((e.node_a, e.node_b) for e in self.mesh.edges)
        if key not in DeltaReconciler._ODD_CACHE: DeltaReconciler._ODD_CACHE[key] = self._odd_cycle_edges_compute()
        return DeltaReconciler._ODD_CACHE[key]
    def _odd_cycle_edges_compute(self):
        import networkx as nx
        G = nx.Graph()
        for i, e in enumerate(self.mesh.edges): G.add_edge(e.node_a, e.node_b, idx=i)
        odd = np.zeros(len(self.mesh.edges), dtype=bool)
        # an edge (u,v) lies on an odd cycle iff u and v are joined by an EVEN-length path avoiding the edge;
        # tested on the bipartite double cover of G minus the edge
        for i, e in enumerate(self.mesh.edges):
            if e.organ is None: continue
            H = nx.Graph()
            for j, f in enumerate(self.mesh.edges):
                if j == i: continue
                H.add_edge((f.node_a, 0), (f.node_b, 1)); H.add_edge((f.node_a, 1), (f.node_b, 0))
            odd[i] = H.has_node((e.node_a, 0)) and H.has_node((e.node_b, 0)) and nx.has_path(H, (e.node_a, 0), (e.node_b, 0))
        return odd

    def occupancy(self):
        occ = np.zeros(self.n_edges, dtype=np.int64); per_part = []
        for p in self.parts:
            sel = (p.state == DORM) & (p.edge >= 0)
            c = np.bincount(p.edge[sel].astype(np.int64), minlength=self.n_edges) if sel.any() else np.zeros(self.n_edges, dtype=np.int64)
            per_part.append(c); occ += c
        return occ, per_part

    def _refresh_flags(self):
        locked = np.array([e.locked for e in self.mesh.edges], dtype=bool)
        for p in self.parts:
            sel = (p.edge >= 0) & (p.state == DORM)
            if sel.any():
                ei = p.edge[sel].astype(np.int64)
                p.frust[sel] = (~locked[ei]) | p.skip[sel]
        return locked

    def restabilize(self, organs, trigger, m):
        if m < self.start: return None
        self.calls += 1; self.trigger_counts[trigger] = self.trigger_counts.get(trigger, 0) + 1
        occ, _ = self.occupancy(); changed = False
        for o in sorted(organs):
            R = self.org[o]; loc = R["loc"]; occ_l = occ[loc]
            if occ_l.sum() == 0: continue
            locked_now = np.array([self.mesh.edges[i].locked for i in loc])
            self.breach_before += int(((occ_l > 0) & locked_now).sum())
            ents = self.dictator.stream(m, [(int(loc[j]), int(occ_l[j])) for j in np.nonzero(occ_l)[0]], trigger)
            field = self.ledger.assess(ents)                                   # Levy-weighted containment field per edge
            h = np.array([field.get(int(i), 0.0) for i in loc])
            for j, i in enumerate(loc):                                         # rebuild: occupied repaired edge loses its override
                e = self.mesh.edges[int(i)]
                if e.repaired and occ_l[j] > 0 and h[j] > R["J"][j]:
                    e.repaired = False; self.rebuilds += 1; changed = True
            rep = np.array([self.mesh.edges[int(i)].repaired for i in loc])
            Feff = R["F"] * (~rep)[None, :]
            E = Feff @ R["J"] - Feff @ h
            cur = sum((1 << k) for k, v in enumerate(R["flip"]) if self.mesh.charge[v] == -1)
            tol = 1e-9 * max(1.0, float(np.abs(E).max()))
            cand = np.nonzero(E <= E.min() + tol)[0]
            occ_mask = occ_l > 0
            covers = (Feff[cand][:, occ_mask] > 0).all(1) if occ_mask.any() else np.ones(len(cand), bool)
            ham = np.array([bin(int(c) ^ cur).count("1") for c in cand])
            key = np.lexsort((cand, ham, ~covers)); c = int(cand[key[0]])
            if c != cur:
                for k, v in enumerate(R["flip"]): self.mesh.charge[v] = int(R["ch"][c, k])
                self.flips += bin(c ^ cur).count("1"); changed = True
        if changed: self.mesh.process_polarities()
        locked = self._refresh_flags()
        occ_mask = occ > 0
        self.breach_after += int((occ_mask & locked).sum())
        return locked

    def reconcile(self, m):
        """Monthly real reconcile(): delta (whole == sum of parts), Levy-weighted restabilization of every organ, inversion check."""
        if m < self.start:
            self.series.append((m, 0, 0, 0, 0, self.flips, int(sum(1 for e in self.mesh.edges if not e.locked)))); return
        occ, per_part = self.occupancy()
        if int(occ.sum()) != int(sum(c.sum() for c in per_part)): self.delta_ok = False
        locked = self.restabilize(range(len(self.org)), "monthly", m)
        occ, _ = self.occupancy(); om = occ > 0
        # NaCl inversion symmetry still holds on the restabilized mesh
        if m % 12 == 0 or m == 1:
            if not self.mesh.inversion_holds(): self.inversion_ok = False
        self.series.append((m, int(om.sum()), int((om & ~locked).sum()), int((om & ~locked & self.odd_edge).sum()),
                            int((om & locked).sum()), self.flips, int((~locked).sum())))
        self.prev_occ_total = int(occ.sum())

    def summary(self):
        s = np.array(self.series) if self.series else np.zeros((0, 7))
        return dict(cl_W_hold=self.W_hold, cl_restab_calls=self.calls, cl_node_flips=self.flips, cl_breach_before=self.breach_before,
                    cl_breach_after=self.breach_after, cl_rebuilds=self.rebuilds, cl_hold_levy=self.ledger.total,
                    cl_hold_entries=self.ledger.entries, cl_inversion_ok=bool(self.inversion_ok), cl_delta_ok=bool(self.delta_ok),
                    cl_occupied_edges_end=int(s[-1, 1]) if len(s) else 0,
                    cl_occupied_frustrated_end=int(s[-1, 2]) if len(s) else 0,
                    cl_occupied_odd_frustrated_end=int(s[-1, 3]) if len(s) else 0,
                    cl_occupied_locked_monthmax=int(s[:, 4].max()) if len(s) else 0,
                    cl_n_frustrated_end=int(s[-1, 6]) if len(s) else 0,
                    cl_trigger_counts=dict(self.trigger_counts))
