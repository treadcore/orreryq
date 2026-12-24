#!/bin/sh
# burn-disc.sh set | 1|2|3 -- the archive's three discs, burned as a set, or the Archiver opened on one.
#
# Paul, 23 December: "can you open it with those folders customized" and then "can you do this as a
# set?". There is one drive, so a set is three burns in a row: this burns each disc folder with the
# Blu-ray Archiver's own tool (bluray.py burn: 4x, verified, ejected, then the folder moves to
# ~/Downloads/Burned), and between discs waits for a blank one to be put in. No Make Disc Folders
# step: each folder already is one disc, with its README and SHA256SUMS.
#
#     burn-disc.sh set     every disc not yet burned, 1 to 3, waiting for a blank BD-25 before each
#     burn-disc.sh 1|2|3   the Archiver app opened on that disc's folder, to burn it by hand
#
#     1  ~/Downloads/Orrery-Archive   the training packs, PACK-001 to 049
#     2  ~/Downloads/Orrery-Code      repositories, this Mac, the queue, PACK-050, radbeeper, Copal
#     3  ~/Downloads/Orrery-Films     the films
#
# After a verified disc, its packs are written into the queue's archive/packs/BURNED.tsv
# (fleet-archive.py burned), so the next archive begins after them. A disc that does not burn or does
# not verify stops the set; its folder stays where it was, and `burn-disc.sh set` again carries on
# from it with a new blank. The app opened by hand takes its folder from BLURAY_QUEUE.
BLURAY="$HOME/code/bluray/bluray.py"
ARCHIVE="$HOME/code/orrery/tools/fleet-archive.py"
QUEUE="$HOME/code/treadcore/build/queue/grove"
DAY=${DAY:-$(date +%Y-%m-%d)}   # DAY=2026-12-23 keeps a set's labels alike across midnight
ISO=${ISO:-}                     # ISO=1 builds a UDF image first and burns that with hdiutil
SPEED=${SPEED:-4}                # SPEED=2 is slower and kinder to a slim drive

folder() { case "$1" in 1) echo "$HOME/Downloads/Orrery-Archive" ;; 2) echo "$HOME/Downloads/Orrery-Code" ;; 3) echo "$HOME/Downloads/Orrery-Films" ;; esac; }
label() { case "$1" in 1) echo "Orrery 1 of 3: training, $DAY" ;; 2) echo "Orrery 2 of 3: code and records, $DAY" ;; 3) echo "Orrery 3 of 3: films, $DAY" ;; esac; }
packs() { case "$1" in 1) echo "PACK-001 PACK-049" ;; 2) echo "PACK-050 PACK-050" ;; esac; }

blank() {
  python3 "$BLURAY" drive --json 2>/dev/null | python3 -c 'import json,sys
d = json.load(sys.stdin)
sys.exit(0 if d["drive"].get("blank") and not d.get("burning") else 1)'
}

case "$1" in
  set)
    for d in 1 2 3; do
      F=$(folder $d)
      if [ ! -d "$F" ] || [ -z "$(ls -A "$F" 2>/dev/null)" ]; then
        echo "disc $d: $(basename "$F") is not here (burned already, in ~/Downloads/Burned?): skipped"
        continue
      fi
      echo
      echo "== disc $d of 3: $(basename "$F")   write on it: $(label $d)"
      if ! blank; then
        echo "   Put a blank BD-25 in the drive. Waiting for it (Ctrl-C stops; nothing is lost)..."
        until blank; do sleep 5; done
      fi
      OUT=$(mktemp -t burn-disc)
      { python3 "$BLURAY" burn --yes --speed "$SPEED" ${ISO:+--iso} "$F"; echo $? > "$OUT.rc"; } 2>&1 | tee "$OUT"; rc=$(cat "$OUT.rc"); rm -f "$OUT.rc"
      # drutil can say "Burn failed" and still exit 0 (23 Dec 2026), so its words count too
      if [ $rc -ne 0 ] || grep -qi 'burn failed' "$OUT"; then
        B="$(dirname "$F")/Burned/$(basename "$F")"
        [ -d "$B" ] && [ ! -e "$F" -o -z "$(ls -A "$F" 2>/dev/null)" ] && { rmdir "$F" 2>/dev/null; mv "$B" "$F"; echo "   moved $(basename "$F") back out of Burned"; }
        echo; echo "disc $d did not burn or did not verify: the set stops here. $(basename "$F") stays where it is;"
        echo "put in a new blank and run burn-disc.sh set again."; rm -f "$OUT"; exit 1
      fi
      rm -f "$OUT"
      if [ -d "$F" ] && [ -n "$(ls -A "$F" 2>/dev/null)" ]; then
        echo "disc $d: the burn ended but $(basename "$F") did not move to Burned: stopping to be safe."; exit 1
      fi
      p=$(packs $d)
      if [ -n "$p" ]; then
        python3 "$ARCHIVE" "$QUEUE" burned $p "$(label $d)" && echo "   recorded: ${p% *} to ${p#* } burned, \"$(label $d)\""
      fi
      echo "   disc $d done. Label it: $(label $d)"
    done
    echo
    echo "The set is done. The folders are in ~/Downloads/Burned; delete them when the discs are kept."
    ;;
  1|2|3)
    F=$(folder "$1")
    APP="$HOME/Applications/Blu-ray/Blu-ray Archiver.app"
    [ -d "$APP" ] || { echo "no app at $APP (cd ~/code/bluray && make install)"; exit 1; }
    [ -d "$F" ] || { echo "no folder $F"; exit 1; }
    if pgrep -f "Blu-ray Archiver.app/Contents/MacOS" >/dev/null; then
      osascript -e 'tell application "Blu-ray Archiver" to quit' >/dev/null 2>&1
      sleep 2
    fi
    open -n --env BLURAY_QUEUE="$F" "$APP"
    echo "Blu-ray Archiver opened on $F"
    ;;
  *)
    sed -n '2,16p' "$0" | sed 's/^# \{0,1\}//'
    exit 2
    ;;
esac
