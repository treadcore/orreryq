# Orrery and copal-tm as Mac Applications: Bundles, Icons and Ad-hoc Signatures

*Paul Richeson · Lab Report — IEEE Format · 28 October 2026*

Paul Richeson, treadcore.org: producer, animator, writer, coder, implementer, developer, founder; Claude Code as the team pair (form and corrections of 7 December 2026 by Claude Opus 5.5). Copyright (c) 2026 Paul Richeson. MIT licensed, as orrery and copal-tm.

The same report is kept in both projects, as `docs/mac-app-lab-report.md`
in each. Companions:
- orrery's `tools/mac-app.sh` and `tools/mac-icon.py`;
- copal-tm's `tools/mac-app.sh`, `tools/mac-icon.py` and its `Makefile`
  (`make install`);
- copal-tm's `docs/design-lab-report.md` §X-B, on the macOS back end that
  gives the second application something real to show.

---

## Abstract: TL;DR, Question, Summary

<!-- form:front -->

!html(mac-app/form/seal.html)

**TL;DR.** orrery and copal-tm, two command-line programs with no dependencies, are now Mac applications in ~/Applications, Orrery.app, 1.4 megabytes, and Copal TM.app, 968 kilobytes, each with its own copy of the program, a launcher, a drawn icon and an ad-hoc signature that codesign verifies. Gatekeeper rejects both, as it rejects every bundle without a Developer ID: they are signed for this Mac, not yet for another person's.

**Question.** How do orrery and copal-tm, two command-line programs with no dependencies, become signed Mac applications that open from Finder, and how far does their signature reach?

**Summary.** orrery and copal-tm were command-line programs on the Mac that coordinates the fleet, an Apple M1 iMac on macOS 26.6.2; each was started from a terminal, orrery with a command line five options long. Both are now Mac applications in ~/Applications, opened from Finder, Launchpad, Spotlight and the Dock. Each bundle carries its own copy of the program, a small launcher named launch, an Info.plist, an icon drawn at 1,024 pixels by a short Python program and made into an icon file by sips and iconutil, and an ad-hoc signature; neither project gained a dependency. Orrery.app, 1.4 megabytes, runs orrery's AppKit window with the grove console's options written into its launcher, PATH put back and its output in ~/Library/Logs/orrery.log; Copal TM.app, 968 kilobytes, has Terminal open a window running copal-tm. codesign's deep verification passes both; Gatekeeper's assessment, spctl, rejects both, as it rejects every bundle without a Developer ID. Two faults were fixed: on the case-insensitive disk, a launcher named Orrery overwrote the binary orrery, so both launchers are now named launch; and proc_pidinfo refused an unprivileged reader 221 of 558 processes, so Copal TM lists root's processes through sysctl and draws a dash for the CPU and memory it cannot read. Handing either app to another person's Mac takes a Developer ID, and that is Paul's decision.

!html(mac-app/form/films.html)

<!-- /form:front -->

<!-- form:update -->

**Update, 7 December 2026.** Later work changed how Orrery.app is installed, signed and started; no later report in the series covers Copal TM.app. The same afternoon, 28 October, orrery got a Makefile (its git history, 14:03): make install builds the binary and makes Orrery.app, and keeps the app's options from one install to the next. At 16:02 the app moved to the Applications folder every account shares, where it may be written, and to the home folder's own Applications folder otherwise. On 18 November, *The Same Application Tomorrow* replaced the ad-hoc signature and the launcher script of Sections III and IV. Signed ad hoc, every build was a new application to macOS's local network privacy, and a bundle whose executable was a script gave it no code to file the grant under, so the Mac refused 333 of 349 of the console's ssh connections in three minutes. Now make install signs Orrery.app with a self-signed identity of orrery's own (tools/mac-sign.sh); the binary is the bundle's executable and does the launcher's three jobs itself (src/bundle.rs), reading its options from Contents/Resources/arguments. Gatekeeper's verdict is unchanged: handing the app to another Mac still wants a Developer ID and notarization (that report's Section VI-B).

<!-- /form:update -->

**Abstract.** orrery and copal-tm were installed on the Mac that coordinates the fleet as
command-line programs. Each was started from a terminal, and orrery with a
command line five options long. Both are now also Mac applications in
`~/Applications`, opened from Finder, Launchpad, Spotlight and the Dock.

| | Orrery.app | Copal TM.app |
| --- | --- | --- |
| What it is | orrery's native AppKit window, started with the grove console's options | a launcher: Terminal opens a window running copal-tm |
| How it is made | `tools/mac-app.sh [OPTIONS]` | `make install` (`APP=0` skips it) |
| Size | 1.4 MB | 968 KB |
| Signature | ad hoc, sealed (`codesign -v --deep` passes) | ad hoc, sealed |

Each bundle has:
- a copy of its program;
- a small launcher script;
- an `Info.plist`;
- an icon drawn by a short Python program in the project's own colors;
- an ad-hoc code signature.

Neither project gained a dependency: the tools used are `sips`,
`iconutil`, `codesign` and Python's `zlib`, all part of macOS. *[Correction, 7 December 2026: Python 3 is not part of macOS itself. On this Mac, checked today, the python3 that comes with macOS is only Apple's shim, the same file as its git, and it runs the Python 3.9.6 of Apple's Command Line Tools, with that Python's own zlib; sips, iconutil and codesign are macOS's own. No dependency was gained all the same: the Command Line Tools were already on the Mac for cargo's linker (From Cargo to a Mac Application, Section II).]*

Two faults were found and fixed on the way:
- on a Mac's case-insensitive disk, a launcher named `Orrery` overwrote the
  binary `orrery`;
- macOS refuses an unprivileged reader most of root's processes (in the
  macOS back end).

The signatures are **ad hoc**: they satisfy Apple silicon's rule that all
code is signed, and they let the bundles open on this Mac. Gatekeeper's own
assessment (`spctl -a`) **rejects** both, as it rejects every bundle without
a Developer ID. The bundles are signed applications for this Mac. They are
not yet ones to hand to another person's Mac (§VII).

<!-- form:passes -->

## Three Passes: for a Five-Year-Old, for Everyone, for the Engineer

**Like you are five.** Paul has two helper programs on his Mac. One, orrery, keeps watch over a room full of computers; the other, copal-tm, shows how hard a computer is working. Before, he had to type a long line of words to start them. Now each lives in a box in the Mac's Applications folder, with a picture on the front, and one click opens it. In each box are the program itself, a little note that says how to start it, a label that tells the Mac what is inside, and a picture drawn by a short program. Each box is sealed, so the Mac can tell if anyone changes what is inside. The seal is homemade: Paul's Mac opens the box, but if he mailed it to a friend, the friend's Mac would refuse it unless told to trust it. A seal that every Mac accepts needs a paid membership with Apple, and that is Paul's choice. (Figs. P1 and P2.)

!html(mac-app/form/pass1.html)

**For everyone.** Four parties use the two applications. Paul makes them, with one script for orrery, tools/mac-app.sh, and make install for copal-tm, and opens them from Finder, Launchpad, Spotlight or the Dock; Launch Services registers each bundle so the Mac can find it; Terminal gives copal-tm its window; and Gatekeeper judges a bundle that came from elsewhere. The script builds the release binary, writes Orrery.app.new with a copy of the binary, a launcher and an Info.plist, draws the icon, signs the binary and then the bundle, moves the new bundle over the old and registers it; a failure leaves the working app in place. Orrery's launcher puts PATH back, because Finder starts an app with a bare one, sends orrery's output to a log and opens the window; Copal TM's launcher asks Terminal to open copal-tm, then exits. The signature is ad hoc: enough for this Mac, and rejected by Gatekeeper. (Figs. P3 and P4.)

!html(mac-app/form/pass2.html)

**For the engineer.** Inside mac-app.sh, cargo builds the binary and the bundle is written as Orrery.app.new. tools/mac-icon.py draws the icon on N = 1,024 pixels a side, giving each pixel the cover α = min(1, max(0, 0.5 − d)), where d is the distance in pixels from the pixel's center to the shape's edge, positive outside, so edges are smooth without supersampling; zlib writes the RGBA PNG, sips scales it to the ten iconset sizes, and iconutil makes the icon file. codesign signs the binary, then the bundle, and seals a hash of every file: codesign's verification passes only while H(fᵢ) = hᵢ for every file i, where H is the hash, fᵢ the file's bytes now and hᵢ its hash at signing. On the case-insensitive disk, names a and b are one file when lower(a) = lower(b): the first build's launcher, Orrery, replaced the binary, orrery, and codesign refused the bundle. Gatekeeper accepts a downloaded bundle only with a Developer ID and notarization. (Figs. P5 and P6.)

!html(mac-app/form/pass3.html)

<!-- /form:passes -->

## I. Objective

<!-- form:map1 -->

!html(mac-app/form/map1.html)

<!-- /form:map1 -->

Paul's prompts:

> After make install, how do I get an application launcher, like in the
> Applications folder? Can I also get this install for Orrery?

<!-- form:g1 -->

!html(mac-app/form/g1.html)

<!-- /form:g1 -->

> Write a lab report about making orrery and copal-tm into signed Mac
> applications. Place documentation in both projects.

<!-- form:g2 -->

!html(mac-app/form/g2.html)

<!-- /form:g2 -->

<!-- form:b1 -->

!html(mac-app/form/b1.html)

<!-- /form:b1 -->

1. After `make install`, copal-tm should also be an application in the
   Applications folder.
2. The same for orrery, which has no Makefile.
3. Sign both, and record how, in both projects.

<!-- form:s1 -->

!html(mac-app/form/s1.html)

<!-- /form:s1 -->

## II. Materials

<!-- form:map2 -->

!html(mac-app/form/map2.html)

<!-- /form:map2 -->

| Item | Detail |
| --- | --- |
| Machine | the iMac that coordinates grove: Apple M1 (arm64, 4 Efficiency and 4 Performance cores), 16 GB, macOS 26.6.2, a case-insensitive APFS disk |
| orrery | `~/code/orrery`, no dependencies; `--gui` opens an AppKit window through the Objective-C runtime (`src/mac.rs`) |
| copal-tm | `~/code/copal-tm` 0.1.4, no dependencies, a terminal program; since commit 0a8730f it reads macOS natively |
| Tools | `sips` and `iconutil` (icons), `codesign` and `spctl` (signing and its check), `lsregister` (Launch Services), `open` |
| Precedent | treadcore's `scripts/install.sh`, which builds `~/Applications/Treadcore.app` |

<!-- form:s2 -->

!html(mac-app/form/s2.html)

<!-- /form:s2 -->

<!-- form:g3 -->

!html(mac-app/form/g3.html)

<!-- /form:g3 -->

<!-- form:g4 -->

!html(mac-app/form/g4.html)

<!-- /form:g4 -->

## III. Why these choices

<!-- form:map3 -->

!html(mac-app/form/map3.html)

<!-- /form:map3 -->

| Question | Answer | Because |
| --- | --- | --- |
| `/Applications` or `~/Applications`? | **`~/Applications`**, settable with `APPDIR` | Treadcore.app is already there; it needs no administrator; Finder, Launchpad and Spotlight index it the same |
| Should the bundle run the installed binary or carry its own? | **its own copy**, in `Contents/MacOS` | a bundle that carries its code can be signed and sealed whole; it does not break when `~/.local/bin` changes |
| How does a terminal program become an app? | `open -a Terminal FILE` on the copy inside the bundle | Terminal runs an executable file in a new window. AppleScript (`tell application "Terminal" to do script`) would ask for Automation permission on first use; `open` does not |
| Does the launcher app need a Dock icon? | **no** (`LSUIElement`) for Copal TM; **yes** for Orrery | Copal TM's launcher exits once Terminal has the window, so a Dock icon would only bounce. Orrery's launcher `exec`s the window itself, so the Dock icon is orrery's own |
| How does orrery get its options? | written into the launcher when the app is made: `tools/mac-app.sh --operator paul --fleet grove --fleet-cmd … --queue …` | an app opened from Finder has no command line; running the script again changes them |
| What PATH and output does it have from Finder? | `~/.local/bin`, Homebrew and `/usr/local/bin` put back; output appended to `~/Library/Logs/orrery.log` | Finder starts an app with a bare PATH, and orrery runs `copal fleet` and Python tools; with no terminal, the log is where it speaks |
| How are the icons made? | a Python drawing at 1,024 px, anti-aliased by signed distance, written as RGBA PNG with `zlib`; `sips` scales to the ten iconset sizes; `iconutil` makes the `.icns` | no image library to install; the drawing lives in the repository and can be regenerated; transparency for the corners (PPM, which `sips` also reads, has none) |
| Which signature? | **ad hoc** (`codesign --sign -`), the binary and then the bundle | Apple silicon runs only signed code. Ad hoc needs no certificate, and is what the Rust linker already applies. A Developer ID costs an Apple Developer Program membership and is Paul's decision (§VII) |
| How is a failed build kept from breaking the app? | built as `NAME.app.new`, then moved over the old | a failure leaves the working bundle in place |

<!-- form:s3 -->

!html(mac-app/form/s3.html)

<!-- /form:s3 -->

<!-- form:g5 -->

!html(mac-app/form/g5.html)

<!-- /form:g5 -->

<!-- form:g6 -->

!html(mac-app/form/g6.html)

<!-- /form:g6 -->

<!-- form:g7 -->

!html(mac-app/form/g7.html)

<!-- /form:g7 -->

## IV. The bundles

<!-- form:map4 -->

!html(mac-app/form/map4.html)

<!-- /form:map4 -->

![orrery's icon](mac-app/orrery-icon.png) ![copal-tm's icon](mac-app/copal-tm-icon.png)

*Fig. 1. The icons at 256 px. orrery's (left): a brass sun and three tilted
orbits on the window's paper (`draw.rs`, light theme: base `#fce2ab`, line
`#c4a870`, accent `#87704f`). copal-tm's (right): the CPU history's green
trace over its grid and four ladder meters, in the program's own hues
(green `#7cf05a`, cyan `#4fe3e8`, orange `#f0a03a`, yellow `#f2e34a`).*

<!-- form:g8 -->

!html(mac-app/form/g8.html)

<!-- /form:g8 -->

<!-- form:b2 -->

!html(mac-app/form/b2.html)

<!-- /form:b2 -->

```
Orrery.app/Contents/
  Info.plist            org.copal.orrery, CFBundleExecutable = launch
  MacOS/launch          PATH, the log, then exec orrery --gui OPTIONS
  MacOS/orrery          the release binary
  Resources/orrery.icns 486,037 bytes
  _CodeSignature/

Copal TM.app/Contents/
  Info.plist            org.copal.copal-tm, CFBundleExecutable = launch, LSUIElement
  MacOS/launch          exec open -a Terminal "$(dirname "$0")/copal-tm"
  MacOS/copal-tm        the release binary
  Resources/copal-tm.icns 178,554 bytes
  _CodeSignature/
```

<!-- form:s4 -->

!html(mac-app/form/s4.html)

<!-- /form:s4 -->

The launchers, as written:

```sh
#!/bin/sh
# Orrery.app's launcher, written by /Users/user/code/orrery/tools/mac-app.sh.
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
mkdir -p "$HOME/Library/Logs"
exec "$(dirname "$0")/orrery" --gui '--operator' 'paul' '--fleet' 'grove' '--fleet-cmd' '/Users/user/.local/bin/copal fleet' '--queue' '/Users/user/code/treadcore/build/queue/grove' >>"$HOME/Library/Logs/orrery.log" 2>&1
```

```sh
#!/bin/sh
# Copal TM.app's launcher, written by copal-tm's tools/mac-app.sh.
exec open -a Terminal "$(dirname "$0")/copal-tm"
```

<!-- form:s5 -->

!html(mac-app/form/s5.html)

<!-- /form:s5 -->

## V. Method, to repeat

<!-- form:map5 -->

!html(mac-app/form/map5.html)

<!-- /form:map5 -->

**orrery** (no Makefile; the script builds, installs and bundles):

```sh
cd ~/code/orrery
tools/mac-app.sh --operator paul --fleet grove \
    --fleet-cmd "$HOME/.local/bin/copal fleet" \
    --queue "$HOME/code/treadcore/build/queue/grove"
# also: tools/mac-app.sh            (the fleet alone, --gui added)
#       APPDIR=/Applications tools/mac-app.sh ...
#       tools/mac-app.sh --uninstall
```

<!-- form:s6 -->

!html(mac-app/form/s6.html)

<!-- /form:s6 -->

It runs `cargo build --release` and installs `~/.local/bin/orrery`. It
writes the bundle, draws the icon, signs the binary and then the bundle,
swaps the bundle in, and registers it with Launch Services. It ends by
printing the command line the app will run.

<!-- form:g9 -->

!html(mac-app/form/g9.html)

<!-- /form:g9 -->

<!-- form:b3 -->

!html(mac-app/form/b3.html)

<!-- /form:b3 -->

**copal-tm:**

```sh
cd ~/code/copal-tm
make install            # ~/.local/bin/copal-tm and ~/Applications/Copal TM.app
make install APP=0      # the binary only
make uninstall          # both
```

<!-- form:s7 -->

!html(mac-app/form/s7.html)

<!-- /form:s7 -->

**Checking a bundle:**

```sh
codesign -v --deep ~/Applications/Orrery.app      # silent and 0: sealed
codesign -dv ~/Applications/Orrery.app            # Signature=adhoc
spctl -a -vv ~/Applications/Orrery.app            # Gatekeeper's verdict
open ~/Applications/Orrery.app; tail ~/Library/Logs/orrery.log
```

<!-- form:s8 -->

!html(mac-app/form/s8.html)

<!-- /form:s8 -->

## VI. Results

<!-- form:map6 -->

!html(mac-app/form/map6.html)

<!-- /form:map6 -->

| Check | Orrery.app | Copal TM.app |
| --- | --- | --- |
| `codesign -v --deep` | passes | passes |
| `codesign -dv` | `Identifier=org.copal.orrery`, `Signature=adhoc`, `TeamIdentifier=not set`, sealed resources v2 | `Identifier=org.copal.copal-tm`, the same otherwise |
| `spctl -a -vv` (Gatekeeper) | **rejected** | **rejected** |
| Opened with `open` | the window opened; the log: `orrery: window open, backing scale 2  posture: operator`; the process is `Orrery.app/Contents/MacOS/orrery --gui --operator paul --fleet grove …` | a Terminal window running `Copal TM.app/Contents/MacOS/copal-tm` (pid 35522) |
| Icon drawing | 16.5 s for 1,024² pixels in Python | about the same |
| Build of the bundle after the binary | under a minute, mostly the icon | the same |

<!-- form:s9 -->

!html(mac-app/form/s9.html)

<!-- /form:s9 -->

<!-- form:g10 -->

!html(mac-app/form/g10.html)

<!-- /form:g10 -->

<!-- form:g11 -->

!html(mac-app/form/g11.html)

<!-- /form:g11 -->

**The faults, in the order found:**

1. *The launcher overwrote the binary.* The first Orrery.app named its
   launcher `Orrery` and its binary `orrery`, in the same folder. On a
   case-insensitive disk those are one file: writing the launcher replaced
   the binary. `codesign` then refused the bundle ("code object is not
   signed at all … `Contents/MacOS/orrery`"). That message read at first
   like a missing signature, and the script's comment said so. Listing the
   folder showed a single 409-byte file; the error was the collision. Both
   launchers are now named `launch`, and the comment is corrected.
2. *An unprivileged user cannot read root's processes on macOS* (found the
   same day while writing copal-tm's macOS back end, LR in copal-tm
   §X-B):
   - `proc_pidinfo(PROC_PIDTBSDINFO)` refused 221 of 558 processes;
   - `sysctl KERN_PROC_ALL` lists them all, as `ps` reads them;
   - their CPU and memory stay unreadable (`/bin/ps` is setuid root to get
     them), and Copal TM draws a dash there, not a zero.

<!-- form:s10 -->

!html(mac-app/form/s10.html)

<!-- /form:s10 -->

**Errors and limits.** The Gatekeeper verdict and the launches were checked
on this one Mac. Nothing was tried on a second Mac, so §VII's account of one
is Apple's documented behavior, not a measurement.

<!-- form:g12 -->

!html(mac-app/form/g12.html)

<!-- /form:g12 -->

## VII. Discussion: what "signed" means here

<!-- form:map7 -->

!html(mac-app/form/map7.html)

<!-- /form:map7 -->

macOS has three levels, and these bundles are on the first:

| Level | What it takes | What it gives |
| --- | --- | --- |
| **Ad hoc** (these) | `codesign --sign -`; no certificate | Apple silicon runs the code; the bundle is sealed, so a changed file is detected (`codesign -v` fails). Opens on the Mac that built it, and on a Mac it is copied to without the quarantine flag (`scp`, `rsync`) |
| Developer ID | an Apple Developer Program membership; `codesign --sign "Developer ID Application: …" --options runtime` | a named, revocable signer; Gatekeeper still asks for notarization |
| Notarized | Developer ID, then `xcrun notarytool submit … --wait` and `xcrun stapler staple` | `spctl` accepts; opens with no warning after a download |

<!-- form:g13 -->

!html(mac-app/form/g13.html)

<!-- /form:g13 -->

<!-- form:b4 -->

!html(mac-app/form/b4.html)

<!-- /form:b4 -->

A bundle that is downloaded, mailed or AirDropped arrives quarantined.
Gatekeeper refuses an ad-hoc one: the person must Control-click, choose
Open, and confirm, or remove the flag (`xattr -dr com.apple.quarantine`).
For the fleet's console on its own Mac, ad hoc is what is wanted: nothing to
renew and nothing to pay. For handing orrery or Copal TM to another person,
the next step is a Developer ID. The scripts' two `codesign` lines take an
identity in place of `-` and are otherwise ready for it. That is Paul's
decision, and it costs a membership.

<!-- form:s11 -->

!html(mac-app/form/s11.html)

<!-- /form:s11 -->

Two smaller points remain open:
- Copal TM uses Terminal. A person who lives in iTerm or Ghostty would want
  the launcher to name that program instead.
- Orrery's options are fixed when the app is made. A second fleet would
  want a second app, or a choice in the window.

<!-- form:s12 -->

!html(mac-app/form/s12.html)

<!-- /form:s12 -->

<!-- form:data -->

## Test Data and Simulations

Everything was checked on the one Mac that made the bundles, the M1 iMac on macOS 26.6.2, with its case-insensitive APFS disk. Each bundle was checked with codesign, for its seal, its identifier and its kind of signature, and with spctl, for Gatekeeper's verdict, then opened with open: for Orrery.app, the window, the line in ~/Library/Logs/orrery.log and the process's command line were read; for Copal TM.app, the Terminal window and the process running copal-tm. The icon's drawing and the bundle's build were timed, and the files' sizes read. copal-tm's process reads were counted the same day, while its macOS back end was written. Nothing was tried on a second Mac: what happens there is Apple's documented behavior, not a measurement.

| Measure | Orrery.app | Copal TM.app |
|---|---|---|
| Bundle size | 1.4 MB | 968 KB |
| Icon file | 486,037 bytes | 178,554 bytes |
| Icon drawing, 1,024² pixels in Python | 16.5 s | about the same |
| Bundle build after the binary | under a minute, mostly the icon | the same |
| Seal (codesign, deep check) | passes | passes |
| Gatekeeper's verdict (spctl) | rejected | rejected |
| The first launcher, after it overwrote the binary | a single 409-byte file | not reported |
| Processes proc_pidinfo refused | not measured | 221 of 558 |

!html(mac-app/form/data.html)

Neither chart is a simulation. Fig. T1 is a replay of the process counts in the table above, and Fig. T2 a replay of its two icon sizes. The report runs no model forward; what it computes is the icon itself, each of its 1,024² pixels given its cover from its distance to an edge (Pass 3).

<!-- /form:data -->

