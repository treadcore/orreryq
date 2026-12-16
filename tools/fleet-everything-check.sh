#!/bin/sh
# The one password's root half (fleet-everything.sh), run for real in a throwaway container: the packages
# updated, each step run from root's own folder after the terminal has gone, a failed step not stopping the
# next. Each line is a claim; the first false one ends it. ON THE MAC, never on a machine of the fleet:
#
#     for i in alpine:3.24 ubuntu:24.04; do tar -C tools -cf - fleet-everything.sh fleet-update.sh \
#         fleet-firmware.sh fleet-everything-check.sh | docker run -i --rm $i sh -c \
#         'mkdir /t && cd /t && tar xf - && IN_A_CONTAINER=yes sh fleet-everything-check.sh'; done
set -eu
[ "${IN_A_CONTAINER:-}" = yes ] || { echo "this installs and updates packages: only in a container (see its head)" >&2; exit 2; }
R=/var/lib/fleet-everything
fail() { echo "FAILED: $*"; cat $R/log 2>/dev/null | tail -20; exit 1; }
ok() { echo "ok  $*"; }
if command -v apk >/dev/null; then
    apk add -q doas util-linux-misc >/dev/null; root="doas -n"; adduser -D user
    mkdir -p /etc/doas.d; echo "permit nopass user" > /etc/doas.d/t.conf
else
    export DEBIAN_FRONTEND=noninteractive
    apt-get -qq update >/dev/null; apt-get -qq install -y sudo bsdutils >/dev/null 2>&1; root="sudo -n"; useradd -m user
    echo "user ALL=(ALL) NOPASSWD: ALL" > /etc/sudoers.d/t
fi
H=$(getent passwd user | cut -d: -f6)
mkdir -p "$H/orrery-recipes"; cp ./*.sh "$H/orrery-recipes/"
cat > "$H/orrery-recipes/one.sh" <<'S'
sleep 3; pwd > /tmp/where; [ -t 0 ] && echo tty >> /tmp/where; id -u >> /tmp/where
S
chown -R user "$H/orrery-recipes"
# As the user, on a terminal that closes at once, as ssh -t does.
su user -c "cd ~/orrery-recipes && script -qec \"$root sh fleet-everything.sh --detach 'one=sh one.sh' 'bad=sh -c \\\"exit 3\\\"' 'update=sh fleet-update.sh' 'last=touch /tmp/last'\" /dev/null" > /tmp/said || fail "it was not started: $(cat /tmp/said)"
grep -q "started: 4 step" /tmp/said && [ ! -f $R/result ] && ok "started, and the terminal is free before the first step has ended"
echo "echo changed > /tmp/changed" > "$H/orrery-recipes/one.sh"
i=0; until [ -f $R/result ]; do i=$((i + 1)); [ $i -lt 300 ] || fail "no result in ten minutes"; sleep 2; done
[ "$(sed -n 1p /tmp/where)" = $R/scripts ] && [ "$(sed -n 2p /tmp/where)" = 0 ] && [ ! -f /tmp/changed ] && ok "the steps ran as root, from root's own copy, with no terminal"
[ -f /tmp/last ] && ok "a step that failed did not stop those after it"
[ "$(cat $R/result)" = "done: one update last; failed: bad" ] || fail "the result said: $(cat $R/result)"
ok "the result names what was done and what failed: $(cat $R/result)"
grep -qE "by-hand (apk|apt) " /var/log/fleet-update.log && ok "the packages were updated: $(tail -1 /var/log/fleet-update.log | cut -d' ' -f3-)"
su user -c "cat $R/result $R/log" >/dev/null && ok "the user can read both without a password"
[ ! -f $R/running ] && ok "and nothing is left marked as running"
echo PASSED
