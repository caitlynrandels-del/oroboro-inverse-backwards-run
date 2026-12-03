#!/usr/bin/env python3
"""Zip the deliverables to /workspace/inverse-backwards-run-results.zip. Large copied source data (the 1.21M raw rows) is not zipped;
the copied code, summaries and this run's outputs are."""
import os, zipfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); OUT = os.path.abspath(os.path.join(ROOT, "..", "inverse-backwards-run-results.zip"))
SKIP_EXT = (".zip",); SKIP_DIRS = ("__pycache__", ".git")
def skip(rel, size):
    if any(s in rel.split(os.sep) for s in SKIP_DIRS): return True
    if rel.startswith(os.path.join("source_copy", "forward_1p21M_prevention_sim_copy", "data", "raw_")) or rel.endswith("COMBINED_all_runs_raw.csv.gz"): return True
    if rel.startswith(os.path.join("source_copy", "metastatic-cascade-analysis_github")) and size > 5_000_000: return True
    return rel.endswith(SKIP_EXT)
n = 0; skipped = []
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for r, ds, fs in os.walk(ROOT):
        ds[:] = [d for d in ds if d not in SKIP_DIRS]
        for f in sorted(fs):
            p = os.path.join(r, f); rel = os.path.relpath(p, ROOT); sz = os.path.getsize(p)
            if skip(rel, sz): skipped.append(rel); continue
            z.write(p, os.path.join("inverse-backwards-run", rel)); n += 1
open(os.path.join(ROOT, "provenance", "zip_skipped_files.txt"), "w").write("\n".join(skipped) + "\n")
print(f"written {OUT}: {n} files, {os.path.getsize(OUT)/1e6:.1f} MB; skipped {len(skipped)} (listed in provenance/zip_skipped_files.txt)")
