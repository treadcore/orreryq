# Getting Started: A Queue From the Examples, in Seven Steps

*Orreryq · 26 December 2026*

This takes you from a fresh checkout to a running queue. Most of it is three commands, and the console's **Settings → Setup** page shows the same list, ticks off each step as it is done, and has a button for each step a button can do.

```sh
cd ~/code/orrery && cargo build --release
python3 tools/queue-setup.py ~/code/treadcore/build/queue/mine init     # the queue, from examples/queue/
./target/release/orrery --gui --operator "$USER" --queue ~/code/treadcore/build/queue/mine
```

Then open **Settings → Setup** (Command-7, then Setup) and follow the list.

## 1. What you need

| | needed for | |
|---|---|---|
| **this repository** | everything | `cargo build --release` (no crates: see `Cargo.toml`) |
| **Python 3** | the keeper, the planners, the console's data | the macOS one is enough |
| **treadcore** in `~/code/treadcore` | the treadcore planner and its census jobs | `plan.json "project"` says where |
| **Parliament Chess** in `~/code/chess`, and PHP | the chess generations (optional) | `init` adds chess only when the checkout is there |
| **ssh without a password** to each machine | every machine but this one | the keeper runs each job over ssh |

A machine that works for the queue needs git and Rust (each lane builds treadcore itself), and PHP for chess jobs. A machine with a card needs CUDA for crucible islands and chess training.

## 2. Make the queue

```sh
python3 tools/queue-setup.py QUEUE init [--projects treadcore,parliament-chess] [--force]
```

This makes the folder and writes three files from [`examples/queue/`](../examples/queue/), filling in `{{ORRERY}}`, `{{QUEUE}}`, `{{TREADCORE}}`, `{{CHESS}}`, `{{PHP}}` and `{{HOSTNAME}}` for this computer:

- **`config.json`**: who works, and how the keeper runs (section 3).
- **`plan.json`**: what treadcore trains (section 4).
- **`parliament/plan.json`**: the chess generations (section 5).

`init` never writes over a file that is already there unless you add `--force`, and then it keeps the old one beside it as `FILE.bak-before-init-DATE`. The console's **Make the queue** button runs the same command.

The new queue starts with one machine, this one (`mac`, target `-`), with **auto promotions off**. A found improvement waits on the Candidates page for a person's Approve until you turn auto on.

## 3. config.json: who works

| key | what it does |
|---|---|
| `hosts` | the machines working now. `name` is the lane's name; `target` is `user@host` for ssh, or `-` for this computer; `caps` says which jobs it takes (`cpu`, `php`, `gpu` on the CPU lane of a machine with a card, `cuda` on the card's own lane); `nice` 10 or 19 |
| `lane_of` | a card's lane names its machine's CPU lane (`worker-2-cuda` → `worker-2`), so pausing or powering off the machine moves both |
| `poweroff`, `reboot` | the command that machine allows for **Shut the fleet down** and **Restart** (for example `sudo -n /usr/bin/systemctl poweroff`) |
| `cpus` | a limit on how many cores the lane uses (Machines' CPU limiter writes it) |
| `bench` | machines kept aside: known, not working. The examples put three there (`worker-1`, `worker-2`, `worker-2-cuda`) to copy from |
| `aliases` | other names this computer's records carry → its lane's name |
| `planner` | the one command the keeper asks for work. With more than one project it is `tools/plans/multi.py`, which asks each of `planners` in order |
| `planners` | each project's planner: `treadcore` first (the primary), then `parliament-chess` |
| `projects` | which lanes take which project's jobs, by caps and job kinds |
| `low_water` | top the queue up when fewer than this many jobs wait |
| `poll_s`, `sync_s` | how often the keeper looks at its lanes, and how often it gathers every machine's records |
| `auto` | found improvements promote themselves (`fleet-queue.py QUEUE auto on|off`) |
| `rotation` | auto mode asks one of each kind of run in turn |
| `auto_restart` | a machine waiting for a boot (after an update) restarts after its job in hand |
| `keep` | files on the machines that a restart saves first (the GPU islands' `island.state`) |

**To add a machine:** change a bench entry's `target` to the machine, then

```sh
python3 tools/fleet-queue.py QUEUE machine worker-1 add          # or Machines → Add in the console
```

The keeper refuses a name that has never answered; `add anyway` adds it all the same. **To take one out:** `machine NAME remove` (its job in hand goes back on the queue and it goes to the bench).

## 4. plan.json: what treadcore trains

| key | what it does |
|---|---|
| `project` | the treadcore checkout |
| `commit` | `origin/main`: read again after a fetch at every top-up, so the fleet works on the newest commit |
| `census_host` | the machine that runs whole censuses |
| `history` | the ledger of every census read, inside the project |
| `weights` | a census: `seeds` and `secs` per trial, `map`, the first trial seed `seed0`, the held-out read (`held_seeds` from `held_seed0`, seeds no search has seen), and `promote_every_min` |
| `push` | where an approved promotion goes |
| `crucible` | the GPU islands (with `cuda` lanes): generations, population, episodes and the world's switches. With no `cuda` lane it does nothing |
| `rotation`, `models` | as config.json's, for the plan |

The values are the grove fleet's of December 2026. A census of 150 seeds × 900 s is a long read for one computer; with only this one, try `"seeds": 24, "secs": 300` until more machines join.

## 5. Parliament Chess

The chess planner (`~/code/chess/bin/orrery-gen.php`) runs a chain of generations. Each generation labels positions on PHP lanes, trains a net on a GPU lane, and plays the new net against the champion; a net that beats the champion by the bar is elected. When the last listed generation is decided, the planner lists the next as a copy of it, **until `continue.max` generations are listed. Then it stops, quietly.**

That limit is the one setting changed often, and it has its own command:

```sh
python3 tools/fleet-queue.py QUEUE chess              # where it stands
python3 tools/fleet-queue.py QUEUE chess max 1000     # set the limit
python3 tools/fleet-queue.py QUEUE chess max +100     # or raise it
```

It keeps the old plan as `parliament/plan.json.bak-before-maxN-DATE`, writes the new one whole, and reads it back. Settings → Setup has **+100**, **+500** and **Double** for the same. A limit lower than the generations already listed is refused.

The example starts at 40 generations, with one generation listed (`g001`, the grove fleet's settings of g243). Until a generation is elected, the hand-written Medium player stands in as the champion.

## 6. Open the console and start the keeper

```sh
./target/release/orrery --gui --operator "$USER" --queue QUEUE
```

`--queue` sets both what the console reads (`tools/plans/treadcore-view.py`) and what its buttons run (`tools/fleet-queue.py`). `--operator` shows the buttons. **Settings → Setup** lists:

1. **The queue's folder.**
2. **config.json:** who works.
3. **The planners:** each planner's script is there.
4. **plan.json:** the project is a git checkout.
5. **Every machine answers:** each lane reported, none unreachable.
6. **The keeper runs:** the **Start the keeper** button, or the switch in the header (`fleet-queue.py QUEUE ensure`).
7. **Parliament Chess:** its limit, and whether it has a PHP lane and a GPU lane to run on.

A green lamp is done, amber is left to do or to look at, red is broken. The same list is printed by

```sh
python3 tools/queue-setup.py QUEUE check          # --json for the console's copy
```

which reads files only, so it is safe to run at any time.

## 7. Watching it work

- **Queue → Fleet**: what each lane is doing now.
- **Queue → Timeline**: every lane's jobs across the day.
- **Results → Candidates**: improvements found; Approve sends one to main (when auto is off).
- **Results → Lineage**: every project's generations, chess included.
- **Results → Flags**: what needs a person.

[docs/fleet-train.md](fleet-train.md) is the long description of the queue and its runs, and [docs/plan.md](plan.md) is the project's plan.

## The settings beside the list

Settings → Setup also holds the settings changed by hand, each a button for a command you can type:

| setting | command |
|---|---|
| Parliament Chess's limit | `fleet-queue.py QUEUE chess max N` |
| auto promotions | `fleet-queue.py QUEUE auto on|off` |
| rotation | `fleet-queue.py QUEUE rotation on|off` |
| auto restart | `fleet-queue.py QUEUE auto-restart on|off` |

Every change goes into `QUEUE/events.jsonl`, so it can be found later.
