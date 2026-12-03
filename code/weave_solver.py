#!/usr/bin/env python3
"""Exact topology solver for the dream-catcher niche of the native polarity mesh (inverse copy).
Speculative modeling only; no clinical claims.

Per organ, the flippable niche nodes are organ, hub and the 8 hoop nodes (10 nodes, 1024 charge configurations).
The circulation ring and Genesis are held fixed (Genesis has infinite weight in the native code).
NaCl rule (oro_mesh.PolarityMesh.process_polarities): an edge is LOCKED if its end charges are opposite (or it is
repaired), otherwise FRUSTRATED. A dormant cell on a frustrated edge cannot colonize (oro_native.py line 412-414).

Outputs:
  * frustration index (minimum number of frustrated edges) and ground states of the local niche;
  * odd-cycle catalogue (simple cycles by length) of the local niche graph;
  * the exact minimum hold weight W*/J for the closed-loop restabilization energy
        E(c) = sum_e J_e F_e(c) - W_hold * sum_e occ_e F_e(c)
    such that, for EVERY possible occupancy pattern of the occupiable edges, every minimum-energy configuration
    frustrates every occupied edge. J_e = 0.999 is the native Levy edge weight (PolarityMesh.apply_levy).
"""
import json, os, sys, itertools
import numpy as np, networkx as nx
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from oro_mesh import build_system_mesh

def organ_niche(mesh, meta, o):
    name = meta["organs"][o]
    flip = [f"organ:{name}", f"hub:{name}"] + list(meta["hoop_nodes"][o])
    fs = set(flip)
    loc = [i for i, e in enumerate(mesh.edges) if (e.node_a in fs or e.node_b in fs)]
    occ_ok = [i for i in meta["niche_edge_idx"][o]]            # organ_hub + spokes + hoops (reseat pool) -> occupiable
    land = list(meta["spoke_idx"][o]) + list(meta["hoop_idx"][o])  # landing pools
    return flip, loc, occ_ok, land

def config_table(mesh, flip, loc):
    """F[c, j] = 1 if local edge loc[j] is frustrated under configuration c (bit k of c -> charge of flip[k] = -1)."""
    n = len(flip); C = 1 << n
    bits = ((np.arange(C)[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int8)
    ch = np.where(bits == 1, -1, 1)                                         # C x n
    idx = {v: k for k, v in enumerate(flip)}
    F = np.zeros((C, len(loc)), dtype=np.int8)
    for j, ei in enumerate(loc):
        e = mesh.edges[ei]
        a = ch[:, idx[e.node_a]] if e.node_a in idx else np.full(C, mesh.charge[e.node_a])
        b = ch[:, idx[e.node_b]] if e.node_b in idx else np.full(C, mesh.charge[e.node_b])
        F[:, j] = (a == b)
    native = sum((1 << k) for k, v in enumerate(flip) if mesh.charge[v] == -1)
    return F, ch, native

def min_hold_weight(F, loc, occ_ok):
    """Exact W*/J over all nonempty occupancy subsets O of occ_ok (occupancy 1 per edge is the worst case)."""
    q = [loc.index(i) for i in occ_ok]; nq = len(q); C = F.shape[0]
    FQ = np.zeros(C, dtype=np.int64)
    for k, j in enumerate(q): FQ |= (F[:, j].astype(np.int64) << k)
    tot = F.sum(1).astype(np.int64)
    O = np.arange(1, 1 << nq, dtype=np.int64)
    # a(O) = min over configs covering O of total frustration
    a = np.full(len(O), 10 ** 9, dtype=np.int64)
    for c in range(C):
        cov = (FQ[c] & O) == O
        a = np.where(cov & (tot[c] < a), tot[c], a)
    assert (a < 10 ** 9).all()
    pc = np.vectorize(lambda x: bin(x).count("1"))
    best = -1.0; wit = None
    # popcount table for 17 bits
    pop = np.array([bin(i).count("1") for i in range(1 << nq)], dtype=np.int64)
    for c in range(C):
        miss = pop[O & ~FQ[c]]                      # |O \ F_c|
        m = miss > 0
        if not m.any(): continue
        r = (a[m] - tot[c]) / miss[m]
        k = int(np.argmax(r))
        if r[k] > best:
            best = float(r[k]); oo = int(O[m][k]); wit = dict(config=int(c), occupied_mask=oo, a=int(a[m][k]), tot_c=int(tot[c]), missed=int(miss[m][k]))
    return best, wit, q

def cycles_catalogue(mesh, flip, loc):
    G = nx.Graph()
    for ei in loc:
        e = mesh.edges[ei]; G.add_edge(e.node_a, e.node_b, idx=ei, kind=e.kind)
    # include the fixed circulation edge between the two attached circ nodes (closes return/approach loops)
    circ_here = [v for v in G.nodes if v.startswith("circ")]
    for e_i, e in enumerate(mesh.edges):
        if e.kind == "circ" and e.node_a in circ_here and e.node_b in circ_here: G.add_edge(e.node_a, e.node_b, idx=e_i, kind="circ")
    cyc = list(nx.simple_cycles(G))
    lens = {}
    for c in cyc: lens[len(c)] = lens.get(len(c), 0) + 1
    tri = [c for c in cyc if len(c) == 3]
    return G, cyc, lens, tri

def analyze(cancer_organs):
    mesh, meta = build_system_mesh(cancer_organs)
    out = dict(organs=cancer_organs, n_nodes=len(mesh.nodes), n_edges=len(mesh.edges),
               n_frustrated_native=sum(1 for e in mesh.edges if not e.locked), per_organ=[])
    for o in range(len(cancer_organs)):
        flip, loc, occ_ok, land = organ_niche(mesh, meta, o)
        F, ch, native = config_table(mesh, flip, loc)
        tot = F.sum(1)
        fi = int(tot.min()); gs = np.nonzero(tot == fi)[0].tolist()
        kinds = [mesh.edges[i].kind for i in loc]
        landj = [loc.index(i) for i in land]; hoopj = [loc.index(i) for i in meta["hoop_idx"][o]]; occj = [loc.index(i) for i in occ_ok]
        rim = np.nonzero(F[:, hoopj].all(1))[0]
        closed = np.nonzero(F[:, occj].all(1))[0]
        allland = np.nonzero(F[:, landj].all(1))[0]
        W, wit, q = min_hold_weight(F, loc, occ_ok)
        Wl, witl, _ = min_hold_weight(F, loc, land)
        G, cyc, lens, tri = cycles_catalogue(mesh, flip, loc)
        tri_frust_native = sum(1 for t in tri if any(F[native, loc.index(G[t[i]][t[(i + 1) % 3]]["idx"])] for i in range(3) if G[t[i]][t[(i + 1) % 3]]["idx"] in loc))
        rec = dict(organ=cancer_organs[o], flippable_nodes=flip,
                   local_edges=[dict(idx=i, a=mesh.edges[i].node_a, b=mesh.edges[i].node_b, kind=mesh.edges[i].kind,
                                     J=mesh.edges[i].weight, frustrated_native=bool(F[native, j])) for j, i in enumerate(loc)],
                   native_config=int(native), native_frustrated=int(tot[native]),
                   native_frustrated_occupiable=int(F[native, occj].sum()),
                   frustration_index=fi, n_ground_states=len(gs),
                   rim_weave_min_frustration=int(tot[rim].min()), rim_weave_n_configs=int(len(rim)),
                   rim_weave_best=[int(c) for c in rim[tot[rim] == tot[rim].min()]],
                   closed_niche_min_frustration=int(tot[closed].min()), closed_niche_n_configs=int(len(closed)),
                   all_landing_frustrated_min=int(tot[allland].min()),
                   W_star_over_J=W, W_star_witness=wit, W_star_over_J_landing_only=Wl,
                   cycle_length_counts={str(k): v for k, v in sorted(lens.items())},
                   n_odd_cycles=sum(v for k, v in lens.items() if k % 2), n_even_cycles=sum(v for k, v in lens.items() if k % 2 == 0),
                   n_triangles=len(tri), triangles_with_a_frustrated_edge_native=tri_frust_native)
        out["per_organ"].append(rec)
    return out, mesh, meta

if __name__ == "__main__":
    P = json.load(open(os.path.join(HERE, "params_native_original.json")))
    res = {}
    for cn, c in P["cancers"].items():
        r, mesh, meta = analyze(list(c["organ_permissiveness"]))
        res[cn] = r
        for po in r["per_organ"]:
            print(cn, po["organ"], "nativeF", po["native_frustrated"], "occF", po["native_frustrated_occupiable"], "FI", po["frustration_index"],
                  "rim", po["rim_weave_min_frustration"], "closed", po["closed_niche_min_frustration"], "W*/J", round(po["W_star_over_J"], 6),
                  "land", round(po["W_star_over_J_landing_only"], 6), "cycles", po["cycle_length_counts"], "odd", po["n_odd_cycles"])
    json.dump(res, open(os.path.join(HERE, "..", "data", "weave_topology.json"), "w"), indent=1)
