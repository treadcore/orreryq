#!/bin/sh
# fleet-poweroff-trace.sh -- find where a machine's power-off stops, and try one suspect at a time.
#
# Run it ON THE MACHINE (calber is the one it was written for; docs/calber-poweroff.md is the account):
#
#   sudo sh fleet-poweroff-trace.sh arm              once, as root: the capture, and nothing unloaded
#   sh fleet-poweroff-trace.sh status                as anyone: is it armed, and what did each stop leave
#   sudo sh fleet-poweroff-trace.sh unload nvidia    the card's modules come out before the power-off
#   sudo sh fleet-poweroff-trace.sh unload mei       the management engine's driver does, and the card's stay
#   sudo sh fleet-poweroff-trace.sh unload both | none
#   sudo sh fleet-poweroff-trace.sh remove           all of it away again; the log and the kept dumps stay
#
# or from the Mac, one password, in your own terminal:
#
#   sh tools/fleet-root-round.sh --poweroff-trace calber
#
# WHY. Between 17 and 26 November the hold powered calber off seventeen times with `systemctl poweroff`.
# Every one of those boots' journals ends the same way, two seconds after the order: "systemd-shutdown:
# Sending SIGTERM to remaining processes", "Journal stopped". After at least two of them the machine never
# went down: it answered no wake packet until a person held its button, and on the 26th Paul saw its
# screen standing at the power-off line. THE JOURNAL STOPS BEFORE THE PART THAT HANGS. What is left after
# it is systemd-shutdown (kill, unmount, detach, its hooks), then the kernel's power-off: every driver's
# shutdown, the processors parked, "reboot: Power down", and the firmware asked for S5. None of that
# reaches a disk, because by then there is none to write to. This script keeps it somewhere else.
#
# WHAT IT ARMS, AND WHAT EACH MARK MEANS. Two marks, kept in the firmware's variable store:
#
#   the hook's mark   systemd-shutdown runs /usr/lib/systemd/system-shutdown/* as its LAST act before it
#                     asks the kernel for the power-off: every process killed, every disk unmounted or
#                     read-only. This script is installed there, and writes one small EFI variable saying
#                     it was reached and when. PRESENT: userspace finished. ABSENT: it hung before that,
#                     detaching disks or in another hook.
#   the kernel's dump printk.always_kmsg_dump=Y has the kernel hand its last messages to pstore (here the
#                     efi_pstore backend) on a shutdown as it does on a panic. In kernel_power_off() the
#                     order is: the reboot notifiers and device_shutdown() (EVERY DRIVER'S SHUTDOWN: the
#                     card's, the management engine's, the disks', the network's), the power-off
#                     preparation, the other processors parked, syscore shutdown, the line "reboot: Power
#                     down", THE DUMP, and only then machine_power_off(), the firmware. So a dump that
#                     ends in "Power down" says the kernel got through every driver and what remained was
#                     the firmware; no dump says it did not get that far.
#
# Read together, for a stop after which the machine was found hung:
#
#   hook's mark and a dump ending "Power down"   the firmware did not cut the power (ACPI S5 was asked)
#   hook's mark, no dump                         a driver's shutdown hung: unload one suspect and see
#   neither                                      systemd-shutdown hung before its hooks (disks, md, NFS)
#
# At the next boot a unit (orrery-poweroff-trace.service) reads both, writes one line about the stop
# before to /var/log/orrery-poweroff-trace.log, and clears the hook's mark. systemd-pstore, which Ubuntu
# enables, has by then moved the dump to /var/lib/systemd/pstore. `status` prints the log. The machine
# cannot know whether it hung: a stop that reached "Power down" and went dark, and one that reached it
# and sat there, leave the same marks. The hold knows (it was not answered: its flag of kind `power`),
# so the line to read is the one for the stop the flag names.
#
# THE SUSPECTS, ONE AT A TIME. `unload nvidia` has the hook take nvidia_uvm, nvidia_drm, nvidia_modeset
# and nvidia out before the kernel is asked, so the card's shutdown code never runs in the kernel's
# power-off (Paul, 26 November: "I wonder if its the video card needing to be unloaded with its CUDA job
# before we shutdown". The job is already gone at every power-off, the card at 0 %; the module is not).
# `unload mei` does the same for mei_me and what hangs from it, a driver with a record of hanging a
# shutdown and a management engine reflashed on 7 November. THE HANG IS ABOUT ONE STOP IN SIX, so a
# suspect is cleared slowly: sixteen clean power-offs in a row with it unloaded are needed before "it has
# stopped" is better than one chance in twenty of luck (0.82^16). One hang with it unloaded acquits it at
# once.
#
# WHAT IT COSTS. Each power-off writes about 4 KB to the firmware's variable store (the dump, cut down
# from 10 KB) and one small variable, and each boot clears them: wear the store is built for, but not
# something to leave armed on a machine that is switched off five times a day for good. `remove` when the
# answer is known. The hook never holds a power-off up: it gives a module fifteen seconds to come out, and
# systemd-shutdown itself gives every hook ninety.
#
# Run again, `arm` writes the same things. Not for Alpine (OpenRC has no such hook, and Copal's machines
# have not hung): there it says so and changes nothing.
set -u

NAME=orrery-poweroff-trace
# TRACE_ROOT names a stand-in tree and TRACE_JOURNAL a file of journal lines, for checking the hook and
# the boot's reading without root or a power-off (tools/fleet-poweroff-trace-check.sh on the machine's
# own shell); unset, as a person runs it, these are the machine's own places.
R=${TRACE_ROOT:-}
BIN=$R/usr/local/sbin/$NAME
HOOK=$R/usr/lib/systemd/system-shutdown/$NAME
UNIT=$R/etc/systemd/system/$NAME.service
CONF=$R/etc/$NAME.conf
LOG=$R/var/log/$NAME.log
PARAM=$R/sys/module/printk/parameters/always_kmsg_dump
VARS=$R/sys/firmware/efi/efivars
VAR=$VARS/OrreryPoweroff-6f727265-7279-4f51-9a3b-706f77657230
KEPT=$R/var/lib/systemd/pstore
PSTORE=$R/sys/fs/pstore
MODULES=$R/proc/modules
KMSG=$R/dev/kmsg
DUMP_BYTES=4096

say() { printf '%s\n' "$*"; }
kmsg() { [ -w "$KMSG" ] && printf '<5>%s: %s\n' "$NAME" "$*" >> "$KMSG" 2>/dev/null; return 0; }
journal_before() { if [ -n "${TRACE_JOURNAL:-}" ]; then cat "$TRACE_JOURNAL"; else journalctl -b -1 -o short-iso --no-pager 2>/dev/null; fi; }
unload_one() { if [ -n "$R" ]; then echo "$1" >> "$R/unloaded"; else timeout 15 modprobe -r "$1" 2>&1; fi; }
stamp() { date +%Y-%m-%dT%H:%M:%S%z | sed 's/\(..\)$/:\1/'; }
need_root() { [ -n "$R" ] || [ "$(id -u)" = 0 ] || { say "run as root (sudo): $1 changes the machine" >&2; exit 1; }; }
conf() { sed -n "s/^$1=//p" "$CONF" 2>/dev/null | tail -1; }
before() { awk -v a="$1" -v b="$2" 'BEGIN { exit !(a < b) }'; }    # two stamps of one form, as text

# Which modules a suspect is, dependents first.
modules_of() {
    case "$1" in
        nvidia) say "nvidia_uvm nvidia_drm nvidia_modeset nvidia" ;;
        mei) say "mei_wdt mei_hdcp mei_pxp mei_gsc_proxy mei_me" ;;
        both) say "nvidia_uvm nvidia_drm nvidia_modeset nvidia mei_wdt mei_hdcp mei_pxp mei_gsc_proxy mei_me" ;;
    esac
}

# ---- the hook: systemd-shutdown's last act. $1 is poweroff, halt, reboot or kexec ----------------------
hook() {
    case "$1" in poweroff|halt) ;; *) exit 0 ;; esac    # a restart has not hung, and is left as it was
    what=$(conf UNLOAD); what=${what:-none}
    # The mark first, saying what is about to be tried: if the unloading itself hangs, the mark names it.
    if [ -d "$VARS" ]; then
        [ -e "$VAR" ] && chattr -i "$VAR" 2>/dev/null
        printf '\007\000\000\000%s' "hook reached $(stamp) for $1, unload $what" > "$VAR" 2>/dev/null
    fi
    kmsg "hook reached for $1; unload $what; loaded: $(grep -o -E '^(nvidia[a-z_]*|mei[a-z_]*)' "$MODULES" | tr '\n' ' ')"
    for m in $(modules_of "$what"); do
        grep -q "^$m " "$MODULES" || continue
        if out=$(unload_one "$m"); then
            kmsg "unloaded $m"
        else
            kmsg "could not unload $m: $out"
        fi
    done
    kmsg "hook done; the kernel is asked next"
    exit 0
}

# ---- at boot: arm this boot, and write down what the stop before left -----------------------------------
boot() {
    [ -w "$PARAM" ] && echo Y > "$PARAM"
    [ -n "$R" ] || mount -o remount,kmsg_bytes=$DUMP_BYTES /sys/fs/pstore 2>/dev/null
    now=$(stamp)
    armed=$(conf ARMED)
    asked=$(journal_before | grep -E 'System is (powering down|halting|rebooting)' | tail -1)
    when=$(printf '%s' "$asked" | cut -c1-25)
    case "$asked" in
        *"powering down"*) kind="a power-off" ;;
        *halting*) kind="a halt" ;;
        *rebooting*) kind="a restart" ;;
        *) kind="" ;;
    esac
    mark=
    if [ -e "$VAR" ]; then
        mark=$(tail -c +5 "$VAR" 2>/dev/null | tr -d '\000')
        chattr -i "$VAR" 2>/dev/null
        rm -f "$VAR"
    fi
    if [ -z "$kind" ]; then
        line="the boot before ended with no stop asked of it (a power cut, or a held button): nothing to read"
    elif [ -n "$armed" ] && before "$when" "$armed"; then
        line="the stop before ($kind, asked $when) was before the trace was armed ($armed): nothing to read"
    elif [ "$kind" = "a restart" ]; then
        line="the stop before was a restart, asked $when: the hook leaves restarts alone"
    else
        # A dump made after the stop was asked: systemd-pstore has moved it to $KEPT by now (a text file
        # it joined from the parts); one it did not move is still in pstore's own folder.
        dumps=$(find "$KEPT" "$PSTORE" -type f -newermt "$when" 2>/dev/null | sort)
        down=0
        for f in $dumps; do
            grep -a -q 'Power down' "$f" 2>/dev/null && down=1
        done
        if [ -n "$dumps" ] && [ "$down" = 1 ]; then
            k="the kernel shut every driver down and reached \"Power down\" (the dump is kept: $(printf '%s' "$dumps" | head -1 | xargs dirname)). IF THE MACHINE DID NOT GO DARK, THE FIRMWARE DID NOT CUT ITS POWER"
        elif [ -n "$dumps" ]; then
            k="a dump was kept that does not reach \"Power down\" ($(printf '%s' "$dumps" | head -1)): read it, it is not a clean power-off's"
        elif [ -n "$mark" ]; then
            k="NO DUMP: the kernel was asked and did not reach \"Power down\". IF THE MACHINE HUNG, IT HUNG IN A DRIVER'S SHUTDOWN (or the dump could not be written: see one clean power-off's line for whether it can)"
        else
            k="no dump and no mark. IF THE MACHINE HUNG, IT HUNG IN systemd-shutdown BEFORE ITS HOOKS (disks, md, the NFS server)"
        fi
        line="the stop before: $kind, asked $when. The hook: ${mark:-NOT REACHED}. The kernel: $k"
    fi
    say "$now  $line" >> "$LOG"
    chmod 0644 "$LOG" 2>/dev/null
    exit 0
}

# ---- the verbs a person gives ----------------------------------------------------------------------------
arm() {
    need_root arm
    command -v systemctl >/dev/null 2>&1 && [ -d /usr/lib/systemd ] || { say "no systemd here: this trace is for the Ubuntu machines; nothing changed"; exit 0; }
    [ -e "$PARAM" ] || { say "this kernel has no printk.always_kmsg_dump: nothing changed" >&2; exit 1; }
    backend=$(cat /sys/module/pstore/parameters/backend 2>/dev/null)
    [ -n "$backend" ] && [ "$backend" != "(null)" ] || modprobe efi_pstore 2>/dev/null
    backend=$(cat /sys/module/pstore/parameters/backend 2>/dev/null)
    [ -n "$backend" ] && [ "$backend" != "(null)" ] || say "NOTE: pstore has no backend here, so the kernel's dump will not be kept; the hook's mark still is"
    install -m 0755 "$0" "$BIN.tmp" && mv "$BIN.tmp" "$BIN"
    mkdir -p "$(dirname "$HOOK")"
    install -m 0755 "$0" "$HOOK.tmp" && mv "$HOOK.tmp" "$HOOK"
    if [ ! -e "$CONF" ]; then
        printf '# Written by orrery tools/fleet-poweroff-trace.sh. UNLOAD is none, nvidia, mei or both.\nUNLOAD=none\nARMED=%s\n' "$(stamp)" > "$CONF"
    fi
    cat > "$UNIT.tmp" <<EOF
# Written by orrery tools/fleet-poweroff-trace.sh: each boot, arm the kernel's dump on a power-off and
# write down what the stop before left (/var/log/$NAME.log).
[Unit]
Description=Orrery: what the last power-off left, and the capture armed for the next
After=systemd-pstore.service systemd-journald.service local-fs.target

[Service]
Type=oneshot
ExecStart=$BIN boot
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
EOF
    mv "$UNIT.tmp" "$UNIT"
    systemctl daemon-reload
    systemctl enable "$NAME.service" >/dev/null 2>&1
    # This boot, now: the parameter and the dump's size. Not the unit's whole run, which would write a
    # line about a stop from before the arming.
    echo Y > "$PARAM"
    mount -o remount,kmsg_bytes=$DUMP_BYTES /sys/fs/pstore 2>/dev/null
    say "armed. The next power-off leaves the hook's mark and the kernel's dump; the boot after it writes $LOG."
    status
}

status() {
    if [ -x "$HOOK" ] && [ -e "$UNIT" ]; then
        say "armed: the hook is in place, unloading $(conf UNLOAD) before a power-off (armed $(conf ARMED))"
    else
        say "NOT ARMED: sudo sh $0 arm"
    fi
    say "the kernel's dump on a power-off: $( [ "$(cat "$PARAM" 2>/dev/null)" = Y ] && echo on || echo OFF ) (printk.always_kmsg_dump); pstore's backend: $(cat "$R/sys/module/pstore/parameters/backend" 2>/dev/null || echo none)"
    say "loaded now: $(grep -o -E '^(nvidia[a-z_]*|mei[a-z_]*)' "$MODULES" | tr '\n' ' ')"
    n=$(find "$KEPT" -type f 2>/dev/null | wc -l | tr -d ' ')
    say "dumps kept in $KEPT: $n file(s)"
    if [ -s "$LOG" ]; then
        say "what each stop left, newest last ($LOG):"
        tail -12 "$LOG" | sed 's/^/  /'
    else
        say "no stop read yet: the line is written at the boot after a power-off"
    fi
    newest=$(find "$KEPT" -type f -name 'dmesg*' 2>/dev/null | sort | tail -1)
    if [ -n "$newest" ] && [ -r "$newest" ]; then
        say "the newest dump's last lines ($newest):"
        tail -n 8 "$newest" | cut -c1-160 | sed 's/^/  /'
    fi
    return 0
}

unload() {
    need_root unload
    case "${1:-}" in none|nvidia|mei|both) ;; *) say "unload none | nvidia | mei | both" >&2; exit 2 ;; esac
    [ -e "$CONF" ] || { say "not armed: sudo sh $0 arm first" >&2; exit 1; }
    sed "s/^UNLOAD=.*/UNLOAD=$1/" "$CONF" > "$CONF.tmp" && mv "$CONF.tmp" "$CONF"
    say "from the next power-off: unload $1 ($(modules_of "$1"))"
}

remove() {
    need_root remove
    systemctl disable "$NAME.service" >/dev/null 2>&1
    rm -f "$UNIT" "$HOOK" "$BIN" "$CONF"
    systemctl daemon-reload 2>/dev/null
    [ -w "$PARAM" ] && echo N > "$PARAM"
    if [ -e "$VAR" ]; then chattr -i "$VAR" 2>/dev/null; rm -f "$VAR"; fi
    say "removed. $LOG and the dumps in $KEPT are left to read; delete them when done."
}

case "${1:-}" in
    poweroff|halt|reboot|kexec) hook "$1" ;;
    boot) need_root boot; boot ;;
    arm) arm ;;
    status) status ;;
    unload) unload "${2:-}" ;;
    remove) remove ;;
    *) sed -n '2,16p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
