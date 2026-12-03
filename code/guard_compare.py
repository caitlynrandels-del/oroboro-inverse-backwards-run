#!/usr/bin/env python3
"""Compare originals_sha256_BEFORE.json vs originals_sha256_AFTER.json; write provenance/ORIGINALS_UNCHANGED.md."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); PV = os.path.join(HERE, "..", "provenance")
b = json.load(open(os.path.join(PV, "originals_sha256_BEFORE.json"))); a = json.load(open(os.path.join(PV, "originals_sha256_AFTER.json")))
lines = ["# Originals unchanged: sha256 before / after", "", f"Before: {b['taken']}  ", f"After: {a['taken']}", "",
         "| Folder (original, read-only) | files before | files after | tree sha256 before | tree sha256 after | unchanged |", "|---|---|---|---|---|---|"]
allok = True; diffs = []
for d in b["dirs"]:
    x = b["dirs"][d]; y = a["dirs"].get(d, {})
    ok = x["tree_sha256"] == y.get("tree_sha256"); allok &= ok
    if not ok:
        fx, fy = x["files"], y.get("files", {})
        diffs += [f"{d}/{k}" for k in sorted(set(fx) | set(fy)) if fx.get(k) != fy.get(k)]
    lines.append(f"| `{d}` | {x['n_files']} | {y.get('n_files')} | `{x['tree_sha256'][:16]}…` | `{y.get('tree_sha256','')[:16]}…` | {'yes' if ok else 'NO'} |")
lines += ["", f"**All originals unchanged: {'YES' if allok else 'NO'}**", ""]
if diffs: lines += ["Changed files:", ""] + [f"- `{x}`" for x in diffs]
lines += ["Per-file sha256 lists: `originals_sha256_BEFORE.json`, `originals_sha256_AFTER.json` (same folder). The tree hash is sha256 over the sorted (path, file-sha256) list; `.git` folders are skipped."]
open(os.path.join(PV, "ORIGINALS_UNCHANGED.md"), "w").write("\n".join(lines) + "\n")
print("originals unchanged =", allok)
raise SystemExit(0 if allok else 3)
