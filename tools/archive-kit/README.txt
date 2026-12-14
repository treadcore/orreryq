THE TRAINING ARCHIVE: GAME LOGS OF THE FLEET
============================================

Paul Richeson. Written 14 December 2026. MIT License, Copyright (c) 2026 Paul Richeson.

This folder stands on its own. Everything needed to read it is in it:

    README.txt      this file: what the archive is, why it was kept, how to use it
    DATA.txt        the data, block by block: the packs, the manifest, every line of a game log
    retrieve.py     a script that lists, checks and extracts; it needs only Python 3
    MANIFEST.tsv    every file in the archive: its pack, its sha256, its size, its path
    PACKS.sha256    the sha256 of each pack, to check a disc with one command
    CONTENTS.txt    one line a pack: how many files, how much, which jobs, which days
    BURNED.tsv      which packs went to which disc, and when (present once a disc is burned)
    COUNTS.tsv      how many games, and how much computing, each pack holds
    PACK-NNN.tar.xz the packs themselves

A disc holds some of the packs and all of the other files, so any one disc can say what is on
every other.


WHAT THIS IS
------------

A fleet of computers trains the tanks of a game by playing it. A "read" plays the same starting
worlds (seeds) twice over, once with a trial set of values in the tank's brain and once without,
and compares the scores. Each batch of a dozen seeds leaves one text file, a game log: a sheet of
numbers for each team in each game -- score, kills, deaths, what was built, the road laid, the
rewards earned, how each wave of the fight went. It is a record of what happened, not a replay: the
moves themselves are not in it.

The fleet makes about 3 GB of these a day. The working queue keeps each for a day, while the
programs that judge a trial still read it. After that the logs are packed here: compressed about
seven to one, a sha256 written for every file, and each pack read back whole before the
originals are removed.


WHY IT WAS KEPT
---------------

Honestly: day to day, nothing reads this archive. The verdict of every read, the values it
tried, its seeds and the commit of the game it played all stay with the working queue, and those
are what the training uses. This archive is for three things that those cannot do.

1.  TO ASK A NEW QUESTION OF OLD GAMES. The per-seed, per-team numbers are only here. A study
    across thousands of games -- how much a single seed swings a result, which maps decide a
    verdict, what a change gives up in building or road -- needs them. Each time such a measure
    was invented (4 November 2026, 2 December 2026) it could be applied only to the logs that
    still existed.

2.  TO STAND BEHIND A RESULT. The working queue keeps the verdict; these are the games that
    produced it. If a verdict is doubted, `python3 retrieve.py margin JOB` computes it again
    from the logs alone.

3.  TO OUTLIVE THE CODE. Every game here can in principle be played again from its seed, its
    values and its commit. That needs the game at that commit to build and to play to the same
    digit, and about 23 machine-days for the first 117 GB. A disc needs neither. Decades on,
    with nothing but `tar` and a sha256 tool, these numbers can still be read.

What it costs: about 0.4 GB a day compressed, one 25 GB disc every two months.

If none of the three matters to whoever holds this, the archive can be thrown away without
harming the training. Nothing depends on it.


HOW TO USE IT
-------------

See what is here:

    python3 retrieve.py

Check that a disc is whole (two ways; the first needs no Python):

    shasum -a 256 -c PACKS.sha256        (on Linux: sha256sum -c PACKS.sha256)
    python3 retrieve.py verify

A pack listed in PACKS.sha256 that is on another disc is reported as missing by the first
command; that is expected. The second checks only the packs that are present, file by file.

Find a job, take it out, and compute its result:

    python3 retrieve.py list h30
    python3 retrieve.py get h3000
    python3 retrieve.py margin h3000

Without Python at all:

    grep -F "results/h3000/" MANIFEST.tsv | cut -f1 | sort -u     which pack holds it
    tar -xJf PACK-039.tar.xz "results/h3000/*"                    take it out (GNU tar: add --wildcards)
    shasum -a 256 results/h3000/.../g-660000020.log               compare with column 2 of its manifest row

Put a job's logs back into a live queue, where the queue's own tools read them:

    python3 retrieve.py get h3000 --to /path/to/the/queue

Packs on several discs: mount each and name the others with --packs:

    python3 retrieve.py --packs /Volumes/DISC-2 get w36441


WHERE THE REST OF THE RECORD IS
-------------------------------

The game is treadcore; the console that runs the fleet is orrery. The lab reports that used
these logs, the tools that wrote them and the generations that came of them are in those two
repositories. This archive is only the raw games.
