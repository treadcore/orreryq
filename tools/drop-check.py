#!/usr/bin/env python3
"""drop-check.py [TOOLS] -- what the keeper writes down when a job's ssh ends by itself.

    python3 -I tools/drop-check.py          the tools beside this file
    python3 -I tools/drop-check.py DIR      fleet-queue.py of another folder

14 December 2026: macmini's five dropped jobs said nothing of why. A stand-in for ssh answers here;
no machine is asked anything.
"""
import importlib.util, os, shutil, stat, sys, tempfile, time
here = os.path.dirname(os.path.abspath(__file__))
tools = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else here
d = tempfile.mkdtemp(prefix="drop-check-")
claims = []


def claim(text, ok):
    claims.append(bool(ok))
    print("%s  %s" % ("ok  " if ok else "FAIL", text))


spec = importlib.util.spec_from_file_location("drop_fq", os.path.join(tools, "fleet-queue.py"))
fq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fq)
fake = os.path.join(d, "ssh")


def ssh(master, own):
    """A stand-in ssh: `-O check` answers as `master` says, any other call as `own` says."""
    open(fake, "w").write("#!/bin/sh\ncase \" $* \" in *\" -O check \"*) %s ;; *) %s ;; esac\n" % (master, own))
    os.chmod(fake, os.stat(fake).st_mode | stat.S_IEXEC)
    fq.SSH = [fake] + fq.SSH[1:]
    fq.HEAT_SSH = [fake] + fq.HEAT_SSH[1:]


host = {"name": "mini", "target": "u@mini.invalid"}
has = hasattr(fq, "drop_note")
claim("the keeper has a note to take at a drop", has)
note = fq.drop_note if has else (lambda h: "")
UP, GONE = "echo 'Master running (pid=4242)' >&2; exit 0", "echo 'Control socket connect(/x/cm-1): No such file or directory' >&2; exit 255"
ssh(GONE, "exit 0")
a = note(host)
claim("the shared connection gone and the machine answering: both said, which names the shared connection", "the shared connection was gone" in a and "No such file" in a and "answered a connection of its own" in a)
ssh(UP, "exit 0")
a = note(host)
claim("the shared connection up and the machine answering: said so, with the connection's pid", "the shared connection was up (Master running (pid=4242))" in a and "answered a connection of its own" in a)
ssh(GONE, "echo 'ssh: connect to host mini port 22: Operation timed out' >&2; exit 255")
a = note(host)
claim("the machine gone: its own connection's error is kept", "did not answer a connection of its own (ssh: connect to host mini port 22: Operation timed out)" in a)
ssh(UP, "sleep 30")
t = time.time()
a = note(host)
claim("a machine that hangs does not hold the lane: the note is back within ten seconds", time.time() - t < 10 and "did not answer a connection of its own in 8 s" in a)
src = open(os.path.join(tools, "fleet-queue.py")).read()
claim("the note goes into the job's log and its requeued event", 'out.write("at the drop: %s\\n" % said)' in src and '"at_the_drop": said' in src)
shutil.rmtree(d, ignore_errors=True)
bad = claims.count(False)
print("%d claims, %s" % (len(claims), "all true" if not bad else "%d FALSE" % bad))
sys.exit(1 if bad else 0)
