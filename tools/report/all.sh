#!/bin/sh
# Every lab report in docs/ as its page: REPORT SHORT-TITLE EYEBROW. An eyebrow names the project, Orreryq
# (Paul, 6 November: the pages carry the new name; the program, its command and Orrery.app stay orrery).
# Add a line for a new report, run it, and link the page from docs/index.html. Then every report of
# orrery and of treadcore is collected as HTML and listed in docs/reports.html (collect.py), so the
# collection keeps up with both repositories.
set -eu
cd "$(dirname "$0")/../../docs"
while IFS='|' read -r name short eyebrow; do
    [ -n "$name" ] || continue
    python3 ../tools/report/build.py "$name-lab-report.md" "$name-lab-report.html" "$short" "$eyebrow"
done <<'LIST'
appkit-gui|From Cargo to AppKit|Rust · AppKit · no crates
mac-app|Mac Applications|Orreryq · the app · bundles and signatures
cuda-node|A CUDA Node|Orreryq · the fleet · CUDA
cuda-shim|Two Worlds on One Kernel|Orreryq · the fleet · CUDA 12.9 on Alpine through an Ubuntu shim of glibc, outside in, three passes
tests|Every Test, and What It Says About the Nets|Orreryq · treadcore and crucible · the compilers, the card, the census and the training, each test drawn
alpine-cuda|Alpine CUDA Mode|Orreryq · the fleet · an RTX 4060 Ti under Copal's Alpine, CUDA in a glibc sandbox
pascal-versions|Held Back on Purpose|Orreryq · the fleet · CUDA versions
cuda-hybrid|One Source, Two CUDAs|Orreryq · crucible · CUDA 12 and 13
difficulty|Promotion Difficulty|Orreryq · the search · promotions
copal-machines|Copal Machines Join|Orreryq · the fleet · machines
storage|Fleet Storage|Orreryq · the fleet · storage
fleet-commanders|Fleet Commanders|Orreryq · the fleet · commanders
fleet-orchestration|Commanding the Fleet|Orreryq · the fleet · orchestration
brain-versions|Many Versions of One Brain|Orreryq · the brain · whole-number choices
algorhythm|Algorhythm|Orreryq · the brain · hybrid programming
analysis|Reading a Growing Brain|Orreryq · the brain · analysis
balance|Too Many Shots|Orreryq · the game · balance
jaguaribe-clock|A Dead Clock Battery|Orreryq · the fleet · machines
whole-line|The Whole Line|Orreryq · the fleet · the line, end to end
double|The Double Report|Orreryq · the fleet · the design and the guide
bot-styles|Eight Named Minds|Orreryq · the brain · styles and bridges
fortify|A Stale Dial|Orreryq · the brain · what we measured and changed
terrain|A Terrain for Each Dataset|Orreryq · the brain · maxima and what works on them
waves|Waves, Width and Waiting|Orreryq · the brain and the fleet · temperament, capacity, the queue
economy|The Zero-Sum Economy|treadcore · the game and the brain · ore, oil, workers, supply, trade
diff|The Day's Difference|Orreryq · treadcore · 2 November in exact code, flow and UML
nets|The Nets Explorer|Orreryq · the brain · every learned net, where it has been, kept by request
x8dt3|The X8DT3-LN4F, Warm Again|Orreryq · the fleet · a Supermicro server's jumpers and BIOS
storage-options|Storage, Reconsidered|Orreryq · the fleet · storage options, nothing decided
idle-fleet|Fifty-Four Idle Minutes|Orreryq · the fleet · the line replayed twice, and restarting
duty-cycle|The Duty Cycle|Orreryq · the fleet · utilization, waiting and the round table
line-film|Three Generations, Filmed|Orreryq · the montage · the line, the crowd and the wires
outgrowing|Outgrowing Yourself|Orreryq · the fleet · the GPU, the line, and what a generation keeps
one-rule|One Rule, Two Machines|Orreryq · crucible · the trees, the mazes, the CUDA gauntlet and the GPU's generations
round-corner|Round the Corner|Orreryq · crucible · maze navigation: the senses, the errand, the proving ground and the breach
full-card|Every Generation on Film|Orreryq · crucible · treadcore · the maze home, one wall, the camp, a full card, the footage and a page that reads itself
calber-power-cut|The Orange Bar|Orreryq · the fleet · calber's power cut, read from its own records
calber-bios-recovery|calber's Recovery|Orreryq · the fleet · a Gigabyte Z370's CMOS clear, its BIOS, and the checks after a power cut
ram-speed|Memory at Its Rated Speed|Orreryq · the fleet · XMP on calber, the procedure for any machine, and the quick guide
calber-update-f15|F15 on calber|Orreryq · the fleet · a BIOS list read correctly, the flash, the firmware it brought, CSM off
calber-ssd|Six Cheap SSDs, Thirteen Ways|Orreryq · the fleet · the fastest layout for calber's six SATA SSDs, measured
network|The Share and the Wire|Orreryq · the fleet · calber's array over NFS from every machine, and the home network mapped from inside
firmware|Every Part's Firmware|Orreryq · the fleet · every part's firmware, what is current, and how each is updated
forward|Always Forward|Orreryq · the search · incremental progress, the stall, and a harness that keeps what it learns
checked|Every Block Checked|Orreryq · the search · what was built on 13 November: a line that settles, a block that comes off, one dial at a time, the yardstick
reopened|Old Decisions, Reopened|Orreryq · the search · eight rules set aside or changed as trial runs, the review, and the next round
deployed|The First Morning|Orreryq · the search · the design of 13 November watched as it went live, the line that came back, and the watch
loop|The Loop Closed|Orreryq · the search · floors that give, the game's verdict back to the cards, the watch that flags, and what more cards speed
seeds|Where the Seeds Went|Orreryq · the search · a proof held by one map, trials that read as noise, and a net shipped on one read
orange-queue|The Orange Queue|Orreryq · the fleet · seven hours of dropped connections, jobs left running behind, and three cards busy with nothing
hearth|The Fleet as the Hearth|Orreryq · the fleet · reading the house's air, what the mesh radios can tell, and what to buy
hearth-auto|Holding the Room|Orreryq · the fleet · the watts set by a target, the room's thermometers and SeaTac's air, in three modes
hearth-response|The Room Turns|Orreryq · the fleet · a step of 428 W, the room's answer, and every disk and CPU beside it
hearth-regulation|Keeping the Room|Orreryq · the fleet · how to use, read and look after the thermal regulation
hearth-house|The House, Measured|Orreryq · the fleet · ten days of the fleet's heat, the doors and the oven taken out, and the figures the hold now uses
hearth-soak|The Soak|Orreryq · the fleet · full tilt's hot day, last night's cooling and this morning's recovery: the house's heat capacity asked again for the hours
local-signing|The Same Application Tomorrow|Orreryq · the console on a Mac · a signing identity of its own, and why macOS called every machine unreachable
orreryq|The Orrery Q Process|Orreryq · the whole · every page, one CPU and one GPU generation traced, the net, the watts and where to step in
film|A Film Beside Every Report|Orreryq · documentation · narration-timed film scripts, one storyboard drawn twice, recordings reenacted, and a standing directive
voice|A Voice for Every Film|Orreryq · the films · a narrator on the Mac's GPU
scalars|Winning Scalars|Orreryq · the search and the islands · the one dial that wins, the test that held it, and the island a migrant emptied
navigation|The Screen That Moved by Itself|Orreryq · the console · one table of pages, a navigator only a hand moves, a held queue, and the flags that close themselves
known-tree|The Known Tree|Orreryq · Parliament Chess · the book as a B-tree, the tree the nets actually played, its branches named, and what a table of solved positions would and would not buy
demonstrations|Three Lineages, One Page|Orreryq · the console · every project's generations drawn one way, and the register of Parliament Chess's demonstrations
placement-fleet|Read for Another Session|Orreryq · the fleet · fifteen placement reads for a treadcore session over Remote Control, two fits caught out, a default the games seldom reach, and three game versions read by the queue's own families
one-net-mid|Halfway to One Net|Orreryq · treadcore and crucible · the generations timed, the walls mended, one net on GPU and CPU
house|Taking the House|Orreryq · treadcore and crucible · shells on the road, the guard first, a watchdog on the gate, and a fleet that changes version
endless|The Endless Siege|Orreryq · treadcore and crucible · pillboxes that rise again, a learner that rises too, and crates in the game
ready|Ready before the Fight|Orreryq · treadcore and crucible · home to mend and rearm before the fight, and the empty gun's house taken
attention|Where the Tank Looks|Orreryq · treadcore and crucible · attention for a tank's senses, a generation locked, and a world for every tank
the-net|The Net, Explained|Orreryq · the brain · the neural net that plays treadcore, from the outside in
howto|How to Use Orrery|Orreryq · start here · the app, the fleet and the reports, from the logs and the live screens
unattended|Nine Days Unattended|Orreryq · the fleet · four faults that ended well, the checks that prove their mending, and machines switched by hand
unattended-overview|When Nothing Fails and Nothing Happens|Orreryq · the fleet · the overview: quiet faults, the one fix they share, and a machine that asks for a hand
LIST
python3 ../tools/report/collect.py
python3 ../tools/report/site-check.py
