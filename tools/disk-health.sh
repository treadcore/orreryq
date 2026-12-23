#!/bin/sh
# disk-health.sh -- why a machine's drives come and go, read as root, changing nothing.
#
# Paul, 23 December: bosporus "came back different" at its boots of 19 and 20 December (a WD80EMAZ
# one boot, an ST8000DM004 the next), and "the HD swaps are not intentional". On 20 December at
# 17:36 a second WD80EMAZ (serial 7HKNRK6J) showed up as sdk and is gone now: its link in
# /dev/disk/by-id points at nothing. The user account cannot read the kernel log or SMART, so this
# is run once by a person, as root:
#
#     scp tools/disk-health.sh user@bosporus:/tmp/ && ssh -t user@bosporus doas sh /tmp/disk-health.sh
#
# It READS ONLY: no test is started, nothing is mounted, written, rescanned or spun down. It prints
# its findings and keeps them in /tmp/disk-health.txt (readable by the user), so they can be
# fetched afterward. POSIX sh, for Alpine's ash.

OUT=/tmp/disk-health.txt

say() { printf '\n== %s\n' "$*"; }

main() {
say "$(hostname) at $(date '+%Y-%m-%d %H:%M:%S %Z'), up $(uptime | sed 's/.*up *//; s/,  *[0-9]* user.*//')"

say "Drives now (lsblk)"
lsblk -d -o NAME,SIZE,MODEL,SERIAL,HCTL,STATE 2>/dev/null

say "Which port each drive is on (ataN = a cable and a controller port)"
for d in /sys/block/sd*; do
  n=${d##*/}
  p=$(readlink -f "$d/device" | grep -o 'ata[0-9]*' | head -1)
  h=$(readlink -f "$d/device" | grep -o 'host[0-9]*' | head -1)
  c=$(readlink -f "$d/device" | sed 's#/host[0-9].*##; s#.*/##')
  printf '%-4s %-6s %-6s controller %s  %s\n' "$n" "${p:--}" "$h" "$c" "$(cat "$d/device/model" 2>/dev/null)"
done

say "The LSI card's slots (host2:0:T:0, T = 0..7: two breakout cables, slots 0-3 and 4-7)"
for t in 0 1 2 3 4 5 6 7; do
  n=$(lsblk -d -n -o NAME,HCTL 2>/dev/null | awk -v h="2:0:$t:0" '$2 == h {print $1}')
  echo "slot $t: ${n:-EMPTY}"
done

say "Controllers"
lspci 2>/dev/null | grep -iE 'sata|ahci|raid|sas|storage' || echo "(lspci not installed)"

say "Stale disk links (a drive the kernel had and lost)"
for l in /dev/disk/by-id/*; do
  case "$l" in *-part*) continue ;; esac
  [ -e "$l" ] || echo "GONE: ${l##*/} -> $(readlink "$l")"
done

say "Kernel, this boot: link resets, errors, drives attached and lost"
dmesg 2>/dev/null | grep -iE 'mpt[23]sas|mpt2sas_cm|sas: |log_info|ata[0-9.]+: (hard resetting|SATA link|link is slow|limiting SATA|SError|exception|failed command|COMRESET|softreset failed|disabled)|I/O error|Medium Error|offline device|detected capacity change|Attached SCSI disk|rejecting I/O|Buffer I/O' | tail -120

say "Kernel, earlier boots (/var/log/messages*): the same lines"
for f in /var/log/messages.0 /var/log/messages; do
  [ -r "$f" ] && grep -hiE 'mpt[23]sas|log_info|ata[0-9.]+: (hard resetting|SATA link down|SError|exception|COMRESET|softreset failed|disabled)|I/O error|Medium Error|Attached SCSI disk|rejecting I/O' "$f" | tail -80
done
ls -l /var/log/messages* 2>/dev/null

say "Boots, as the log has them"
grep -h 'Linux version' /var/log/messages* 2>/dev/null | cut -c1-80

say "SMART, every drive (read only: -H health, -A attributes, error log)"
if ! command -v smartctl >/dev/null; then
  echo "smartctl is not installed (apk add smartmontools)"
else
  for d in /dev/sd?; do
    [ -b "$d" ] || continue
    echo
    echo "---- $d"
    smartctl -i "$d" | grep -E 'Device Model|Serial Number|User Capacity|SATA Version'
    smartctl -H "$d" | grep -iE 'overall|result'
    smartctl -A "$d" | grep -E 'Reallocated_Sector|Reported_Uncorrect|Command_Timeout|Current_Pending|Offline_Uncorrectable|UDMA_CRC_Error|Power_On_Hours|Power_Cycle_Count|Start_Stop|Temperature_Celsius|Spin_Retry|Load_Cycle'
    smartctl -l error "$d" | grep -E 'ATA Error Count|No Errors Logged' | head -2
  done
fi

say "Power: the supply's rails as the board reads them, when it can"
sensors 2>/dev/null | grep -iE 'in[0-9]|12v|5v|3\.3v|vcc' | head -12 || echo "(no sensors)"

say "What to read"
cat <<'T'
UDMA_CRC_Error_Count rising, or "hard resetting link" / "SATA link down" on one ataN: the cable or
  the port (or the backplane), not the drive. Reseat or swap the cable; the drive is likely fine.
Reallocated / Pending / Offline_Uncorrectable above zero, or health not PASSED: the drive itself.
Several ports dropping at once, or drives missing at boot but not in use: power. Eleven drives on
  one supply spin up together; a tired supply or a shared splitter loses one at random.
A drive that is GONE above, or missing from lsblk: it fell off after boot (look for its ataN above).
T
}

main 2>&1 | tee "$OUT"
chmod 644 "$OUT"
echo
echo "Kept in $OUT"
