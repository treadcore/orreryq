#!/usr/bin/env python3
"""land-check.py [PLANNER] [land-one PLANNER TC PD COMMIT] -- the line replayed on a main that moved by documents.

    python3 -I tools/plans/land-check.py              the planner beside this file
    python3 -I tools/plans/land-check.py PLANNER FLAGS   another planner, and another flags.py

14 December 2026: a plain folder stood where the replay's worktree is made, and a line proved past main
did not go to it. Every repository here is made in a scratch place: a "remote", and a checkout whose
main is a document behind the remote's and whose line is two commits of source ahead.
"""
import importlib.util, json, os, shutil, subprocess, sys, tempfile, time
here = os.path.dirname(os.path.abspath(__file__))


def mod(path):
    spec = importlib.util.spec_from_file_location("land_planner_%d" % os.getpid(), path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def plan_of(m, tc, pd):
    p = m.Plan.__new__(m.Plan)
    p.tc, p.pd, p.cfg, p.state = tc, pd, {}, {}
    return p


if len(sys.argv) > 1 and sys.argv[1] == "land-one":
    # One asker, a process of its own (as each press of To main is).
    _, _, planner, tc, pd, commit = sys.argv
    try:
        print("landed %s" % plan_of(mod(planner), tc, pd).land(commit))
    except SystemExit as e:
        print("stopped: %s" % e)
    sys.exit(0)

planner = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(here, "treadcore.py")
m = mod(planner)
root = tempfile.mkdtemp(prefix="land-check-")
claims = []
ENV = dict(os.environ, GIT_AUTHOR_NAME="check", GIT_AUTHOR_EMAIL="check@example.invalid", GIT_COMMITTER_NAME="check",
           GIT_COMMITTER_EMAIL="check@example.invalid", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
os.environ.update(ENV)


def claim(text, ok):
    claims.append(bool(ok))
    print("%s  %s" % ("ok  " if ok else "FAIL", text))


def git(d, *a):
    r = subprocess.run(["git", "-C", d] + list(a), capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("git %s: %s" % (" ".join(a), r.stderr))
    return r.stdout.strip()


def world(name, line_touches_readme=False):
    """(checkout, plan folder, the line's head): the remote's main is one document commit past the checkout's."""
    w = os.path.join(root, name)
    remote, tc, other = os.path.join(w, "remote.git"), os.path.join(w, "tc"), os.path.join(w, "other")
    os.makedirs(w)
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", remote], check=True)
    subprocess.run(["git", "clone", "-q", remote, tc], check=True, capture_output=True)
    os.makedirs(os.path.join(tc, "source"))
    open(os.path.join(tc, "source", "weights.rs"), "w").write("a = 1\nb = 1\n")
    open(os.path.join(tc, "README.md"), "w").write("one\n")
    open(os.path.join(tc, ".gitignore"), "w").write("build/\n")
    git(tc, "add", "-A")
    git(tc, "commit", "-q", "-m", "base")
    git(tc, "push", "-q", "origin", "HEAD:refs/heads/main")
    # The remote's main moves by a document, from another checkout.
    subprocess.run(["git", "clone", "-q", remote, other], check=True, capture_output=True)
    open(os.path.join(other, "README.md"), "w").write("one\ntwo\n")
    git(other, "commit", "-q", "-am", "a report")
    git(other, "push", "-q", "origin", "HEAD:refs/heads/main")
    # The line: two promotions of source on the old main, never checked out on main's branch.
    git(tc, "checkout", "-q", "--detach")
    open(os.path.join(tc, "source", "weights.rs"), "w").write("a = 2\nb = 1\n")
    git(tc, "commit", "-q", "-am", "promote one")
    open(os.path.join(tc, "source", "weights.rs"), "w").write("a = 2\nb = 3\n")
    if line_touches_readme:
        open(os.path.join(tc, "README.md"), "w").write("the line's own words\n")
    git(tc, "commit", "-q", "-am", "promote two")
    head = git(tc, "rev-parse", "HEAD")
    git(tc, "checkout", "-q", "main")
    pd = os.path.join(tc, "build", "queue", "plan")
    os.makedirs(pd)
    return tc, pd, head, remote


def debris(pd, age_s):
    d = os.path.join(pd, "line-replay", "source")
    os.makedirs(d)
    open(os.path.join(d, "weights.rs"), "w").write("half of a pick\n")
    t = time.time() - age_s
    for x in (os.path.join(d, "weights.rs"), d, os.path.dirname(d)):
        os.utime(x, (t, t))


def left(pd):
    return sorted(x for x in os.listdir(pd) if x.startswith("line-replay"))


def on_main(remote):
    return git(remote, "show", "main:source/weights.rs"), git(remote, "show", "main:README.md")


def land(tc, pd, head):
    try:
        return plan_of(m, tc, pd).land(head), ""
    except SystemExit as e:
        return "", str(e)


# 1. Nothing in the way: the line replays on the moved main and is pushed.
tc, pd, head, remote = world("clean")
got, why = land(tc, pd, head)
claim("main moved by a document: the line's two promotions are replayed on it and pushed", bool(got) and on_main(remote) == ("a = 2\nb = 3", "one\ntwo"))
claim("no folder and no worktree is left behind", left(pd) == [] and len(git(tc, "worktree", "list").splitlines()) == 1)

# 2. The morning of 14 December: a plain folder where the worktree was made, from the evening before.
tc, pd, head, remote = world("debris")
debris(pd, 15 * 3600)
got, why = land(tc, pd, head)
claim("a plain folder left where the worktree was made, hours old: the line still goes to main", bool(got) and on_main(remote) == ("a = 2\nb = 3", "one\ntwo"))
claim("and what was left is cleared", left(pd) == [])

# 3. A folder another asker is using at this moment is not touched, and does not stop this one.
tc, pd, head, remote = world("fresh")
debris(pd, 5)
got, why = land(tc, pd, head)
claim("a folder made seconds ago (another asker's) is left alone, and this asker lands all the same", bool(got) and left(pd) == ["line-replay"] and on_main(remote)[0] == "a = 2\nb = 3")

# 4. Six presses in three seconds, six processes.
tc, pd, head, remote = world("six")
ps = [subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), "land-one", planner, tc, pd, head], stdout=subprocess.PIPE, text=True) for _ in range(6)]
outs = [p.communicate()[0].strip() for p in ps]
landed = [o for o in outs if o.startswith("landed")]
claim("six askers at once: the line is on main (%d landed it; the rest stopped with a reason)" % len(landed),
      len(landed) >= 1 and on_main(remote) == ("a = 2\nb = 3", "one\ntwo") and all(o.startswith("landed") or o.startswith("stopped: ") for o in outs))
claim("and none of the six left a folder or a worktree", left(pd) == [] and len(git(tc, "worktree", "list").splitlines()) == 1)

# 5. A line that truly does not replay: stopped, with git's own word, and the checkout untouched.
tc, pd, head, remote = world("conflict", line_touches_readme=True)
before = (git(tc, "rev-parse", "HEAD"), git(tc, "status", "--porcelain"))
got, why = land(tc, pd, head)
claim("a line that conflicts with main's document is stopped, and the reason carries git's own words", not got and "does not replay" in why and "git:" in why)
claim("main on the remote is as it was, the checkout is untouched, and nothing is left", on_main(remote) == ("a = 1\nb = 1", "one\ntwo")
      and (git(tc, "rev-parse", "HEAD"), git(tc, "status", "--porcelain")) == before and left(pd) == [] and len(git(tc, "worktree", "list").splitlines()) == 1)

# 6. The planner's flag for a proved line that did not go to main, and the sweep's rule for it.
flags_py = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(os.path.dirname(here), "flags.py")
spec = importlib.util.spec_from_file_location("land_flags", flags_py)
fl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fl)
q = os.path.join(root, "queue")
os.makedirs(os.path.join(q, "plan"))
os.makedirs(os.path.join(q, "flags"))
open(os.path.join(q, "events.jsonl"), "w").close()
open(os.path.join(q, "keeper.beat"), "w").close()
json.dump({"hosts": [], "auto": True}, open(os.path.join(q, "config.json"), "w"))
p = m.Plan.__new__(m.Plan)
p.q, p.pd, p.state = q, os.path.join(q, "plan"), {}
src = open(planner).read()
said = 'self.flag("tomain", "the line %s is proved past main' in src and 'key="tomain:line:%s:%s"' in src
claim("where the planner's own landing stops, it raises a flag with the reason, not only a line on stderr", said)
p.flag("tomain", "the line 3055f51 is proved past main (+1.10 +/- 0.20 over 4000 seeds) and did NOT go to main: main moved by documents, and the line does not replay on it",
       key="tomain:line:3055f5194997:main moved by documents")
p.flag("tomain", "the line 3055f51 is proved past main (+1.12 +/- 0.19 over 4400 seeds) and did NOT go to main: main moved by documents, and the line does not replay on it",
       key="tomain:line:3055f5194997:main moved by documents")
made = [json.load(open(os.path.join(q, "flags", f))) for f in os.listdir(os.path.join(q, "flags")) if f.endswith(".json")]
claim("the same head and reason at the next proof is the same flag, not a second", len(made) == 1 and made[0]["kind"] == "tomain")
json.dump({"local_line": {"promotions": ["r0373"], "commit": "3055f51949974cfa09cf0934de7c296b49c06320"}}, open(os.path.join(q, "plan", "state.json"), "w"))
v = fl.judge(made[0], fl.Fleet(q, None), {})
claim("the sweep lets it stand while that head is the line's, and says the planner tries again", not v[0] and "does not replay" in v[2] and "next proof" in v[2])
json.dump({"local_line": {}}, open(os.path.join(q, "plan", "state.json"), "w"))
v = fl.judge(made[0], fl.Fleet(q, None), {})
claim("once the line has gone to main the flag is over", v[0] and "no longer stands" in v[1])

shutil.rmtree(root, ignore_errors=True)
bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
