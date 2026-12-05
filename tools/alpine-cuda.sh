#!/bin/sh
# ALPINE CUDA MODE: an NVIDIA card of Turing or later doing CUDA work under Copal's Alpine.
# Written for saskatchewan's RTX 4060 Ti (Ada, sm_89), the fleet's fourth card.
#
# Paul, 4 December: "add this to orrery. an install upgrade to cuda script. and all the steps
# we use to deploy it." And: "provide a clear warning that the video display will be text only
# when Alpline Cuda mode manual compiles is on. you do have my permission to use glibc or any
# nice to have for rendering and desktop environments. We want a minimal setup, would similear
# to that on Ubuntu with Cuda. But this will be newer, and different, but we want to have a
# fleet orchestrated Orrery Process."
#
#   +---------------------------------------------------------------------------------+
#   |  WARNING: WHILE CUDA MODE IS ON, THE MACHINE'S SCREEN IS TEXT ONLY.              |
#   |  nouveau is blocked and NVIDIA's own module drives the card. NVIDIA's graphics  |
#   |  libraries are glibc programs, and Alpine is musl, so no desktop (Hyprland, X)  |
#   |  can use the card: the screen is the kernel's text console on the firmware's    |
#   |  framebuffer, and Copal's desktop autostart is set aside. ssh, the queue's      |
#   |  lanes and every service keep working. `alpine-cuda.sh revert` and a boot give |
#   |  the desktop back.                                                              |
#   +---------------------------------------------------------------------------------+
#
# THE TWO HALVES, and why each is where it is:
#   THE KERNEL'S. NVIDIA's open kernel modules (Alpine's nvidia-src, from edge's testing
#     repository), compiled on the machine by akms for the running linux-lts, with Alpine's own
#     compiler. Open modules serve Turing and later only (a Pascal card's last driver is the 580
#     series, closed, and Alpine has no build of it: those cards stay on Ubuntu). The module
#     loads NVIDIA's GSP firmware for its version, /lib/firmware/nvidia/VERSION/, which comes
#     from NVIDIA's driver package, the .run, and nowhere else.
#   THE USER'S. libcuda, nvidia-smi and nvcc are glibc programs. They live in /opt/cuda-root:
#     Ubuntu 24.04.5's base image (sha256 pinned), CUDA 12.9's nvcc and runtime from NVIDIA's
#     Ubuntu repository (the same toolkit as the Pascal islands, so the same crucible.cu is
#     compiled the same way on all four cards), and the driver's user-space libraries from the
#     same .run as the firmware: libcuda must be the loaded module's version exactly. Each
#     version's libraries are kept in their own folder, /opt/nvidia/VERSION, and cuda-run picks
#     the one that matches the module loaded, so an upgraded driver waiting for its boot breaks
#     nothing.
#   cuda-run COMMAND runs COMMAND there through bubblewrap, as the user who runs it: Ubuntu's
#     /usr, the machine's /home, /tmp, /mnt and /dev. The queue's saskatchewan-cuda lane runs
#     every job through it (config.json's "wrap").
#
# Run it ON THE MACHINE, as root. The Machines screen in orrery copies it to ~/orrery-recipes/
# and types the command into the machine's Sessions tile, where the password is typed. By hand:
#
#   scp tools/alpine-cuda.sh saskatchewan:orrery-recipes/
#   ssh -t saskatchewan 'cd orrery-recipes && sudo sh alpine-cuda.sh'
#
# STEPS. With none, all of them in this order; every one checks before it acts, so a second
# run is safe and a run after `apk upgrade` is the upgrade.
#   check     what is there, as anyone: the card, the kernel, the module, the firmware, the
#             sandbox, CUDA mode (no root, changes nothing)
#   module    the kernel's half: linux-lts-dev, akms, nvidia-src@testing; the module built for
#             the running kernel; NVIDIA's .run (sha256 checked) and its GSP firmware
#   sandbox   the user's half: /opt/cuda-root, Ubuntu's base, g++ and make, CUDA 12.9's nvcc
#             and runtime; the driver's libraries and nvidia-smi in /opt/nvidia/VERSION
#   wrap      /usr/local/bin/cuda-run, and nvidia-smi on the machine's own PATH through it
#   switch    CUDA MODE ON, from the next boot: nouveau blocked, the desktop autostart set
#             aside, the boot service (alpine-cuda) that builds the module for a new kernel,
#             loads it and makes /dev/nvidia*; and the console step
#   console   tty1's automatic login starts copal-tm, the task manager, instead of the desktop
#             (/etc/profile.d/Z99-alpine-cuda-tm.sh; Ctrl-C or quitting it gives the shell)
#   test      once the module is loaded: nvidia-smi, a CUDA program compiled for the card and
#             run, and crucible built for the card as the islands build it
#   upgrade   apt's upgrade inside the sandbox; then module and sandbox again (a new driver
#             from apk brings its own .run, firmware and libraries)
#   revert    CUDA mode off from the next boot: nouveau and the desktop back. The module, the
#             firmware and the sandbox are kept (revert --all removes them too)
#
# Everything it prints as root also goes to /var/lib/alpine-cuda/alpine-cuda.log, which the lab report
# quotes. NOT /var/log: Copal holds /var/log in memory (a tmpfs), so a boot empties it, and the
# first install's record went with the boot that took CUDA mode up (saskatchewan, 4 December 2026).
set -eu

STATE=/var/lib/alpine-cuda
LOG=$STATE/alpine-cuda.log
R=/opt/cuda-root
CACHE=/var/cache/alpine-cuda
CONF=/etc/alpine-cuda.conf
MODPROBE=/etc/modprobe.d/alpine-cuda.conf
AUTOSTART=/etc/copal/autostart-desktop
BOOT=/usr/local/sbin/alpine-cuda-boot
SERVICE=/etc/init.d/alpine-cuda
TM=/etc/profile.d/Z99-alpine-cuda-tm.sh

# Ubuntu 24.04.5's base image, as cdimage.ubuntu.com's SHA256SUMS gives it.
BASE=ubuntu-base-24.04.5-base-amd64.tar.gz
BASE_URL=https://cdimage.ubuntu.com/ubuntu-base/releases/24.04/release/$BASE
BASE_SHA=e77b6f10c2590cef872b33ee9f635a0e3fd1f57fb074c0e52b5c7f56147a0c86
# NVIDIA's CUDA repository for 24.04, by its keyring package (the same pin as cuda-node.sh).
KEYRING_URL=https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2404/x86_64/cuda-keyring_1.1-1_all.deb
KEYRING_SHA=d2a6b11c096396d868758b86dab1823b25e14d70333f1dfa74da5ddaf6a06dba
CUDA=12-9
CUDA_DOT=12.9
# NVIDIA's driver packages by version: the .run's sha256 as NVIDIA publishes it beside the
# file. A version not here (nvidia-src moved on) is checked against NVIDIA's own .sha256sum,
# fetched over HTTPS from the same place, and the run says so.
run_sha() {
    case "$1" in
        595.45.04) echo cd496549246cba2a3b75291c6c14eec45f9d375d9dea310f1345a01af54e8f5e ;;
        *) echo "" ;;
    esac
}
# The driver's user-space libraries CUDA needs (the rest of the .run is graphics: not wanted).
NV_LIBS="libcuda libnvidia-ptxjitcompiler libnvidia-nvvm libnvidia-nvvm70 libnvidia-gpucomp libnvidia-ml libnvidia-cfg libnvidia-pkcs11-openssl3"

say()  { printf '\n==> %s\n' "$*"; }
note() { printf '    %s\n' "$*"; }
die()  { printf '\nalpine-cuda.sh: error: %s\n' "$*" >&2; exit 1; }
# A command shown before it runs, so the log reads as the commands and what they said.
run()  { printf '    $ %s\n' "$*"; "$@"; }

warning() {
    cat <<'EOF'

  +-----------------------------------------------------------------------------+
  |  WARNING: ALPINE CUDA MODE MAKES THIS MACHINE'S SCREEN TEXT ONLY.            |
  |                                                                             |
  |  From the next boot nouveau is blocked and NVIDIA's own module drives the   |
  |  card. NVIDIA's graphics libraries are glibc programs and Alpine is musl:   |
  |  no desktop (Hyprland, X) can use the card. The screen shows the kernel's   |
  |  text console, and Copal's desktop autostart is set aside, so tty1 is a     |
  |  plain login. ssh, the queue's lanes and every service keep working.        |
  |                                                                             |
  |  To have the desktop back:  sudo sh alpine-cuda.sh revert   and boot.       |
  +-----------------------------------------------------------------------------+
EOF
}

# ---- what is there ----------------------------------------------------------------------------

# The first NVIDIA display device: its PCI address and device id.
card() {
    for d in /sys/bus/pci/devices/*; do
        [ "$(cat "$d/vendor" 2>/dev/null)" = 0x10de ] || continue
        case "$(cat "$d/class" 2>/dev/null)" in 0x03*) echo "$(basename "$d") $(cat "$d/device")"; return 0 ;; esac
    done
    return 1
}

# The card's generation from its device id, before any driver is there. Open modules start at
# Turing (TU102, 0x1e02); everything under 0x1e00 is Pascal or older.
generation() {
    id=$(( $1 ))
    if   [ $id -ge $((0x2900)) ]; then echo "Blackwell"
    elif [ $id -ge $((0x2680)) ]; then echo "Ada"
    elif [ $id -ge $((0x2200)) ]; then echo "Ampere"
    elif [ $id -ge $((0x1e00)) ]; then echo "Turing"
    else echo "pre-Turing"; fi
}

KERNEL=$(uname -r)
# The module source's version: what akms builds, and what the user space must match.
src_version() { ls -d /usr/src/nvidia-[0-9]* 2>/dev/null | sed 's|.*/nvidia-||' | sort | tail -n1; }
built_version() { modinfo -k "$KERNEL" -F version nvidia 2>/dev/null || true; }
loaded_version() { cat /sys/module/nvidia/version 2>/dev/null || true; }
mode_on() { [ -f "$MODPROBE" ]; }

check() {
    say "alpine-cuda.sh check, $(date -u +%Y-%m-%dT%H:%M:%SZ), on $(hostname)"
    . /etc/os-release
    note "system      ${PRETTY_NAME:-?} ($(cat /etc/alpine-release 2>/dev/null)), $(uname -m)"
    if c=$(card); then
        set -- $c
        note "card        $1 10de:${2#0x} ($(generation "$2"))$(command -v lspci >/dev/null && lspci -s "$1" 2>/dev/null | sed 's/.*: / /')"
    else
        note "card        no NVIDIA display device"
    fi
    note "kernel      $KERNEL, headers $( [ -e "/lib/modules/$KERNEL/build" ] && echo there || echo MISSING)"
    v=$(src_version); b=$(built_version); l=$(loaded_version)
    note "source      nvidia-src ${v:-not installed}"
    note "module      built for $KERNEL: ${b:-no}; loaded: ${l:-no}$(grep -q '^nouveau ' /proc/modules && echo ' (nouveau is)')"
    for x in $(printf '%s\n' ${v:-} ${l:-} | sort -u); do
        fw=/lib/firmware/nvidia/$x
        note "firmware    $fw: $(ls "$fw"/gsp_*.bin >/dev/null 2>&1 && ls "$fw" | tr '\n' ' ' || echo missing)"
    done
    note "sandbox     $R: $( [ -f "$R/etc/os-release" ] && . "$R/etc/os-release" && echo "$PRETTY_NAME" || echo missing)$( [ -x "$R/usr/local/cuda-$CUDA_DOT/bin/nvcc" ] && echo ", CUDA $CUDA_DOT")"
    note "user space  $(ls "$R/opt/nvidia" 2>/dev/null | tr '\n' ' ' || true)"
    note "cuda-run    $( [ -x /usr/local/bin/cuda-run ] && echo /usr/local/bin/cuda-run || echo missing)"
    if mode_on; then
        note "CUDA mode   ON ($MODPROBE): the screen is text only"
    else
        note "CUDA mode   off: nouveau drives the screen"
    fi
    note "console     $( [ -f "$TM" ] && echo "tty1 starts copal-tm ($TM)" || echo "no copal-tm hook")"
    note "boot        $(rc-update show default 2>/dev/null | grep -q ' alpine-cuda ' && echo 'the alpine-cuda service in default' || echo 'no alpine-cuda service')"
    ls -l /dev/nvidia* 2>/dev/null | sed 's/^/    /' || true
}

# ---- the kernel's half ------------------------------------------------------------------------

need_root() { [ "$(id -u)" = 0 ] || die "run as root: sudo sh $0 $*"; }

module() {
    need_root module
    say "The kernel's half: NVIDIA's open module, built for $KERNEL"
    c=$(card) || die "no NVIDIA display device"
    set -- $c
    g=$(generation "$2")
    [ "$g" != pre-Turing ] || die "the card (10de:${2#0x}) is older than Turing: NVIDIA's open modules do not serve it. Its driver is the 580 series on Ubuntu (cuda-node.sh)"
    note "card $1 10de:${2#0x}, $g"
    case "$KERNEL" in *-lts) ;; *) die "the running kernel is $KERNEL: Alpine CUDA mode is built for linux-lts" ;; esac
    grep -q '^@testing ' /etc/apk/repositories || {
        note "edge's testing repository, tagged: only what is asked for with @testing comes from it"
        run sh -c 'echo "@testing https://dl-cdn.alpinelinux.org/alpine/edge/testing" >> /etc/apk/repositories'
        run apk update
    }
    # nvidia-src is "masked in: @testing" without the tag (4 December, the first try).
    run apk add linux-lts-dev akms nvidia-src@testing
    # The headers for the RUNNING kernel: after an upgrade, the installed kernel is newer than the
    # running one until the boot, and NVIDIA's makefile builds for `uname -r` whatever akms asks
    # (Alpine's AKMBUILD does not pass SYSSRC: 4 December, "/lib/modules/6.18.65-0-lts/build: No
    # such file or directory" while building for 6.18.66). So it is built after the boot, by the
    # alpine-cuda service, or by this step run then.
    installed=$(cat /usr/share/kernel/lts/kernel.release 2>/dev/null || echo "$KERNEL")
    if [ "$installed" != "$KERNEL" ]; then
        note "linux-lts $installed is installed but $KERNEL is running: boot into it first;"
        note "the alpine-cuda service (switch) builds the module at that boot by itself"
    elif [ "$(built_version)" = "$(src_version)" ]; then
        note "nvidia $(built_version) is built for $KERNEL"
    else
        run akms install all
        [ "$(built_version)" = "$(src_version)" ] || die "akms did not leave nvidia $(src_version) for $KERNEL (akms status; its log in /var/lib/akms)"
    fi
    run akms status
    firmware "$(src_version)"
}

# NVIDIA's .run for VERSION, downloaded once into $CACHE and checked.
fetch_run() {
    V=$1; f=$CACHE/NVIDIA-Linux-x86_64-$V.run
    mkdir -p "$CACHE"
    sha=$(run_sha "$V")
    if [ -z "$sha" ]; then
        note "driver $V has no pinned sha256 here: NVIDIA's own .sha256sum is read"
        sha=$(curl -fsSL "https://us.download.nvidia.com/XFree86/Linux-x86_64/$V/NVIDIA-Linux-x86_64-$V.run.sha256sum" | awk '{print $1}')
        [ -n "$sha" ] || die "no sha256 for NVIDIA-Linux-x86_64-$V.run"
    fi
    if ! { [ -f "$f" ] && echo "$sha  $f" | sha256sum -c - >/dev/null 2>&1; }; then
        note "downloading NVIDIA's driver package, about 420 MB"
        run curl -fsSL -o "$f.part" "https://us.download.nvidia.com/XFree86/Linux-x86_64/$V/NVIDIA-Linux-x86_64-$V.run"
        echo "$sha  $f.part" | sha256sum -c - >/dev/null 2>&1 || { rm -f "$f.part"; die "NVIDIA-Linux-x86_64-$V.run did not match its sha256: not used"; }
        mv "$f.part" "$f"
    fi
    note "NVIDIA-Linux-x86_64-$V.run: sha256 $sha, checked"
}

# The .run unpacked (once) into $CACHE/nvidia-VERSION. makeself's own unpacker is a shell
# script that wants a few GNU tools, so it runs in the sandbox when there is one; before that,
# the payload is cut out here and unpacked by busybox's tar.
unpack_run() {
    V=$1; d=$CACHE/nvidia-$V; f=$CACHE/NVIDIA-Linux-x86_64-$V.run
    [ -f "$d/nvidia-smi" ] && return 0
    fetch_run "$V"
    rm -rf "$d.part"; mkdir -p "$d.part"
    # makeself: the header's line count, then the archive (xz or zstd compressed tar).
    skip=$(sed -n 's/^skip="\{0,1\}\([0-9]*\)"\{0,1\}$/\1/p' "$f" | head -n1)
    [ -n "$skip" ] || skip=$(awk '/^__ARCHIVE_BELOW__/ {print NR + 1; exit}' "$f")
    [ -n "$skip" ] || die "could not find the archive in $f"
    note "the .run's archive starts at line $skip"
    if tail -n +"$skip" "$f" | head -c 6 | od -An -c | grep -q '7 *z *X *Z'; then
        tail -n +"$skip" "$f" | xz -dc | tar -xf - -C "$d.part"
    else
        tail -n +"$skip" "$f" | zstd -dc | tar -xf - -C "$d.part"
    fi
    [ -f "$d.part/nvidia-smi" ] || die "the .run unpacked without nvidia-smi: not the layout expected"
    rm -rf "$d"; mv "$d.part" "$d"
    note "unpacked: $(ls "$d" | wc -l) files in $d"
}

# GSP firmware: the open module will not start the card without it.
firmware() {
    V=$1; fw=/lib/firmware/nvidia/$V
    if ls "$fw"/gsp_*.bin >/dev/null 2>&1; then
        note "firmware $fw: $(ls "$fw" | tr '\n' ' ')"
        return 0
    fi
    unpack_run "$V"
    run mkdir -p "$fw"
    run cp "$CACHE/nvidia-$V"/firmware/gsp_*.bin "$fw/"
    note "firmware $fw: $(ls "$fw" | tr '\n' ' ')"
}

# ---- the user's half --------------------------------------------------------------------------

# A command run as root inside the sandbox's own root, writable (apt and dpkg need that).
# /tmp IS 1777, AS EVERY /tmp IS: bwrap makes a --tmpfs 0755 and root's, and apt checks each
# repository's signature as its own user, _apt, through a temporary file in /tmp. Without the
# --perms, every repository read "is not signed" (saskatchewan, 4 December 2026, the first install).
inside() {
    bwrap --bind "$R" / --dev /dev --proc /proc --perms 1777 --tmpfs /tmp \
        --ro-bind /etc/resolv.conf /etc/resolv.conf --bind "$CACHE" /var/cache/alpine-cuda \
        --setenv PATH /usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
        --setenv DEBIAN_FRONTEND noninteractive --setenv HOME /root --setenv LANG C.UTF-8 \
        --unsetenv LD_LIBRARY_PATH -- "$@"
}
in_run() { printf '    [sandbox] $ %s\n' "$*"; inside "$@"; }

sandbox() {
    need_root sandbox
    say "The user's half: $R (Ubuntu 24.04.5 base, CUDA $CUDA_DOT)"
    mkdir -p "$CACHE"
    if [ ! -f "$R/etc/os-release" ]; then
        b=$CACHE/$BASE
        if ! { [ -f "$b" ] && echo "$BASE_SHA  $b" | sha256sum -c - >/dev/null 2>&1; }; then
            run curl -fsSL -o "$b.part" "$BASE_URL"
            echo "$BASE_SHA  $b.part" | sha256sum -c - >/dev/null 2>&1 || { rm -f "$b.part"; die "$BASE did not match its sha256: not used"; }
            mv "$b.part" "$b"
        fi
        note "$BASE: sha256 $BASE_SHA, checked"
        run mkdir -p "$R"
        run tar -xzf "$b" -C "$R"
    fi
    # Ubuntu's resolv.conf is a link to systemd's; the machine's own is bound over a plain file.
    rm -f "$R/etc/resolv.conf"; : > "$R/etc/resolv.conf"
    note "$(. "$R/etc/os-release"; echo "$PRETTY_NAME") in $R"
    if ! inside sh -c 'command -v g++ && command -v make && command -v xz && command -v zstd' >/dev/null 2>&1; then
        in_run apt-get update -q
        in_run apt-get install -y -q --no-install-recommends ca-certificates g++ make xz-utils zstd
    fi
    if ! inside dpkg-query -W cuda-keyring >/dev/null 2>&1; then
        k=$CACHE/cuda-keyring_1.1-1_all.deb
        run curl -fsSL -o "$k" "$KEYRING_URL"
        echo "$KEYRING_SHA  $k" | sha256sum -c - >/dev/null 2>&1 || { rm -f "$k"; die "cuda-keyring did not match its pinned sha256: not installed"; }
        in_run dpkg -i /var/cache/alpine-cuda/cuda-keyring_1.1-1_all.deb
    fi
    if [ ! -x "$R/usr/local/cuda-$CUDA_DOT/bin/nvcc" ]; then
        in_run apt-get update -q
        # By name, nothing else from NVIDIA's repository: no driver package can come in this way.
        in_run apt-get install -y -q --no-install-recommends cuda-nvcc-$CUDA cuda-cudart-dev-$CUDA
    fi
    # -L AS WELL AS -e: NVIDIA's packages make /usr/local/cuda through update-alternatives, a link
    # to /etc/alternatives/cuda, which is absolute and so resolves only inside the sandbox. Seen from
    # the machine it points at nothing, -e says no, and ln fails on the link that is there
    # (saskatchewan, 4 December 2026, the second install). A link of either kind is left as it is.
    [ -e "$R/usr/local/cuda" ] || [ -L "$R/usr/local/cuda" ] || ln -s "cuda-$CUDA_DOT" "$R/usr/local/cuda"
    note "$(inside /usr/local/cuda/bin/nvcc --version | tail -n2 | head -n1)"
    # The driver's libraries for every version that may be loaded: the source's (the next boot's)
    # and the one loaded now.
    for V in $( { src_version; loaded_version; } | sort -u); do
        userspace "$V"
    done
}

userspace() {
    V=$1; u=$R/opt/nvidia/$V
    if [ -f "$u/lib/libcuda.so.$V" ] && [ -x "$u/bin/nvidia-smi" ]; then
        note "driver $V's user space: $u, there"
        return 0
    fi
    unpack_run "$V"
    n=$CACHE/nvidia-$V
    rm -rf "$u.part"; mkdir -p "$u.part/lib" "$u.part/bin"
    # A library a version does not ship is skipped (595.45.04 has no libnvidia-nvvm70). An if, not
    # `[ -f ] && cp`: under set -e the loop would otherwise end false whenever the LAST name is absent.
    for l in $NV_LIBS; do
        if [ -f "$n/$l.so.$V" ]; then cp "$n/$l.so.$V" "$u.part/lib/"; fi
    done
    cp "$n/nvidia-smi" "$u.part/bin/"
    [ -f "$u.part/lib/libcuda.so.$V" ] || die "no libcuda.so.$V in the .run"
    rm -rf "$u"; mv "$u.part" "$u"
    # Each library's soname link (libcuda.so.1, libnvidia-ml.so.1, ...), made by Ubuntu's ldconfig
    # in that folder only; the folder is found by cuda-run's LD_LIBRARY_PATH, not ld.so.cache.
    inside ldconfig -n "/opt/nvidia/$V/lib"
    ln -sf libcuda.so.1 "$u/lib/libcuda.so"
    note "driver $V's user space: $(ls "$u/lib" | tr '\n' ' ')"
}

wrap() {
    need_root wrap
    say "cuda-run: a command in the sandbox, as the user who runs it"
    cat > /usr/local/bin/cuda-run <<'EOF'
#!/bin/sh
# cuda-run [COMMAND ...]: COMMAND in Alpine CUDA mode's glibc sandbox (orrery's
# tools/alpine-cuda.sh): Ubuntu's /usr from /opt/cuda-root, CUDA at /usr/local/cuda, the
# driver's libraries for the module loaded now; the machine's /home, /tmp, /mnt, /dev, /proc
# and /sys, and its network. With no command, a shell there.
R=/opt/cuda-root
V=$(cat /sys/module/nvidia/version 2>/dev/null)
if [ -z "$V" ]; then
    echo "cuda-run: NVIDIA's module is not loaded (CUDA mode off, or the boot could not build it): sudo sh ~/orrery-recipes/alpine-cuda.sh check" >&2
    exit 69
fi
if [ ! -f "$R/opt/nvidia/$V/lib/libcuda.so.$V" ]; then
    echo "cuda-run: the module loaded is $V and $R has no user space for it: sudo sh ~/orrery-recipes/alpine-cuda.sh sandbox" >&2
    exit 69
fi
[ $# -gt 0 ] || set -- bash
exec bwrap --ro-bind "$R" / --dev-bind /dev /dev --proc /proc --ro-bind /sys /sys \
    --bind /home /home --bind /tmp /tmp --bind-try /mnt /mnt --bind-try /var/tmp /var/tmp \
    --bind-try "$HOME" "$HOME" --tmpfs /run \
    --ro-bind /etc/resolv.conf /etc/resolv.conf --ro-bind /etc/hosts /etc/hosts \
    --ro-bind /etc/passwd /etc/passwd --ro-bind /etc/group /etc/group \
    --setenv PATH "/opt/nvidia/$V/bin:/usr/local/cuda/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin" \
    --setenv LD_LIBRARY_PATH "/opt/nvidia/$V/lib" --setenv CUDA_RUN "$V" \
    --die-with-parent -- "$@"
EOF
    chmod 755 /usr/local/bin/cuda-run
    note "/usr/local/bin/cuda-run"
    # nvidia-smi on the machine's own PATH, for orrery's probe, copal-tm and the login banner.
    printf '#!/bin/sh\n# alpine-cuda.sh: NVIDIA'"'"'s nvidia-smi is a glibc program; it runs in the sandbox.\nexec /usr/local/bin/cuda-run nvidia-smi "$@"\n' > /usr/local/bin/nvidia-smi
    chmod 755 /usr/local/bin/nvidia-smi
    note "/usr/local/bin/nvidia-smi (through cuda-run)"
}

# ---- CUDA mode --------------------------------------------------------------------------------

switch() {
    need_root switch
    say "CUDA mode ON, from the next boot"
    [ -n "$(built_version)" ] || [ "$(cat /usr/share/kernel/lts/kernel.release 2>/dev/null)" != "$KERNEL" ] \
        || die "no NVIDIA module for $KERNEL yet: run the module step first"
    ls "/lib/firmware/nvidia/$(src_version)"/gsp_*.bin >/dev/null 2>&1 || die "no GSP firmware for $(src_version): run the module step first"
    cat > "$MODPROBE" <<'EOF'
# alpine-cuda.sh switch (orrery): Alpine CUDA mode. nouveau is blocked and NVIDIA's open module
# drives the card. WHILE THIS FILE IS HERE THE SCREEN IS TEXT ONLY. `alpine-cuda.sh revert`
# takes it away (and the desktop returns at the next boot).
blacklist nouveau
options nouveau modeset=0
install nouveau /bin/false
EOF
    note "$MODPROBE: nouveau blocked"
    if [ -f "$AUTOSTART" ]; then
        run mv "$AUTOSTART" "$AUTOSTART.before-cuda"
        note "Copal's desktop autostart set aside: tty1 is a text login"
    fi
    [ -f "$CONF" ] || cat > "$CONF" <<'EOF'
# alpine-cuda.sh (orrery). CONSOLE=firmware keeps the kernel's text console on the
# framebuffer the firmware set up (simpledrm); CONSOLE=nvidia loads nvidia-drm, whose own
# framebuffer is the card's full resolution, still text only.
CONSOLE=firmware
EOF
    cat > "$BOOT" <<'EOF'
#!/bin/sh
# alpine-cuda-boot (orrery's alpine-cuda.sh): at every boot in CUDA mode, NVIDIA's module for
# this kernel (built by akms if a kernel upgrade left it without one: akms builds for the
# running kernel only), loaded, and its device files made: the module makes none itself.
K=$(uname -r)
CONSOLE=firmware
[ -f /etc/alpine-cuda.conf ] && . /etc/alpine-cuda.conf
# Each boot's lines are kept in /var/lib/alpine-cuda/boot.log: syslog's /var/log is in memory on Copal.
mkdir -p /var/lib/alpine-cuda
log() { echo "alpine-cuda-boot: $*"; echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) $*" >> /var/lib/alpine-cuda/boot.log; logger -t alpine-cuda "$*" 2>/dev/null; }
if ! modinfo -k "$K" nvidia >/dev/null 2>&1; then
    log "no nvidia module for $K: akms install all"
    akms install all >> /var/lib/alpine-cuda/boot.log 2>&1 || { log "akms failed for $K (/var/lib/alpine-cuda/boot.log)"; exit 1; }
fi
modprobe nvidia || { log "modprobe nvidia failed: dmesg | grep -i nvrm"; exit 1; }
modprobe nvidia-uvm || log "modprobe nvidia-uvm failed"
[ "$CONSOLE" = nvidia ] && { modprobe nvidia-drm modeset=1 fbdev=1 || log "modprobe nvidia-drm failed"; }
mk() { [ -c "$1" ] || mknod -m 666 "$1" c "$2" "$3"; chmod 666 "$1"; }
mk /dev/nvidiactl 195 255
n=0
for g in /proc/driver/nvidia/gpus/*; do
    [ -e "$g" ] || continue
    mk /dev/nvidia$n 195 $n; n=$((n + 1))
done
u=$(awk '$2 == "nvidia-uvm" {print $1}' /proc/devices)
[ -n "$u" ] && { mk /dev/nvidia-uvm "$u" 0; mk /dev/nvidia-uvm-tools "$u" 1; }
log "nvidia $(cat /sys/module/nvidia/version) loaded on $K, $n card(s)"
EOF
    chmod 755 "$BOOT"
    cat > "$SERVICE" <<'EOF'
#!/sbin/openrc-run
# orrery's alpine-cuda.sh: Alpine CUDA mode at boot.
description="NVIDIA's module for this kernel (built if missing), loaded, /dev/nvidia* made"
depend() {
    need localmount
    after modules net sshd
}
start() {
    [ -f /etc/modprobe.d/alpine-cuda.conf ] || { einfo "CUDA mode is off"; return 0; }
    ebegin "Alpine CUDA mode"
    /usr/local/sbin/alpine-cuda-boot
    eend $?
}
EOF
    chmod 755 "$SERVICE"
    # Once only: switch is run again to take up a newer boot script or the console hook.
    if rc-update show default 2>/dev/null | grep -q ' alpine-cuda '; then
        note "the alpine-cuda service is in default already"
    else
        run rc-update add alpine-cuda default
    fi
    console_tm
    warning
    note "Boot to take it up:  sudo reboot"
}

revert() {
    need_root revert
    say "CUDA mode OFF, from the next boot"
    rm -f "$MODPROBE" "$TM"
    [ -f "$AUTOSTART.before-cuda" ] && run mv "$AUTOSTART.before-cuda" "$AUTOSTART"
    rc-update del alpine-cuda default 2>/dev/null || true
    note "nouveau and Copal's desktop return at the next boot"
    if [ "${1:-}" = --all ]; then
        run rm -rf "$R" "$CACHE" /usr/local/bin/cuda-run /usr/local/bin/nvidia-smi "$BOOT" "$SERVICE" "$CONF"
        run rm -rf /lib/firmware/nvidia/[0-9]*
        run apk del nvidia-src akms
        note "the module, the firmware and the sandbox removed"
    fi
}

# THE TEXT SCREEN SHOWS THE MACHINE (Paul, 4 December 2026, the first boot in CUDA mode: "it
# booted in text mode. yay. it sits there at a prompt, already logged in. perhaps we can start
# copal-tm"). Copal logs tty1 in by itself and starts the desktop only while
# /etc/copal/autostart-desktop is there, which switch sets aside. A login hook in /etc/profile.d,
# read by every login shell and acting on tty1 alone, starts copal-tm there instead: the task
# manager, with the card's load through nvidia-smi. Three seconds first, and Ctrl-C keeps the
# shell; quitting copal-tm gives the shell too. The trap is the shell's own, so a Ctrl-C ends the
# countdown and not the reading of the login files. Not ~/.profile: Copal rewrites its block there.
console_tm() {
    cat > "$TM" <<'EOF'
# alpine-cuda.sh switch (orrery): in Alpine CUDA mode the screen is text only, so tty1's automatic
# login starts copal-tm, the task manager, instead of the desktop. Ctrl-C in the countdown keeps
# the shell; quitting copal-tm gives the shell. `alpine-cuda.sh revert` removes this file.
if [ -f /etc/modprobe.d/alpine-cuda.conf ] && [ "$(tty 2>/dev/null)" = /dev/tty1 ] \
   && [ -z "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ] && [ -z "${ALPINE_CUDA_TM:-}" ]; then
    export ALPINE_CUDA_TM=1
    _tm=
    for _c in "$(command -v copal-tm 2>/dev/null)" "$HOME/.local/bin/copal-tm" /usr/local/bin/copal-tm /usr/bin/copal-tm; do
        if [ -n "$_c" ] && [ -x "$_c" ]; then _tm=$_c; break; fi
    done
    if [ -n "$_tm" ]; then
        printf '\n  Alpine CUDA mode: the screen is text only.\n'
        printf '  copal-tm in 3 seconds. Ctrl-C now for a shell; quit it (q) for a shell later.\n\n'
        _go=1
        trap '_go=' INT
        sleep 3 || _go=
        trap - INT
        [ -n "$_go" ] && "$_tm"
        unset _go
    fi
    unset _tm _c
fi
EOF
    chmod 644 "$TM"
    note "$TM: tty1 starts copal-tm"
}

# ---- the proof --------------------------------------------------------------------------------

test_() {
    say "The test: the card through cuda-run"
    [ -n "$(loaded_version)" ] || die "NVIDIA's module is not loaded: is CUDA mode on, and was the machine booted since? ($0 check)"
    who=${SUDO_USER:-${DOAS_USER:-$(id -un)}}
    run /usr/local/bin/cuda-run nvidia-smi
    t=$(mktemp -d /tmp/alpine-cuda-test.XXXXXX)
    cat > "$t/hello.cu" <<'EOF'
// alpine-cuda.sh's test: the card's properties, then a million-element add checked on the host.
#include <cstdio>
#include <cuda_runtime.h>
__global__ void add(const float *a, const float *b, float *c, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) c[i] = a[i] + b[i];
}
int main() {
    int drv = 0, rt = 0; cudaDeviceProp p;
    if (cudaDriverGetVersion(&drv) || cudaRuntimeGetVersion(&rt) || cudaGetDeviceProperties(&p, 0)) {
        printf("CUDA error: %s\n", cudaGetErrorString(cudaGetLastError())); return 1;
    }
    printf("%s, sm_%d%d, %d SMs, %.1f GiB; driver CUDA %d.%d, runtime %d.%d\n", p.name, p.major, p.minor,
           p.multiProcessorCount, p.totalGlobalMem / 1073741824.0, drv / 1000, drv % 1000 / 10, rt / 1000, rt % 1000 / 10);
    const int n = 1 << 20; float *a, *b, *c;
    cudaMallocManaged(&a, n * 4); cudaMallocManaged(&b, n * 4); cudaMallocManaged(&c, n * 4);
    for (int i = 0; i < n; i++) { a[i] = i; b[i] = 2 * i; }
    add<<<(n + 255) / 256, 256>>>(a, b, c, n);
    if (cudaDeviceSynchronize()) { printf("kernel failed: %s\n", cudaGetErrorString(cudaGetLastError())); return 1; }
    int bad = 0; for (int i = 0; i < n; i++) bad += c[i] != 3.0f * i;
    printf("%d of %d sums wrong\n", bad, n);
    return bad != 0;
}
EOF
    cap=$(/usr/local/bin/cuda-run nvidia-smi --query-gpu=compute_cap --format=csv,noheader | head -n1 | tr -d ' .')
    note "the card's compute capability: sm_$cap"
    cd "$t"
    run /usr/local/bin/cuda-run nvcc -O2 -arch=sm_$cap -o hello hello.cu
    run /usr/local/bin/cuda-run ./hello
    c=$(eval echo "~$who")/code/treadcore/crucible
    if [ -f "$c/Makefile" ]; then
        cp -r "$c" "$t/crucible"
        cd "$t/crucible"
        run /usr/local/bin/cuda-run make -s which
        # AS THE ISLANDS BUILD IT (the NEAR home's flags, from the planner's crucible_flags; its RANGES
        # numbers have their defaults in crucible.cu). A plain `make` is no build anyone runs: at
        # treadcore f45bf75 it fails on every card, PILLBOXES being used outside WORLD (the first
        # test on saskatchewan, 4 December 2026).
        run /usr/local/bin/cuda-run make -s HYBRID=1 WORLD=1 FOREST=1 NAV=1 R_NEAR=1 H=48
        ls -l crucible | sed 's/^/    /'
        note "$(/usr/local/bin/cuda-run ./crucible --help 2>&1 | head -n1 | cut -c1-90) ..."
    else
        note "no $c: crucible's build skipped"
    fi
    cd /
    rm -rf "$t"
    say "The card answers through cuda-run"
}

upgrade() {
    need_root upgrade
    say "Upgrade: the sandbox's packages, then the driver's halves"
    [ -f "$R/etc/os-release" ] || die "no sandbox yet: run $0 first"
    in_run apt-get update -q
    in_run apt-get upgrade -y -q
    module
    sandbox
}

# ---- the run ----------------------------------------------------------------------------------

# Everything into the log as well, the step's own exit status kept.
if [ -z "${ALPINE_CUDA_LOGGED:-}" ] && [ "$(id -u)" = 0 ]; then
    export ALPINE_CUDA_LOGGED=1
    mkdir -p "$STATE"
    rc=$(mktemp)
    { sh "$0" "$@" 2>&1; echo $? > "$rc"; } | tee -a "$LOG"
    s=$(cat "$rc"); rm -f "$rc"
    exit "${s:-1}"
fi

step=${1:-all}
[ $# -gt 0 ] && shift
case "$step" in
    check)   check ;;
    module)  module ;;
    sandbox) sandbox ;;
    wrap)    wrap ;;
    switch)  switch ;;
    console) need_root console; console_tm ;;
    test)    test_ ;;
    upgrade) upgrade ;;
    revert)  revert "$@" ;;
    warning) warning ;;
    all)
        need_root
        check; module; sandbox; wrap
        if mode_on; then note "CUDA mode is already on"; [ -f "$TM" ] || console_tm; else switch; fi
        if [ -n "$(loaded_version)" ]; then test_; else
            say "Next: boot into CUDA mode (sudo reboot), then: sudo sh $0 test"
        fi ;;
    *) sed -n '2,/^set -eu/p' "$0" | sed '$d'; exit 2 ;;
esac
