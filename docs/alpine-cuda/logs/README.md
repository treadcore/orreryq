# Alpine CUDA mode: the logs, kept as an archive

Paul, 4 December 2026: "keep reference of these logs and our progress", then "keep all items. like an archive."

Every record of saskatchewan's move to Alpine CUDA mode is kept here as it was taken, and is never edited or trimmed. A later copy goes in beside the earlier ones under a new name. *Alpine CUDA Mode* (`docs/alpine-cuda-lab-report.md`) quotes them; its Table II lists the runs they record.

| File | Taken | From | What it holds |
|---|---|---|---|
| `alpine-cuda.log` | 4 December, 19:02 (after the fourth run, before the boot) | `/var/log/alpine-cuda.log` on saskatchewan, as the user over ssh | everything the four install runs printed as root, 02:55:12 to 03:01:35 UTC, apt's output in full: 679 lines. **The only copy:** Copal holds `/var/log` in memory, and the boot at 19:06 emptied it |
| `test-1.txt` | 4 December, 19:07:51 to 19:07:53 | `sh ~/orrery-recipes/alpine-cuda.sh test`, run by the pair over ssh as the user | the first test after the boot: nvidia-smi through `cuda-run`, a CUDA program compiled for sm_89 and run on the card ("0 of 1048576 sums wrong"), `make which`, and crucible's plain `make` failing on `PILLBOXES` |
| `build-1.txt` | 4 December, 19:08 to 19:11 | crucible copied to a scratch folder and built through `cuda-run` as the islands build it (`HYBRID=1 WORLD=1 FOREST=1 NAV=1 R_NEAR=1 H=48`) | ptxas's register and spill lines for each kernel, "built in 175 s", the binary's size, and its first lines of `--help` |

**On the machine, from the fourth edition on:**
- The script logs every run as root to `/var/lib/alpine-cuda/alpine-cuda.log`.
- The boot service logs each boot's lines to `/var/lib/alpine-cuda/boot.log`.
- Both files are appended to and never truncated, and both survive a boot.
- They are readable over ssh, and a copy of each is taken into this folder under a dated name, as `alpine-cuda-2026-12-05.log`, when the report quotes it.

**Added the same evening:**

| File | Taken | From | What it holds |
|---|---|---|---|
| `memfill-1.txt` | 4 December, 19:15 to 19:16 (03:15 to 03:16 UTC, 5 December) | `cuda-run ./memfill 60` (`tools/cuda/memfill.cu`), as the user over ssh | 15.18 GiB of the card taken in 16 pieces, 473 passes of write and check, 0 words wrong, 245 and 269 GB/s |
| `memfill-1-smi.csv` | the same minute, every 5 s | `cuda-run nvidia-smi --query-gpu=...` from a second ssh session | memory used, utilisation, power, temperature, clocks and fan, 14 samples |
| `sk2-census-anchor-1.txt` | 4 December, 19:16:59 to 19:22:20 (03:16 to 03:22 UTC, 5 December) | the bench census-anchor-1's own commands, run on saskatchewan through `cuda-run` (SK2) | the census build and its acceptance on sm_89, to compare with boburner's run of the same bench |
| `sk2-census-anchor-1-out/` | 4 December, 19:22 | that run's `out/` folder: `build.txt`, `plain.tsv`, `plain.txt`, `census.tsv`, `census.txt` | the tables compared row by row with boburner's (`results/b-census-anchor-1` in the queue): plain 24 of 24 rows identical, census 324 of 336 |
| `memnoise-1.txt`, `sk2-census-anchor-1-out/memnoise.*` | 4 December, 19:23 | `crucible-census` with the anchor and `memory:noise=0.02, 0.05, 0.1`, 1,024 runs a file, seed 20261205 | e2-5's one helpful cell asked again on a second card: −0.0009 ± 0.0003 at 0.05, nearly all of it on T2 |
| `test-2.txt` | 4 December, 19:28 to 19:31 | `sh ~/orrery-recipes/alpine-cuda.sh test` again, by the pair as the user, after Paul's reboot cut his own run off in the build | every step passed, the island build included: "The card answers through cuda-run", exit 0; and the card idle at P8, 5 W, with copal-tm on the screen |

On the machine, `/var/lib/alpine-cuda/alpine-cuda.log` holds Paul's `switch` and `test` of 19:25 (the test up to the reboot), and `/var/lib/alpine-cuda/boot.log` its first boot, 03:27:55 UTC.
