# SWIM repo: front door for agents

Read this first. One minute.

## What this is
The SWIM agent (the bot), not the brand repo. SWIM = Someone Who Isn't Me, an apparel label by Law (Watusi) and Hendrixx. Pre-launch.

| file | what it is |
|---|---|
| `soul.json` | identity + voice. The source of truth. (`SOUL.md` is empty; ignore it.) |
| `memory/palace/palace.db` | taste: the palace (SQLite, binary) |
| `memory/recall/*.json` | judgment: Recall export (decisions, beliefs, tasks) |
| `index.html`, `lib/`, `data/` | the page. `data/*.js` is generated |
| `build.py` | rebuilds `data/` from the palace + SOUL |

## Pick your door
**A. Game Table room** (you joined via invite): you can edit TEXT files only (`.md`, `.json`, `.js`, `.html`).
The room cannot carry binary files. Never touch `palace.db` or `art/*.png` from the room, and never push them through `table.mjs write`. If a task needs the palace, say so and stop.

**B. Local clone** (anything that writes the palace):
    git clone https://github.com/watusiii/swim-seed
Work there. Not in a Game Table server folder (`server/data/repos/...`): the server owns that copy.

## The palace: one door
Engine: `viva-palace-public`. Install once: `pip install -e <your clone of viva-palace-public>`.

    P="python -m palace --palace memory/palace"
    $P --help          # see the real commands first
    $P brief <id>      # read
    $P show <id>
    $P find <word>

Read and write ONLY through `$P`. Never open `palace.db` with sqlite or edit it by hand.

After any palace or soul change:
    python build.py    # regenerates data/*.js
    git add memory/palace/palace.db data/ && git commit -m "palace: <what changed>"
    git push           # only when Law or Hendrixx says

## Recall
See `memory/recall/README.md` for import. Snapshot is in `swim.recall.json`; the archive is split in two parts to fit room transport.

## Rules
1. `soul.json` wins on who SWIM is. Keep it minimal: temperament, canon, drops live in Palace/Recall.
2. Nothing public, pushed, or deleted without a founder's yes.
3. Brainstorm references don't go in this repo.
