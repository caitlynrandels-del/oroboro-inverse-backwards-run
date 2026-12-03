#!/usr/bin/env python3
"""oro job: inverse / backwards constraint-satisfaction run of the native metastasis cascade (new copy).
Run with:  launcher/oro python launcher/jobs/inverse      (oro finds this main.py and runs it with python3)
Stages (ORO_STAGES=comma list; default: preflight,topology,verify,backward,phase3,analyze,charts,docs,guard,zip).
Speculative modeling only; no clinical claims. Never writes outside /workspace/inverse-backwards-run (+ the zip beside it)."""
import os, sys, subprocess, time, json, datetime
JOB = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(JOB, "..", "..", "..")); CODE = os.path.join(ROOT, "code")
LOGS = os.path.join(ROOT, "launcher", "logs"); os.makedirs(LOGS, exist_ok=True)
MAN = os.path.join(LOGS, "inverse_manifest.json"); man = json.load(open(MAN)) if os.path.exists(MAN) else dict(stages=[])
from zoneinfo import ZoneInfo
def now(): return datetime.datetime.now(ZoneInfo("America/Chicago")).strftime("%Y-%m-%d %H:%M:%S %Z")
def say(m): print(f"[oro-job inverse {now()}] {m}", flush=True)
def run(stage, args, cwd=CODE):
    lf = os.path.join(LOGS, f"inverse_{stage}.log"); t0 = time.time(); st = now(); say(f"stage {stage}: python3 {' '.join(args)}")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    with open(lf, "a") as f:
        f.write(f"\n===== {st} python3 {' '.join(args)} (cwd {cwd})\n"); f.flush()
        p = subprocess.Popen(["python3", "-u"] + args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
        for line in p.stdout:
            f.write(line); f.flush()
            if any(t in line for t in ("DONE", "spec ", "PREFLIGHT", "Error", "Traceback", "FAIL", "written", "unchanged", "W*", "verified")): print("    " + line.rstrip(), flush=True)
        rc = p.wait()
    man["stages"].append(dict(stage=stage, cmd=args, rc=rc, start=st, end=now(), seconds=round(time.time() - t0), log=os.path.relpath(lf, ROOT)))
    json.dump(man, open(MAN, "w"), indent=1)
    if rc != 0: say(f"stage {stage} FAILED rc={rc}; see {lf}"); sys.exit(rc)
    say(f"stage {stage} ok ({round(time.time()-t0)} s)")
STAGES = os.environ.get("ORO_STAGES", "preflight,topology,verify,backward,phase3,analyze,charts,docs,guard,zip").split(",")
for s in STAGES:
    if s == "preflight": run("preflight", ["preflight.py"])
    elif s == "topology": run("topology", ["weave_solver.py"]); run("params", ["make_params.py"])
    elif s == "verify": run("verify", ["verify_forward.py", "arms_spec.json5", "spec_ladder.json", "spec_static.json", "spec_param.json", "spec_residual.json", "spec_timing.json", "spec_levy.json"])
    elif s == "backward": run("backward", ["backward_solver.py"])
    elif s == "phase3": run("phase3", ["phase3_monitor.py"])
    elif s == "analyze": run("analyze", ["analyze.py"])
    elif s == "charts": run("charts", ["charts.py"])
    elif s == "docs": run("docs", ["make_docs.py"])
    elif s == "guard": run("guard", [os.path.join(ROOT, "provenance", "hash_originals.py"), os.path.join(ROOT, "provenance", "originals_sha256_AFTER.json")], cwd=ROOT); run("guard_compare", ["guard_compare.py"])
    elif s == "zip": run("zip", ["make_zip.py"])
say("job finished")
