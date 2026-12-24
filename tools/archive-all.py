#!/usr/bin/env python3
"""archive-all.py plan | stage [SECTION ...] | sums -- everything on three Blu-rays.

Paul, 23 December: "I want an archive ... a clone of all the vonglurt repos and treadcore.org and
orreryq.com and an export of the important ssh keys, and pictures of the current running orrery fleet
... the steady heat ... and the radbeeper stats ... Our goal is 2 disks ... a full archive of vonglurt
and copal scripts and the training, and all the config files on this Mac, enough to do a build and
verify its operation with config files as backup." Then: the films too ("they are reproducible by
scripts? ... let's still burn them, but not check them in"), the narration recordings skipped (the
films carry the voice, teleprompt.py remakes it), the SSH keys as plain copies (his choice), nothing
moved out of ~/code.

THREE DISCS, A FOLDER EACH IN ~/Downloads, burned with the Blu-ray Archiver ("Other Folder..."):

    Orrery-Archive   disc 1, the training record: PACK-001 to PACK-049 (staged 23 December).
    Orrery-Code      disc 2, everything else that is not a film:
        github/      every repository of vonglurt, treadcore and copallinux, a git bundle each
                     (`git clone file.bundle` gives the repository back, every branch and tag).
                     orreryq.com is treadcore/orreryq (the site is the repository's root);
                     treadcore.org is treadcore/treadcore.
        local/       what this Mac has that GitHub does not: each checkout's own branches (orrery's
                     line, orrery/accepted, lives only in ~/code/treadcore), the repositories with no
                     remote, and every checkout's uncommitted and untracked files.
        folders/     the folders in ~/code that are not git repositories, a tar each, without build
                     output (target/, .venv/, node_modules/).
        mac/         this Mac's configuration: shell, git, ssh config and KEYS (plain copies, Paul's
                     choice: keep this disc as you would keep the keys), ~/.copal (the fleet's CA and
                     operator key), ~/.config, Orrery's settings, launch agents, Claude's settings and
                     memory, a Brewfile and the versions of every tool a build needs.
        queue/       the training queue's state that the packs do not hold: the hearth, the
                     telemetry, Parliament Chess, the GPU homes, the vault, the generation record.
        training/    the packs made since disc 1 (PACK-050 on), with the manifest and the kit.
        radbeeper/   the counters' logs from saskatchewan, treadcore-vm and this Mac, and a reading.
        pictures/    the fleet as it ran (Paul's screenshots, from ~/Downloads/Orrery-Archive-pictures).
        screen/      the screen recordings: real captures, not reproducible.
        copal/       a working Copal, ready to write to a card or a disk: the PC image (x86_64 UEFI) and
                     the Pi 4 image as .img.xz, the Alpine payloads they are built from, and the netboot
                     server's files (Paul, 23 December: "the netboot, the output of make image ... the PC
                     is an important target ... a working copy burned").
    Orrery-Films     disc 3, the films: ~/code/orrery/output without the narration recordings and the
                     rendered frames (both remade by the scripts) and without the screen recordings.

WHAT IT CHANGES. It writes only into the two disc folders, and runs `fleet-archive.py pack` (which
writes new packs into the queue's archive and deletes nothing). Large files are HARD LINKS, not
copies: no space is used and the originals stay whatever the Archiver moves. Nothing in ~/code is
changed, moved or deleted. A section run again is made again from nothing.

    archive-all.py plan               sizes of every section and disc; writes nothing
    archive-all.py stage              every section (an hour or so: GitHub, then the pack)
    archive-all.py stage github mac   only those sections
    archive-all.py sums               SHA256SUMS and README.txt in each disc folder, and each disc's
                                      burned size measured (hdiutil) against a BD-25

Sections: github local folders mac queue training radbeeper pictures screen copal films.
"""
import datetime
import glob
import json
import os
import shutil
import subprocess
import sys

HOME = os.path.expanduser("~")
CODE = os.path.join(HOME, "code")
DL = os.path.join(HOME, "Downloads")
Q = os.path.join(CODE, "treadcore", "build", "queue", "grove")
ORRERY = os.path.join(CODE, "orrery")
DISC1 = os.path.join(DL, "Orrery-Archive")
DISC2 = os.path.join(DL, "Orrery-Code")
DISC3 = os.path.join(DL, "Orrery-Films")
PICTURES = os.path.join(DL, "Orrery-Archive-pictures")
BD25 = 23.29 * 2 ** 30  # what the Blu-ray Archiver finds usable on a BD-25 (hdiutil sectors)
OWNERS = ("vonglurt", "treadcore", "copallinux")
SKIP_DIRS = ("target", ".venv", "node_modules", "__pycache__", ".DS_Store")
# The queue's state the packs do not hold (fleet-archive.py RAW: results, logs, done, failed, stopped,
# crucible, crucible-hybrid, models, patches, plan, flags, runs, and the loose files, are in the packs).
QUEUE_SKIP = ("results", "logs", "done", "failed", "stopped", "crucible", "crucible-hybrid", "models",
              "patches", "plan", "flags", "runs", "running", "queue", "archive", "leftover", "orphan-rebuilt")
RADBEEPER = [("saskatchewan", "user@saskatchewan", "/var/lib/radbeeper"),
             ("treadcore-vm", "user@192.168.64.39", ".local/share/radbeeper")]
SECTIONS = ("github", "local", "folders", "mac", "queue", "training", "radbeeper", "pictures", "screen", "copal", "films")
COPAL = os.path.join(CODE, "copal", "build")


def say(*a):
    print(*a, flush=True)


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def fresh(path):
    if os.path.isdir(path) and not os.path.islink(path):
        shutil.rmtree(path)
    os.makedirs(path)
    return path


def size_of(path):
    if os.path.isfile(path):
        return os.path.getsize(path)
    total = 0
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            try:
                total += os.lstat(os.path.join(root, f)).st_size
            except OSError:
                pass
    return total


def gb(n):
    return "%.2f GB" % (n / 1e9)


def link(src, dst):
    """A hard link (no space, the original stays); a copy when the two are on different disks."""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def tar_dir(src, out, skip=SKIP_DIRS, base=None):
    """src as an uncompressed tar, build output left out."""
    ex = []
    for s in skip:
        ex += ["--exclude", s]
    base = base or os.path.dirname(src)
    r = run(["tar", "-cf", out] + ex + ["-C", base, os.path.relpath(src, base)])
    if r.returncode:
        say("  tar %s: %s" % (src, r.stderr.strip()[-300:]))


def checkouts():
    """(name, path, is_worktree) of every git checkout at the top of ~/code."""
    out = []
    for d in sorted(os.listdir(CODE)):
        p = os.path.join(CODE, d)
        g = os.path.join(p, ".git")
        if os.path.isdir(g):
            out.append((d, p, False))
        elif os.path.isfile(g):
            out.append((d, p, True))
    return out


def not_git():
    out = []
    for d in sorted(os.listdir(CODE)):
        p = os.path.join(CODE, d)
        if not d.startswith(".") and not os.path.exists(os.path.join(p, ".git")):
            out.append((d, p))
    return out


def repos():
    """[(owner/name, visibility, KB)] on GitHub."""
    out = []
    for o in OWNERS:
        r = run(["gh", "repo", "list", o, "--limit", "500", "--json", "nameWithOwner,visibility,diskUsage"])
        if r.returncode:
            say("  gh repo list %s: %s" % (o, r.stderr.strip()))
            continue
        out += [(x["nameWithOwner"], x["visibility"], x["diskUsage"]) for x in json.loads(r.stdout)]
    return out


def films():
    """[(path, rel)] of the films disc: orrery/output without narration, rendered frames and screen."""
    out = []
    base = os.path.join(ORRERY, "output")
    for root, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if not d.endswith("-frames") and not (root == base and d == "screen")]
        for f in files:
            if f.endswith(".narration.wav") or f == ".DS_Store":
                continue
            p = os.path.join(root, f)
            out.append((p, os.path.relpath(p, base)))
    return out


# ---- the sections -------------------------------------------------------------------------------

def s_github():
    home = fresh(os.path.join(DISC2, "github"))
    work = os.path.join(DL, ".orrery-archive-mirrors")
    os.makedirs(work, exist_ok=True)
    rows = []
    local = {}
    for _, path, wt in checkouts():
        if wt:
            continue
        u = run(["git", "-C", path, "remote", "get-url", "origin"]).stdout.strip()
        key = u.rstrip("/").removesuffix(".git").split("github.com")[-1].lstrip(":/").split("443/")[-1].lower()
        if key and key not in local:
            local[key] = path
    for name, vis, kb in sorted(repos(), key=lambda r: (r[0].lower() not in local, r[2])):
        owner, repo = name.split("/")
        m = os.path.join(work, owner + "--" + repo + ".git")
        say("  %s (%s)" % (name, vis.lower()))
        url = "ssh://git@ssh.github.com:443/%s.git" % name
        if os.path.isdir(m) and not run(["git", "-C", m, "for-each-ref", "--count=1"]).stdout.strip():
            shutil.rmtree(m)  # a clone stopped part way (Ctrl-C): begin it again
        if os.path.isdir(m):
            r = run(["git", "-C", m, "remote", "update", "--prune"])
        else:
            # FROM THE CHECKOUT HERE, THEN ONLY WHAT IT LACKS FROM GITHUB (23 December): the house's link to
            # GitHub gave about 150 KB/s, five hours for 3.1 GB, and most of it (orrery, chancerycursive,
            # copal, treadcore, Parliament Chess) is already in ~/code. --dissociate copies those objects, so
            # the mirror stands alone; its refs are GitHub's own.
            ref = local.get(name.lower())
            r = run(["git", "clone", "--mirror", "-q"] + (["--reference-if-able", ref, "--dissociate"] if ref else []) + [url, m])
            if ref:
                say("    history from %s; the rest from GitHub" % ref)
        if r.returncode:
            say("    could not clone: %s" % r.stderr.strip()[-300:])
            rows.append("%s\t%s\tFAILED" % (name, vis))
            continue
        out = os.path.join(home, "%s--%s.bundle" % (owner, repo))
        r = run(["git", "-C", m, "bundle", "create", out, "--all"])
        v = run(["git", "bundle", "verify", out], cwd=m)
        ok = r.returncode == 0 and v.returncode == 0
        rows.append("%s\t%s\t%s\t%s" % (name, vis, gb(os.path.getsize(out)) if os.path.exists(out) else "-", "verified" if ok else "NOT VERIFIED"))
    with open(os.path.join(home, "REPOSITORIES.tsv"), "w") as f:
        f.write("repository\tvisibility\tbundle\tcheck\n" + "\n".join(rows) + "\n")
    with open(os.path.join(home, "README.txt"), "w") as f:
        f.write("Every GitHub repository of %s, as of %s, a git bundle each.\n\n"
                "To get one back:   git clone OWNER--NAME.bundle NAME\n"
                "Every branch and tag is in it. orreryq.com is treadcore--orreryq (the site is the repository's\n"
                "root, served by GitHub Pages); treadcore.org is treadcore--treadcore.\n" % (", ".join(OWNERS), datetime.date.today()))
    say("  %d repositories" % len(rows))


def s_local():
    home = fresh(os.path.join(DISC2, "local"))
    rows = []
    for name, path, wt in checkouts():
        remotes = run(["git", "-C", path, "remote"]).stdout.split()
        if not wt:
            out = os.path.join(home, name + ".bundle")
            # What GitHub lacks: refs not on any remote (all of it where there is no remote).
            args = ["--all"] + (["--not", "--remotes"] if remotes else [])
            r = run(["git", "-C", path, "bundle", "create", out] + args)
            if r.returncode:
                note = "nothing GitHub lacks" if "empty bundle" in r.stderr else "bundle failed: " + r.stderr.strip()[-120:]
                if os.path.exists(out):
                    os.remove(out)
            else:
                note = "own refs %s%s" % (gb(os.path.getsize(out)), "" if remotes else " (no remote: the whole repository)")
        else:
            note = "worktree (its branch is in its repository's bundle)"
        # Uncommitted: modified, and untracked files git does not ignore.
        files = run(["git", "-C", path, "ls-files", "-m", "-o", "--exclude-standard", "-z"]).stdout.split("\0")
        files = [f for f in files if f and os.path.isfile(os.path.join(path, f))]
        if files:
            lst = os.path.join(home, name + "-uncommitted.list")
            with open(lst, "w") as f:
                f.write("\n".join(files) + "\n")
            run(["tar", "-cf", os.path.join(home, name + "-uncommitted.tar"), "-C", path, "-T", lst])
            note += "; %d uncommitted file(s)" % len(files)
        branch = run(["git", "-C", path, "rev-parse", "--abbrev-ref", "HEAD"]).stdout.strip()
        head = run(["git", "-C", path, "rev-parse", "--short", "HEAD"]).stdout.strip()
        rows.append("%s\t%s\t%s %s\t%s" % (name, ",".join(run(["git", "-C", path, "remote", "get-url", r_]).stdout.strip() for r_ in remotes) or "-", branch, head, note))
        say("  %s: %s" % (name, note))
    with open(os.path.join(home, "CHECKOUTS.tsv"), "w") as f:
        f.write("folder\tremote\tbranch\twhat is here\n" + "\n".join(rows) + "\n")
    with open(os.path.join(home, "README.txt"), "w") as f:
        f.write("What this Mac's checkouts in ~/code had that GitHub did not, %s.\n\n"
                "NAME.bundle: the branches and tags not on any remote (for a repository with no remote, all of it).\n"
                "  With a remote: clone the GitHub bundle first, then   git -C NAME fetch ../local/NAME.bundle '*:*'\n"
                "  With none:     git clone NAME.bundle NAME\n"
                "NAME-uncommitted.tar: modified and untracked files, unpacked over the checkout (tar -xf, inside it).\n"
                "CHECKOUTS.tsv: each folder, its remote, the branch it stood on, and what was kept.\n" % datetime.date.today())


def s_folders():
    home = fresh(os.path.join(DISC2, "folders"))
    for name, path in not_git():
        if os.path.isdir(path):
            say("  %s" % name)
            tar_dir(path, os.path.join(home, name + ".tar"))
        elif os.path.isfile(path):
            link(path, os.path.join(home, name))
    with open(os.path.join(home, "README.txt"), "w") as f:
        f.write("The folders in ~/code that are not git repositories, a tar each (tar -xf NAME.tar), without\n"
                "build output: %s. Loose files are as they were.\n" % ", ".join(SKIP_DIRS))


def s_mac():
    home = fresh(os.path.join(DISC2, "mac"))
    say("  dotfiles, ssh, copal, config, Orrery, Claude")
    for f in (".zshrc", ".zprofile", ".profile", ".bashrc", ".gitconfig", ".gitignore_global"):
        p = os.path.join(HOME, f)
        if os.path.isfile(p):
            shutil.copy2(p, os.path.join(home, "home" + "_" + f.lstrip(".")))
    # ssh: everything but the live sockets (cm-*, hk-*, agent/).
    ssh = os.path.join(HOME, ".ssh")
    for f in sorted(os.listdir(ssh)):
        p = os.path.join(ssh, f)
        if f.startswith(("cm-", "hk-")) or f in ("agent", ".DS_Store"):
            continue
        d = os.path.join(home, "ssh", f)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        if os.path.isdir(p):
            shutil.copytree(p, d)
        elif os.path.isfile(p):
            shutil.copy2(p, d)
    if os.path.isdir(os.path.join(HOME, ".copal")):
        shutil.copytree(os.path.join(HOME, ".copal"), os.path.join(home, "copal"), ignore=shutil.ignore_patterns(".DS_Store"))
    cfg = os.path.join(HOME, ".config")
    if os.path.isdir(cfg):
        tar_dir(cfg, os.path.join(home, "config.tar"), base=HOME)
    for rel in ("Library/Application Support/Orrery", "Library/LaunchAgents", ".cargo/config.toml", ".cargo/config"):
        p = os.path.join(HOME, rel)
        d = os.path.join(home, rel.replace("/", "_").replace(" ", "-"))
        if os.path.isdir(p):
            shutil.copytree(p, d)
        elif os.path.isfile(p):
            shutil.copy2(p, d)
    # Claude: settings, the standing rules and the memory of every project (not the transcripts).
    cl = os.path.join(home, "claude")
    os.makedirs(cl)
    for f in ("settings.json", "CLAUDE.md"):
        p = os.path.join(HOME, ".claude", f)
        if os.path.isfile(p):
            shutil.copy2(p, os.path.join(cl, f))
    for m in glob.glob(os.path.join(HOME, ".claude", "projects", "*", "memory")):
        shutil.copytree(m, os.path.join(cl, "memory", os.path.basename(os.path.dirname(m))))
    say("  Brewfile and versions")
    run(["brew", "bundle", "dump", "--force", "--file", os.path.join(home, "Brewfile")])
    lines = []
    for cmd in (["sw_vers"], ["uname", "-a"], ["xcode-select", "-p"], ["swiftc", "--version"], ["rustc", "--version"],
                ["cargo", "--version"], ["rustup", "show"], ["python3", "--version"], ["git", "--version"], ["gh", "--version"],
                ["brew", "--version"], ["ffmpeg", "-version"], ["xz", "--version"], ["node", "--version"], ["php", "--version"]):
        try:
            r = run(cmd)
            lines.append("$ %s\n%s" % (" ".join(cmd), "\n".join((r.stdout + r.stderr).strip().splitlines()[:6])))
        except OSError:
            lines.append("$ %s\n(not installed)" % " ".join(cmd))
    r = run(["crontab", "-l"])
    lines.append("$ crontab -l\n%s" % (r.stdout.strip() or "(none)"))
    with open(os.path.join(home, "VERSIONS.txt"), "w") as f:
        f.write("\n\n".join(lines) + "\n")
    with open(os.path.join(home, "README.txt"), "w") as f:
        f.write(RESTORE)


def s_queue():
    home = fresh(os.path.join(DISC2, "queue"))
    names = [n for n in sorted(os.listdir(Q)) if n not in QUEUE_SKIP and not n.startswith((".", "keeper.pid", "keeper.beat", "shutdown-cancelled"))]
    say("  %s" % ", ".join(names))
    lst = os.path.join(home, "queue.list")
    with open(lst, "w") as f:
        f.write("\n".join(names) + "\n")
    run(["tar", "-cf", os.path.join(home, "queue-state.tar"), "-C", Q, "-T", lst])
    a = os.path.join(Q, "archive")
    for n in ("generations", "now"):
        if os.path.isdir(os.path.join(a, n)):
            shutil.copytree(os.path.join(a, n), os.path.join(home, n))
    for n in ("generations.json",):
        if os.path.isfile(os.path.join(a, n)):
            shutil.copy2(os.path.join(a, n), os.path.join(home, n))
    with open(os.path.join(home, "README.txt"), "w") as f:
        f.write("The training queue grove (~/code/treadcore/build/queue/grove) as of %s: what its packs do not hold.\n\n"
                "queue-state.tar: %s.\n"
                "generations/: one folder a generation of the brain, its values, evidence and commit; generations.json: every\n"
                "promotion asked for, the failed ones too. now/: the run's settings and ledgers.\n"
                "The raw record (results, game logs, plan, runs, the GPU homes' champions) is in the packs: disc 1 and training/.\n"
                % (datetime.date.today(), ", ".join(names)))


def s_training():
    home = fresh(os.path.join(DISC2, "training"))
    say("  fleet-archive.py pack (xz on every core): what no pack holds yet")
    r = subprocess.run([sys.executable, os.path.join(ORRERY, "tools", "fleet-archive.py"), Q, "pack"])
    if r.returncode:
        say("  the pack stopped: %d" % r.returncode)
    subprocess.run([sys.executable, os.path.join(ORRERY, "tools", "fleet-archive.py"), Q, "kit"], stdout=subprocess.DEVNULL)
    packs = os.path.join(Q, "archive", "packs")
    # Disc 1's packs wherever the Blu-ray Archiver has them: still staged, moved into its dated disc folder,
    # or burned (Burned/); and any pack fleet-archive.py has been told was burned.
    on_disc1 = set()
    for d in [DISC1] + glob.glob(DISC1 + "-*") + glob.glob(os.path.join(DL, "Burned", os.path.basename(DISC1) + "*")):
        if os.path.isdir(d):
            on_disc1 |= set(os.listdir(d))
    try:
        with open(os.path.join(Q, "archive", "packs", "BURNED.tsv")) as f:
            on_disc1 |= {l.split("\t")[0] for l in f if l.startswith("PACK-")}
    except OSError:
        pass
    n = 0
    for f in sorted(os.listdir(packs)):
        p = os.path.join(packs, f)
        if f.startswith("PACK-") and f.endswith(".tar.xz"):
            if f not in on_disc1:
                link(p, os.path.join(home, f))
                n += 1
        elif os.path.isfile(p) and not f.endswith(".part") and f != ".DS_Store":
            shutil.copy2(p, os.path.join(home, f))  # copies: the nightly pack appends to MANIFEST and COUNTS in place
    say("  %d new pack(s)" % n)


def s_radbeeper():
    home = fresh(os.path.join(DISC2, "radbeeper"))
    for name, target, path in RADBEEPER:
        say("  %s" % name)
        with open(os.path.join(home, name + ".tar"), "wb") as out:
            r = subprocess.run(["ssh", "-o", "ConnectTimeout=10", target, "tar -cf - -C %s ." % path], stdout=out, stderr=subprocess.PIPE)
        if r.returncode:
            say("    %s: %s" % (name, r.stderr.decode(errors="replace").strip()[-200:]))
    r = run(["ssh", "-o", "ConnectTimeout=10", "user@saskatchewan", "~/.local/bin/radbeeper now --json"])
    if r.returncode == 0:
        with open(os.path.join(home, "now-saskatchewan.json"), "w") as f:
            f.write(r.stdout)
    mac = os.path.join(HOME, ".local", "share", "radbeeper")
    if os.path.isdir(mac):
        tar_dir(mac, os.path.join(home, "mac.tar"), skip=("radbeeper-bin",))
    with open(os.path.join(home, "README.txt"), "w") as f:
        f.write("The GMC-320 counters' logs as of %s: cpm-SERIAL-YYYY-MM.tsv (counts), temp-SERIAL-YYYY-MM.tsv (the room's\n"
                "temperature, 85.0 = not read yet), spectrum-YYYY-MM.tsv, random-*. saskatchewan holds both counters since\n"
                "16 November; treadcore-vm and the Mac held the Re 4.26 before. now-saskatchewan.json: a reading at staging.\n"
                "The program is github/vonglurt--radbeeper.bundle.\n" % datetime.date.today())


def s_pictures():
    home = fresh(os.path.join(DISC2, "pictures"))
    if os.path.isdir(PICTURES):
        for f in sorted(os.listdir(PICTURES)):
            if not f.startswith("."):
                link(os.path.join(PICTURES, f), os.path.join(home, f))
    with open(os.path.join(home, "README.txt"), "w") as f:
        f.write("The Orrery console as the fleet ran, 23 December 2026: the Queue's Timeline (six hours of every machine's\n"
                "work, the fleet at 1,610 W) and Machines > Heat > Hearth (the room held at 26.6 C against its 27.7 C target).\n")
    say("  %d picture(s)" % (len(os.listdir(home)) - 1))


def s_screen():
    home = fresh(os.path.join(DISC2, "screen"))
    src = os.path.join(ORRERY, "output", "screen")
    if os.path.isdir(src):
        for f in sorted(os.listdir(src)):
            if not f.startswith("."):
                link(os.path.join(src, f), os.path.join(home, f))
    say("  %s" % gb(size_of(home)))


def s_copal():
    home = fresh(os.path.join(DISC2, "copal"))
    images = sorted(glob.glob(os.path.join(COPAL, "copal-*.img.xz")))
    for p in images:
        link(p, os.path.join(home, "images", os.path.basename(p)))
        if os.path.exists(p + ".sha256"):
            shutil.copy2(p + ".sha256", os.path.join(home, "images", os.path.basename(p) + ".sha256"))
    for p in sorted(glob.glob(os.path.join(COPAL, "copal-*-build-times.tsv"))):
        shutil.copy2(p, os.path.join(home, "images", os.path.basename(p)))
    cache = os.path.join(COPAL, "cache")
    n = 0
    for f in sorted(os.listdir(cache)) if os.path.isdir(cache) else []:
        p = os.path.join(cache, f)
        if os.path.isfile(p):
            link(p, os.path.join(home, "payloads", f))
            n += 1
        elif os.path.isdir(p) and not any(os.path.exists(p + x) for x in (".tar.gz", ".tar.xz", ".zip")):
            tar_dir(p, os.path.join(home, "payloads", f + ".tar"))  # a payload kept only unpacked
            n += 1
    nb = os.path.join(COPAL, "netboot")
    if os.path.isdir(nb):
        tar_dir(nb, os.path.join(home, "netboot.tar"))
    head = run(["git", "-C", os.path.dirname(COPAL), "describe", "--always", "--tags"]).stdout.strip()
    with open(os.path.join(home, "README.txt"), "w") as f:
        f.write("""A working Copal Linux, as of %s (copal %s; its source is github/copallinux--copal.bundle).

images/copal-pc.img.xz    PC, laptop, Intel Mac: x86_64, UEFI. 8 GB when unpacked.
images/copal-pi4.img.xz   Raspberry Pi 4 / 400 / CM4: aarch64. 8 GB when unpacked.
  Each was built unattended (IMAGE_SIZE=8g ./copal build BOARD --auto), passed tools/verify-build.sh
  (VERIFIED: image, source and checkout agree), and the PC image was booted in QEMU (x86_64, UEFI) to
  its login prompt: Linux 6.18 LTS, every service ok, "Copal Linux on Alpine ... Not set up yet".
  To write one: Raspberry Pi Imager or balenaEtcher take the .img.xz as it is; or
      xz -dc copal-pc.img.xz | sudo dd of=/dev/rdiskN bs=4m     (macOS; check N with diskutil list)
      xz -dc copal-pc.img.xz | sudo dd of=/dev/sdX bs=4M status=progress   (Linux)
  The first boot sets it up. Log in as root, with no password until setup. Check: shasum -a 256 -c *.sha256
payloads/   the Alpine releases (and netboot.xyz, Ubuntu netboot) the images are made from, as downloaded,
            each with its .sha256; a payload kept only unpacked is a .tar.
netboot.tar the network boot server's files (build/netboot: the card a listed Pi fills itself from);
            docs/netboot.md in the source says how to serve them.
""" % (datetime.date.today(), head))
    say("  %d image(s), %d payload(s), netboot %s" % (len(images), n, "yes" if os.path.isdir(nb) else "no"))


def s_films():
    home = fresh(DISC3)
    for p, rel in films():
        link(p, os.path.join(home, rel))
    with open(os.path.join(home, "README.txt"), "w") as f:
        f.write("The films of orreryq, treadcore, Parliament Chess, Copal and the house, as of %s: ~/code/orrery/output.\n"
                "Left out, because the scripts make them again: each read-along's narration recording (the film carries\n"
                "the voice; tools/report/teleprompt.py and tools/voice/ remake it from the report) and the rendered frames.\n"
                "The screen recordings are on disc 2 (screen/). The tools are in disc 2's github/treadcore--orreryq.bundle.\n"
                % datetime.date.today())
    say("  %s" % gb(size_of(home)))


RESTORE = """This Mac's configuration, as of the archive. To build and check the work on a new Mac:

1. Tools: install the Command Line Tools (xcode-select --install) and Homebrew, then
       brew bundle --file Brewfile
   and rustup (https://rustup.rs) with the toolchain named in VERSIONS.txt.
2. Keys: ssh/ goes back to ~/.ssh (chmod 700 ~/.ssh; chmod 600 the private keys), copal/ to ~/.copal
   (the fleet's CA and the operator key: the fleet trusts what these sign). Shell and git: home_*.
   config.tar unpacks in ~ (it holds ~/.config). Orrery's settings: Library_Application-Support_Orrery.
3. Code: clone every repository from github/ (git clone OWNER--NAME.bundle NAME, in ~/code), then
   fetch each local/NAME.bundle into its checkout and unpack NAME-uncommitted.tar over it (local/README.txt).
   The folders that are not repositories are folders/NAME.tar.
4. Build and check:
       cd ~/code/orrery && make install          # the Orrery console
       cd ~/code/orrery && cargo test             # its tests
       cd ~/code/treadcore && cargo build --release && cargo test
   and the queue's checks: python3 tools/plans/*-check.py, python3 tools/report/site-check.py.
5. The training queue: unpack queue/queue-state.tar into ~/code/treadcore/build/queue/grove, then the
   packs (disc 1 and training/) with python3 retrieve.py (training/README.txt says how).
"""

RUNNERS = {"github": s_github, "local": s_local, "folders": s_folders, "mac": s_mac, "queue": s_queue, "training": s_training,
           "radbeeper": s_radbeeper, "pictures": s_pictures, "screen": s_screen, "copal": s_copal, "films": s_films}


# ---- plan and sums ------------------------------------------------------------------------------

def plan():
    say("What each disc would hold (nothing is written):\n")
    d1 = size_of(DISC1) if os.path.isdir(DISC1) else 0
    say("disc 1  Orrery-Archive   %s  (staged: the training packs PACK-001 to PACK-049)" % gb(d1))
    gh = sum(kb for _, _, kb in repos()) * 1024
    rows = [("github", gh, "%d repositories, about their size on GitHub" % len(repos()))]
    loc = 0
    for name, path, wt in checkouts():
        if not wt and not run(["git", "-C", path, "remote"]).stdout.split():
            loc += size_of(os.path.join(path, ".git"))
    rows.append(("local", loc, "the repositories with no remote, plus each checkout's own branches and uncommitted files"))
    rows.append(("folders", sum(size_of(p) for _, p in not_git()), ", ".join(n for n, _ in not_git())))
    rows.append(("mac", 0.05e9, "configuration, keys, Claude's memory, Brewfile, versions"))
    rows.append(("queue", sum(size_of(os.path.join(Q, n)) for n in os.listdir(Q) if n not in QUEUE_SKIP), "hearth, telemetry, Parliament Chess, GPU homes, vault, generations"))
    rows.append(("training", 4.5e9, "the packs since disc 1: an estimate, about 20 GB of record at 4 to 5 to 1"))
    rows.append(("radbeeper", 0.11e9, "saskatchewan, treadcore-vm, the Mac"))
    rows.append(("pictures", size_of(PICTURES) if os.path.isdir(PICTURES) else 0, "from ~/Downloads/Orrery-Archive-pictures"))
    rows.append(("screen", size_of(os.path.join(ORRERY, "output", "screen")), "screen recordings"))
    t2 = sum(r[1] for r in rows)
    say("disc 2  Orrery-Code       %s" % gb(t2))
    for n, s, what in rows:
        say("          %-10s %10s  %s" % (n, gb(s), what))
    f = films()
    t3 = sum(os.path.getsize(p) for p, _ in f)
    say("disc 3  Orrery-Films      %s  (%d files)" % (gb(t3), len(f)))
    for n, t in (("disc 2", t2), ("disc 3", t3)):
        say("%s: %s of a BD-25's %s%s" % (n, gb(t), gb(BD25), "" if t < BD25 else "  -- OVER: it will not fit"))


def sums():
    for d in (DISC1, DISC2, DISC3):
        if not os.path.isdir(d):
            say("%s: not staged" % d)
            continue
        out = os.path.join(d, "SHA256SUMS")
        files = []
        for root, dirs, fs in os.walk(d):
            for f in fs:
                p = os.path.join(root, f)
                if f not in ("SHA256SUMS", ".DS_Store"):
                    files.append(os.path.relpath(p, d))
        files.sort()
        say("%s: hashing %d files" % (os.path.basename(d), len(files)))
        with open(out, "w") as fh:
            for i in range(0, len(files), 200):
                r = run(["shasum", "-a", "256"] + files[i:i + 200], cwd=d)
                fh.write(r.stdout)
        r = run(["hdiutil", "makehybrid", "-print-size", "-hfs", "-udf", "-o", "/dev/null", d])
        try:
            # hdiutil prints the count to stderr, not stdout ("10589781 (0x...) sectors").
            sectors = int((r.stdout + " " + r.stderr).split()[0])
            b = sectors * 2048
            say("  burned size %s of %s: %s" % (gb(b), gb(BD25), "fits" if b <= BD25 else "OVER: will not fit"))
        except (ValueError, IndexError):
            say("  hdiutil could not measure it: %s" % (r.stderr or r.stdout).strip()[-200:])
    top = os.path.join(DISC2, "README.txt")
    if os.path.isdir(DISC2):
        with open(top, "w") as f:
            f.write(__doc__.split("THREE DISCS")[1].split("WHAT IT CHANGES")[0].join(["THREE DISCS", ""]))
            f.write("\nEach disc's SHA256SUMS checks it alone:   shasum -a 256 -c SHA256SUMS\n")


def main(a):
    if not a or a[0] not in ("plan", "stage", "sums"):
        print(__doc__)
        sys.exit(2)
    if a[0] == "plan":
        plan()
    elif a[0] == "sums":
        sums()
    else:
        want = a[1:] or list(SECTIONS)
        bad = [w for w in want if w not in SECTIONS]
        if bad:
            sys.exit("no section %s; the sections are %s" % (", ".join(bad), " ".join(SECTIONS)))
        os.makedirs(DISC2, exist_ok=True)
        for w in want:
            t0 = datetime.datetime.now()
            say("== %s" % w)
            RUNNERS[w]()
            say("   (%ds)" % (datetime.datetime.now() - t0).total_seconds())
        say("\nNext: archive-all.py sums, then burn each folder with the Blu-ray Archiver (Other Folder...).")


if __name__ == "__main__":
    main(sys.argv[1:])
