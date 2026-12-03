#!/bin/sh
# fleet-poweroff-trace-check.sh -- the trace's hook and its reading at boot, proved on a stand-in tree.
#
#   sh tools/fleet-poweroff-trace-check.sh        ends PASSED, or says which claim failed
#
# No root, no power-off, no module touched: TRACE_ROOT is a scratch folder with the few files the script
# reads (its settings, the firmware's variable store as a folder, pstore's kept dumps, /proc/modules), and
# TRACE_JOURNAL a file of the journal lines a boot would have ended with. Each claim is one stop and the
# sentence the boot after it must write. `arm` and `remove` are not run here (they are systemctl's and
# root's), only read: sh -n. The two claims about a kept dump want GNU find, which reads the journal's
# stamp as a time; on the Mac they are passed over and said so, and the whole of it is run on the
# machine's own shell with
#
#   scp tools/fleet-poweroff-trace*.sh user@calber:/tmp/ && ssh user@calber sh /tmp/fleet-poweroff-trace-check.sh
set -u
T=$(cd "$(dirname "$0")" && pwd)
S="$T/fleet-poweroff-trace.sh"
failed=0
claim() {   # WORDS, then the test
    w=$1; shift
    if "$@"; then echo "ok  $w"; else echo "FAILED: $w"; failed=$((failed + 1)); fi
}
GNU=$(find --version 2>/dev/null | grep -c GNU)
gnu_claim() {
    if [ "$GNU" != 0 ]; then claim "$@"; else echo "--  passed over, no GNU find here: $1"; fi
}

fresh() {   # a stand-in machine, armed at ARMED with UNLOAD
    R=$(mktemp -d "${TMPDIR:-/tmp}/trace-check.XXXXXX")
    mkdir -p "$R/etc" "$R/var/log" "$R/var/lib/systemd/pstore" "$R/sys/fs/pstore" "$R/sys/firmware/efi/efivars" \
             "$R/sys/module/printk/parameters" "$R/sys/module/pstore/parameters" "$R/proc" "$R/dev"
    printf 'UNLOAD=%s\nARMED=%s\n' "$2" "$1" > "$R/etc/orrery-poweroff-trace.conf"
    echo N > "$R/sys/module/printk/parameters/always_kmsg_dump"
    echo efi_pstore > "$R/sys/module/pstore/parameters/backend"
    printf 'nvidia_uvm 2080768 2 - Live\nnvidia_drm 139264 0 - Live\nnvidia_modeset 1687552 1 nvidia_drm, Live\nmei_pxp 16384 0 - Live\nmei_hdcp 28672 0 - Live\nnvidia 105373696 53 nvidia_uvm, Live\nmei_me 57344 2 - Live\nmei 176128 5 mei_me, Live\ne1000e 368640 0 - Live\n' > "$R/proc/modules"
    : > "$R/dev/kmsg"
    export TRACE_ROOT="$R"
}
journal() { printf '%s\n' "$@" > "$R/journal"; export TRACE_JOURNAL="$R/journal"; }
dump() {    # a kept dump whose last line is $1, made now
    mkdir -p "$R/var/lib/systemd/pstore/1795700000"
    printf '<6>[30110.1] sd 0:0:0:0: [sda] Synchronizing SCSI cache\n<0>[30110.9] %s\n' "$1" > "$R/var/lib/systemd/pstore/1795700000/dmesg.txt"
}
last() { tail -1 "$R/var/log/orrery-poweroff-trace.log" 2>/dev/null; }
has() { last | grep -q -- "$1"; }
VAR=sys/firmware/efi/efivars/OrreryPoweroff-6f727265-7279-4f51-9a3b-706f77657230

claim "the script parses (sh -n)" sh -n "$S"

# The hook: a power-off leaves the mark, with the four attribute bytes the variable store wants first.
fresh 2026-11-26T09:00:00+00:00 none
sh "$S" poweroff
claim "a power-off's hook writes the mark, behind the variable's four attribute bytes" sh -c "[ \"\$(head -c 4 '$R/$VAR' | od -An -tx1 | tr -d ' \n')\" = 07000000 ] && tail -c +5 '$R/$VAR' | grep -q '^hook reached 2026.* for poweroff, unload none\$'"
claim "with nothing to unload, no module is asked out" test ! -e "$R/unloaded"
claim "and the hook says in the kernel's log what was loaded" grep -q 'hook reached for poweroff; unload none; loaded: nvidia_uvm nvidia_drm nvidia_modeset mei_pxp mei_hdcp nvidia mei_me mei' "$R/dev/kmsg"
rm -rf "$R"

fresh 2026-11-26T09:00:00+00:00 nvidia
sh "$S" poweroff
claim "unload nvidia takes the card's four modules out, dependents first, and no other" sh -c "[ \"\$(tr '\n' ' ' < '$R/unloaded')\" = 'nvidia_uvm nvidia_drm nvidia_modeset nvidia ' ]"
rm -f "$R/unloaded" "$R/$VAR"
sh "$S" unload mei > /dev/null
sh "$S" halt
claim "unload mei takes mei_me and what hangs from it, the ones that are loaded, and leaves the card's" sh -c "[ \"\$(tr '\n' ' ' < '$R/unloaded')\" = 'mei_hdcp mei_pxp mei_me ' ]"
rm -f "$R/unloaded" "$R/$VAR"
sh "$S" reboot
claim "a restart is left as it was: no mark, nothing unloaded" sh -c "[ ! -e '$R/$VAR' ] && [ ! -e '$R/unloaded' ]"

# The boot after: one line a stop, by what the stop left.
journal "2026-11-26T13:47:07+00:00 calber systemd-logind[1170]: System is powering down."
sh "$S" poweroff; dump "reboot: Power down"; sh "$S" boot
gnu_claim "a mark and a dump ending Power down: the kernel finished, and what is left is the firmware" has 'reached "Power down".*THE FIRMWARE DID NOT CUT ITS POWER'
claim "the line carries the hook's own words" has 'The hook: hook reached .* for poweroff, unload mei'
claim "the boot clears the mark" test ! -e "$R/$VAR"
claim "and arms the kernel's dump for this boot" grep -q Y "$R/sys/module/printk/parameters/always_kmsg_dump"

rm -rf "$R/var/lib/systemd/pstore/1795700000"
sh "$S" poweroff; sh "$S" boot
claim "a mark and no dump: a driver's shutdown" has "NO DUMP.*IT HUNG IN A DRIVER'S SHUTDOWN"

sh "$S" boot
claim "neither: systemd-shutdown before its hooks" has 'The hook: NOT REACHED.*BEFORE ITS HOOKS'

sh "$S" poweroff; dump "nvidia 0000:01:00.0: shutdown"; sh "$S" boot
gnu_claim "a dump that does not reach Power down is named to be read, not called clean" has 'does not reach "Power down"'
rm -rf "$R/var/lib/systemd/pstore/1795700000"

journal "2026-11-26T08:00:00+00:00 calber systemd-logind[1170]: System is powering down."
sh "$S" boot
claim "a stop from before the arming is not read as a hang" has 'before the trace was armed'

journal "2026-11-26T13:47:07+00:00 calber systemd-logind[1170]: System is rebooting."
sh "$S" boot
claim "a restart is said to be one" has 'was a restart'

journal "2026-11-26T13:40:00+00:00 calber kernel: perf: interrupt took too long"
sh "$S" boot
claim "a boot that ended with no stop asked (a cut, a held button) is said to be that" has 'no stop asked of it'

claim "status reads without root and shows the lines" sh -c "sh '$S' status | grep -q 'no stop asked of it'"
rm -rf "$R"

echo
[ "$failed" = 0 ] && echo PASSED || echo "FAILED: $failed claim(s)"
[ "$failed" = 0 ]
