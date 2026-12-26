#!/usr/bin/env python3
"""fleet-queue: the fleet as one computer -- a queue of jobs, a lane a machine,
a keeper that keeps it all running, and two ways to stop.

    tools/fleet-queue.py DIR start           the keeper, in the foreground
    tools/fleet-queue.py DIR ensure          start the keeper in the background
                                             unless it is already running
    tools/fleet-queue.py DIR stop-adding     the queue drains; what runs finishes;
                                             then the results are collected and
                                             the keeper ends
    tools/fleet-queue.py DIR autostart       the console opening: the keeper starts unless a person
                                             stopped it (a stop, a shutdown, a finished drain)
    tools/fleet-queue.py DIR resume-adding
    tools/fleet-queue.py DIR resume          THE QUEUE GOES AGAIN, whatever stopped it: adding is
                                             on, a shutdown's and a stop's switches are off, and
                                             the keeper starts unless it is running
    tools/fleet-queue.py DIR machine NAME pause|finish|stop|resume|remove|add [anyway]|restart [now]
                                             one machine, all its lanes. pause: the job in hand
                                             finishes, nothing new starts. finish: the same, and
                                             when its jobs in hand end it leaves the queue for the
                                             bench by itself (a GPU island keeps its segment).
                                             stop: the job in hand goes back on the queue now,
                                             nothing new starts. resume: it takes work again.
                                             remove: the job in hand goes back on the queue now
                                             and it leaves the queue at once, kept on the bench.
                                             add: from the bench, or from machines.json; refused
                                             for a name that has never answered a probe and does
                                             not answer now (`add anyway` adds it all the same)
    tools/fleet-queue.py DIR assign NAME PROJECT on|off
                                             one machine takes that project's jobs, or does not
    tools/fleet-queue.py DIR project NAME pause|stop|resume
                                             one project, every machine: pause and stop as above
    tools/fleet-queue.py DIR stop-now        stop every running job now, collect
                                             the results there are, end
    tools/fleet-queue.py DIR shutdown-now    SHUT THE FLEET DOWN: add nothing,
                                             start nothing; each machine finishes
                                             the job in hand, its results and its
                                             ledger come back, then it powers off;
                                             a report says who finished what
    tools/fleet-queue.py DIR sync            gather every machine's record now
    tools/fleet-queue.py DIR new KIND [k=v ...]
                                             ask the planner for a run (a census,
                                             parts, switches, spsa, train ...):
                                             DIR/runs/RID.json; the planner turns
                                             it into jobs at its next top-up
    tools/fleet-queue.py DIR runs            the runs asked for, and where each is
    tools/fleet-queue.py DIR cancel RID      a run takes no more jobs; its queued
                                             jobs leave the queue
    tools/fleet-queue.py DIR stop-job ID     one job, and nothing else: queued, it leaves
                                             the queue; running, it is stopped on its
                                             machine at the keeper's next beat, and its
                                             lane goes on to the next job
    tools/fleet-queue.py DIR approve RID     a prepared promotion becomes main
    tools/fleet-queue.py DIR push-check      can this machine push the project's branch?
    tools/fleet-queue.py DIR flags [--all] [--brief]
                                             what needs attention: the flags not yet
                                             acknowledged (--all: every one)
    tools/fleet-queue.py DIR ack ID|all [--by NAME]
                                             mark a flag (or all) acknowledged
    tools/fleet-queue.py DIR now            do it now: sync, then promote the strongest
                                             current candidate (pushed in auto mode), or
                                             re-read the older ones on today's defaults
    tools/fleet-queue.py DIR status [--json]
    tools/fleet-queue.py DIR health         is it running as it should: the keeper, its code,
                                             its planning and syncing, the lanes, the jobs waiting
    tools/fleet-queue.py DIR restart-all     finish all, then reboot: every machine with the restart
                                             rule restarts after its jobs in hand, one away at a time,
                                             the files it alone holds copied here first ("keep"), and
                                             is as it was when it is back; the queue runs throughout
    tools/fleet-queue.py DIR auto-restart on|off
                                             a machine whose update waits for a boot is restarted by
                                             the keeper after its job in hand, one machine at a time
    tools/fleet-queue.py DIR temps [now]     each machine's temperature against its limit, as last
                                             read by the keeper; with now, read here
    tools/fleet-queue.py DIR plan-now        the keeper asks the planner for work at its next beat
    tools/fleet-queue.py DIR restart         the keeper restarts on the code on disk; the jobs
                                             running carry on, handed over to the new keeper
    tools/fleet-queue.py DIR add JOB.json    put a job on the queue by hand

DIR/config.json says who works and who plans:

    {"hosts": [{"name": "calber", "target": "user@192.168.8.181", "caps": ["cpu", "gpu"]},
               {"name": "mac", "target": "-", "caps": ["cpu"], "nice": 19}],
     "planner": "python3 -I /path/to/project/scripts/fleet-plan.py DIR",
     "low_water": 6, "poll_s": 10, "max_failures_in_a_row": 5, "sync_s": 1800}

"keep" names files a machine alone holds, as patterns from its $HOME ("fleet/q/*/island.state"): before
a restart they are copied to DIR/keep/MACHINE/ and compared, and after it read again (save_files).

A host may also say how it powers off for shutdown-now ("poweroff": "doas -n
/sbin/poweroff"); one that does not is left running and the report says so.
The keeper runs `PLANNER sync` every sync_s seconds (and at the end), so
every machine's record is gathered without anyone asking, and `PLANNER
chores` every chores_s (60): the project's housekeeping, what is stale begun
in the background, whether or not a window is open.

The planner is asked when the jobs a CPU lane could take fall under
low_water (the GPU islands' own queue does not count), each plan_s, for
a lane idle with nothing it can start, and replan_after_s (15) after a
job marked "replan" comes back: a chain's step, whose next only the
planner can ask for. A pass holds the keeper's beat; health calls the loop
stuck after heartbeat_s (60, or 6 poll_s) with no beat, unless a planner pass
began since the last beat.

THE HEAT. Each temp_s (120) every machine's temperature is read over a connection
of its own: its hottest CPU sensor, its card (temps.json; a week in plan/temps.jsonl;
`temps` prints them). A machine at its limit -- a host's "hot_c", else what its
sensor calls high and never above 90, else 85; a card's "gpu_hot_c", 85 -- finishes
the job in hand and takes nothing new, its lanes saying "cooling", until it reads
cool_by_c (8) under. A machine whose connection dropped under a job rests
cool_off_s (60) the same way while it is read at once.

CPU lanes idle idle_flag_s (900) with nothing they can start raise a flag
saying why, as far as the keeper can see: a build failed (its first error
line), builds or jobs not done, or nothing queued that fits.

The planner is the project's: `PLANNER plan N` prints a JSON list of up to N
new jobs, and `PLANNER collect` gathers what the finished jobs found. The
queue knows nothing about what a job is for. A job:

    {"id": "w0042", "kind": "weights", "title": "census of w_near at 1.4",
     "needs": "cpu" | "gpu" | "host:NAME",
     "after": ["r0007", ...],          jobs that must be done first
     "after_host": "prep-{host}",      a job that must be done on the host that
                                       takes this one (its build, say)
     "cmd": "bash, run on the host from $HOME",
     "send": [{"src": "a file here", "dst": "a path on the host"}], before the cmd
     "fetch": "a path under $HOME, copied back into DIR/results/ID/",
     "deliver": {"src": "path on the host", "to": "user@store", "dst": "path on the store"},
     "on_done": "a command run here, after, with JOB_ID and RESULT_DIR set",
     "replan": true,                   the planner is asked soon after it comes back
     "priority": "high" | "low",       ahead of the standing work, or after it (the background job)
     "timeout_s": 7200}

Everything is a file a person can read: queue/, running/HOST/, done/, failed/,
stopped/ (a job each, its JSON), logs/ID.log, results/ID/, lanes/HOST.json
(what each lane is doing), events.jsonl, and the switches STOP_ADDING and
STOP_NOW (and SHUTDOWN), flags/ (what needs a person's attention, each
acknowledged or not), keeper.json (the keeper: pid, start, last plan, last and
next sync, the caffeinate holding a Mac awake). A job is claimed by renaming its file, so two lanes never run one
job. A remote job runs in its own process group, its pid kept on the host,
so `stop-now` can stop all of it.
"""
import glob
import re
import hashlib
import json
import os
import shlex
import signal
import subprocess
import sys
import threading
import time
from base64 import b64encode

SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", "-o", "ServerAliveInterval=30"]


def now():
    return time.time()


class Queue:
    def __init__(self, d):
        self.d = os.path.abspath(d)
        for sub in ("queue", "running", "done", "failed", "stopped", "logs", "results", "lanes", "stop-job", "send-back"):
            os.makedirs(os.path.join(self.d, sub), exist_ok=True)
        self.lock = threading.Lock()
        self.flag_lock = threading.Lock()
        # A status's own memory of each folder it read (jobs_in, status()): this thread's, for one call.
        self.memo = threading.local()
        self.restarting = False
        # When the checks after a cut are asked for next (tools/boots.py): soon after a host comes back.
        self.boots_at = None
        # When a chain's step came back (a job with `replan`): the planner is asked then, not at its
        # next pass. The earliest asked, so a burst of returns is one pass (change B).
        self.replan_at = None
        # THE HANDOVER (Paul, 4 November: "build A"). A keeper that restarts itself keeps its jobs:
        # it re-executes in place, its children (the ssh of each running job) are still its children,
        # and the new keeper waits on them and finishes each job as any job finishes. From the moment
        # a handover begins nothing reaps a child (hand_lock), so a job that ends inside it is still
        # there, with its exit code, for the new keeper to read.
        self.hand_lock = threading.Lock()
        self.handing = False
        self.parked = set()
        self.started = {}
        # THE HEAT (take_heat): each machine's last reading, the machines held because one read hot,
        # and until when a machine rests after its connection dropped.
        self.heat = {}
        self.cooling = {}
        self.rest = {}
        self.heat_lock = threading.Lock()
        self.adopt = {}

    # ---- files ---------------------------------------------------------
    def p(self, *a):
        return os.path.join(self.d, *a)

    def config(self):
        with open(self.p("config.json")) as f:
            return json.load(f)

    def event(self, what, **kw):
        line = json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%S"), "event": what, **kw})
        with self.lock, open(self.p("events.jsonl"), "a") as f:
            f.write(line + "\n")

    def jobs_in(self, sub):
        # ONE READ OF EACH FOLDER A STATUS (24 November, docs/navigation-lab-report.md). A status asked
        # for thirteen folders and five were distinct: done/, 75,764 jobs, was opened and parsed three
        # times, 314,978 files in all and 25.7 of its 27.2 s; it ran past the window's timeout, and the
        # window drew every page of the Queue, the Results and the Settings without a queue. Inside
        # status() each folder is read once and handed out as copies; everywhere else -- the keeper,
        # whose lanes move jobs between folders every few seconds -- reads the disk every time.
        memo = getattr(self.memo, "jobs", None)
        if memo is not None:
            if sub not in memo:
                memo[sub] = self._jobs_in(sub)
            return [dict(j) for j in memo[sub]]
        return self._jobs_in(sub)

    def _jobs_in(self, sub):
        out = []
        base = self.p(sub)
        for root, _, files in os.walk(base):
            for fn in sorted(files):
                if fn.endswith(".json"):
                    try:
                        with open(os.path.join(root, fn)) as f:
                            j = json.load(f)
                        j["_file"] = os.path.join(root, fn)
                        out.append(j)
                    except (OSError, ValueError):
                        pass
        return out

    def ids_in(self, sub):
        # THE IDS BY THE FILES' NAMES (4 December). Every add asks known(), and known() parsed every job in
        # done/ (92,332 of them, 96,228 in the five folders: 35 s on the Mac), so a pass's jobs went into the
        # queue one each half minute, the keeper's beat waited on them, and a bench asked at 14:03 was still
        # not queued at 14:06. A job's file is SEQ-ID.json (add() names it so, and every move keeps the name:
        # all 96,228 agreed on 4 December), so the id is read from the name; a name not of that form is
        # opened, as before. Inside status() the memo's copies serve, as jobs_in's do.
        memo = getattr(self.memo, "jobs", None)
        if memo is not None and sub in memo:
            return {j["id"] for j in memo[sub]}
        out = set()
        for root, _, files in os.walk(self.p(sub)):
            for fn in files:
                if not fn.endswith(".json"):
                    continue
                seq, dash, jid = fn[:-5].partition("-")
                if dash and seq.isdigit() and jid:
                    out.add(jid)
                    continue
                try:
                    with open(os.path.join(root, fn)) as f:
                        out.add(json.load(f)["id"])
                except (OSError, ValueError, KeyError, TypeError):
                    pass
        return out

    def known(self):
        return set().union(*(self.ids_in(s) for s in ("queue", "running", "done", "failed", "stopped")))

    def add(self, job):
        if not job.get("id") or any(c in job["id"] for c in "/ ."):
            raise ValueError("a job needs an id of letters, digits, - and _")
        if job["id"] in self.known():
            return False
        # The file name orders the queue: the planner's order, kept. A job
        # marked "priority": "high" (what a person asked for) goes ahead of
        # the standing work: its number is set back a few years. One marked
        # "low" (the background job's) goes after it: set forward as far.
        seq = int(now() * 1000) - {"high": 10 ** 11, "low": -10 ** 11}.get(job.get("priority"), 0)
        tmp = self.p("queue", ".%s.tmp" % job["id"])
        with open(tmp, "w") as f:
            json.dump(job, f, indent=1)
        os.rename(tmp, self.p("queue", "%d-%s.json" % (seq, job["id"])))
        return True

    def flag(self, name):
        return os.path.exists(self.p(name))

    def unpin(self, jid, by):
        """A queued job's needs host:X becomes its "or" need, or cpu: whoever fits takes it -- unless
        no machine but X can run it (stays): that job keeps its pin, and the event says why."""
        for j in self.jobs_in("queue"):
            if j["id"] == jid and j.get("needs", "").startswith("host:"):
                was = j["needs"]
                why = stays(self.config(), j)
                if why:
                    self.event("job kept", job=jid, on=was[5:], why=why, by=by)
                    return False
                j["needs"] = j.pop("or", None) or "cpu"
                j["moved_from"] = was[5:]
                path = j.pop("_file")
                with open(path + ".tmp", "w") as f:
                    json.dump(j, f, indent=1)
                os.replace(path + ".tmp", path)
                self.event("job unpinned", job=jid, was=was, needs=j["needs"], by=by)
                return True
        return False

    def notice(self, kind, text, key=None, progress=False, again=False):
        """Raise a flag: something a person (or the agent working with them)
        should look at. One a key: a key already flagged is not raised again.
        flags/SEQ-KIND.json, until acknowledged (ack). A progress record
        (progress=True: a candidate found, say) is news, not a question: it
        is shown (progress()) and never waits for anyone.
        again=True: a flag the KEEPER closed by itself (its cause went away) does not hold the key;
        the same cause come back is flagged again. A person's acknowledgement holds it for good."""
        d = self.p("flags")
        os.makedirs(d, exist_ok=True)
        key = key or "%s:%s" % (kind, text)
        # LANES THAT LOSE THEIR HOSTS TOGETHER RAISE THEIR FLAGS IN ONE MILLISECOND. A power cut takes
        # calber and calber-cuda (one box, two lanes) and the small switch's machines at the same
        # instant; their lanes time out on the same beat and arrive here at once. Named by the clock
        # alone, two flags were one name: both wrote the same .tmp, the first rename took it, the
        # second raised FileNotFoundError, and that lane's thread died -- calber's CPU lane on 7
        # November and again on 8 November. The beat starts a dead lane again (07:49:28, a minute
        # on), so what was lost was the flag and the minute; a lane that died holding a job would
        # lose more. So the look for the key and the write are one step under a lock (apart, two
        # lanes with one key could both find none), the number steps past any name already taken,
        # and the .tmp is the thread's own.
        with self.flag_lock:
            for f in os.listdir(d):
                try:
                    old = json.load(open(os.path.join(d, f)))
                    if old.get("key") == key and not (again and str((old.get("ack") or {}).get("by", "")).startswith("the keeper")):
                        return False
                except (OSError, ValueError):
                    pass
            seq = int(now() * 1000)
            while os.path.exists(os.path.join(d, "%d-%s.json" % (seq, kind))):
                seq += 1
            fid = "%d-%s" % (seq, kind)
            tmp = os.path.join(d, ".%s.%d-%d.tmp" % (fid, os.getpid(), threading.get_ident()))
            with open(tmp, "w") as f:
                json.dump({"id": fid, "t": time.strftime("%Y-%m-%dT%H:%M:%S"), "kind": kind, "text": text, "key": key, "ack": None,
                           "progress": bool(progress)}, f)
            os.rename(tmp, os.path.join(d, fid + ".json"))
        self.event("flag", kind=kind, text=text)
        return True

    def flags(self, every=False):
        out = []
        for f in sorted(glob.glob(self.p("flags", "*.json"))):
            try:
                j = json.load(open(f))
            except (OSError, ValueError):
                continue
            if every or not (j.get("ack") or j.get("progress")):
                out.append(j)
        return out

    def progress(self):
        """The progress records, oldest first: what the fleet has found."""
        out = []
        for f in sorted(glob.glob(self.p("flags", "*.json"))):
            try:
                j = json.load(open(f))
            except (OSError, ValueError):
                continue
            if j.get("progress"):
                out.append(j)
        return out

    def ack(self, fid, by):
        n = 0
        for f in sorted(glob.glob(self.p("flags", "*.json"))):
            # ONE FLAG THAT CANNOT BE READ DOES NOT STOP THE REST (13 November). A flag written twice over in
            # the cut of 8 November was not JSON, and Acknowledge all died on it with "Extra data: line 1
            # column 193" before it reached any other: 23 flags stood unacknowledged behind one bad file.
            # flags() and progress() had always passed over such a file; this did not.
            try:
                j = json.load(open(f))
            except (OSError, ValueError):
                continue
            if not j.get("ack") and not j.get("progress") and (fid == "all" or j["id"] == fid):
                j["ack"] = {"t": time.strftime("%Y-%m-%dT%H:%M:%S"), "by": by}
                with open(f + ".tmp", "w") as out:
                    json.dump(j, out)
                os.replace(f + ".tmp", f)
                n += 1
                # Acknowledging a stranded job passes it on: the pin to its machine comes off and
                # any lane that fits takes it (Paul, 3 November: "create an acknowledge which
                # passes it on to the queue"). A job that stays with its machine is only
                # acknowledged: it waits for Resume (unpin, stays).
                if j.get("kind") == "stranded" and not by.startswith("the keeper"):
                    self.unpin((j.get("key") or "")[len("stranded:"):], by)
        if n:
            self.event("acknowledged", flag=fid, by=by, count=n)
        return n


# ---- running a job on a host --------------------------------------------------

def remote(target, script, timeout=None, stdin=None, capture=True):
    """Run `script` under bash on the host (or here for "-"), sent as base64 so
    no quoting is read twice, whatever the host's login shell."""
    b = b64encode(script.encode()).decode()
    cmd = ["bash", "-c", script] if target == "-" else SSH + [target, 'exec bash -c "$(echo %s | base64 -d)"' % b]
    # ssh's own failure, 255, three times over half a minute before it is believed: the Copal
    # machines reset a connection now and then (154 "unreachable" and 81 failed jobs in two days
    # on saskatchewan, while it answered every other ssh), and one reset lost a finished read.
    for attempt in range(3):
        r = subprocess.run(cmd, input=stdin, capture_output=capture, text=stdin is None or isinstance(stdin, str),
                           timeout=timeout)
        if r.returncode != 255 or target == "-" or attempt == 2:
            return r
        time.sleep(15)


class Child:
    """A job's process: its Popen, or, adopted across a restart, its pid alone. THE POPEN IS KEPT
    while the job runs: one let go is reaped by subprocess on its own, and its code is lost."""
    def __init__(self, p=None, pid=None):
        self.p, self.pid = p, p.pid if p else pid

    def poll(self):
        """The exit code; None while it runs; "gone" if it is not this process's child."""
        if self.p:
            return self.p.poll()
        try:
            done, status = os.waitpid(self.pid, os.WNOHANG)
        except ChildProcessError:
            return "gone"
        return os.waitstatus_to_exitcode(status) if done else None

    def reap(self):
        if self.p:
            return self.p.wait()
        try:
            return os.waitstatus_to_exitcode(os.waitpid(self.pid, 0)[1])
        except ChildProcessError:
            return "gone"

    def terminate(self):
        try:
            os.kill(self.pid, signal.SIGTERM)
        except OSError:
            pass

    def kill(self):
        try:
            os.kill(self.pid, signal.SIGKILL)
        except OSError:
            pass


CPU_STEPS = (1, 2, 4, 8, 16, 32, 64, 128)


def limiter(host):
    """THE CPU LIMITER (Paul, 5 November: "a CPU limiter where we use 2^n CPUs, so 1, 2, 4, 8 ...
    I don't want it to be stressed"). A host's "cpus" in config.json, a power of two, is the number
    of CPUs its jobs are told the machine has: every job asks `nproc` (or, on a Mac, `sysctl -n
    hw.ncpu`) how many seeds or threads to run at once, so both answer the limit, for the job and
    every shell under it; cargo, rayon and OpenMP are told the same, and THREADS where a job reads it.
    A host's "background", on a Mac, runs the job at the background policy (taskpolicy -b): the
    efficiency cores and the lowest priority, so a person at the machine does not feel it."""
    out = ""
    n = host.get("cpus")
    if n in CPU_STEPS:
        out += ("nproc() { echo %d; }; export -f nproc\n"
                "sysctl() { if [ \"$*\" = \"-n hw.ncpu\" ]; then echo %d; else command sysctl \"$@\"; fi; }; export -f sysctl\n"
                "export CARGO_BUILD_JOBS=%d RAYON_NUM_THREADS=%d OMP_NUM_THREADS=%d THREADS=%d\n") % ((n,) * 6)
    if host.get("background"):
        out += "command -v taskpolicy >/dev/null && taskpolicy -b -p $$ >/dev/null 2>&1\n"
    return out


def run_job(q, host, job, log, t0=None, adopted=None):
    """The job's command, in its own process group on the host, its pid kept
    in ~/.fleet-queue/ID.pid so stop-now can stop the whole group. Its exit code;
    "gone" when an adopted job turns out not to be this process's child."""
    jid = job["id"]
    body = job["cmd"]
    # A host's "wrap" (config.json) runs the job's command through it: Alpine CUDA mode's
    # cuda-run (tools/alpine-cuda.sh), a glibc sandbox with CUDA in it, on a musl machine. Bash
    # there, as here; the process group, the pid file and stop-now as for any job.
    if host.get("wrap"):
        body = "%s bash -c %s" % (host["wrap"], shlex.quote(body))
    t0 = t0 or now()
    deadline = t0 + job.get("timeout_s", 4 * 3600)
    # A host's "nice" (config.json) lowers the whole job, its children too.
    nice = "renice -n %d -p $$ >/dev/null 2>&1\n" % host["nice"] if host.get("nice") else ""
    # ONE COPY OF A JOB ON A MACHINE. A pid file already there is an earlier copy of this job whose
    # connection closed under it (14 November: 276 jobs put back, each first copy left running;
    # columbia at fifteen censuses on eight cores): it is stopped before this one starts.
    wrapper = nice + limiter(host) + (
        "mkdir -p ~/.fleet-queue; cd ~; set -m\n"
        "f=~/.fleet-queue/%s.pid; if [ -f $f ]; then kill -TERM -$(cat $f) 2>/dev/null; sleep 2; kill -KILL -$(cat $f) 2>/dev/null; rm -f $f; fi\n"
        "( %s ) &\n"
        "echo $! > ~/.fleet-queue/%s.pid\n"
        "wait $!; rc=$?; rm -f ~/.fleet-queue/%s.pid; exit $rc\n"
    ) % (jid, body, jid, jid)
    b = b64encode(wrapper.encode()).decode()
    cmd = ["bash", "-c", wrapper] if host["target"] == "-" else SSH + [host["target"], 'exec bash -c "$(echo %s | base64 -d)"' % b]
    with open(log, "a") as out:
        if adopted:
            out.write("-- the keeper restarted at %s; the job ran on (pid %d)\n" % (time.strftime("%H:%M:%S"), adopted))
            out.flush()
            child = Child(pid=adopted)
        else:
            out.write("$ %s\n" % job.get("cmd", "")[:2000])
            out.flush()
            child = Child(p=subprocess.Popen(cmd, stdout=out, stderr=subprocess.STDOUT, start_new_session=True))
        q.procs[jid] = (child, host)
        q.started[jid] = (t0, job["_file"], host["name"])
        try:
            while True:
                with q.hand_lock:
                    if q.handing:
                        # Handed over: this thread ends with the exec, the job runs on.
                        q.parked.add(host["name"])
                        rc = "parked"
                    else:
                        rc = child.poll()
                if rc == "parked":
                    while True:
                        time.sleep(60)
                if rc is not None:
                    return rc
                if now() > deadline:
                    stop_remote(host, jid)
                    child.kill()
                    child.reap()
                    out.write("timed out after %s s\n" % job.get("timeout_s", 4 * 3600))
                    return 124
                time.sleep(1)
        finally:
            q.procs.pop(jid, None)
            q.started.pop(jid, None)


def stop_asked(q, jid):
    """`stop-job ID` asked for this one."""
    return os.path.exists(q.p("stop-job", jid))


def sent_back(q, jid):
    """A machine or a project was stopped: this job runs again, somewhere, later."""
    return os.path.exists(q.p("send-back", jid))


def stop_remote(host, jid):
    script = "f=~/.fleet-queue/%s.pid; [ -f $f ] && kill -TERM -$(cat $f) 2>/dev/null; sleep 2; [ -f $f ] && kill -KILL -$(cat $f) 2>/dev/null; rm -f $f; true" % jid
    try:
        return remote(host["target"], script, timeout=30).returncode == 0
    except (subprocess.TimeoutExpired, OSError):
        return False


def stop_leftovers(q, host):
    """A job put back while its machine could not be told to stop it is written down
    (leftover/LANE--ID); the lane, when the machine answers, stops it before it takes anything."""
    name = host["name"]
    d = q.p("leftover")
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.startswith(name + "--") and stop_remote(host, f[len(name) + 2:]):
            try:
                os.remove(os.path.join(d, f))
            except OSError:
                pass
            q.event("leftover stopped", host=name, job=f[len(name) + 2:])


# ---- the heat ---------------------------------------------------------------------

# Every temperature a Linux box will tell without root: each hwmon sensor with its name and the limit
# it gives itself, and the card's own. A Mac tells nothing without root, and so reads as no sensor.
HEAT_PROBE = ('for h in /sys/class/hwmon/hwmon*; do n=$(cat $h/name 2>/dev/null); for f in $h/temp*_input; do '
              'v=$(cat $f 2>/dev/null) || continue; [ -n "$v" ] && echo "$n $v $(cat ${f%_input}_max 2>/dev/null)"; done; done; '
              'command -v nvidia-smi >/dev/null && nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader,nounits | sed "s/^/gpu /"; '
              # And whether a boot waits (auto_restart): the packages ask for one, a kernel newer than the one
              # running is installed (by version, not by date), or the running kernel's modules are gone.
              'r=$(uname -r); n=$(ls /lib/modules 2>/dev/null | sort -V 2>/dev/null | tail -n1); '
              'if [ -f /var/run/reboot-required ]; then echo "reboot the packages ask for a boot"; '
              'elif [ -n "$n" ] && [ "$n" != "$r" ]; then echo "reboot kernel $n is installed, $r runs"; '
              'elif [ -d /lib/modules ] && [ ! -d "/lib/modules/$r" ]; then echo "reboot the running kernel has no modules left"; fi; true')
HEAT_CPU = ("coretemp", "k10temp", "zenpower", "cpu_thermal")
# A CONNECTION OF ITS OWN, never the shared one the jobs ride (~/.ssh/config's ControlMaster): the
# reading is wanted most just after that one dropped, and must not be one more thing on it.
HEAT_SSH = SSH + ["-o", "ControlMaster=no", "-o", "ControlPath=none"]


def machine_of(host):
    return host.get("lane_of", host["name"])


def drop_note(host):
    """What was true of the connection at the moment a job's ssh ended by itself (exit 255), in words.

    THE DROP SAID NOTHING (14 December). macmini dropped a running job five times in five days, a
    minute and a half to five minutes into it; ssh printed nothing, the machine never sleeps, its
    link showed no error, and the job ran again each time, so there was nothing to read afterward.
    The jobs of a machine ride one shared connection (~/.ssh/config, ControlMaster), and a job's ssh
    ends this way when that one dies; it ends the same way when the machine is gone. Two questions
    tell them apart, asked at once and kept with the job: is the shared connection still up
    (`ssh -O check`), and does the machine answer a connection of its own. Neither may hold the
    lane: eight seconds each at most."""
    out = []
    try:
        r = subprocess.run(SSH[:1] + ["-O", "check", host["target"]], capture_output=True, text=True, timeout=8, stdin=subprocess.DEVNULL)
        word = (r.stderr or r.stdout).strip().splitlines()[-1:] or [""]
        out.append("the shared connection was up (%s)" % word[0][:80] if r.returncode == 0 else "the shared connection was gone (%s)" % (word[0][:120] or "no word"))
    except (OSError, subprocess.TimeoutExpired) as e:
        out.append("the shared connection could not be asked (%s)" % type(e).__name__)
    t = time.time()
    try:
        r = subprocess.run(HEAT_SSH + ["-o", "ConnectTimeout=5", host["target"], "true"], capture_output=True, text=True, timeout=8, stdin=subprocess.DEVNULL)
        if r.returncode == 0:
            out.append("the machine answered a connection of its own in %.1f s" % (time.time() - t))
        else:
            word = r.stderr.strip().splitlines()[-1:] or [""]
            out.append("the machine did not answer a connection of its own (%s)" % (word[0][:120] or "exit %d" % r.returncode))
    except (OSError, subprocess.TimeoutExpired) as e:
        out.append("the machine did not answer a connection of its own in 8 s (%s)" % type(e).__name__)
    return "; ".join(out)


def read_heat(cfg, host):
    """One reading of a machine, degrees C: its hottest CPU sensor and the limit the sensor gives
    itself, its hottest card, its hottest disk. None if it did not answer. `heat_probe`, a host's
    or config.json's, is a command run in the probe's place (a box with a meter of its own; the check)."""
    probe = host.get("heat_probe") or cfg.get("heat_probe") or HEAT_PROBE
    b = b64encode(probe.encode()).decode()
    cmd = ["bash", "-c", probe] if host["target"] == "-" else HEAT_SSH + [host["target"], 'exec bash -c "$(echo %s | base64 -d)"' % b]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=25, stdin=subprocess.DEVNULL)
    except (subprocess.TimeoutExpired, OSError):
        return None
    if r.returncode != 0:
        return None
    cpu, cpu_max, gpu, disk = [], [], [], []
    waits = None
    for line in r.stdout.splitlines():
        w = line.split()
        try:
            if w and w[0] == "reboot":
                waits = line[7:].strip() or "a boot waits"
            elif len(w) >= 2 and w[0] == "gpu":
                gpu.append(float(w[1]))
            elif len(w) >= 2 and w[0] in HEAT_CPU:
                cpu.append(float(w[1]) / 1000)
                if len(w) >= 3 and 40000 <= float(w[2]) <= 110000:
                    cpu_max.append(float(w[2]) / 1000)
            elif len(w) >= 2 and w[0] == "nvme":
                disk.append(float(w[1]) / 1000)
        except ValueError:
            pass
    return {"t": now(), "cpu": max(cpu) if cpu else None, "cpu_max": min(cpu_max) if cpu_max else None,
            "gpu": max(gpu) if gpu else None, "disk": max(disk) if disk else None, "boot_waits": waits}


def heat_limits(cfg, host, r):
    """The limits a reading is held against, written into it."""
    main = next((h for h in cfg["hosts"] if h["name"] == machine_of(host)), host)
    r["cpu_hot"] = main.get("hot_c") or cfg.get("hot_c") or (min(r["cpu_max"], 90) if r.get("cpu_max") else 85)
    r["gpu_hot"] = main.get("gpu_hot_c") or cfg.get("gpu_hot_c", 85)
    return r


def take_heat(q, cfg, host):
    """THE TEMPERATURE MONITOR (Paul, 15 November, the morning after two machines were switched off
    hot: "create a temperature monitor every so often, and if the ssh client drops off ... some sort
    of cool off period (or reduction of new tasks for a moment while measuring the temperature").

    One reading of host's machine, kept (temps.json, plan/temps.jsonl), and the machine's hot spell
    begun or ended by it. HOT is a CPU at its limit -- the host's "hot_c", else config.json's, else
    what the sensor calls high (never above 90), else 85 -- or a card at "gpu_hot_c" (85). A hot
    machine's lanes finish the job in hand and take nothing new (the lane says "cooling") until
    every part reads cool_by_c (8) under its limit: the gap is what keeps a machine at its limit
    from taking a job a reading and dropping it the next."""
    m = machine_of(host)
    r = read_heat(cfg, host)
    if r is None:
        return None
    heat_limits(cfg, host, r)
    by = cfg.get("cool_by_c", 8)
    parts = [(what, r[k], r[k + "_hot"]) for what, k in (("CPU", "cpu"), ("card", "gpu")) if r.get(k) is not None]
    over = ["%s %.0f C, its limit %.0f" % p for p in parts if p[1] >= p[2]]
    with q.heat_lock:
        was = q.cooling.get(m)
        if over and not was:
            q.cooling[m] = {"since": now(), "why": "; ".join(over)}
        elif was and all(v <= hot - by for _, v, hot in parts):
            del q.cooling[m]
        r["cooling"] = m in q.cooling
        q.heat[m] = r
        every = dict(q.heat)
    if over and not was:
        q.event("hot", host=m, why="; ".join(over))
        q.notice("heat", "%s is hot (%s): its lanes finish the job in hand and take nothing new until it reads %d degrees under" % (
            m, "; ".join(over), by), key="heat:%s:%s" % (m, time.strftime("%Y-%m-%d %H")))
    elif was and not r["cooling"]:
        q.event("cooled", host=m, minutes=round((now() - was["since"]) / 60, 1),
                detail=", ".join("%s %.0f C" % (w, v) for w, v, _ in parts))
    try:
        with open(q.p(".temps.json.tmp"), "w") as f:
            json.dump(every, f)
        os.replace(q.p(".temps.json.tmp"), q.p("temps.json"))
        os.makedirs(q.p("plan"), exist_ok=True)
        with q.lock, open(q.p("plan", "temps.jsonl"), "a") as f:
            f.write(json.dumps(dict(r, host=m)) + "\n")
    except OSError:
        pass
    return r


def held(q, cfg, host):
    """Why this lane takes nothing new just now, or None: its machine read hot and has not read cool,
    or its connection dropped and it rests cool_off_s (60) while its temperature is read. A hot spell
    with no reading in ten minutes lapses: a sensor that stopped answering must not hold a lane."""
    m = machine_of(host)
    with q.heat_lock:
        c, r = q.cooling.get(m), q.heat.get(m)
        if c and (r is None or now() - r["t"] > max(600, 3 * cfg.get("temp_s", 120))):
            del q.cooling[m]
            c = None
            lapsed = True
        else:
            lapsed = False
    if lapsed:
        q.event("cooled", host=m, detail="no reading in ten minutes: the hold lapses")
    if c:
        return "hot: " + c["why"]
    if now() < q.rest.get(m, 0):
        return "resting after its connection dropped"
    return None


def send(q, host, job, log):
    """Files from here to the host, before the job runs."""
    for f in job.get("send", []):
        src, dst = os.path.expanduser(f["src"]), f["dst"]
        with open(src, "rb") as data:
            body = data.read()
        r = remote(host["target"], "mkdir -p $(dirname %s) && cat > %s" % (dst, dst), timeout=600, stdin=body)
        with open(log, "a") as out:
            out.write("sent %s -> %s (%d bytes, %s)\n" % (src, dst, len(body), "ok" if r.returncode == 0 else "FAILED"))
        if r.returncode != 0:
            return False
    return True


def fetch(q, host, job, log):
    """A path under the host's $HOME, copied into results/ID/ with tar."""
    rel = job["fetch"]
    dest = q.p("results", job["id"])
    os.makedirs(dest, exist_ok=True)
    src = "tar -C ~ -cf - %s" % shlex.quote(rel)
    # A finished read is the dearest thing on the wire: a reset here cost the whole census.
    for attempt in range(4):
        a = subprocess.Popen(["bash", "-c", src] if host["target"] == "-" else SSH + [host["target"], src], stdout=subprocess.PIPE)
        b = subprocess.run(["tar", "-C", dest, "-xf", "-"], stdin=a.stdout, capture_output=True)
        a.wait()
        ok = a.returncode == 0 and b.returncode == 0
        with open(log, "a") as out:
            out.write("fetched %s -> %s (%s)\n" % (rel, dest, "ok" if ok else "FAILED"))
        if ok or a.returncode != 255:
            return ok
        time.sleep(15)
    return False


def deliver(q, host, job, log):
    """A file from the host to the store, hashed as it passes (read once),
    written as .part, its hash read again on the store, then renamed."""
    d = job["deliver"]
    src, to, dst = d["src"], d["to"], d["dst"]
    h = hashlib.sha256()
    n = 0
    if host["target"] == to:
        r = remote(to, "sha256sum %s | cut -c1-64; mkdir -p $(dirname %s); mv %s %s" % (src, dst, src, dst), timeout=600)
        ok = r.returncode == 0
        with open(log, "a") as out:
            out.write("delivered in place on the store: %s (%s)\n" % (dst, "ok" if ok else "FAILED"))
        return ok
    reader = (subprocess.Popen(["bash", "-c", "cat %s" % src], stdout=subprocess.PIPE) if host["target"] == "-"
              else subprocess.Popen(SSH + [host["target"], "cat %s" % src], stdout=subprocess.PIPE))
    writer = subprocess.Popen(SSH + [to, "mkdir -p $(dirname %s) && cat > %s.part" % (dst, dst)], stdin=subprocess.PIPE)
    while True:
        chunk = reader.stdout.read(1 << 20)
        if not chunk:
            break
        h.update(chunk)
        n += len(chunk)
        writer.stdin.write(chunk)
    writer.stdin.close()
    reader.wait()
    writer.wait()
    there = remote(to, "sha256sum %s.part | cut -c1-64" % dst, timeout=600).stdout.strip()
    ok = reader.returncode == 0 and writer.returncode == 0 and there == h.hexdigest()
    with open(log, "a") as out:
        out.write("delivered %d bytes to %s:%s, sha256 %s %s\n" % (n, to, dst, h.hexdigest()[:16], "ok" if ok else "DIFFERS: %s" % there[:16]))
    if ok:
        remote(to, "mv %s.part %s" % (dst, dst), timeout=60)
        remote(host["target"], "rm -f %s" % src, timeout=60)
    return ok


# ---- a lane -------------------------------------------------------------------

def projects_of(cfg):
    """The projects sharing the queue, in order: {name: {"caps": the lane's capability
    it runs on, "kinds": its jobs' kinds}}. The one without kinds takes every other
    kind. The queue still knows nothing of what a job is for: only whose it is."""
    return cfg.get("projects") or {"jobs": {"caps": "cpu"}}


def project_of(cfg, job):
    ps = projects_of(cfg)
    for name, p in ps.items():
        if job.get("kind") in p.get("kinds", ()):
            return name
    return next((n for n, p in ps.items() if not p.get("kinds")), next(iter(ps)))


def working(cfg, h):
    """A lane's record as it stands now: what it refuses, by machine and by project.
    The record a lane was started with goes stale; this is read at each pick."""
    return dict(h, _cfg=cfg, _refuse=set(h.get("off", ())) | set(cfg.get("paused_projects", ())))


def fits(host, job):
    if host.get("_refuse") and project_of(host["_cfg"], job) in host["_refuse"]:
        return False
    need = job.get("needs", "cpu")
    if need.startswith("host:"):
        return need[5:] == host["name"]
    return need in host.get("caps", ["cpu"])


def builder(host):
    """The name a host's builds are done under. A SECOND LANE ON ONE MACHINE (Paul, 13 November: "yes
    build 1 and 2") is a host entry of its own, the same target, with "build_of" naming the machine's
    first: a census splits its seeds over every core and is as long as its slowest share, so between
    jobs and in each job's tail most of the cores stand idle (saskatchewan, a minute sampled each five
    seconds: 3, 2, 0, 0, 0, 8, 6, 4, 4, 17, 17, 17 census processes on 24 threads). A second lane takes
    its own job into those gaps. It builds nothing: what the first lane built on that machine is its build."""
    return host.get("build_of", host["name"])


def ready(host, job, done):
    """The host could start the job now: it fits, and what it waits for
    (its jobs, and its build on this host) is done."""
    ah = job.get("after_host")
    if ah and ah.format(host=builder(host)) not in done:
        return False
    return fits(host, job) and all(a in done for a in job.get("after", []))


def lane_file(q, name):
    try:
        with open(q.p("lanes", name + ".json")) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def stays(cfg, j):
    """Why a job pinned to its machine (needs host:X) cannot be passed to any other, or "" when it
    can. A job that names where else it may run ("or") can always move: rehome moves it unasked.

    AN ACKNOWLEDGEMENT PASSED ON WHAT COULD ONLY FAIL ELSEWHERE (26 November). The hold paused
    calber-cuda and whitewolf-cuda at the room's ceiling, their island segments were flagged
    stranded, and Acknowledge all at 12:06 unpinned the eight of them to "cpu", which is what the
    flag said it would do. x-whitewolf-cuda-2959 went to saskatchewan-2, which has no nvcc, failed
    its build in 2 s, and the four queued behind it failed with it; x-calber-cuda-4129 failed so on
    macmini, and 4130 behind it. 4128 ran because it fell to calber's own CPU lane, the one machine
    that holds its island. Nothing of either island was lost, but a segment that had fallen to
    another machine with a card would have been worse than a failure: the island there is that
    machine's, so it would have trained that island and been booked as this one's, and the
    segment lock, finding that machine's own segment holding the island, would have stopped
    that segment to take its place. So:

      an island segment (kind crucible) runs only where its island.state is kept;
      a build (kind prepare) is that machine's own, and what waits on it waits on that machine;
      a job pinned to a lane that takes no CPU work (a card's lane, caps cuda) has no "cpu" to
        fall back to: a CPU lane is the one kind of lane that cannot run it.

    Every other pinned job keeps Paul's rule of 3 November: acknowledged, it goes to any CPU lane."""
    if j.get("or"):
        return ""
    host = (j.get("needs") or "")[5:]
    if j.get("kind") == "crucible":
        return "an island segment runs where its island is kept, on %s" % host
    if j.get("kind") == "prepare":
        return "it is %s's own build" % host
    h = next((h for h in cfg.get("hosts", []) if h["name"] == host), None)
    if h is not None and "cpu" not in h.get("caps", ["cpu"]):
        return "%s is a %s lane, and no CPU lane can run its work" % (host, "/".join(h.get("caps") or ["card"]))
    return ""


HOLD_FRESH_S = 1800
# A JOB IS STRANDED AFTER TWO MINUTES, NOT AT ONCE (25 December). Of the 55 flags raised from 22 to 25
# December, 40 were stranded flags the keeper closed itself within seconds: the hold pausing a machine's first
# lane pauses its card's lane with it for the two seconds before it puts that back (carry()), and the hold
# writes its `held` after the pause, at the end of its look. Each raised five flags for boburner's segments.
# A job is flagged once it has waited on a paused or absent machine this long (config "stranded_grace_s");
# its first sight is kept in QUEUE/stranded-seen.json, as `machine X pause` runs this in a process of its own.
STRANDED_GRACE_S = 120


def hold_rests(q, cfg):
    """The lanes the heat hold rests at this moment, by its own record (hearth/hold.json).

    A REST BY THE HOLD IS NOT A STRANDING (Paul, 14 December: "No flag for a hold's rest"). At the
    room's ceiling the hold pauses a card's lane, or has a machine finish its job and switches it
    off, and brings each back when the room cools: calber eight times in the day before. Each rest
    raised a flag for every island segment queued for the lane, five at a time, and each flag said
    Resume or Add the machine -- against the hold, which would rest it again. On the morning of 14
    December ten such flags stood, and nothing in them was a person's to do.
    A lane rests by the hold when the hold is acting and beat within the half hour, and the lane is
    in its `held`, or the lane's machine is in its `offed`. NOT when the hold has tried to wake the
    machine and it did not answer (hearth/power.json: asked on, not ok): then it waits for a
    person -- calber's button, that same morning -- and its jobs are stranded as before."""
    try:
        h = json.load(open(q.p("hearth", "hold.json")))
    except (OSError, ValueError):
        return set()
    if not isinstance(h, dict) or not h.get("auto") or now() - (h.get("beat") or 0) > HOLD_FRESH_S:
        return set()
    try:
        power = json.load(open(q.p("hearth", "power.json")))
    except (OSError, ValueError):
        power = {}
    failed = {m for m, p_ in (power.items() if isinstance(power, dict) else []) if isinstance(p_, dict) and p_.get("what") == "on" and p_.get("ok") is False}
    held, off = set(h.get("held") or []), set(h.get("offed") or []) - failed
    out = set()
    for l in list(cfg.get("hosts", [])) + list(cfg.get("bench", [])):
        name = l.get("name", "")
        m = l.get("lane_of") or (name[:-5] if name.endswith("-cuda") else name)
        if name in held or m in off:
            out.add(name)
    return out


def hold_says(q, cfg):
    """What the heat hold has to do with each machine, for the roster: the lanes it rests
    (hold_rests), the machines it switched off, each machine's mark (`hand`, `never`) and what it
    asks a person to do (hearth/machines.json and hold.json's `hands`, tools/hearth_regulator.py).

    WHOSE REST IT IS, SAID WHERE THE MACHINE IS SHOWN (Paul, 14 December: "Show a hold's rest as the
    hold's"). The roster's word for a lane taking nothing was "paused", whoever paused it, and the
    Fleet page said "takes nothing until Resume": on 26 November whitewolf, rested by the hold since
    the morning, read as a machine a person had set aside, and a Resume pressed against the hold was
    undone at its next look. A machine the hold had switched off read "Removed", with Forget offered
    beside Add."""
    rests = hold_rests(q, cfg)
    try:
        h = json.load(open(q.p("hearth", "hold.json")))
    except (OSError, ValueError):
        h = {}
    try:
        mine = json.load(open(q.p("hearth", "machines.json")))
    except (OSError, ValueError):
        mine = {}
    h = h if isinstance(h, dict) else {}
    fresh = bool(h.get("auto")) and now() - (h.get("beat") or 0) <= HOLD_FRESH_S
    return {"rests": rests, "offed": set(h.get("offed") or []) if fresh else set(),
            "marks": {n: m.get("switch") for n, m in (mine.items() if isinstance(mine, dict) else []) if isinstance(m, dict) and m.get("switch")},
            "asks": {n: a.get("what") for n, a in ((h.get("hands") or {}).items() if fresh else []) if isinstance(a, dict)}}


def rehome(q, cfg):
    """A queued job pinned to a machine (needs host:X) that is paused or no longer in the queue
    waits for nothing that will come. Paul, 3 November: "when a machine is paused or removed the
    queue not started on that item should move to another machine queue." A job that says where
    else it may run ("or": a need, "fast" or "cpu") is rewritten to that and taken by the next
    lane that fits; one that cannot move (a promotion wants the Mac's checkout and its push) is
    flagged once, with the way out. Nothing running is touched: that is the lane's job in hand."""
    active = {h["name"] for h in cfg["hosts"] if not h.get("paused")}
    # And one restarting comes back: its jobs wait for it, unflagged (15 December, ten flags in a minute).
    resting = set(hold_rests(q, cfg)) | {l["name"] for h in cfg["hosts"] if h.get("restarting") and not h["restarting"].get("flagged")
                                         for l in lanes_of(cfg, h["name"])}
    moved = 0
    stranded, rested, own = set(), set(), set()
    grace = cfg.get("stranded_grace_s", STRANDED_GRACE_S)
    seen_p = q.p("stranded-seen.json")
    try:
        seen = json.load(open(seen_p))
    except (OSError, ValueError):
        seen = {}
    seen = seen if isinstance(seen, dict) else {}
    was, t = dict(seen), now()
    for j in q.jobs_in("queue"):
        need = j.get("needs", "cpu")
        if not need.startswith("host:") or need[5:] in active:
            continue
        host = need[5:]
        if j.get("or"):
            j["needs"] = j.pop("or")
            j["moved_from"] = host
            path = j.pop("_file")
            tmp = path + ".tmp"
            with open(tmp, "w") as f:
                json.dump(j, f, indent=1)
            os.replace(tmp, path)
            q.event("job moved", job=j["id"], was=host, needs=j["needs"])
            moved += 1
        elif host in resting:
            rested.add(j["id"])   # it waits out the hold's rest: no flag (hold_rests)
        elif j.get("kind") == "prepare" and any(h["name"] == host for h in cfg["hosts"]):
            # A PAUSED MACHINE'S OWN BUILD WAITS FOR IT, UNFLAGGED (Paul, 16 December: "fix the stranded
            # warning"). prep-xinanjiang-e118b97 was flagged stranded from 08:05 while xinanjiang stood
            # paused by a person: the flag asked for the Resume a person had chosen not to give, and no
            # other machine can build for it (stays). What waits on a build is that machine's own work,
            # so nothing else is held. It runs when the machine is resumed; removed, it is flagged as before.
            own.add(j["id"])
        else:
            stranded.add(j["id"])
            if t - seen.setdefault(j["id"], t) < grace:
                continue
            is_ = "paused" if any(h["name"] == host for h in cfg["hosts"]) else "not in the queue"
            why = stays(cfg, j)
            if why:
                text = "%s waits for %s, which is %s, and no other machine can run it: %s. Resume or Add it on the Queue's Fleet page, or cancel the job" % (
                    j["id"], host, is_, why)
            else:
                text = "%s waits for %s, which is %s: Resume or Add it on the Queue's Fleet page; acknowledge this to let any machine take it; or cancel the job" % (
                    j["id"], host, is_)
            q.notice("stranded", text, key="stranded:" + j["id"], again=True)
    seen = {k: v for k, v in seen.items() if k in stranded}
    if seen != was:
        try:
            tmp = "%s.%d.tmp" % (seen_p, os.getpid())
            with open(tmp, "w") as f:
                json.dump(seen, f)
            os.replace(tmp, seen_p)
        except OSError:
            pass
    # A stranded flag answers itself once the job is no longer stranded (its machine is back, it
    # moved, it ran, or it was cancelled): a flag that outlives its cause is what Paul saw on 3
    # November after Add, Resume and Stop, and it said nothing true any more.
    for f in glob.glob(q.p("flags", "*-stranded.json")):
        try:
            fl = json.load(open(f))
        except (OSError, ValueError):
            continue
        jid = (fl.get("key") or "")[len("stranded:"):]
        if not fl.get("ack") and jid and jid not in stranded:
            q.ack(fl["id"], "the keeper: its machine rests by the heat hold, which brings it back" if jid in rested else
                  "the keeper: a paused machine's own build waits for its Resume" if jid in own else "the keeper: no longer stranded")
    return moved


def starved(q, cfg, idle_s=None):
    """The lanes idle at least idle_s with nothing queued they could start.

    THE QUEUE'S LENGTH IS NOT THE QUESTION. On 28 October it held eleven jobs
    and five CPU lanes sat idle: five were builds for whitewolf, waiting
    behind its six-hour school job, and six were crucible's segments, queued
    ahead for the GPU lanes. Eleven is above the low-water mark, so the
    keeper never asked for more. A lane with nothing it can start is the
    question, whatever else is queued."""
    idle_s = cfg.get("starve_idle_s", 30) if idle_s is None else idle_s
    jobs = q.jobs_in("queue")
    done = q.ids_in("done")
    out = []
    for h in cfg["hosts"]:
        l = lane_file(q, h["name"])
        h = working(cfg, h)
        # A lane for one kind of job (the Mac's, promotions alone) is not hungry: nothing the
        # planner could add would feed it, and asking each minute is how a queue grew to 1,915.
        if not {"cpu", "gpu", "cuda"} & set(h.get("caps", ["cpu"])):
            continue
        if l.get("state") == "idle" and now() - l.get("since", now()) >= idle_s and not any(ready(h, j, done) for j in jobs):
            out.append(h["name"])
    return out


def first_error(q, jid):
    """The first line of a job's last run that says what went wrong: a `fatal:` or `error:` line
    (git, cargo), else the last line it wrote. A log keeps every run of its job, each begun with the
    job's command, which is skipped."""
    try:
        log = open(q.p("logs", jid + ".log"), errors="replace").read()
    except OSError:
        return "no log"
    for j in q.jobs_in("failed"):
        if j["id"] == jid and j.get("cmd"):
            head = "$ %s\n" % j["cmd"][:2000]
            at = log.rfind(head)
            if at >= 0:
                log = log[at + len(head):]
            break
    m = re.search(r"^((?:fatal|error)(?:\[\w+\])?: .*)$", log, re.M)
    if m:
        return m.group(1)[:200]
    said = [l for l in log.splitlines() if l.strip() and not l.startswith("[") and not l.startswith("$ ")]
    return said[-1][:200] if said else "nothing said"


def idle_reason(q, cfg, names, info=None):
    """WHY THESE LANES HAVE NOTHING THEY CAN START, as far as the keeper can see (the lab report of
    4 November, "Fifty-Four Idle Minutes", change D). That night five CPU lanes stood idle 54 minutes
    under a full queue, every job behind a build that had failed with `fatal: invalid reference`,
    and nothing said so until a person looked. In order: a build that failed (with its first error
    line), a build not done, a job waited on not done, nothing queued that fits."""
    jobs = q.jobs_in("queue")
    done, failed = q.ids_in("done"), q.ids_in("failed")
    by = {h["name"]: working(cfg, h) for h in cfg["hosts"]}
    broken, building, waiting, empty = {}, {}, {}, []
    for n in names:
        mine = [j for j in jobs if n in by and fits(by[n], j)]
        if not mine:
            empty.append(n)
            continue
        for j in mine:
            b = j.get("after_host", "").format(host=builder(by[n])) if j.get("after_host") else None
            if b and b in failed:
                broken[n] = b
                break
            if b and b not in done:
                building[n] = b
                break
            pend = [a for a in j.get("after", []) if a not in done]
            if pend:
                waiting[n] = pend[0]
                break
    parts = []
    if broken:
        first = sorted(broken.values())[0]
        parts.append("the build failed on %d machine%s (%s): %s (logs/%s.log)" % (
            len(broken), "" if len(broken) == 1 else "s", ", ".join(sorted(broken)), first_error(q, first), first))
    if building:
        parts.append("waiting on builds not done: %s" % ", ".join("%s (%s)" % (b, n) for n, b in sorted(building.items())))
    if waiting:
        parts.append("waiting on jobs not done: %s" % ", ".join("%s (%s)" % (b, n) for n, b in sorted(waiting.items())))
    if empty:
        info = info or {}
        asked = (info.get("last_plan") or "")[11:16]
        parts.append("nothing queued fits %s (%d queued); the planner was last asked at %s and added %s" % (
            ", ".join(empty), len(jobs), asked or "?", info.get("last_plan_added", "?")))
    return "; ".join(parts)


def idle_lanes(q, cfg, idle_s=None):
    """CPU lanes idle idle_s (idle_flag_s, 900) with nothing they can start, and since when the first
    of them: the CPU lanes are where the planner keeps work, so one idle a quarter hour is a fault."""
    idle_s = cfg.get("idle_flag_s", 900) if idle_s is None else idle_s
    if not idle_s:
        return [], None
    caps = {h["name"]: h.get("caps", ["cpu"]) for h in cfg["hosts"]}
    names = [n for n in starved(q, cfg, idle_s=idle_s) if "cpu" in caps.get(n, [])]
    since = min((lane_file(q, n).get("since", now()) for n in names), default=None)
    return names, since


def cpu_queued(cfg, jobs):
    """The queued jobs a CPU machine could take: what the low water counts (the duty-cycle report's
    change A; Paul, 5 November: "build A"). The GPU islands keep six segments a card queued on purpose;
    counted with the rest they held the queue over low_water for good, so the planner was asked only
    each plan_s, and a CPU machine whose queue ran dry stood about a minute until the starved path
    asked for it: the CPU's last two percent. None when no CPU machine is at work."""
    cpu = [working(cfg, h) for h in cfg["hosts"] if "cpu" in h.get("caps", ["cpu"]) and not h.get("paused")]
    if not cpu:
        return None
    # The background job's pieces are not work the planner keeps up: counted, they would stand in
    # for it, and the lanes would take them while the line's own work waited for a pass.
    return sum(1 for j in jobs if j.get("priority") != "low" and any(fits(h, j) for h in cpu))


def breaker_stop(q):
    """STOP_ADDING is up, and the breaker put it there (it writes "breaker" in it; a person's press leaves
    it empty)."""
    try:
        with open(q.p("STOP_ADDING")) as f:
            return f.read().startswith("breaker")
    except OSError:
        return False


def load_json(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def code_id():
    """This file's identity: what a keeper runs, against what is on disk."""
    try:
        with open(os.path.abspath(__file__), "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()[:12]
    except OSError:
        return None


def lane(q, host, alive):
    name = host["name"]
    os.makedirs(q.p("running", name), exist_ok=True)

    said = {}

    def say(state, job=None, since=None):
        # "since" is when the lane came to this state: an idle lane says
        # idle every three seconds, and an hour of it must read as an hour.
        # An adopted job keeps the time it began.
        jid = job and job["id"]
        if said.get("state") != state or said.get("job") != jid:
            said.update(state=state, job=jid, since=since or now())
        tmp = q.p("lanes", ".%s.tmp" % name)
        with open(tmp, "w") as f:
            json.dump({"host": name, "state": state, "job": jid, "kind": job and job.get("kind"),
                       "title": job and job.get("title"), "since": said["since"]}, f)
        os.rename(tmp, q.p("lanes", name + ".json"))

    # A job the keeper before this one handed over: this lane finishes it before it takes another.
    handed = q.adopt.pop(name, None)
    if handed:
        try:
            j = dict(json.load(open(handed["file"])), _file=handed["file"])
            work(q, host, j, say, adopted=handed)
        except Exception as e:  # the job fails; the lane goes on
            q.event("lane error", host=name, job=handed.get("id"), detail=repr(e)[:300])
            try:
                os.rename(handed["file"], q.p("failed", os.path.basename(handed["file"])))
            except OSError:
                pass
    say("idle")
    while alive.is_set() and not q.flag("STOP_NOW"):
        if q.flag("SHUTDOWN"):
            power_off(q, host, say)
            return
        # A host taken out of config.json leaves: its lane ends after the job
        # in hand, so a host can be removed while the queue runs.
        cfg = q.config()
        me = next((h for h in cfg["hosts"] if h["name"] == name), None)
        if me is None:
            q.event("lane left", host=name, why="not in config.json")
            say("removed")
            return
        host = working(cfg, me)
        # PAUSED COMES BEFORE REACHABLE. A machine a person has set aside is not a
        # machine that is down: it raises no flag, and it may well be off.
        if me.get("paused"):
            say("paused")
            time.sleep(3)
            continue
        # A host that cannot be reached waits, probed each minute, and takes
        # nothing: a machine that is down must not fail the queue's jobs.
        if not reachable(host):
            q.event("host unreachable", host=name)
            q.notice("host", "%s cannot be reached: its lane waits" % name, key="host:%s:%s" % (name, time.strftime("%Y-%m-%d %H")))
            say("unreachable")
            def waiting():
                r = next((h for h in q.config()["hosts"] if h["name"] == name), None)
                return not q.flag("SHUTDOWN") and r is not None and not r.get("paused")
            while alive.is_set() and not q.flag("STOP_NOW") and waiting() and not reachable(host):
                for _ in range(20):
                    if not alive.is_set() or q.flag("STOP_NOW") or not waiting():
                        break
                    time.sleep(3)
            if alive.is_set() and not q.flag("STOP_NOW") and waiting():
                q.event("host back", host=name)
                # A machine back from dark may be back from a boot: read it soon.
                q.boots_at = q.boots_at or now() + 20
            continue
        stop_leftovers(q, host)
        # A machine that read hot, or whose connection has just dropped, takes nothing new for now.
        if held(q, cfg, host):
            say("cooling")
            time.sleep(3)
            continue
        done, failed = q.ids_in("done"), q.ids_in("failed") | q.ids_in("stopped")
        picked = None
        for j in q.jobs_in("queue"):
            if not fits(host, j):
                continue
            after = j.get("after", [])
            if any(a in failed for a in after):
                # It cannot run: say so, and why.
                try:
                    os.rename(j["_file"], q.p("failed", os.path.basename(j["_file"])))
                    q.event("failed", job=j["id"], why="a job it waited for failed")
                except OSError:
                    pass
                continue
            if ready(host, j, done):
                try:
                    claimed = q.p("running", name, os.path.basename(j["_file"]))
                    os.rename(j["_file"], claimed)
                    j["_file"] = claimed
                    picked = j
                    break
                except OSError:
                    continue  # another lane took it
        if not picked:
            say("idle")
            time.sleep(3)
            continue
        try:
            work(q, host, picked, say)
            if q.flag("SHUTDOWN"):
                power_off(q, host, say)
                return
        except Exception as e:  # the job fails; the lane goes on
            q.event("lane error", host=name, job=picked["id"], detail=repr(e)[:300])
            try:
                os.rename(picked["_file"], q.p("failed", os.path.basename(picked["_file"])))
            except OSError:
                pass
    say("stopped")


def power_off(q, host, say):
    """Shutdown: the host's record comes back (PLANNER sync HOST), then it
    powers off by its own command; the lane ends. What it did is reported."""
    name = host["name"]
    planner = q.config().get("planner")
    if planner and reachable(host):
        say("reporting")
        r = subprocess.run(["bash", "-c", "%s sync %s" % (planner, name)], capture_output=True, text=True, timeout=1800)
        q.event("reported", host=name, detail=(r.stdout or r.stderr)[-300:])
    cmd = host.get("poweroff")
    if not cmd:
        q.event("left running", host=name, why="no poweroff in config.json")
        say("left running")
        return
    if not reachable(host):
        q.event("powered off", host=name, detail="already unreachable")
        say("off")
        return
    # A report may take half an hour. Resume can cancel shutdown during it.
    if not q.flag("SHUTDOWN"):
        q.event("poweroff cancelled", host=name)
        return
    # The connection drops as the machine goes down: ssh's 255 is expected.
    try:
        r = remote(host["target"], "nohup sh -c 'sleep 2; %s' >/dev/null 2>&1 &" % cmd, timeout=60)
        ok = r.returncode in (0, 255)
        detail = (r.stderr or "").strip()[-200:]
    except subprocess.TimeoutExpired:
        ok, detail = True, "the connection hung as it went down"
    time.sleep(10)
    if ok and not reachable(host):
        q.event("powered off", host=name)
        say("off")
    else:
        q.event("poweroff failed", host=name, detail=detail or "it still answers")
        say("poweroff failed")


def reachable(host):
    """ssh answers (always, for this machine)."""
    if host["target"] == "-":
        return True
    try:
        return remote(host["target"], "true", timeout=30).returncode == 0
    except (subprocess.TimeoutExpired, OSError):
        return False


def work(q, host, j, say, adopted=None):
    name = host["name"]
    if True:
        log = q.p("logs", j["id"] + ".log")
        if adopted:
            # Handed over by the keeper before this one: it ran on through the restart.
            t0 = adopted["t0"]
            say("running", j, since=t0)
            q.event("adopted", job=j["id"], host=name, pid=adopted["pid"])
            rc = run_job(q, host, j, log, t0, adopted=adopted["pid"])
            if rc == "gone":
                with open(log, "a") as out:
                    out.write("the keeper restarted and the job's process was not its own to wait on: the job goes back on the queue\n")
                os.rename(j["_file"], q.p("queue", os.path.basename(j["_file"])))
                q.event("requeued", job=j["id"], host=name, why="the keeper restarted and could not take it up")
                return
        else:
            say("running", j)
            q.event("started", job=j["id"], host=name, kind=j.get("kind"))
            t0 = now()
            rc = 1
            if send(q, host, j, log) and not stop_asked(q, j["id"]) and not sent_back(q, j["id"]):
                rc = run_job(q, host, j, log, t0)
        ok = rc == 0
        if ok and j.get("deliver"):
            say("delivering", j)
            ok = deliver(q, host, j, log)
        if ok and j.get("fetch"):
            say("fetching", j)
            ok = fetch(q, host, j, log)
        back = sent_back(q, j["id"])
        if back:
            try:
                os.remove(q.p("send-back", j["id"]))
            except OSError:
                pass
        if (q.flag("STOP_NOW") or stop_asked(q, j["id"])) and not ok:
            dest = "stopped"
        elif back and not ok:
            # Not the job's fault, and not the end of it: stopped/ would read as
            # a failure to whatever waits on it (a crucible island counts three).
            with open(log, "a") as out:
                out.write("stopped by a person setting this machine or project aside: the job goes back on the queue\n")
            os.rename(j["_file"], q.p("queue", os.path.basename(j["_file"])))
            q.event("requeued", job=j["id"], host=name, why="sent back")
            return
        elif q.restarting and not ok:
            # The keeper restarts for new code: what it cut short runs again.
            with open(log, "a") as out:
                out.write("the keeper restarted for new code: the job goes back on the queue\n")
            os.rename(j["_file"], q.p("queue", os.path.basename(j["_file"])))
            q.event("requeued", job=j["id"], host=name, why="the keeper restarted for new code")
            return
        elif not ok and rc == 255 and j.get("ssh_tries", 0) < 3:
            # ssh's own failure: not the job's fault, whether or not the host answers a moment
            # later. It goes back on the queue for any host, its log kept, three times at most.
            # STOPPED WHERE IT RAN, FIRST: the connection closed, the job did not. Put back without
            # this, its first copy ran on beside the second (14 November, docs/orange-queue-lab-report.md).
            said = drop_note(host) if host["target"] != "-" else ""
            stopped = host["target"] == "-" or stop_remote(host, j["id"])
            if not stopped:
                os.makedirs(q.p("leftover"), exist_ok=True)
                open(q.p("leftover", "%s--%s" % (name, j["id"])), "w").close()
            with open(log, "a") as out:
                out.write("ssh failed (255): the job goes back on the queue; its copy on %s %s\n" % (
                    name, "is stopped" if stopped else "could not be stopped yet: the lane stops it when the machine answers"))
                if said:
                    out.write("at the drop: %s\n" % said)
            j2 = {k: v for k, v in j.items() if k != "_file"}
            j2["ssh_tries"] = j.get("ssh_tries", 0) + 1
            with open(j["_file"], "w") as f:
                json.dump(j2, f, indent=1)
            os.rename(j["_file"], q.p("queue", os.path.basename(j["_file"])))
            q.event("requeued", job=j["id"], host=name, why="host unreachable", **({"at_the_drop": said} if said else {}))
            # A COOL-OFF (Paul, 15 November): every lane of this machine takes nothing new for
            # cool_off_s (60) from the drop, and its temperature is read now, over a connection of its
            # own: a machine found hot stays held until it reads cool (take_heat).
            cfg = q.config()
            rest = cfg.get("cool_off_s", 60)
            if rest:
                q.rest[machine_of(host)] = now() + rest
                r = take_heat(q, cfg, host)
                q.event("cool-off", host=name, seconds=rest, detail="no reading" if r is None else ", ".join(
                    "%s %.0f C" % (w, r[k]) for w, k in (("CPU", "cpu"), ("card", "gpu")) if r.get(k) is not None) or "no sensor")
            return
        else:
            dest = "done" if ok else "failed"
        j2 = {k: v for k, v in j.items() if k != "_file"}
        j2.update({"host": name, "rc": rc, "seconds": round(now() - t0, 1), "ended": time.strftime("%Y-%m-%dT%H:%M:%S")})
        with open(j["_file"], "w") as f:
            json.dump(j2, f, indent=1)
        os.rename(j["_file"], q.p(dest, os.path.basename(j["_file"])))
        q.event(dest, job=j["id"], host=name, kind=j.get("kind"), seconds=j2["seconds"])
        if j.get("replan"):
            # A chain's step came back: its next is asked soon, not at the planner's next pass
            # (change B). A few seconds' grace gathers the returns of a burst into one pass.
            at = now() + q.config().get("replan_after_s", 15)
            q.replan_at = at if q.replan_at is None else min(q.replan_at, at)
        try:
            os.remove(q.p("stop-job", j["id"]))
        except OSError:
            pass
        # The breaker: failures in a row, any host, any kind.
        with q.lock:
            q.streak = q.streak + 1 if dest == "failed" else 0
        if dest == "done" and j.get("on_done"):
            env = dict(os.environ, JOB_ID=j["id"], RESULT_DIR=q.p("results", j["id"]))
            with open(log, "a") as out:
                subprocess.run(["bash", "-c", j["on_done"]], env=env, stdout=out, stderr=subprocess.STDOUT)


# ---- the keeper -----------------------------------------------------------------

def last_event_t(q):
    """The time of the last event written, read from the file's end -- passing over the asks that
    start this keeper (autostart, resume), which come after the cut and are not where it began."""
    try:
        with open(q.p("events.jsonl"), "rb") as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 8192))
            lines = f.read().decode("utf-8", "replace").splitlines()
    except OSError:
        return None
    for line in reversed(lines):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("event") not in ("autostart", "resume", "resume adding"):
            return e.get("t")
    return None


def booted_at():
    """When this machine booted, as a keeper.json stamp."""
    try:
        if sys.platform == "darwin":
            m = re.search(r"sec = (\d+)", subprocess.run(["sysctl", "-n", "kern.boottime"], capture_output=True, text=True, timeout=10).stdout)
            t = int(m.group(1)) if m else None
        else:
            t = next(int(l.split()[1]) for l in open("/proc/stat") if l.startswith("btime"))
    except (OSError, subprocess.SubprocessError, StopIteration, ValueError):
        return None
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(t)) if t else None


def keeper(q):
    cfg = q.config()
    # A KEEPER THAT NEVER ENDED LEFT ITS PID BEHIND. Every end the keeper makes (a stop, a drain, a
    # shutdown, an exception) removes keeper.pid in its finally; a power cut, a crash of the Mac or a
    # kill does not. So a keeper.pid naming another process, found by the keeper starting now, is the
    # mark of a cut: where it began (the last event written), when this Mac came back, and when the
    # keeper did, go to cut.json for the After a cut page (tools/boots.py). Its own pid is an exec.
    try:
        before = int(open(q.p("keeper.pid")).read())
    except (OSError, ValueError):
        before = None
    cut = before is not None and before != os.getpid()
    quiet = last_event_t(q) if cut else None
    with open(q.p("keeper.pid"), "w") as f:
        f.write(str(os.getpid()))
    q.procs = {}
    q.streak = 0
    # What the keeper before handed over, if it was this process (exec keeps the pid; a pid
    # from another process could name some other child): each job stays in running/ for its lane.
    try:
        hand = json.load(open(q.p("handover.json")))
        os.remove(q.p("handover.json"))
    except (OSError, ValueError):
        hand = {}
    if hand.get("keeper") == os.getpid():
        q.adopt = {e["host"]: e for e in hand.get("jobs", []) if os.path.exists(e["file"])}
    taken = {e["file"] for e in q.adopt.values()}
    # Jobs a keeper that died left running go back on the queue: their lanes
    # died with it.
    requeued = 0
    for j in q.jobs_in("running"):
        if j["_file"] in taken:
            continue
        os.rename(j["_file"], q.p("queue", os.path.basename(j["_file"])))
        q.event("requeued", job=j["id"], why="the keeper before this one died while it ran")
        requeued += 1
    if cut:
        rec = {"quiet_since": quiet, "keeper_back": time.strftime("%Y-%m-%dT%H:%M:%S"), "requeued": requeued,
               "mac_booted": booted_at(), "source": "keeper"}
        with open(q.p(".cut.json.tmp"), "w") as f:
            json.dump(rec, f, indent=1)
        os.replace(q.p(".cut.json.tmp"), q.p("cut.json"))
        q.event("came back after a cut", quiet_since=quiet, requeued=requeued)
    # Nothing is running now, so nothing is left to send back.
    for jid in os.listdir(q.p("send-back")):
        os.remove(q.p("send-back", jid))
    q.event("keeper started", pid=os.getpid())
    # A Mac running the keeper stays awake exactly while it runs: caffeinate
    # waits on the keeper's pid and ends with it (config "keep_awake": false
    # to leave the Mac to its own settings).
    awake = None
    # A keeper that restarted itself is the same process (exec keeps the
    # pid), so the caffeinate waiting on it still holds: it is kept.
    try:
        inherited = int(os.environ.pop("FLEET_QUEUE_AWAKE", ""))
        os.kill(inherited, 0)
        awake = inherited
    except (ValueError, OSError):
        pass
    if awake is None and sys.platform == "darwin" and cfg.get("keep_awake", True):
        try:
            awake = subprocess.Popen(["caffeinate", "-dimsu", "-w", str(os.getpid())], stdin=subprocess.DEVNULL,
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True).pid
        except OSError:
            awake = None
    life = {"pid": os.getpid(), "started": time.strftime("%Y-%m-%dT%H:%M:%S"), "awake": awake,
            "last_plan": None, "last_plan_added": None, "last_sync": None, "sync_s": cfg.get("sync_s", 1800),
            "last_chores": None, "chores_said": None, "idle": None, "last_boots": None, "boots_said": None,
            # The code it runs: health() sets it against the file on disk.
            "code": code_id(), "file": os.path.abspath(__file__),
            "restart_lose_s": cfg.get("restart_lose_s", 600)}

    # A spell of idle lanes goes on across the keeper's own restart (the same pid): one flag, not two.
    prev = load_json(q.p("keeper.json")) or {}
    if prev.get("pid") == os.getpid() and prev.get("idle"):
        life["idle"] = prev["idle"]

    def tell():
        with open(q.p(".keeper.json.tmp"), "w") as f:
            json.dump(life, f)
        os.replace(q.p(".keeper.json.tmp"), q.p("keeper.json"))
    alive = threading.Event()
    alive.set()
    threads = {}
    planner = cfg.get("planner")
    low = cfg.get("low_water", 2 * len(cfg["hosts"]))
    poll = cfg.get("poll_s", 10)

    def plan(n):
        took_from = now()
        # A PASS HOLDS THE BEAT: the planner runs in this loop, so the beat waits on it, and a pass
        # had come to 53-65 s against health's 60 (8 November: heartbeat BAD at every pass, a stuck
        # loop to anyone reading it, the keeper well). The pass says when it began, for health, and
        # the stamp stays until the next beat (the loop's top), because the beat waits on what follows
        # the pass too: 11:20 that day, a 64 s pass, 10 s adding its five jobs, then the poll's sleep.
        life["planning_since"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        tell()
        r = subprocess.run(["bash", "-c", "%s plan %d" % (planner, n)], capture_output=True, text=True, timeout=PLAN_TIMEOUT_S)
        life["last_plan_s"] = round(now() - took_from, 1)
        if r.returncode != 0:
            q.event("planner failed", detail=(r.stderr or r.stdout)[-400:])
            q.notice("planner", "the planner failed: " + (r.stderr or r.stdout).strip()[-200:])
            return
        life["last_plan"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        added = 0
        for job in json.loads(r.stdout or "[]"):
            if q.add(job):
                added += 1
        life["last_plan_added"] = added
        if added:
            q.event("planned", added=added, seconds=life["last_plan_s"])

    def collect():
        if planner:
            r = subprocess.run(["bash", "-c", "%s collect" % planner], capture_output=True, text=True, timeout=3600)
            q.event("collected", detail=(r.stdout or r.stderr)[-400:])

    syncing = threading.Lock()

    def sync():
        # On its own thread, one at a time: gathering is slow and must not
        # hold the keeper.
        if not planner or not syncing.acquire(blocking=False):
            return
        try:
            r = subprocess.run(["bash", "-c", "%s sync" % planner], capture_output=True, text=True, timeout=3600)
            q.event("synced" if r.returncode == 0 else "sync failed", detail=(r.stdout or r.stderr)[-400:])
            life["last_sync"] = time.strftime("%Y-%m-%dT%H:%M:%S")
            if r.returncode != 0:
                q.notice("sync", "the sync failed: " + (r.stderr or r.stdout).strip()[-200:])
        except subprocess.TimeoutExpired:
            q.event("sync failed", detail="timed out")
        finally:
            syncing.release()

    chore_lock = threading.Lock()

    def chores():
        # THE HOUSEKEEPING IS THE KEEPER'S (the lab report of 4 November, change C). The Results and
        # Analysis pages' documents and the recordings' sweep were begun by the window, so a closed
        # window let the disks fill and opening one began everything at once. The planner's `chores`
        # says what is stale and begins it in the background; this only asks, on its own thread.
        if not planner or not chore_lock.acquire(blocking=False):
            return
        try:
            r = subprocess.run(["bash", "-c", "%s chores" % planner], capture_output=True, text=True, timeout=300)
            life["last_chores"] = time.strftime("%Y-%m-%dT%H:%M:%S")
            life["chores_said"] = (r.stdout or "").strip()[-300:] or None
            if r.returncode != 0:
                said = (r.stderr or r.stdout).strip()
                q.event("chores failed", detail=said[-400:])
                q.notice("chores", "the housekeeping failed: " + (said.splitlines() or ["?"])[-1][-200:])
        except subprocess.TimeoutExpired:
            q.event("chores failed", detail="timed out")
        finally:
            chore_lock.release()

    boots_lock = threading.Lock()
    boots_py = os.path.join(os.path.dirname(os.path.abspath(__file__)), "boots.py")

    def boots():
        # AFTER A CUT THE CHECKS ARE THE KEEPER'S (Paul, 8 November: "The actions we are doing after a
        # power loss, should be done auto, with GUI buttons"). tools/boots.py reads a machine once a
        # boot -- the firmware against the boot before, the islands' saves, the queue's own files --
        # so asking often costs a boot id a machine. Asked at the start, soon after a machine that
        # could not be reached answers, and each boots_s.
        if not os.path.exists(boots_py) or not boots_lock.acquire(blocking=False):
            return
        try:
            r = subprocess.run([sys.executable, "-I", boots_py, q.d, "check"], capture_output=True, text=True, timeout=900)
            life["last_boots"] = time.strftime("%Y-%m-%dT%H:%M:%S")
            life["boots_said"] = (r.stdout or r.stderr or "").strip()[-300:] or None
            if r.returncode != 0:
                q.event("boots failed", detail=(r.stderr or r.stdout)[-400:])
        except subprocess.TimeoutExpired:
            q.event("boots failed", detail="timed out")
        finally:
            boots_lock.release()

    heat_lock = threading.Lock()

    def heat():
        # Each machine once, all at once, each over a connection of its own (take_heat). A machine
        # set aside is read too: it may be aside because it was hot.
        if not heat_lock.acquire(blocking=False):
            return
        try:
            c = q.config()
            seen, ts = set(), []
            for h in c["hosts"]:
                if machine_of(h) not in seen:
                    seen.add(machine_of(h))
                    ts.append(threading.Thread(target=take_heat, args=(q, c, working(c, h)), daemon=True))
            for t in ts:
                t.start()
            for t in ts:
                t.join(40)
            life["last_heat"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        finally:
            heat_lock.release()

    # A week of readings is kept.
    try:
        tf = q.p("plan", "temps.jsonl")
        keep = [l for l in open(tf) if '"t": ' in l and float(l.split('"t": ')[1].split(",")[0].rstrip("}")) > now() - 7 * 86400]
        with open(tf + ".tmp", "w") as f:
            f.writelines(keep)
        os.replace(tf + ".tmp", tf)
    except (OSError, ValueError, IndexError):
        pass
    temp_s = cfg.get("temp_s", 120)
    last_heat = 0.0
    boots_s = cfg.get("boots_s", 600)
    last_boots = 0.0
    chores_s = cfg.get("chores_s", 60)
    last_chores = 0.0
    sync_s = cfg.get("sync_s", 1800)
    last_sync = 0.0
    # A run asked for (DIR/runs/) is planned at once, not at the low-water mark.
    runs_seen = 0.0
    planned_at = 0.0
    plan_s = cfg.get("plan_s", 300)
    # A lane idle with nothing it can start asks for work each starve_s,
    # however long the queue (starved()).
    starve_s = cfg.get("starve_s", 60)
    told_hungry = []
    code_seen = (life["code"], os.stat(__file__).st_mtime if os.path.exists(__file__) else 0)

    def restart(why):
        # THE KEEPER RESTARTS ITSELF ON NEW CODE. A keeper started at 12:28
        # ran 12:28's code until 21:20, and the fix made at 14:29 waited for
        # "its next start" all evening. The process execs itself: the same
        # pid, so keeper.pid and the caffeinate hold.
        #
        # AND IT KEEPS ITS JOBS (4 November). It stopped every running job and
        # ran it again from the start: 132 jobs and 7.7 machine-hours in the
        # week to 4 November. Now no lane takes more work, each finishes what is
        # not its command (a send, a fetch) or parks on its command, and the
        # running jobs are written down, pid and all (handover.json), for the
        # new keeper, whose children they still are. A lane still busy after 90
        # seconds is cut off as before, and its job runs again.
        q.restarting = True
        q.event("keeper restarting", why=why)
        alive.clear()
        with q.hand_lock:
            q.handing = True
        until = now() + 90
        while now() < until:
            with q.hand_lock:
                parked = set(q.parked)
            if all(not t.is_alive() or n in parked for n, t in threads.items()):
                break
            time.sleep(0.5)
        with q.hand_lock:
            jobs = [{"id": jid, "pid": child.pid, "host": name, "file": f, "t0": t0}
                    for jid, (child, host) in q.procs.items() if jid in q.started
                    for t0, f, name in [q.started[jid]]]
        with open(q.p(".handover.json.tmp"), "w") as f:
            json.dump({"keeper": os.getpid(), "at": time.strftime("%Y-%m-%dT%H:%M:%S"), "jobs": jobs}, f)
        os.replace(q.p(".handover.json.tmp"), q.p("handover.json"))
        q.event("handed over", jobs=[j["id"] for j in jobs])
        # restart-check.sh's knob (config "handover_hold_s", 0): the handover held open, so that
        # a job can end inside it and be read from its exit by the new keeper.
        time.sleep(q.config().get("handover_hold_s", 0))
        try:
            os.remove(q.p("RESTART"))
        except OSError:
            pass
        sys.stdout.flush()
        sys.stderr.flush()
        env = dict(os.environ, FLEET_QUEUE_AWAKE=str(awake or ""))
        os.execve(sys.executable, [sys.executable, os.path.abspath(__file__), q.d, "start"], env)

    try:
        while True:
            with open(q.p("keeper.beat"), "w") as f:
                f.write(str(now()))
            life["beat"] = time.strftime("%Y-%m-%dT%H:%M:%S")
            life.pop("planning_since", None)
            life["next_sync"] = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(last_sync + sync_s)) if last_sync and sync_s else None
            tell()
            if q.flag("SHUTDOWN"):
                # Each lane powers its host off after the job in hand; when
                # none is left the keeper reports and ends.
                if not any(t.is_alive() for t in threads.values()) and not q.jobs_in("running"):
                    collect()
                    report = shutdown_report(q)
                    q.event("shut down", detail=report["summary"])
                    q.notice("shutdown", "the fleet shut down: " + report["summary"])
                    break
                time.sleep(poll)
                continue
            if planner and sync_s and now() - last_sync > sync_s:
                last_sync = now()
                threading.Thread(target=sync, daemon=True).start()
            if planner and chores_s and now() - last_chores > chores_s:
                last_chores = now()
                threading.Thread(target=chores, daemon=True).start()
            if temp_s and now() - last_heat > temp_s:
                last_heat = now()
                threading.Thread(target=heat, daemon=True).start()
            if boots_s and (now() - last_boots > boots_s or (q.boots_at is not None and now() >= q.boots_at)):
                last_boots = now()
                q.boots_at = None
                threading.Thread(target=boots, daemon=True).start()
            # A machine finishing leaves once its lanes are empty; then a job pinned to a machine
            # that left or paused moves where it may, or is flagged.
            leave_when_done(q)
            auto_restart(q)
            restart_when_done(q)
            rehome(q, q.config())
            # Keep a lane alive for every host; one that died is started again.
            for h in q.config()["hosts"]:
                t = threads.get(h["name"])
                if t is None or not t.is_alive():
                    if t is not None:
                        q.event("lane restarted", host=h["name"])
                    t = threading.Thread(target=lane, args=(q, h, alive), daemon=True)
                    t.start()
                    threads[h["name"]] = t
            # One job stopped (`stop-job`): its lane sees why, files it under stopped/ and goes
            # on. A job not started yet is its lane's to skip, and one past its command finishes.
            for jid in os.listdir(q.p("stop-job")):
                if jid in q.procs:
                    p, host = q.procs[jid]
                    q.event("stopping job", job=jid, host=host["name"])
                    stop_remote(host, jid)
                    p.terminate()
            for jid in os.listdir(q.p("send-back")):
                if jid in q.procs:
                    p, host = q.procs[jid]
                    q.event("sending job back", job=jid, host=host["name"])
                    stop_remote(host, jid)
                    p.terminate()
            if q.flag("STOP_NOW"):
                q.event("stopping now")
                alive.clear()
                for jid, (p, host) in list(q.procs.items()):
                    stop_remote(host, jid)
                    p.terminate()
                for t in threads.values():
                    t.join(timeout=60)
                # What was running goes to stopped/, its log kept.
                for j in q.jobs_in("running"):
                    os.rename(j["_file"], q.p("stopped", os.path.basename(j["_file"])))
                collect()
                q.event("stopped")
                break
            # THE BREAKER. A job that fails at once empties the queue as fast
            # as the planner fills it; after this many failures in a row the
            # keeper stops adding and says so (converge stops after three).
            limit = cfg.get("max_failures_in_a_row", 5)
            # THE BREAKER RESETS ITSELF, ONCE (Paul, 4 November: "what step of a human is required.
            # automate this please"). Its stop is marked as the breaker's, so a person's Stop adding is
            # never lifted by it. After breaker_resume_min (30) the queue adds again; a breaker that trips
            # again within two hours of resetting itself stays off, since then the cause is real and a
            # person reads logs/. A breaker's stop does not end the keeper when the queue drains.
            breaker_file = q.p("breaker.json")
            if q.streak >= limit and not q.flag("STOP_ADDING"):
                with open(q.p("STOP_ADDING"), "w") as f:
                    f.write("breaker %d\n" % int(time.time()))
                q.event("stop adding", why="%d jobs failed in a row: the breaker; it resets itself in %d min unless it tripped within two hours of its last reset"
                        % (q.streak, cfg.get("breaker_resume_min", 30)))
                q.notice("breaker", "%d jobs failed in a row: the queue stopped adding; it adds again by itself in %d minutes, unless it trips again soon after (read logs/)"
                         % (q.streak, cfg.get("breaker_resume_min", 30)))
            resume_s = 60 * cfg.get("breaker_resume_min", 30)
            if resume_s > 0 and breaker_stop(q) and time.time() - os.path.getmtime(q.p("STOP_ADDING")) >= resume_s:
                last_reset = (load_json(breaker_file) or {}).get("reset_at", 0)
                if time.time() - last_reset < 2 * 3600:
                    if not life.get("breaker_told"):
                        q.event("breaker stays off", why="it tripped again within two hours of resetting itself")
                        q.notice("breaker", "the breaker tripped again within two hours of resetting itself: it stays off until a person resumes adding (read logs/)")
                        life["breaker_told"] = True
                else:
                    try:
                        os.remove(q.p("STOP_ADDING"))
                    except OSError:
                        pass
                    q.streak = 0
                    life["breaker_told"] = False
                    with open(breaker_file, "w") as f:
                        json.dump({"reset_at": time.time()}, f)
                    q.event("resume adding", why="the breaker reset itself after %d min" % (resume_s // 60))
                    q.notice("breaker", "the queue adds again by itself, %d minutes after the breaker" % (resume_s // 60))
            # New code on disk: the keeper restarts at its next beat, its jobs
            # handed over (restart()), or at once when a person pressed
            # Restart (DIR/RESTART). Not while a lane delivers or fetches: a
            # transfer is not a process the new keeper can take up.
            try:
                mtime = os.stat(__file__).st_mtime
            except OSError:
                mtime = code_seen[1]
            if mtime != code_seen[1]:
                code_seen = (code_id() or code_seen[0], mtime)
            stale = code_seen[0] != life["code"]
            life["code_on_disk"] = code_seen[0]
            if q.flag("RESTART"):
                restart("Restart was pressed")
            if stale:
                moving = [l for l in (lane_file(q, h["name"]) for h in q.config()["hosts"]) if l.get("state") in ("delivering", "fetching")]
                if not moving:
                    restart("new code on disk (%s, was %s)" % (code_seen[0], life["code"]))
            waiting_jobs = q.jobs_in("queue")
            queued = len(waiting_jobs)
            running = len(q.jobs_in("running"))
            cfg_now = q.config()
            cpu_q = cpu_queued(cfg_now, waiting_jobs)
            # The low water is the CPU's (A), with a few seconds between passes so a planner that has
            # nothing to add is not asked each poll; a chain's step back asks too (B).
            gap = time.time() - planned_at
            short = cpu_q is not None and cpu_q < low and gap > cfg_now.get("low_min_s", 20)
            chain = q.replan_at is not None and now() >= q.replan_at and gap > cfg_now.get("replan_min_s", 5)
            hungry = starved(q, q.config()) if planner and not q.flag("STOP_ADDING") else []
            life["starved"] = hungry
            # A FLEET WITH NOTHING TO DO SAYS SO (change D): once a spell, with the reason it can see.
            idle, since = idle_lanes(q, q.config()) if hungry else ([], None)
            spell = life.get("idle")
            if idle:
                # One flag a spell, keyed by the moment it was seen (two spells may share a lane's
                # since); its reason read again each minute (it reads every finished job), and at once
                # when the lanes change.
                spell = spell or {"key": "idle:%d" % now(), "since": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(since)),
                                  "lanes": [], "at": 0}
                spell["quiet"] = None
                if now() - spell["at"] > 60 or spell["lanes"] != idle:
                    spell.update(lanes=idle, why=idle_reason(q, q.config(), idle, life), at=now())
                    q.notice("idle", "%d CPU lane%s idle since %s with nothing they can start (%s): %s" % (
                        len(idle), "" if len(idle) == 1 else "s", spell["since"][11:16], ", ".join(idle), spell["why"]), key=spell["key"])
                life["idle"] = spell
            elif spell:
                # It ends when no CPU lane has been idle with nothing for idle_end_s (60): a job
                # queued and taken in the same second is not the end of it.
                spell["quiet"] = spell.get("quiet") or now()
                if now() - spell["quiet"] >= q.config().get("idle_end_s", 60):
                    q.event("idle lanes at work again", lanes=spell["lanes"], since=spell["since"])
                    life["idle"] = None
            if q.flag("STOP_ADDING"):
                # The breaker's stop waits to reset itself: the keeper stays up. A person's stop drains and ends.
                if queued == 0 and running == 0 and not breaker_stop(q):
                    collect()
                    q.event("drained")
                    alive.clear()
                    break
            elif planner and (short or chain or runs_mtime(q) > runs_seen or time.time() - planned_at > plan_s
                              or (hungry and time.time() - planned_at > starve_s)):
                # Also every plan_s (300 s) whatever the queue's length, so
                # auto mode's promotions and the rotation never wait for it
                # to drain; and each starve_s while a lane is idle with
                # nothing it can start (starved()). Plan now touches runs/.
                if hungry and not short and hungry != told_hungry:
                    q.event("planning for idle lanes", hosts=hungry, queued=queued)
                told_hungry = hungry
                runs_seen = runs_mtime(q)
                planned_at = time.time()
                if chain:
                    life["last_replan"] = time.strftime("%Y-%m-%dT%H:%M:%S")
                # Asked before the pass: a step that comes back during it asks for the next one.
                q.replan_at = None
                try:
                    plan(max(2 * low - (cpu_q if cpu_q is not None else queued), low))
                except (subprocess.TimeoutExpired, ValueError) as e:
                    q.event("planner failed", detail=str(e))
            time.sleep(poll)
    finally:
        alive.clear()
        try:
            os.remove(q.p("keeper.pid"))
        except OSError:
            pass


def runs_mtime(q):
    try:
        return os.stat(q.p("runs")).st_mtime
    except OSError:
        return 0.0


def shutdown_report(q):
    """Who finished what, and what was left: DIR/shutdown.json."""
    ev = [json.loads(l) for l in open(q.p("events.jsonl"))]
    t0 = max((e["t"] for e in ev if e.get("event") == "shutdown now"), default="")
    hosts = {}
    for h in q.config()["hosts"]:
        mine = [e for e in ev if e.get("host") == h["name"]]
        last = [e for e in mine if e.get("event") in ("done", "failed", "stopped")]
        end = [e for e in mine if e["t"] >= t0 and e.get("event") in ("powered off", "left running", "poweroff failed")]
        hosts[h["name"]] = {"last_job": last[-1]["job"] if last else None, "last_result": last[-1]["event"] if last else None,
                            "finished_at": last[-1]["t"] if last else None,
                            "power": end[-1]["event"] if end else "unknown",
                            "reported": any(e.get("event") == "reported" and e["t"] >= t0 for e in mine)}
    left = [j["id"] for j in q.jobs_in("queue")]
    report = {"t": time.strftime("%Y-%m-%dT%H:%M:%S"), "asked": t0, "hosts": hosts, "left_on_the_queue": left,
              "summary": "; ".join("%s: %s, %s" % (n, h["last_job"] or "nothing", h["power"]) for n, h in hosts.items())
              + "; %d jobs never started" % len(left)}
    with open(q.p("shutdown.json"), "w") as f:
        json.dump(report, f, indent=1)
    return report


def keeper_alive(q):
    """The running keeper's pid, or None. A LIVE PID IS NOT A KEEPER: keeper.pid outlives a keeper
    the power took (its finally never ran), and after the reboot that number may be any process's,
    which read as "the keeper is running" would start none -- the one thing a console opened after
    a cut must not get wrong. So the pid's command must be this file's."""
    try:
        pid = int(open(q.p("keeper.pid")).read())
        os.kill(pid, 0)
    except (OSError, ValueError):
        return None
    try:
        cmd = subprocess.run(["ps", "-p", str(pid), "-o", "command="], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return pid
    return pid if os.path.basename(__file__) in cmd else None


# The planner's timeout: a pass longer than this is ended, and health counts a beat held up to this
# long (and heartbeat_s more) by a pass as the keeper working.
PLAN_TIMEOUT_S = 600


def took(s):
    s = int(s)
    return "%d h %02d m" % (s // 3600, s // 60 % 60) if s >= 3600 else "%d min" % (s // 60) if s >= 60 else "%d s" % s


def stamp_age(t):
    """Seconds since a keeper.json stamp (local time), or None."""
    try:
        return now() - time.mktime(time.strptime(t, "%Y-%m-%dT%H:%M:%S"))
    except (TypeError, ValueError):
        return None


def heat_words(r):
    """A reading in a few words: CPU 64 of 86, card 65 of 85."""
    return ", ".join("%s %.0f of %.0f" % (w, r[k], r[k + "_hot"]) for w, k in (("CPU", "cpu"), ("card", "gpu"))
                     if r.get(k) is not None and r.get(k + "_hot")) or "no sensor"


def health(q):
    """Is it running as it should? Each check a level (ok, warn, bad), a name
    and a sentence, for the console's Settings page and `health`. Nothing is
    fixed here: the keeper fixes what it can by itself (plans for idle
    lanes, restarts on new code), and what is left is a button."""
    cfg = q.config()
    pid = keeper_alive(q)
    out = []

    def check(level, name, text):
        out.append({"level": level, "name": name, "text": text})
    info = {}
    if pid:
        try:
            info = json.load(open(q.p("keeper.json")))
        except (OSError, ValueError):
            pass
    lanes = {h["name"]: lane_file(q, h["name"]) for h in cfg["hosts"]}
    running = [(n, l) for n, l in lanes.items() if l.get("job")]
    oldest = max(running, key=lambda r: now() - r[1].get("since", now()), default=None)
    if not pid:
        check("bad", "keeper", "no keeper is running: nothing starts (Resume the queue)")
        return out
    check("ok", "keeper", "pid %d since %s" % (pid, (info.get("started") or "?")[11:16]))
    beat = stamp_age(info.get("beat"))
    poll = cfg.get("poll_s", 10)
    beat_s = cfg.get("heartbeat_s", max(60, 6 * poll))
    pass_s = stamp_age(info.get("planning_since"))
    if beat is not None and beat <= beat_s:
        check("ok", "heartbeat", "last beat %s ago" % took(beat))
    elif beat is not None and pass_s is not None and pass_s <= PLAN_TIMEOUT_S + beat_s:
        # A planner pass began since the last beat (plan()), and the planner's own timeout ends it:
        # no beat until the pass, its jobs added and the poll's sleep are over is the keeper working.
        # Past that timeout it is stuck after all.
        check("ok", "heartbeat", "last beat %s ago: a planner pass, begun %s ago, holds it" % (took(beat), took(pass_s)))
    else:
        check("bad", "heartbeat", "no beat for %s: the keeper is alive but its loop is stuck" % took(beat or 0))
    # The operator's certificate (the plan of 2 November, chapter 14: a warning before it expires). An
    # expired one once dialled every machine and had this Mac penalised for a day before anyone knew.
    for cert in sorted(glob.glob(os.path.expanduser("~/.copal/fleets/*/operator-cert.pub"))):
        fleet = os.path.basename(os.path.dirname(cert))
        try:
            said = subprocess.run(["ssh-keygen", "-L", "-f", cert], capture_output=True, text=True, timeout=10).stdout
        except (OSError, subprocess.TimeoutExpired):
            continue
        m = re.search(r"Valid: from \S+ to (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)", said)
        if not m:
            continue
        left = time.mktime(time.strptime(m.group(1), "%Y-%m-%dT%H:%M:%S")) - now()
        if left <= 0:
            check("bad", "certificate", "%s's operator certificate expired at %s: every button and the chat room fail until Renew (Fleet)" % (fleet, m.group(1)[11:16]))
        elif left < 24 * 3600:
            check("warn", "certificate", "%s's operator certificate runs out in %s, at %s: Renew it (Fleet) before then" % (fleet, took(left), m.group(1).replace("T", " ")))
        else:
            check("ok", "certificate", "%s's operator certificate is good for %s" % (fleet, took(left)))
    disk = code_id()
    lose = info.get("restart_lose_s", 600)
    held = ("; %s's %s is %s in" % (oldest[0], oldest[1].get("title") or oldest[1]["job"], took(now() - oldest[1]["since"]))
            if oldest and now() - oldest[1].get("since", now()) >= lose else "")
    if info.get("code"):
        if info["code"] == disk:
            check("ok", "code", "it runs the code on disk (%s)" % disk)
        else:
            check("warn", "code", "it runs older code (%s, the file is %s): it restarts itself, its running jobs carried "
                  "on, once no lane is delivering or fetching, or press Restart the keeper" % (info["code"], disk))
    else:
        changed = os.stat(__file__).st_mtime
        started = stamp_age(info.get("started"))
        if started is not None and now() - started < changed:
            check("warn", "code", "it started at %s, before the file changed at %s, and is too old to restart "
                  "itself: press Restart the keeper%s" % (info["started"][11:16], time.strftime("%H:%M", time.localtime(changed)), held))
        else:
            check("ok", "code", "it started after the file last changed")
    events = []
    try:
        events = [json.loads(l) for l in open(q.p("events.jsonl")).readlines()[-400:]]
    except (OSError, ValueError):
        pass
    plan_s = cfg.get("plan_s", 300)
    planned = stamp_age(info.get("last_plan"))
    failed = [e for e in events if e.get("event") == "planner failed" and (info.get("last_plan") or "") < e["t"]]
    if failed:
        check("bad", "planning", "the planner failed at %s: %s" % (failed[-1]["t"][11:16], (failed[-1].get("detail") or "")[-160:]))
    elif q.flag("STOP_ADDING"):
        check("warn", "planning", "adding nothing: the queue drains (Resume adding)")
    elif planned is None or planned > 2 * plan_s + 60:
        check("warn", "planning", "last asked the planner %s ago" % (took(planned) if planned is not None else "never"))
    else:
        extra = ""
        if info.get("last_plan_s") is not None:
            extra += "; a pass takes %s" % took(info["last_plan_s"])
        back = stamp_age(info.get("last_replan"))
        if back is not None:
            extra += "; a chain's step last asked for one %s ago" % took(back)
        check("ok", "planning", "last asked the planner %s ago%s" % (took(planned), extra))
    sync_s = cfg.get("sync_s", 1800)
    synced = stamp_age(info.get("last_sync"))
    if not sync_s:
        check("ok", "sync", "sync_s is 0: the keeper gathers nothing by itself")
    elif synced is None or synced > sync_s + 600:
        check("warn", "sync", "last gathered the machines' records %s ago" % (took(synced) if synced is not None else "never"))
    else:
        check("ok", "sync", "last gathered %s ago" % took(synced or 0))
    chores_s = cfg.get("chores_s", 60)
    chored = stamp_age(info.get("last_chores"))
    if cfg.get("planner") and chores_s:
        if chored is None or chored > chores_s + 600:
            check("warn", "chores", "the housekeeping (the pages' documents, the recordings' sweep) last asked %s" % (
                "%s ago" % took(chored) if chored is not None else "never: a keeper older than the chores"))
        else:
            check("ok", "chores", "the housekeeping asked %s ago%s" % (took(chored), ": " + info["chores_said"] if info.get("chores_said") else ""))
    # After a cut (tools/boots.py): a machine back different, an island's save that did not reach its
    # disk, a queue file that does not read back. The record says its own level.
    rec = load_json(q.p("plan", "boots.json")) or {}
    if rec.get("health"):
        lv, text = rec["health"][0], rec["health"][1]
        age = stamp_age(rec.get("checked"))
        stale = age is not None and age > max(1800, 3 * cfg.get("boots_s", 600))
        check(lv if lv in ("ok", "warn", "bad") else "warn", "boots", text + (" (read %s ago)" % took(age) if stale else ""))
    elif os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "boots.py")):
        check("warn", "boots", "no machine read since its boot yet: the keeper asks tools/boots.py at its start")
    if info.get("awake") is not None or sys.platform == "darwin":
        try:
            os.kill(int(info.get("awake")), 0)
            check("ok", "awake", "caffeinate %d holds this Mac awake" % info["awake"])
        except (TypeError, ValueError, OSError):
            check("warn" if cfg.get("keep_awake", True) else "ok", "awake", "nothing holds this Mac awake" if cfg.get("keep_awake", True) else "keep_awake is off")
    down = [n for n, l in lanes.items() if l.get("state") == "unreachable"]
    if down:
        check("bad", "machines", "cannot be reached, its lane waiting: %s" % ", ".join(down))
    else:
        check("ok", "machines", "every machine answers")
    temps = load_json(q.p("temps.json")) or {}
    temp_s = cfg.get("temp_s", 120)
    if pid and temp_s:
        read = {m: r for m, r in temps.items() if now() - r.get("t", 0) < 3 * temp_s + 60 and any(h["name"] == m for h in cfg["hosts"])}
        said = ", ".join("%s %s" % (m, heat_words(r)) for m, r in sorted(read.items()) if r.get("cpu") is not None or r.get("gpu") is not None)
        hot = sorted(m for m, r in read.items() if r.get("cooling"))
        resting = sorted(n for n, l in lanes.items() if l.get("state") == "cooling" and machine_of(next(h for h in cfg["hosts"] if h["name"] == n)) not in hot)
        if hot:
            check("warn", "heat", "hot, taking nothing new until it reads cool: %s (%s)" % (", ".join(hot), said))
        elif resting:
            check("warn", "heat", "resting a minute after a dropped connection: %s (%s)" % (", ".join(resting), said))
        elif said:
            check("ok", "heat", "degrees C against each limit: " + said)
        else:
            check("warn", "heat", "no machine's temperature has been read in %s" % took(3 * temp_s + 60))
    if pid and temp_s:
        waits = sorted("%s (%s)" % (m, r["boot_waits"]) for m, r in read.items() if r.get("boot_waits"))
        if waits and cfg.get("auto_restart"):
            check("ok", "boots", "a boot waits, and each is restarted in turn after its job in hand: %s" % "; ".join(waits))
        elif waits:
            check("warn", "boots", "a boot waits on %d: %s. Restart each on the Queue page, or `auto-restart on`" % (len(waits), "; ".join(waits)))
        else:
            check("ok", "boots", "no machine waits for a boot%s" % ("" if cfg.get("auto_restart") else " (auto restart is off)"))
    aside = sorted({h.get("lane_of", h["name"]) for h in cfg["hosts"] if h.get("paused")})
    if aside:
        check("ok", "paused", "set aside by a person, until Resume: %s" % ", ".join(aside))
    if cfg.get("paused_projects"):
        check("ok", "paused", "projects paused on every machine: %s" % ", ".join(cfg["paused_projects"]))
    hungry = starved(q, cfg)
    idle, since = idle_lanes(q, cfg) if hungry else ([], None)
    if idle:
        check("bad", "lanes", "idle %s with nothing they can start: %s; %s" % (
            took(now() - since), ", ".join(idle), (info.get("idle") or {}).get("why") or idle_reason(q, cfg, idle, info)))
    elif hungry:
        check("warn", "lanes", "idle with nothing they can start: %s (the keeper asks the planner for them each %s)"
              % (", ".join(hungry), took(cfg.get("starve_s", 60))))
    else:
        check("ok", "lanes", "%d of %d running; every idle lane has work it can start" % (len(running), len(lanes)))
    # The jobs no lane can take: needs no machine has, or one machine only
    # (a build for it, say) and that machine an hour into something else.
    # A job pinned to a machine a person removed is not lost but kept: a GPU island's segments wait
    # on the island's own disk, and run in order when Add brings the machine back. Said, not BAD.
    done = q.ids_in("done")
    benched = {b["name"] for b in cfg.get("bench", [])}
    nobody, behind, kept = [], {}, {}
    for j in q.jobs_in("queue"):
        can = [h for h in cfg["hosts"] if fits(h, j)]
        need = j.get("needs", "cpu")
        if not can and need.startswith("host:") and need[5:] in benched:
            kept.setdefault(need[5:], []).append(j["id"])
        elif not can:
            nobody.append(j["id"])
        elif len(can) == 1 and ready(can[0], j, done):
            behind.setdefault(can[0]["name"], []).append(j["id"])
    if nobody:
        check("bad", "jobs", "%d queued that no machine can take (%s): their needs match no lane" % (len(nobody), ", ".join(nobody[:4])))
    if kept:
        check("ok", "aside", "; ".join("%d kept for %s, which a person removed: they run when Add brings it back" % (len(v), n)
                                       for n, v in sorted(kept.items())))
    waits = ["%d behind %s's %s (%s in)" % (len(v), n, lanes[n].get("title") or lanes[n]["job"], took(now() - lanes[n]["since"]))
             for n, v in sorted(behind.items()) if lanes[n].get("job") and now() - lanes[n].get("since", now()) > 3600]
    if waits:
        check("warn", "jobs", "waiting for one machine, busy over an hour: " + "; ".join(waits))
    elif not nobody:
        check("ok", "jobs", "every queued job has a machine it can run on")
    # The search, as the planner last saw it (plan/search.json): busy lanes
    # are not finding. Widening is the planner's own; a search still dry at
    # three times the stall wants what a planner cannot do, a change to the
    # brain.
    s = {}
    try:
        s = json.load(open(q.p("plan", "search.json")))
    except (OSError, ValueError):
        pass
    if s:
        last = ("the last find %s, %d trials ago" % (s["last_find"], s["since_find"]) if s.get("last_find")
                else "nothing found in %d" % s["since_find"])
        said = "%d trials on today's defaults, %d different (%d repeats not asked); %s" % (
            s.get("reads", 0), s.get("distinct", 0), s.get("repeats", 0), last)
        q_ = s.get("sequential") or {}
        if q_:
            said += "; read on until decided: %d reading, %d to read on, %d dropped, %d passed to the held-out reads%s" % (
                q_.get("reading", 0), q_.get("read on", 0), q_.get("dropped", 0), q_.get("passed", 0),
                ", %d seeds a decision" % q_["seeds_a_decision"] if q_.get("seeds_a_decision") else "")
        if s.get("ab"):
            said += "; A/B %d of %d versions asked on today's defaults" % (s["ab"]["versions"] - s["ab"]["left"], s["ab"]["versions"])
        stall = s.get("stall", 150)
        if s.get("stalled") and s.get("reads", 0) - s.get("widened_at", s.get("reads", 0)) >= 3 * stall:
            check("warn", "search", said + ": dry %d trials since it widened, the next gain wants a change to the brain itself"
                  % (s["reads"] - s["widened_at"]))
        elif s.get("stalled"):
            check("ok", "search", said + ": widened (the fit reaches %s doublings, and one wide trial a generation)" % s.get("bound"))
        else:
            check("ok", "search", said)
    # The line: generations carried, not yet proven past main.
    try:
        p = json.load(open(q.p("plan", "pipeline.json")))
        if p.get("line", {}).get("promotions"):
            check("ok", "line", "%d generation(s) carried on the line at %s; last proof %s" % (
                p["line"]["promotions"], p["line"].get("commit"), json.dumps(p.get("proof")) if p.get("proof") else "not yet read"))
    except (OSError, ValueError):
        pass
    # The model slots (plan treadcore's models/models.tsv): the league of
    # learned brains the A/B reads against the rules, by generation.
    try:
        rows = [l.split("\t") for l in open(q.p("models", "models.tsv")).read().splitlines()[1:] if l.strip()]
    except OSError:
        rows = []
    if rows:
        check("ok", "models", "%d of 7 slots, generation %s the newest: %s" % (
            len(rows), max(int(r[2]) for r in rows), ", ".join("%s %s" % (r[0], r[1]) for r in rows)))
    # The difficulty: how far every bar is lowered, so a promotion comes
    # about every every_min. At its floor and a promotion twice overdue, the
    # trials hold no more at any bar a promotion should pass.
    d = s.get("difficulty") or {}
    if d.get("since"):
        every = d.get("every_min", 240)
        ago = (now() - d["since"]) / 60
        # The bar's own words: since 13 November it stands (its ease and its ceiling are one number) and
        # "easier after 4 h dry" was no longer true of it; and "since the last" is since the bar last
        # moved, which a line coming off also does, so it is not called a generation.
        pinned = d.get("ease", 0) >= d.get("floor", 3.0) - 0.051
        said = "the bar: a generation passes at held-out z %.2f; %s since it last moved, %d step(s) this run; %s" % (
            d.get("held_z", 3), took(ago * 60), d.get("generations", 0),
            "it stands there: a dry spell widens the search and does not lower it" if pinned else "harder each generation, easier after 4 h dry")
        if d.get("ease", 0) >= d.get("floor", 3.0) and ago > 480:
            check("warn", "difficulty", said + ": at its easiest and nothing found: the brain itself needs a change")
        else:
            check("ok", "difficulty", said)
    return out


def restart_cost(q):
    """What Restart the keeper carries across: the jobs running, handed over to the new keeper (a lane
    still delivering or fetching after 90 seconds is cut off, and its job runs again)."""
    rows = []
    for h in q.config()["hosts"]:
        l = lane_file(q, h["name"])
        if l.get("job"):
            rows.append((now() - l.get("since", now()), l.get("title") or l["job"], h["name"]))
    rows.sort(reverse=True)
    return {"jobs": len(rows), "oldest": ("%s's %s, %s in" % (rows[0][2], rows[0][1], took(rows[0][0]))) if rows else ""}


def roster(q, cfg, pid):
    """A row a machine, whatever its lanes: in the queue, on the bench (it was removed),
    or only registered (machines.json). What the buttons act on, and absent nothing:
    a machine must be findable to be added."""
    try:
        reg = json.load(open(q.p("machines.json")))
    except (OSError, ValueError):
        reg = {}
    ps = projects_of(cfg)
    temps = load_json(q.p("temps.json")) or {}
    hold = hold_says(q, cfg)
    rows, seen = [], set()
    for h in cfg["hosts"] + cfg.get("bench", []) + [{"name": n, "target": m.get("target", "")} for n, m in reg.items()]:
        name = h.get("lane_of", h["name"])
        if name in seen or (h.get("name", "").endswith("-cuda") and "lane_of" not in h):
            continue
        seen.add(name)
        ls = [x for x in cfg["hosts"] if name in (x["name"], x.get("lane_of"))]
        jobs = []
        for x in ls:
            l = lane_file(q, x["name"])
            if pid and l.get("job"):
                jobs.append({"lane": x["name"], "job": l["job"], "kind": l.get("kind"), "title": l.get("title"),
                             "state": l.get("state"), "age_s": int(now() - l.get("since", now()))})
        states = [lane_file(q, x["name"]).get("state") for x in ls]
        paused = bool(ls) and all(x.get("paused") for x in ls)
        leaving = any(x.get("leaving") for x in ls)
        restarting = next((x["restarting"] for x in ls if x.get("restarting")), None)
        word = ("not in the queue" if not ls else
                "leaving" if leaving else
                {"finishing": "restarting after its job", "saving": "saving before its restart",
                 "card": "back, waiting for its card"}.get(restarting.get("stage"), "restarting") if restarting else
                "stopping" if paused and jobs else
                "paused" if paused else
                "no keeper" if not pid else
                "cooling" if "cooling" in states else
                "running" if jobs else
                "cannot be reached" if "unreachable" in states else
                "idle")
        on = {}
        for p, d in ps.items():
            able = [x for x in ls if d.get("caps", "cpu") in x.get("caps", ["cpu"])]
            on[p] = None if not able else not all(p in x.get("off", ()) for x in able)
        benched = any(name in (b["name"], b.get("lane_of")) for b in cfg.get("bench", []))
        cpu_lanes = [x for x in ls if "cuda" not in x.get("caps", [])]
        # Whose rest: `hold` when every lane that takes nothing is one the hold rests (or the hold
        # switched the machine off and it is on the bench); `deaf` when the hold switched it off and
        # it did not answer its packet, which is a person's to mend; nothing when a person paused it.
        resting = [x["name"] for x in ls if x.get("paused")]
        rest = ("hold" if resting and all(l in hold["rests"] for l in resting) else
                "hold" if not ls and name in hold["offed"] and name in hold["rests"] else
                "deaf" if not ls and name in hold["offed"] else "")
        rows.append({"name": name, "target": h.get("target", ""), "state": word, "joined": bool(ls), "bench": benched,
                     "paused": paused, "leaving": leaving, "restarting": bool(restarting),
                     "rest": rest, "rested": [l for l in resting if l in hold["rests"]],
                     # How it is switched (`hand`, `never`, or nothing: by the packet where that is proved),
                     # and what the hold asks a person to do with it now (`off`, `on`).
                     "switch": hold["marks"].get(name) or "", "ask": hold["asks"].get(name) or "",
                     # Whether Restart can reboot it: its restart rule, copied from the probe.
                     "can_restart": any(x.get("reboot") for x in ls if not x.get("lane_of")),
                     "jobs": jobs, "on": on,
                     # Its last temperatures, if read in the last ten minutes (take_heat).
                     "temp": (lambda r: {k: r.get(k) for k in ("cpu", "cpu_hot", "gpu", "gpu_hot", "disk", "cooling")}
                              if r and now() - r.get("t", 0) < 600 else None)(temps.get(name)),
                     "cpus": next((x["cpus"] for x in cpu_lanes if x.get("cpus")), None),
                     "cores": int(((reg.get(name) or {}).get("facts") or {}).get("cpus") or 0) or None})
    return rows


def status(q):
    """The queue as one document; each folder read once (Queue.jobs_in)."""
    q.memo.jobs = {}
    try:
        return _status(q)
    finally:
        q.memo.jobs = None


def _status(q):
    cfg = q.config()
    lanes = []
    for h in cfg["hosts"]:
        try:
            with open(q.p("lanes", h["name"] + ".json")) as f:
                l = json.load(f)
        except (OSError, ValueError):
            l = {"host": h["name"], "state": "not started"}
        if l.get("since"):
            l["age_s"] = int(now() - l["since"])
        l["caps"] = h.get("caps", ["cpu"])
        lanes.append(l)
    counts = {}
    for sub in ("queue", "running", "done", "failed", "stopped"):
        for j in q.jobs_in(sub):
            k = j.get("kind", "job")
            counts.setdefault(k, {}).setdefault(sub, 0)
            counts[k][sub] += 1
    pid = keeper_alive(q)
    state = ("stopping now" if q.flag("STOP_NOW") and pid else
             "shutting down: each machine finishes, reports, powers off" if q.flag("SHUTDOWN") and pid else
             "shut down" if q.flag("SHUTDOWN") and not pid else
             "stopped" if not pid else
             "draining: adding nothing" if q.flag("STOP_ADDING") else "running, adding")
    recent = sorted(q.jobs_in("done") + q.jobs_in("failed") + q.jobs_in("stopped"), key=lambda j: j.get("ended", ""))[-12:]
    upcoming = q.jobs_in("queue")[:8]
    events = []
    try:
        events = [json.loads(l) for l in open(q.p("events.jsonl")).readlines()[-8:]]
    except OSError:
        pass
    shutdown = None
    try:
        shutdown = json.load(open(q.p("shutdown.json"))) if q.flag("SHUTDOWN") else None
    except (OSError, ValueError):
        pass
    sync = None
    try:
        sync = json.load(open(os.path.join(os.path.dirname(q.d.rstrip("/")), "..", "ledger", "sync.json")))
    except (OSError, ValueError):
        pass
    try:
        keeper_info = json.load(open(q.p("keeper.json"))) if pid else None
    except (OSError, ValueError):
        keeper_info = None
    return {"dir": q.d, "state": state, "keeper_pid": pid, "adding": not q.flag("STOP_ADDING"),
            "keeper": keeper_info, "flags": q.flags(), "progress": q.progress()[-200:],
            "auto": q.config().get("auto", True) is not False,
            "rotation": q.config().get("rotation", True) is not False,
            "shutdown": shutdown, "sync": sync,
            "counts": counts, "lanes": lanes,
            "recent": [{"id": j["id"], "kind": j.get("kind"), "title": j.get("title"), "host": j.get("host"),
                        "seconds": j.get("seconds"), "ok": j["_file"].startswith(q.p("done"))} for j in recent],
            "upcoming": [{"id": j["id"], "kind": j.get("kind"), "title": j.get("title"), "needs": j.get("needs")} for j in upcoming],
            "events": events, "health": health(q), "restart": restart_cost(q),
            "roster": roster(q, cfg, pid),
            "projects": [{"name": n, "paused": n in cfg.get("paused_projects", ())} for n in projects_of(cfg)]}


def ensure(q):
    pid = keeper_alive(q)
    if pid:
        print("the keeper is running (pid %d)" % pid)
        return
    log = open(q.p("keeper.log"), "a")
    p = subprocess.Popen([sys.executable, os.path.abspath(__file__), q.d, "start"], stdout=log, stderr=log,
                         stdin=subprocess.DEVNULL, start_new_session=True)
    print("the keeper started (pid %d)" % p.pid)


def restart_keeper(q):
    """Restart the keeper on the code on disk. A keeper that can restart
    itself (keeper.json says its code) is asked to (DIR/RESTART); one from
    before that is stopped from outside: its jobs stopped on their hosts
    (their ssh would outlive it, and the new keeper would run them twice),
    then a new keeper, which puts them back on the queue."""
    pid = keeper_alive(q)
    if not pid:
        return ensure(q)
    try:
        info = json.load(open(q.p("keeper.json")))
    except (OSError, ValueError):
        info = {}
    cost = restart_cost(q)
    if info.get("code"):
        open(q.p("RESTART"), "w").close()
        q.event("restart asked")
        print("the keeper restarts at its next beat; %d running jobs carried on" % cost["jobs"])
        return
    q.event("restart asked", how="stopped from outside: a keeper from before restarts")
    os.kill(pid, signal.SIGTERM)
    for _ in range(40):
        if not keeper_alive(q):
            break
        time.sleep(0.5)
    else:
        sys.exit("the keeper (pid %d) did not end" % pid)
    hosts = {h["name"]: h for h in q.config()["hosts"]}
    for j in q.jobs_in("running"):
        h = hosts.get(os.path.basename(os.path.dirname(j["_file"])))
        if h:
            stop_remote(h, j["id"])
    try:
        os.remove(q.p("keeper.pid"))
    except OSError:
        pass
    ensure(q)
    print("restarted: %d running jobs went back on the queue" % cost["jobs"])


def save_config(q, cfg):
    """By a rename: every lane reads this file at every pick."""
    tmp = q.p(".config.json.tmp")
    with open(tmp, "w") as f:
        json.dump(cfg, f, indent=1)
    os.replace(tmp, q.p("config.json"))


# THE RESTART (Paul, 8 November: "i would like to be able to reboot on command. can we set that up on
# every machine"). A machine told to restart takes nothing new, as a Finish; once none of its lanes
# has a job in hand the keeper reads its boot id and sends its reboot command (the "reboot" its rule
# allows, copied by the probe from fleet-poweroff-setup.sh's sudoers or doas file); and when it
# answers with another boot id it is back, and takes work again. Paused all the while, so a machine
# rebooting is not a machine down: no flag, no lane waiting on it. Not back in RESTART_WAIT_S, it is
# flagged and left paused for a person. `restart now` sends its running jobs back first, as Stop.
RESTART_WAIT_S = 1200
BOOT_ID = "cat /proc/sys/kernel/random/boot_id 2>/dev/null || sysctl -n kern.boottime"
_restart_read = {}


def boot_id(host):
    """The machine's boot id, or None when it does not answer. One short ssh, not remote()'s three
    tries: a machine rebooting does not answer for minutes, and the beat must not wait on it."""
    script = host.get("boot_id_cmd") or BOOT_ID
    argv = ["bash", "-c", script] if host["target"] == "-" else SSH + ["-o", "ConnectTimeout=5", host["target"], script]
    try:
        r = subprocess.run(argv, capture_output=True, text=True, timeout=15)
    except (subprocess.TimeoutExpired, OSError):
        return None
    out = (r.stdout or "").strip()
    return out if r.returncode == 0 and out else None


def lanes_of(cfg, name):
    return [h for h in cfg["hosts"] if name in (h["name"], h.get("lane_of"))]


def press_restart(cfg, name, **more):
    """Restart's mark on a machine: its lanes take nothing new. The lanes paused already are written
    down ("was"), and are paused still when it is back: a lane the heat hold or a person had resting
    is not set to work by a restart."""
    ls = lanes_of(cfg, name)
    main = next(h for h in ls if h["name"] == name)
    before = main.get("restarting") or {}
    was = before["was"] if "was" in before else [h["name"] for h in ls if h.get("paused")]
    for h in ls:
        h["paused"] = True
        h.pop("leaving", None)
    main["restarting"] = dict({"stage": "finishing", "since": time.strftime("%Y-%m-%dT%H:%M:%S"), "was": was}, **more)


def mark_restart(q, name, **kw):
    """The restart's stage, written on the config as it is now: a button pressed while a machine was
    being read is not written over. False if the restart was called off meanwhile."""
    cfg = q.config()
    main = next((h for h in cfg["hosts"] if h["name"] == name), None)
    if not main or not main.get("restarting"):
        return False
    main["restarting"].update(kw)
    save_config(q, cfg)
    return True


def end_restart(q, name, hold=(), done=True):
    """Its lanes take work again, but those paused before the restart and those in `hold`; and the
    restart is over, unless `done` is False (the CPU lanes working while the card is waited for)."""
    cfg = q.config()
    ls = lanes_of(cfg, name)
    main = next((h for h in ls if h["name"] == name), None)
    if not main or not main.get("restarting"):
        return
    for h in ls:
        if h["name"] not in main["restarting"].get("was", ()) and h["name"] not in hold:
            h.pop("paused", None)
    if done:
        main.pop("restarting", None)
    save_config(q, cfg)


def call_off_restarts(q, name):
    """A machine of a `restart-all` did not come back right: those not sent yet go back to work, so
    one bad kernel does not take the fleet with it. Their names."""
    off = [h["name"] for h in q.config()["hosts"] if h["name"] != name
           and (h.get("restarting") or {}).get("all") and h["restarting"].get("stage") == "finishing"]
    for n in off:
        end_restart(q, n)
        q.event("restart called off", host=n, why="%s did not come back right" % name)
    return off


# THE FILES A MACHINE ALONE HOLDS (Paul, 15 December: "is there a way to ensure that even if it does
# not come back up, the files are synced?"). A job's results come home as it ends, but a GPU island's
# progress (island.state, 150 to 200 MB) is on its own machine and nowhere else. "keep" in config.json,
# or in a host, names such files as patterns from the machine's $HOME. Before its reboot a machine's
# disks are flushed (sync), each file is copied to QUEUE/keep/MACHINE/ and the two sha256 compared; a
# copy that fails stops the reboot. After it they are read again, and one that changed while nothing
# ran is put back from the copy, the changed one kept beside it as .bad-TIME.
KEEP_OK = re.compile(r"[\w*?][\w./*?-]*")
_aside = {}


def aside(key, work):
    """`work` in a thread of its own, once a key: the keeper's beat does not wait on a copy. None
    while it runs, then what it gave; what it raised is its failure, in words."""
    if key not in _aside:
        _aside[key] = box = {}

        def run():
            try:
                box["out"] = work()
            except Exception as e:  # a copy that failed is an answer, not the keeper's end
                box["out"] = {"why": (str(e) or repr(e))[:300]}
        threading.Thread(target=run, daemon=True).start()
    if "out" not in _aside[key]:
        return None
    return _aside.pop(key)["out"]


def on_machine(host, script, timeout):
    """One short script on the machine, over a connection of its own."""
    argv = ["bash", "-c", script] if host["target"] == "-" else HEAT_SSH + ["-n", host["target"], "bash -c " + shlex.quote(script)]
    return subprocess.run(argv, capture_output=True, text=True, timeout=timeout)


def sha_here(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sums_there(host, pats):
    """{path: sha256} of the files `pats` name on the machine, its disks flushed first."""
    for p in pats:
        if not KEEP_OK.fullmatch(p) or ".." in p:
            raise RuntimeError("keep: %r is not a pattern from $HOME" % p)
    r = on_machine(host, 'cd && sync || exit 1; for f in %s; do if [ -f "$f" ]; then '
                         '{ sha256sum "$f" 2>/dev/null || shasum -a 256 "$f"; } || exit 1; fi; done; echo flushed' % (" ".join(pats) or '""'), 900)
    lines = r.stdout.splitlines()
    if r.returncode or not lines or lines[-1] != "flushed":
        raise RuntimeError("its files could not be read: %s" % ((r.stderr.strip().splitlines() or ["no answer"])[-1]))
    sums = {}
    for line in lines[:-1]:
        sha, path = line.split(None, 1)
        path = path.lstrip("*")
        if path.startswith("/") or ".." in path.split("/"):
            raise RuntimeError("keep: it named %r, which is not under $HOME" % path)
        sums[path] = sha
    return sums


def carry(host, there, here, home):
    """One file between the machine and here: home when `home`, else back to the machine."""
    if host["target"] == "-":
        far = os.path.join(os.path.expanduser("~"), there)
        argv = ["cp", far, here] if home else ["cp", here, far]
    else:
        far = "%s:%s" % (host["target"], there)
        argv = ["scp", "-q"] + HEAT_SSH[1:] + ([far, here] if home else [here, far])
    r = subprocess.run(argv, capture_output=True, text=True, timeout=1800)
    if r.returncode:
        raise RuntimeError("%s was not copied: %s" % (there, (r.stderr.strip().splitlines() or ["no reason given"])[-1]))


def save_files(q, main, pats):
    """The machine's own files brought home, each compared; {"kept": {path: sha}, "copied": n}."""
    sums, copied = sums_there(main, pats), 0
    for path, sha in sums.items():
        dst = q.p("keep", main["name"], path)
        if os.path.exists(dst) and sha_here(dst) == sha:
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        carry(main, path, dst + ".new", True)
        if sha_here(dst + ".new") != sha:
            raise RuntimeError("%s came home different from the machine's" % path)
        fd = os.open(dst + ".new", os.O_RDONLY)
        os.fsync(fd)
        os.close(fd)
        os.replace(dst + ".new", dst)
        copied += 1
    return {"kept": sums, "copied": copied}


def check_files(q, main, kept):
    """After the boot: each kept file as it was, or put back from its copy; {"restored": [path]}."""
    if not kept:
        return {"restored": []}
    sums, restored = sums_there(main, sorted(kept)), []
    for path, sha in kept.items():
        if sums.get(path) == sha:
            continue
        carry(main, path + ".back", q.p("keep", main["name"], path), False)
        f = shlex.quote(path)
        r = on_machine(main, "cd && { sha256sum %s.back 2>/dev/null || shasum -a 256 %s.back; } | grep -q ^%s && "
                             "{ [ ! -e %s ] || mv %s %s.bad-%s; } && mv %s.back %s && sync"
                       % (f, f, sha, f, f, f, time.strftime("%Y%m%d-%H%M%S"), f, f), 900)
        if r.returncode:
            raise RuntimeError("%s changed over the restart, and its copy could not be put back" % path)
        restored.append(path)
    return {"restored": restored}


def card_answers(host):
    """Whether the machine's card takes work: its driver loaded, and the same as its tools'."""
    try:
        r = on_machine(host, host.get("card_cmd") or "nvidia-smi -L", 20)
    except (subprocess.TimeoutExpired, OSError):
        return False
    return r.returncode == 0 and "GPU" in r.stdout


def restart_when_done(q):
    """Each restarting machine, a step at each beat (at most one ssh a machine a half minute):
      finishing  its jobs in hand end; then it waits for the machine before it, if one is away
      saving     its disks flushed, the files it alone holds copied home and compared (save_files)
      sent       the reboot sent; another boot id is waited for
      checking   those files read again, and put back if one changed (check_files)
      card       its CPU lanes work; its card's lanes wait until the card answers, because a new
                 kernel may build the driver first (saskatchewan) and a segment would fail meanwhile
    ONE MACHINE IS AWAY AT A TIME. One that does not come back right is flagged, and stops those of
    a `restart-all` that were not sent yet."""
    cfg = q.config()
    mains = [h for h in cfg["hosts"] if h.get("restarting") and not h.get("lane_of")]
    if not mains:
        return
    busy = {os.path.basename(os.path.dirname(j["_file"])) for j in q.jobs_in("running")}
    wait_s = cfg.get("restart_wait_s", RESTART_WAIT_S)
    away = any(h["restarting"].get("stage") != "finishing" and not h["restarting"].get("flagged") for h in mains)

    def wrong(name, r, text):
        off = call_off_restarts(q, name) if r.get("all") else []
        q.notice("restart", text + ("; not restarted after it: %s" % ", ".join(off) if off else ""),
                 key="restart:%s:%s:%s" % (name, r.get("since"), r.get("stage")))

    for main in mains:
        name, r = main["name"], main["restarting"]
        ls = lanes_of(cfg, name)
        stage, key = r.get("stage"), (name, r.get("stage"), r.get("since"))
        if stage == "finishing":
            if not away and not any(h["name"] in busy for h in ls):
                away = mark_restart(q, name, stage="saving")
        elif stage == "saving":
            got = aside(key, lambda m=main: save_files(q, m, m.get("keep", cfg.get("keep", []))))
            if got is None:
                continue
            if got.get("why"):
                end_restart(q, name)
                q.event("machine not restarted", host=name, why=got["why"])
                q.notice("restart", "%s was NOT restarted, and works on: what it alone holds could not be saved first (%s)"
                         % (name, got["why"]), key="restart:%s:%s" % (name, r.get("since")))
                continue
            q.event("files kept", host=name, files=sorted(got["kept"]), copied=got["copied"])
            boot = boot_id(main)
            if boot is None:
                # No reboot sent. Do not repeat the backup forever while every
                # other machine in restart-all is paused behind this one.
                end_restart(q, name)
                q.event("machine not restarted", host=name, why="boot id unavailable")
                wrong(name, r, "%s was not restarted: could not read its boot id" % name)
                continue
            if not mark_restart(q, name, stage="sent", boot=boot, sent=now(), kept=got["kept"]):
                continue
            _restart_read[name] = now()
            cmd = main.get("reboot")
            if main["target"] == "-":
                argv = ["bash", "-c", "nohup sh -c 'sleep 2; %s' >/dev/null 2>&1 &" % cmd]
            else:
                argv = SSH + ["-o", "ConnectTimeout=5", main["target"], "nohup sh -c 'sleep 2; %s' >/dev/null 2>&1 &" % cmd]
            try:
                subprocess.run(argv, capture_output=True, text=True, timeout=30)
            except (subprocess.TimeoutExpired, OSError):
                pass  # the connection may hang as it goes down; the boot id says whether it went
            q.event("machine rebooting", host=name)
        elif stage == "sent":
            if now() - _restart_read.get(name, 0) < cfg.get("restart_poll_s", 30):
                continue
            _restart_read[name] = now()
            boot = boot_id(main)
            if boot and boot != r.get("boot"):
                if mark_restart(q, name, stage="checking", back=now(), flagged=False):
                    q.event("machine back from restart", host=name, seconds=int(now() - r.get("sent", now())))
                    q.boots_at = q.boots_at or now() + 20
            elif now() - r.get("sent", now()) > wait_s and not r.get("flagged"):
                mark_restart(q, name, flagged=True)
                wrong(name, r, "%s did not come back from its restart in %d minutes: it stays paused; Resume takes it back. "
                      "What it alone held is in %s" % (name, wait_s // 60, q.p("keep", name)))
        elif stage == "checking":
            got = aside(key, lambda m=main, k=r.get("kept"): check_files(q, m, k))
            if got is None:
                continue
            cards = [h["name"] for h in ls if "cuda" in h.get("caps", [])]
            if got.get("why"):
                end_restart(q, name, hold=cards)
                wrong(name, r, "%s is back, but its files are not as they were (%s): its card's lane stays paused. The copies are in %s"
                      % (name, got["why"], q.p("keep", name)))
                continue
            if got["restored"]:
                q.event("files put back", host=name, files=got["restored"])
                q.notice("restart", "%s lost %s over its restart; put back from the copy made before it"
                         % (name, ", ".join(got["restored"])), key="restored:%s:%s" % (name, r.get("since")))
            waits = [c for c in cards if c not in r.get("was", ())]
            end_restart(q, name, hold=waits, done=not waits)
            if waits:
                mark_restart(q, name, stage="card")
        elif stage == "card":
            if now() - _restart_read.get(name, 0) < cfg.get("restart_poll_s", 30):
                continue
            _restart_read[name] = now()
            if card_answers(main):
                q.event("card answers", host=name, seconds=int(now() - r.get("back", now())))
                end_restart(q, name)
            elif now() - r.get("back", now()) > wait_s:
                cards = [h["name"] for h in ls if "cuda" in h.get("caps", [])]
                end_restart(q, name, hold=cards)
                wrong(name, r, "%s is back, but its card has not answered in %d minutes: its CPU lanes work and its card's lane stays paused"
                      % (name, wait_s // 60))


def auto_restart(q):
    """THE RESTART AFTER AN UPGRADE, BY ITSELF (Paul, 15 November: "design an auto restart after a
    upgrade happens and we are adding a new item to the machine from the queue. sequence the events.
    such that the machine can update"). On 15 November every machine had a kernel installed that it
    was not running, each up seven days: the nightly update installs and nothing boots.

    THE SEQUENCE, a machine:
      1. the nightly update installs (fleet-update.sh --auto); nothing is restarted by it.
      2. the keeper's reading of the machine (take_heat, each temp_s) says a boot waits, and why.
      3. at the next beat, if the rules below hold, Restart is pressed for it, as a person presses
         it: its lanes take nothing new. This is the moment a new item would have been added.
      4. its jobs in hand finish (restart_when_done); the reboot is sent; the boot id is watched.
      5. it boots on the new kernel; its own boot run brings the packages up to date again, the
         telemetry's collector is started by the next pull, the checks after a boot are asked.
      6. another boot id answers: its lanes take work again. The next reading no longer says a boot
         waits; if it still does, that is flagged and it is not restarted again for the same reason.
      7. every lane of it finishes a job; a job failed there instead turns this off and raises a flag.
      8. then, and only then, the next machine: ONE AT A TIME, so the fleet keeps its other lanes.

    THE RULES: "auto_restart" is on in config.json (off unless set: `auto-restart on`); the machine
    has the restart rule; no machine is restarting, nothing is draining or shutting down; none of its
    lanes is set aside by a person (a restart ends by taking every lane back); it was not restarted
    by this within auto_restart_gap_h (20); and a card's segment in hand has run auto_restart_cuda_s
    (1500) or more, so the CPU lane beside it does not stand idle a whole segment waiting."""
    cfg = q.config()
    if not cfg.get("auto_restart") or q.flag("STOP_ADDING") or q.flag("SHUTDOWN") or q.flag("STOP_NOW"):
        return
    if any(h.get("restarting") or h.get("leaving") for h in cfg["hosts"]):
        return
    record = load_json(q.p("auto-restart.json")) or {}
    # THE ONE BEFORE MUST HAVE WORKED SINCE: every lane of the machine restarted last has finished a
    # job after it came back, and failed none. A kernel that came up without its card's driver fails
    # its first segment; the next machine is then not sent the same way, and a flag says why.
    prev = record.get("_last")
    if prev and any(h["name"] == prev for h in cfg["hosts"]):
        lanes = {h["name"] for h in cfg["hosts"] if prev in (h["name"], h.get("lane_of")) and not h.get("paused")}
        ok, bad, back, back_t = set(), None, False, 0.0
        try:
            with open(q.p("events.jsonl"), "rb") as f:
                f.seek(max(0, os.path.getsize(q.p("events.jsonl")) - 400000))
                tail = f.read().decode("utf-8", "replace").splitlines()[1:]
        except OSError:
            tail = []
        for line in tail:
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get("event") == "machine back from restart" and e.get("host") == prev:
                ok, bad, back = set(), None, True
                try:
                    back_t = time.mktime(time.strptime(e.get("t", ""), "%Y-%m-%dT%H:%M:%S"))
                except ValueError:
                    back_t = 0.0
            elif back and e.get("host") in lanes and e.get("event") == "done":
                ok.add(e["host"])
            elif back and e.get("host") in lanes and e.get("event") == "failed":
                bad = e.get("job")
        if bad:
            q.notice("restart", "%s failed a job (%s) after its restart: no other machine is restarted by itself until this is acknowledged and `auto-restart on` is given again"
                     % (prev, bad), key="auto-restart-failed:%s:%s" % (prev, record.get(prev, {}).get("t")))
            cfg["auto_restart"] = False
            save_config(q, cfg)
            q.event("auto-restart", on=False, why="%s failed %s after its restart" % (prev, bad))
            return
        # A lane with nothing to take proves nothing either way: after auto_restart_settle_h (2) it is
        # no longer waited for.
        if back and lanes - ok and now() - back_t < 3600 * cfg.get("auto_restart_settle_h", 2):
            return
        if not back and now() - record.get(prev, {}).get("t", 0) < 86400:
            return  # not back yet, or its return is older than the events read: a day at most
    for main in cfg["hosts"]:
        m = main["name"]
        if main.get("lane_of") or not main.get("reboot") or main.get("target") == "-" and not main.get("boot_id_cmd"):
            continue
        ls = [h for h in cfg["hosts"] if m in (h["name"], h.get("lane_of"))]
        r = q.heat.get(m)
        why = r and now() - r["t"] < 600 and r.get("boot_waits")
        if not why or any(h.get("paused") for h in ls):
            continue
        last = record.get(m) or {}
        if last.get("why") == why:
            q.notice("restart", "%s was restarted because %s, and it still says so: it is not restarted again for that (read /var/log/fleet-update.log there)"
                     % (m, why), key="auto-restart:%s:%s" % (m, why))
            continue
        if now() - last.get("t", 0) < 3600 * cfg.get("auto_restart_gap_h", 20):
            continue
        young = [h["name"] for h in ls if "cuda" in h.get("caps", []) and lane_file(q, h["name"]).get("job")
                 and now() - lane_file(q, h["name"]).get("since", now()) < cfg.get("auto_restart_cuda_s", 1500)]
        if young:
            continue
        press_restart(cfg, m, auto=why)
        save_config(q, cfg)
        record[m] = {"why": why, "t": now(), "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
        record["_last"] = m
        with open(q.p(".auto-restart.json.tmp"), "w") as f:
            json.dump(record, f)
        os.replace(q.p(".auto-restart.json.tmp"), q.p("auto-restart.json"))
        q.event("machine restarting", host=m, auto=why)
        return  # one at a time


def leave_when_done(q):
    """Finish, then remove: a machine marked leaving takes nothing new (it is paused), and once none
    of its lanes has a job in hand it goes to the bench as Remove sends it. Nothing is sent back,
    because nothing was cut. Run at each keeper beat."""
    cfg = q.config()
    leaving = sorted({h.get("lane_of", h["name"]) for h in cfg["hosts"] if h.get("leaving")})
    if not leaving:
        return
    busy = {os.path.basename(os.path.dirname(j["_file"])) for j in q.jobs_in("running")}
    for name in leaving:
        ls = [h for h in cfg["hosts"] if name in (h["name"], h.get("lane_of"))]
        if any(h["name"] in busy for h in ls):
            continue
        cfg["hosts"] = [h for h in cfg["hosts"] if h not in ls]
        for h in ls:
            h.pop("leaving", None)
        cfg["bench"] = [b for b in cfg.get("bench", []) if name not in (b["name"], b.get("lane_of"))] + ls
        save_config(q, cfg)
        q.event("machine removed", host=name, why="finished the jobs in hand")


def send_back(q, cfg, which):
    """The running jobs `which` picks go back on the queue at the keeper's next beat."""
    if not keeper_alive(q):
        return 0
    n = 0
    for j in q.jobs_in("running"):
        if which(j, os.path.basename(os.path.dirname(j["_file"]))):
            open(q.p("send-back", j["id"]), "w").close()
            n += 1
    return n


def autostart(q):
    """The console opening (Paul, 8 November: "when you launch orrery it would implicitly resume or
    start"). THE KEEPER STARTS UNLESS A PERSON STOPPED IT. A cut leaves no switch behind -- the
    power took the keeper mid-beat -- while every stop a person makes does: STOP_NOW, SHUTDOWN, or a
    drain (STOP_ADDING) that has run out of work. Those wait for Start, because a console that undid
    a stop each time it opened would make Stop a suggestion (30 October: the queue stopped for days
    while the brain was redesigned)."""
    pid = keeper_alive(q)
    if pid:
        print("the keeper is running (pid %d)" % pid)
        return
    if q.flag("STOP_NOW") or q.flag("SHUTDOWN"):
        print("stopped by a person: the keeper waits for Start")
        return
    if q.flag("STOP_ADDING") and not q.jobs_in("queue") and not q.jobs_in("running"):
        print("drained by a person and finished: the keeper waits for Start")
        return
    q.event("autostart", why="the console opened and no keeper ran")
    ensure(q)


def check_restart(q):
    if q.flag("SHUTDOWN") or q.flag("STOP_NOW"):
        sys.exit("Restart blocked while stopping or shutting down. Press Resume first.")


def resume(q):
    # A live keeper can be draining for hours. Its main loop recreates
    # exited lanes once SHUTDOWN clears. STOP_NOW, however, ends the keeper.
    if keeper_alive(q) and q.flag("STOP_NOW"):
        sys.exit("The keeper is stopping. Press Resume when it has exited.")
    for f in ("STOP_ADDING", "SHUTDOWN", "STOP_NOW"):
        try:
            os.remove(q.p(f))
        except FileNotFoundError:
            pass
    q.event("resume")
    ensure(q)


def never_answered(q, name, ls):
    """Why NAME is not added, or None if it may be. A NAME THAT HAS NEVER ANSWERED IS NOT A MACHINE YET
    (Paul, 14 December: "Refuse, with an override"). On 5 December `xianjiang` was added, a misspelling of
    xinanjiang whose probe had already said "Could not resolve hostname"; it took a lane, never answered,
    and for nine days the planner waited on it for the line's build, so no proof was asked and nothing
    reached main. `pukuki`, for pukaki, came in the same way three times. A machine is known by its
    address: if any record at that address holds a probe's facts it has answered once, and it is added
    as before, switched off or not. If none does, it is asked now, and added only if it answers."""
    try:
        reg = json.load(open(q.p("machines.json")))
    except (OSError, ValueError):
        reg = {}
    targets = {h.get("target") for h in ls if h.get("target")}
    if (reg.get(name) or {}).get("target"):
        targets.add(reg[name]["target"])
    if not targets or "-" in targets or any(m.get("facts") for m in reg.values() if isinstance(m, dict) and m.get("target") in targets):
        return None
    heard = ""
    for t in sorted(targets):
        try:
            r = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", t, "true"], capture_output=True, text=True, timeout=20)
        except (OSError, subprocess.TimeoutExpired):
            heard = "no answer in 20 seconds"
            continue
        if r.returncode == 0:
            return None
        heard = (r.stderr.strip().splitlines() or ["no answer"])[-1]
    return ("%s is NOT added: no machine at %s has ever answered a probe, and none answers now (%s). If the name is misspelled, forget it: "
            "fleet-queue.py QUEUE forget %s. To add it all the same: fleet-queue.py QUEUE machine %s add anyway" % (
                name, ", ".join(sorted(targets)), heard, name, name))


def machine(q, name, how, at_once=False, every=False):
    cfg = q.config()
    mine = lambda h: name in (h["name"], h.get("lane_of"))
    ls = [h for h in cfg["hosts"] if mine(h)]
    anyway = how == "add anyway"
    if anyway:
        how = "add"
    if how == "add":
        if ls:
            sys.exit("%s is already in the queue" % name)
        ls = [h for h in cfg.get("bench", []) if mine(h)]
        if ls:
            cfg["bench"] = [h for h in cfg["bench"] if not mine(h)]
        else:
            try:
                m = json.load(open(q.p("machines.json")))[name]
            except (OSError, ValueError, KeyError):
                sys.exit("%s is on neither the bench nor machines.json: add it on the Machines screen first" % name)
            facts = m.get("facts", {})
            h = {"name": name, "target": m["target"], "caps": ["cpu", "gpu"] if facts.get("gpu") else ["cpu"], "nice": 10}
            if facts.get("poweroff"):
                h["poweroff"] = facts["poweroff"]
            ls = [h]
        why = None if anyway else never_answered(q, name, ls)
        if why:
            q.event("machine not added", host=name, why=why)
            sys.exit(why)
        for h in ls:
            h.pop("paused", None)
        cfg["hosts"] += ls
        save_config(q, cfg)
        q.event("machine added", host=name, **({"anyway": True} if anyway else {}))
        print("%s is in the queue; its lane starts at the keeper's next beat" % name)
        return
    if not ls:
        sys.exit("%s is not in the queue" % name)
    if how.startswith("cpus"):
        # "cpus N": its CPU lanes' jobs told N CPUs, a power of two no more than it has; "cpus all" lifts it.
        word = how.split()[1] if " " in how else ""
        try:
            cores = int((json.load(open(q.p("machines.json"))).get(name, {}).get("facts") or {}).get("cpus") or 0)
        except (OSError, ValueError):
            cores = 0
        if word == "all":
            n = None
        elif word.isdigit() and int(word) in CPU_STEPS and (not cores or int(word) <= cores):
            n = int(word)
        else:
            sys.exit("cpus is 1, 2, 4, 8 ... (a power of two) up to %s, or all" % (cores or "its cores"))
        for h in ls:
            if "cuda" in h.get("caps", []):
                continue
            if n:
                h["cpus"] = n
            else:
                h.pop("cpus", None)
        save_config(q, cfg)
        q.event("machine cpus", host=name, cpus=n or "all")
        print("%s's jobs are told %s CPUs from its next job" % (name, n or "all its"))
        return
    if how == "remove":
        # REMOVE IS AT ONCE (Paul, 7 November: "when I remove a computer, it stops computation, and
        # places its job back in the queue"). It used to leave after the job in hand, and a GPU
        # island, whose jobs are half-hour segments one after another, went on computing on a machine
        # the console showed as gone. What its lanes run goes back on the queue, as Stop now sends it
        # (an island's segment loses the generations since its last save), and it is on the bench
        # before the jobs are cut. The gentle way out is Finish, then remove: `finish`, below.
        names = {h["name"] for h in ls}
        cfg["hosts"] = [h for h in cfg["hosts"] if not mine(h)]
        for h in ls:
            h.pop("leaving", None)
            h.pop("restarting", None)
        cfg["bench"] = [h for h in cfg.get("bench", []) if not mine(h)] + ls
        save_config(q, cfg)
        q.event("machine removed", host=name)
        back = send_back(q, cfg, lambda j, lane: lane in names)
        n = rehome(q, cfg)
        print("%s leaves the queue now%s; Add brings it back%s" % (
            name, ", %d running job(s) back on the queue" % back if back else "", "; %d queued job(s) pinned to it moved" % n if n else ""))
        return
    if how == "finish":
        # FINISH, THEN REMOVE (Paul, 7 November: "a pause then stop button ... stop taking new jobs,
        # and stop accepting new endless jobs"). A pause now, nothing new, island segments
        # included, and a mark: the keeper's beat (leave_when_done) moves it to the bench once none
        # of its lanes has a job in hand. Nothing is cut, so an island ends on a saved segment.
        names = {h["name"] for h in ls}
        for h in ls:
            h["paused"] = True
            h["leaving"] = True
            h.pop("restarting", None)
        save_config(q, cfg)
        q.event("machine finishing", host=name)
        n = rehome(q, cfg)
        busy = [j for j in q.jobs_in("running") if os.path.basename(os.path.dirname(j["_file"])) in names]
        print("%s takes nothing new and leaves the queue %s%s" % (
            name, "when its %d job(s) in hand end" % len(busy) if busy else "at the keeper's next beat: nothing is in hand",
            "; %d queued job(s) pinned to it moved" % n if n else ""))
        return
    if how == "restart":
        check_restart(q)
        main = next((h for h in ls if h["name"] == name), None)
        if not main or not main.get("reboot"):
            sys.exit("%s has no restart rule: apply \"Let the fleet power it off and restart it\" on Machines, "
                     "then Probe it" % name)
        names = {h["name"] for h in ls}
        if (main.get("restarting") or {}).get("stage", "finishing") != "finishing":
            sys.exit("%s is restarting already" % name)
        press_restart(cfg, name, **({"all": True} if every else {}))
        save_config(q, cfg)
        q.event("machine restarting", host=name, now=bool(at_once))
        back = send_back(q, cfg, lambda j, lane: lane in names) if at_once else 0
        busy = [j for j in q.jobs_in("running") if os.path.basename(os.path.dirname(j["_file"])) in names]
        print("%s takes nothing new; %s its files are saved here and it restarts, and is as it was when it is back%s" % (
            name, "with its jobs sent back," if at_once else ("after its %d job(s) in hand" % len(busy) if busy else "at the keeper's next beat"),
            " (%d back on the queue)" % back if back else ""))
        return
    for h in ls:
        # Each of these keeps the machine in the queue, so each takes back a Finish's leaving, and a
        # Restart not yet sent (one sent is the machine's own to finish).
        h.pop("leaving", None)
        if how in ("resume", "pause", "stop"):
            h.pop("restarting", None)
        if how == "resume":
            h.pop("paused", None)
        elif how in ("pause", "stop"):
            h["paused"] = True
        else:
            sys.exit("machine NAME pause|finish|stop|resume|remove|add|restart [now]")
    save_config(q, cfg)
    q.event("machine " + how, host=name)
    n = rehome(q, cfg) if how != "resume" else 0
    if n:
        print("%d queued job(s) pinned to %s moved to another machine" % (n, name))
    if how == "resume":
        print("%s takes work again" % name)
    elif how == "stop":
        names = {h["name"] for h in ls}
        n = send_back(q, cfg, lambda j, lane: lane in names)
        print("%s stopped: %d running jobs go back on the queue" % (name, n))
    else:
        print("%s paused: the job in hand finishes, nothing new starts" % name)


def assign(q, name, project, how):
    cfg = q.config()
    if project not in projects_of(cfg) or how not in ("on", "off"):
        sys.exit("assign NAME PROJECT on|off; the projects are %s" % ", ".join(projects_of(cfg)))
    ls = [h for h in cfg["hosts"] if name in (h["name"], h.get("lane_of"))]
    if not ls:
        sys.exit("%s is not in the queue" % name)
    for h in ls:
        off = [p for p in h.get("off", []) if p != project] + ([project] if how == "off" else [])
        if off:
            h["off"] = off
        else:
            h.pop("off", None)
    save_config(q, cfg)
    q.event("assigned", host=name, project=project, to=how)
    print("%s %s %s: the job in hand finishes either way" % (name, "takes" if how == "on" else "no longer takes", project))


def project(q, name, how):
    cfg = q.config()
    if name not in projects_of(cfg) or how not in ("pause", "stop", "resume"):
        sys.exit("project NAME pause|stop|resume; the projects are %s" % ", ".join(projects_of(cfg)))
    paused = [p for p in cfg.get("paused_projects", []) if p != name] + ([] if how == "resume" else [name])
    cfg["paused_projects"] = paused
    save_config(q, cfg)
    q.event("project " + how, project=name)
    if how == "stop":
        n = send_back(q, cfg, lambda j, lane: project_of(cfg, j) == name)
        print("%s stopped everywhere: %d running jobs go back on the queue" % (name, n))
    else:
        print("%s %s" % (name, "takes work again" if how == "resume" else "paused: what runs finishes, nothing new starts"))


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    q = Queue(argv[0])
    cmd = argv[1]
    if cmd == "start":
        # A keeper that restarted itself is this process: its pid is ours.
        if keeper_alive(q) and keeper_alive(q) != os.getpid():
            sys.exit("a keeper is already running (pid %s)" % keeper_alive(q))
        for f in ("STOP_NOW", "SHUTDOWN"):
            try:
                os.remove(q.p(f))
            except OSError:
                pass
        keeper(q)
    elif cmd == "ensure":
        ensure(q)
    elif cmd == "autostart":
        autostart(q)
    elif cmd == "resume":
        resume(q)
    elif cmd == "machine":
        if len(argv) < 4:
            sys.exit("machine NAME pause|finish|stop|resume|remove|add [anyway]|restart [now]|cpus N")
        machine(q, argv[2], " ".join(argv[3:5]) if argv[3] == "cpus" or argv[3:5] == ["add", "anyway"] else argv[3], at_once=argv[4:5] == ["now"] and argv[3] == "restart")
    elif cmd == "assign":
        if len(argv) < 5:
            sys.exit("assign NAME PROJECT on|off")
        assign(q, argv[2], argv[3], argv[4])
    elif cmd == "project":
        if len(argv) < 4:
            sys.exit("project NAME pause|stop|resume")
        project(q, argv[2], argv[3])
    elif cmd == "temps":
        # Each machine's last reading (the keeper reads them each temp_s); `temps now` reads them here
        # and keeps nothing: the hot spells are the keeper's.
        cfg = q.config()
        if "now" in argv[2:]:
            seen = set()
            for h in cfg["hosts"]:
                if machine_of(h) not in seen:
                    seen.add(machine_of(h))
                    r = read_heat(cfg, working(cfg, h))
                    if r:
                        q.heat[machine_of(h)] = heat_limits(cfg, h, r)
            temps = q.heat
        else:
            temps = load_json(q.p("temps.json")) or {}
        for m, r in sorted(temps.items()):
            print("%-14s %-34s %s%s" % (m, heat_words(r), "disk %.0f  " % r["disk"] if r.get("disk") is not None else "",
                                        "HOT, cooling" if r.get("cooling") else "read %s ago" % took(now() - r["t"])))
    elif cmd == "plan-now":
        # The keeper plans when runs/ changes: every keeper, this one and
        # those from before the button.
        os.makedirs(q.p("runs"), exist_ok=True)
        os.utime(q.p("runs"))
        q.event("plan asked")
        print("the keeper asks the planner for work at its next beat")
    elif cmd == "restart":
        restart_keeper(q)
    elif cmd == "health":
        h = health(q)
        if "--json" in argv:
            print(json.dumps(h, indent=1))
        else:
            for c in h:
                print("%-4s %-10s %s" % ({"ok": "ok", "warn": "LOOK", "bad": "BAD"}[c["level"]], c["name"], c["text"]))
    elif cmd == "stop-adding":
        open(q.p("STOP_ADDING"), "w").close()
        q.event("stop adding")
        print("adding stopped: the queue drains, then results are collected and the keeper ends")
    elif cmd == "resume-adding":
        for f in ("STOP_ADDING",):
            try:
                os.remove(q.p(f))
            except OSError:
                pass
        q.event("resume adding")
        print("adding again")
    elif cmd == "stop-now":
        open(q.p("STOP_NOW"), "w").close()
        q.event("stop now")
        print("stopping now: running jobs are stopped, results collected, the keeper ends")
    elif cmd == "stop-job":
        if len(argv) < 3:
            sys.exit("stop-job ID")
        jid = argv[2]
        waiting = [j for j in q.jobs_in("queue") if j["id"] == jid]
        if waiting:
            os.rename(waiting[0]["_file"], q.p("stopped", os.path.basename(waiting[0]["_file"])))
            q.event("job stopped", job=jid, was="queued")
            print("%s left the queue" % jid)
        elif any(j["id"] == jid for j in q.jobs_in("running")):
            open(q.p("stop-job", jid), "w").close()
            q.event("stop job", job=jid)
            print("%s stops at the keeper's next beat; its lane goes on to the next job" % jid)
        else:
            sys.exit("%s is neither queued nor running" % jid)
    elif cmd == "shutdown-now":
        open(q.p("STOP_ADDING"), "w").close()
        open(q.p("SHUTDOWN"), "w").close()
        q.event("shutdown now")
        print("shutting the fleet down: nothing new starts; each machine finishes its job, reports, then powers off")
    elif cmd == "sync":
        cfg = q.config()
        r = subprocess.run(["bash", "-c", "%s sync" % cfg["planner"]], text=True)
        sys.exit(r.returncode)
    elif cmd == "now":
        # Do it now: the planner syncs, then promotes the strongest current
        # candidate (tested, its families read, pushed in auto mode), or
        # re-reads the strongest older ones on today's defaults.
        cfg = q.config()
        r = subprocess.run(["bash", "-c", "%s now" % cfg["planner"]], text=True)
        sys.exit(r.returncode)
    elif cmd == "resolve":
        # The local line (promotions that self-modified, without push
        # permission or with auto mode off) pushed to main, from a machine
        # that can push.
        cfg = q.config()
        r = subprocess.run(["bash", "-c", "%s resolve" % cfg["planner"]], text=True)
        sys.exit(r.returncode)
    elif cmd == "new":
        if len(argv) < 3:
            sys.exit("new KIND [key=value ...]")
        os.makedirs(q.p("runs"), exist_ok=True)
        n = 1 + max([int(f[1:5]) for f in os.listdir(q.p("runs")) if f[:1] == "r" and f[1:5].isdigit()] or [0])
        rid = "r%04d" % n
        params = dict(kv.split("=", 1) for kv in argv[3:] if "=" in kv)
        with open(q.p("runs", rid + ".json"), "w") as f:
            json.dump({"kind": argv[2], "params": params, "asked": time.strftime("%Y-%m-%dT%H:%M:%S")}, f, indent=1)
        q.event("run asked", run=rid, kind=argv[2], params=params)
        print("%s: %s asked; the planner turns it into jobs at its next top-up" % (rid, argv[2]))
    elif cmd == "runs":
        r = subprocess.run(["bash", "-c", "%s runs" % q.config()["planner"]], text=True)
        sys.exit(r.returncode)
    elif cmd == "approve":
        # Paul's word on a prepared promotion: the planner moves main to it.
        # WHY IT FAILED IS KEPT (Paul, 14 December: "Event and a flag"). On 13 December "To main" was pressed
        # for six promotions in four seconds and failed six times; the planner's words went to a pipe
        # nobody read, the record said "approve failed" six times, and the cause was never found. What
        # the planner says is passed on as before, and its last line is kept in the event and raised as
        # one flag a run and a reason.
        r = subprocess.run(["bash", "-c", "%s approve %s" % (q.config()["planner"], shlex.quote(argv[2]))], text=True, capture_output=True)
        sys.stdout.write(r.stdout)
        sys.stderr.write(r.stderr)
        if r.returncode == 0:
            q.event("approved", run=argv[2])
        else:
            said = [l.strip() for l in r.stderr.splitlines() if l.strip()] or [l.strip() for l in r.stdout.splitlines() if l.strip()]
            why = said[-1][:300] if said else "the planner ended with status %d and said nothing" % r.returncode
            q.event("approve failed", run=argv[2], why=why, status=r.returncode)
            q.notice("tomain", "To main for %s failed: %s" % (argv[2], why), key="tomain:%s:%s" % (argv[2], why[:80]))
        sys.exit(r.returncode)
    elif cmd == "flags":
        fl = q.flags(every="--all" in argv)
        if "--json" in argv:
            print(json.dumps(fl, indent=1))
        elif "--brief" in argv:
            if fl:
                print("orrery %s: %d flag(s) not acknowledged" % (os.path.basename(q.d.rstrip("/")), len(fl)))
                for f in fl:
                    print("  [%s] %s %s: %s" % (f["id"], f["t"][11:16], f["kind"], f["text"]))
        else:
            for f in fl:
                print("%s %s %-10s %s%s" % (f["id"], f["t"], f["kind"], f["text"], "  (acknowledged by %s)" % f["ack"]["by"] if f.get("ack") else ""))
    elif cmd == "restart-all":
        check_restart(q)
        # FINISH ALL, THEN REBOOT (Paul, 15 November: "lets organize future finish all then reboot. or
        # finish all then shutdown"): Restart pressed for every machine that has the rule, all at once;
        # each reboots after its own jobs in hand, one machine away at a time, and is as it was when it
        # is back, the queue and the keeper running throughout. A machine resting or set aside restarts
        # too, and rests on (15 December: "lets restart all of the fleet if we can"). Finish all, then
        # shut down, is `shutdown`.
        cfg = q.config()
        mains = [h for h in cfg["hosts"] if not h.get("lane_of")]
        names = [h["name"] for h in mains if h.get("reboot") and (h.get("target") != "-" or h.get("boot_id_cmd"))]
        for h in mains:
            if h["name"] in names and (h.get("restarting") or {}).get("stage", "finishing") == "finishing":
                machine(q, h["name"], "restart", every=True)
        left = [h["name"] for h in mains if h["name"] not in names]
        if left:
            print("not restarted (no restart rule, or this Mac): %s" % ", ".join(left))
    elif cmd == "auto-restart":
        # auto-restart on|off: whether a machine with a boot waiting is restarted by the keeper, after
        # its job in hand, one machine at a time (auto_restart). Off unless set.
        if len(argv) < 3 or argv[2] not in ("on", "off"):
            print("auto-restart is %s" % ("on" if q.config().get("auto_restart") else "off"))
        else:
            cfg = q.config()
            cfg["auto_restart"] = argv[2] == "on"
            save_config(q, cfg)
            q.event("auto-restart", on=cfg["auto_restart"])
            print("auto-restart is %s" % argv[2])
    elif cmd in ("auto", "rotation"):
        # auto on|off: whether candidates promote themselves; rotation on|off:
        # whether auto mode asks one of each kind of run in turn. The plan
        # reads config.json's "auto" and "rotation", each on unless false.
        key = cmd
        if len(argv) < 3 or argv[2] not in ("on", "off"):
            print("%s is %s" % (key, "on" if q.config().get(key, True) is not False else "off"))
        else:
            cfg = json.load(open(q.p("config.json")))
            cfg[key] = argv[2] == "on"
            with open(q.p("config.json.tmp"), "w") as f:
                json.dump(cfg, f, indent=1)
            os.replace(q.p("config.json.tmp"), q.p("config.json"))
            q.event(key, on=cfg[key])
            print("%s is %s" % (key, argv[2]))
    elif cmd == "progress":
        for f in q.progress():
            print("%s %-10s %s" % (f["t"], f["kind"], f["text"]))
    elif cmd == "ack":
        by = argv[argv.index("--by") + 1] if "--by" in argv else os.environ.get("USER", "someone")
        n = q.ack(argv[2], by)
        print("%d flag(s) acknowledged" % n)
    elif cmd == "push-check":
        # Can this coordinator push the project's branch (Approve is a push)?
        r = subprocess.run(["bash", "-c", "%s push-check" % q.config()["planner"]], text=True)
        sys.exit(r.returncode)
    elif cmd == "cancel":
        rid = argv[2]
        try:
            os.rename(q.p("runs", rid + ".json"), q.p("runs", rid + ".cancelled"))
        except OSError:
            sys.exit("no run %s" % rid)
        n = 0
        for j in q.jobs_in("queue"):
            if j["id"].startswith(rid + "-"):
                os.rename(j["_file"], q.p("stopped", os.path.basename(j["_file"])))
                n += 1
        q.event("run cancelled", run=rid, dropped=n)
        print("%s cancelled: %d queued jobs left the queue; running ones finish" % (rid, n))
    elif cmd == "status":
        s = status(q)
        if "--json" in argv:
            print(json.dumps(s, indent=1))
        else:
            print("%s  (keeper %s)" % (s["state"], s["keeper_pid"] or "not running"))
            for k, c in sorted(s["counts"].items()):
                print("  %-10s %s" % (k, "  ".join("%s %d" % (x, c.get(x, 0)) for x in ("queue", "running", "done", "failed", "stopped"))))
            for l in s["lanes"]:
                print("  %-12s %-10s %s" % (l["host"], l.get("state"), l.get("title") or ""))
    elif cmd == "add":
        for path in argv[2:]:
            with open(path) as f:
                jobs = json.load(f)
            for j in (jobs if isinstance(jobs, list) else [jobs]):
                print(("added " if q.add(j) else "already known ") + j["id"])
    else:
        # THE CONSOLE'S VERBS THAT RUN A TOOL (nets, growth, recordings, bridge, montage, videos, and every
        # verb added after) live in fleet-verbs.py, read fresh each time: a new button changes that file,
        # not this one, so the keeper does not restart for it (Paul, 4 November: "making blockages
        # minimized"; seven restarts had thrown away 71 jobs in two days, most for a new verb).
        verbs = fleet_verbs()
        if verbs and cmd in verbs.VERBS:
            verbs.VERBS[cmd](q, argv)
            return
        sys.exit(__doc__)


def fleet_verbs():
    import importlib.util
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fleet-verbs.py")
    if not os.path.exists(path):
        return None
    spec = importlib.util.spec_from_file_location("fleet_verbs", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


if __name__ == "__main__":
    main(sys.argv[1:])
