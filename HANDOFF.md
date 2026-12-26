# Handoff

Last touched: Dec 26, 2026, on branch `new-readme`.

## What this repo is

Palace by Law Watusi: a command line tool that stores taste as small values at fixed addresses in one SQLite file, and prints a short brief for an AI prompt. This repo is the engine only. A palace's data never lives here.

## How to run it

`pip install -e .` in this folder, then `palace help`. Without installing: `python -m palace help`. Needs Python 3.9 or newer, nothing else.

## What changed in this pull request

- `README.md`: one line on what it is, one block of commands to copy, what it's for, credits. The first example now shows what those commands really print. The old one showed two colors that the steps never added.
- No code changed. The two pictures are the ones already in `assets/`.

## What was tested

- A clean install with pip on Linux with Python 3.13, then every command in the README, including `palace build`, `palace where` and `palace update`.
- The 3D page that `palace build` writes: its code was run outside a browser. It counted the statues, drew them, and stepped in and out of a letter.
- Not tested: Windows, Mac, and other Python versions.

## What's left, in order

1. Fix `AGENTS.md` (question 1). It is the wrong file for this repo.
2. Try the README commands on Windows and correct the note about quotes if needed.
3. Give the tool a version number that moves. It says 0.1.0.

## Questions for Law

1. `AGENTS.md` here describes another project, not the palace, and an agent that opens this repo will follow it. Remove it, or replace it with one about the palace?
