#!/usr/bin/env python3
"""sha256 manifest of the ORIGINAL folders (read-only). Usage: hash_originals.py OUT.json"""
import os, sys, hashlib, json, datetime
ORIG = ["/workspace/oroboro-research/metastasis_native", "/workspace/oroboro-research/metastasis_native_preintegration_backup",
        "/workspace/oroboro-prevention-sim", "/workspace/oroboro-repos/metastatic-cascade-analysis",
        "/workspace/oroboro-repos/Oroboro/research/metastasis-native", "/workspace/oroboro-launcher",
        "/workspace/oroboro-metastasis-wall/launcher", "/workspace/oroboro-metastasis-wall/code",
        "/workspace/oroboro-multidb-sim-v4", "/workspace/oroboro-multidb-sim-v3", "/workspace/study-writeup"]
out = {}
for d in ORIG:
    files = {}
    for r, ds, fs in os.walk(d):
        ds[:] = sorted(x for x in ds if x != ".git")
        for f in sorted(fs):
            p = os.path.join(r, f)
            if os.path.islink(p) or not os.path.isfile(p): continue
            h = hashlib.sha256()
            with open(p, "rb") as fh:
                for b in iter(lambda: fh.read(1 << 20), b""): h.update(b)
            files[os.path.relpath(p, d)] = h.hexdigest()
    tree = hashlib.sha256("".join(f"{k}\0{v}\n" for k, v in sorted(files.items())).encode()).hexdigest()
    out[d] = dict(n_files=len(files), tree_sha256=tree, files=files)
json.dump(dict(taken=datetime.datetime.now().astimezone().isoformat(timespec="seconds"), dirs=out), open(sys.argv[1], "w"), indent=1)
for d, v in out.items(): print(v["n_files"], v["tree_sha256"][:16], d)
