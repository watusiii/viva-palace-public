# palace

![A working palace: 26 letters, 295 statues, height is depth](assets/palace.png)

A memory palace for AI prompts: keep your taste in one place, and hand any AI the exact part it needs.

You store taste as **atoms** (`#003366`, `400gsm`, `35mm`) on **statues** at fixed **addresses** (`S/0/0`).
Ask for a brief and the atoms **cascade**: the letter's, then each parent room's, then the statue's own.
General first, specific last. Like CSS, for prompts.

```
$ palace brief S/0/0
brief:
  from: [S/0/0 First hoodie]
color:
  # S SWIM
  navy: #003366
fabric:
  # S/0 Hoodies
  weight: 400gsm
```

One SQLite file. No server, no API key, no dependencies. Cheap enough for an agent to call on every turn.

## Use it in under a minute

You need Python 3.9 or newer and git.

```
git clone https://github.com/watusiii/viva-palace-public
pip install -e viva-palace-public
```

Make a folder for your palace, go into it, and run:

```
palace init                                  # palace.db in this folder, 26 empty letters
palace set S name "SWIM"
palace set S atoms '{"color": {"navy": "#003366"}}'
palace add S/0 "Hoodies" --atoms '{"fabric": {"weight": "400gsm"}}'
palace add S/0/+ "First hoodie"              # + takes the next free slot
palace brief S/0/0
```

The last line prints the brief above. Paste it into any prompt, or let your agent run the command itself.

The quotes around the atoms are for a Mac or Linux terminal, or Git Bash on Windows.

## What it's for

- Keeping a brand, a game or a client consistent when you work with AI, without pasting the same notes every time.
- Giving an agent only the part it needs, not the whole document.
- Keeping what you learned from a reference as values you can use again.

## See it

```
palace build         # writes your palace as .js files plus a viewer
```

Open the `index.html` it writes. Every room is a box, its statues stand on top, height is depth.
Click a letter to step inside.

![Stepping into letters A, C, T and V of a working palace](assets/walk.gif)

## More than one palace

The engine and your palace are separate. One engine, as many palaces as you like.
Which palace a command uses: `--palace PATH`, else `$PALACE`, else the nearest `palace.db` above you (like git).
`palace where` tells you.

To update the engine, wherever it's installed:

```
palace update        # same as: git pull, in the folder you cloned
```

## The rules

- **Address** `A/4/5/7`: letter A, slot 4, slot 5, slot 7. The address is the key to everything.
- **26 slots per room** (0-25). A full room forces you to curate.
- **Places never move.** Adding never shifts anything, so an address in an old prompt still means the same thing.
- **Content is authored.** You decide what goes in. Store what matters, not everything.

More in [docs/concepts.md](docs/concepts.md). Every command: `palace help`.

## The code

| file | what it is |
|---|---|
| `palace/store.py` | where a palace lives, how it opens, the tables, read/write one statue |
| `palace/cli.py` | every command |
| `palace/net.py` | the network: people and links, plain tables |
| `palace/viewer/` | the 3D view: `tree.js` turns rows into a tree, `iso.js` draws it as nested boxes |

## Credits

Made by Law Watusi ([watusi.cloud](https://watusi.cloud), [@watusiii](https://github.com/watusiii)). Python's standard library and SQLite, nothing else.

## License

MIT. See [LICENSE](LICENSE).
