#!/usr/bin/env python3
"""said-check.py [MULTI] -- what a planner says on a pass that ends well is kept.

    python3 -I tools/plans/said-check.py            the multi.py beside this file
    python3 -I tools/plans/said-check.py MULTI      another

14 December 2026: the planner printed "the line does not replay" at every proof for a day, ended well
each time, and the keeper keeps a pass's words only when it fails. Two made-up planners (shell lines
that print a job list and say things on stderr) are run through multi.py over a scratch queue.
"""
import json, os, shutil, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__))
multi = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(here, "multi.py")
claims = []


def claim(text, ok, more=""):
    claims.append(bool(ok))
    print("%s  %s%s" % ("ok  " if ok else "FAIL", text, "" if ok else "   " + str(more)[:300]))


def queue(first, second):
    q = tempfile.mkdtemp(prefix="said-check-")
    json.dump({"planners": [{"name": "treadcore", "cmd": first}, {"name": "parliament", "cmd": second}]}, open(os.path.join(q, "config.json"), "w"))
    return q


def run(q, *a):
    r = subprocess.run([sys.executable, "-I", multi, q] + list(a), capture_output=True, text=True, timeout=60)
    return r.returncode, r.stdout, r.stderr


def log(q):
    try:
        return open(os.path.join(q, "plan", "planner.log")).read().splitlines()
    except OSError:
        return []


WELL = """sh -c 'echo "to main: the line does not replay on main (git: fatal: already exists)" >&2; echo "[{\\"id\\": \\"w1\\"}, {\\"id\\": \\"w2\\"}]"' --"""
QUIET = """sh -c 'echo "[{\\"id\\": \\"g1\\"}]"' --"""
BROKE = """sh -c 'echo "Traceback: KeyError" >&2; exit 3' --"""

q = queue(WELL, QUIET)
rc, out, err = run(q, "plan", "5")
claim("a pass that ends well gives its jobs as before, the primary's first", rc == 0 and [j["id"] for j in json.loads(out)] == ["w1", "w2", "g1"], (rc, out))
claim("and the primary's words still go to the keeper", "does not replay" in err, err)
lines = log(q)
claim("what the primary said is in plan/planner.log, with its time, verb and planner",
      any("plan treadcore: to main: the line does not replay on main (git: fatal: already exists)" in l and l[:4].isdigit() and l[10] == "T" for l in lines), lines)
claim("the pass leaves a line of its own: its jobs and its seconds", any("plan treadcore: it said the above; 2 job(s) in " in l for l in lines), lines)
claim("a planner that said nothing is on the record as silent", any("plan parliament: it said nothing; 1 job(s) in " in l for l in lines), lines)
rc, out, err = run(q, "said", "2")
claim("`said 2` prints the last two lines kept", rc == 0 and out.splitlines() == lines[-2:], out)
shutil.rmtree(q)

q = queue(WELL, BROKE)
rc, out, err = run(q, "plan", "5")
lines = log(q)
claim("another project's planner failing leaves the primary's jobs, as before", rc == 0 and [j["id"] for j in json.loads(out)] == ["w1", "w2"], (rc, out))
claim("and what it said as it failed is kept, with its exit", any("plan parliament: Traceback: KeyError" in l for l in lines) and any("plan parliament: FAILED (exit 3)" in l for l in lines), lines)
shutil.rmtree(q)

q = queue(BROKE, QUIET)
rc, out, err = run(q, "plan", "5")
lines = log(q)
claim("the primary failing fails the pass with its words, as before", rc == 3 and "KeyError" in err, (rc, err))
claim("and they are kept too", any("plan treadcore: Traceback: KeyError" in l for l in lines) and any("FAILED (exit 3)" in l for l in lines), lines)
shutil.rmtree(q)

q = queue("""sh -c 'echo "flags: 3 over" >&2; echo collected' --""", """sh -c 'echo fine' --""")
rc, out, err = run(q, "chores")
lines = log(q)
claim("the chores' words are kept as well, and their output is as before", rc == 0 and "collected" in out and "parliament: fine" in out and any("chores treadcore: flags: 3 over" in l for l in lines), (rc, out, lines))
claim("a verb that said nothing leaves no line", not any("parliament" in l for l in lines), lines)
shutil.rmtree(q)

# The log is cut to its newer half past two megabytes, on a whole line.
q = queue(WELL, QUIET)
os.makedirs(os.path.join(q, "plan"))
with open(os.path.join(q, "plan", "planner.log"), "w") as f:
    for i in range(30000):
        f.write("2026-12-01T00:00:00  plan treadcore: an old line number %06d, long enough to fill the file up\n" % i)
before = os.path.getsize(os.path.join(q, "plan", "planner.log"))
rc, out, err = run(q, "plan", "5")
lines = log(q)
size = os.path.getsize(os.path.join(q, "plan", "planner.log"))
claim("a log past two megabytes (%.1f MB) is cut to its newer half (%.1f MB)" % (before / 1e6, size / 1e6), before > 2 * 1024 * 1024 and 0.9e6 < size < 1.2e6, (before, size))
claim("on a whole line, the newest kept and this pass's words at the end", lines[0].startswith("2026-12-01T00:00:00  plan treadcore: an old line number") and "029999" in lines[-6] + lines[-5] + lines[-4] and "it said nothing; 1 job(s)" in lines[-1], (lines[0], lines[-4:]))
shutil.rmtree(q)

# A queue whose plan folder cannot be written: the pass goes on.
q = queue(WELL, QUIET)
open(os.path.join(q, "plan"), "w").write("a file where the folder would be")
rc, out, err = run(q, "plan", "5")
claim("a log that cannot be written never fails a pass", rc == 0 and len(json.loads(out)) == 3, (rc, out, err))
rc, out, err = run(q, "said")
claim("and `said` with nothing kept says so", rc == 0 and "nothing kept yet" in out, (rc, out))
shutil.rmtree(q)

bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
