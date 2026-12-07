"""palace: the one front door. People and agents both read and write through it.

  palace init [FOLDER]                     make a new, empty palace (26 letters) in FOLDER (default: here)
  palace where                             which palace.db is in use, and which engine
  palace update                            git pull the engine (it was installed from a git clone)

  palace list [ADDR]                       children of ADDR (default: the 26 letters)
  palace show ADDR                         one statue, full
  palace find TEXT                         search names, notes, atoms
  palace brief ADDR                        the statue plus everything it inherits (letter -> parents -> it)
  palace add ADDR NAME [--notes N] [--source S] [--figure F] [--atoms JSON]
                                           ADDR can end in "+" for the next free slot: A/11/+
  palace set ADDR FIELD VALUE              change one field (VALUE as JSON if it parses, else text)
  palace foyer [TEXT]                      drop something unsorted, or show the foyer
  palace build [--out FOLDER]              write the palace as .js files plus a 3D viewer (index.html)
  palace import FOLDER                     load A.jsonl..Z.jsonl (line 1 = the letter, rest = statues)
  palace net ...                           the network: people and links ("palace net help")

Which palace: --palace PATH, else $PALACE, else the nearest palace.db above the current folder.
Slots are 0-25 at every level below the letters (11 = L). Places never move.
"""
import json, os, shutil, subprocess, sys
from . import __version__, net
from .store import LETTERS, MAX, DB_NAME, connect, find, get, put, row_dict, today

def opts(args):
    o, i = {}, 0
    while i < len(args):
        if args[i].startswith("--"): o[args[i][2:]] = args[i + 1]; i += 2
        else: i += 1
    return o

# ---- setup ----
def cmd_init(folder):
    path = os.path.join(os.path.abspath(folder or "."), DB_NAME)
    if os.path.exists(path): sys.exit(f"there is already a palace at {path}")
    connect(path).commit(); print(f"new palace: {path}\n26 letters, empty. Next:  palace set A name \"...\"  then  palace add A/0 \"...\"")

def cmd_where(path):
    print(f"palace: {path}\nengine: {os.path.dirname(os.path.abspath(__file__))}  (v{__version__})")

def cmd_update():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if not os.path.isdir(os.path.join(root, ".git")):
        sys.exit(f"{root} is not a git clone. Install with: git clone <repo> && pip install -e <repo>")
    sys.exit(subprocess.call(["git", "-C", root, "pull", "--ff-only"]))

# ---- reading ----
def cmd_list(c, addr=None):
    if not addr:
        for L, name in c.execute("select letter, name from letters order by letter"):
            n = c.execute("select count(*) from statues where letter=?", (L,)).fetchone()[0]
            print(f"{L}  {name or '-'}  ({n})")
        return
    for a, name in c.execute("select addr, name from statues where parent=? order by path", (addr,)):
        n = c.execute("select count(*) from statues where addr like ?", (a + "/%",)).fetchone()[0]
        print(f"{a}  {name}" + (f"  ({n})" if n else ""))

def cmd_show(c, addr):
    if "/" not in addr:
        L, name, fig, notes, atoms = c.execute("select * from letters where letter=?", (addr.upper(),)).fetchone()
        print(json.dumps({"letter": L, "name": name, "figure": fig, "notes": notes, "atoms": json.loads(atoms) if atoms else None}, indent=2, ensure_ascii=False))
    else:
        d = get(c, addr); print(json.dumps(d, indent=2, ensure_ascii=False) if d else f"nothing at {addr}")

def _dump(v, ind):
    pad = "  " * ind
    if isinstance(v, dict):
        for k, x in v.items():
            if isinstance(x, (dict, list)): print(f"{pad}{k}:"); _dump(x, ind + 1)
            else: print(f"{pad}{k}: {x}")
    elif isinstance(v, list):
        for x in v:
            if isinstance(x, (dict, list)): print(f"{pad}-"); _dump(x, ind + 1)
            else: print(f"{pad}- {x}")
    else: print(f"{pad}{v}")

def cmd_brief(c, addr):
    """The cascade: the letter's atoms, then each parent's, then the statue's own. General first."""
    parts = addr.split("/"); chain = []
    r = c.execute("select letter, name, atoms from letters where letter=?", (parts[0].upper(),)).fetchone()
    if r: chain.append((r[0], r[1] or "", json.loads(r[2]) if r[2] else {}))
    for i in range(2, len(parts) + 1):
        d = get(c, "/".join(parts[:i]))
        if d: chain.append((d["addr"], d["name"], d.get("atoms") or {}))
    if len(chain) < len(parts): print(f"nothing at {addr}"); return
    print(f"brief:\n  from: [{chain[-1][0]} {chain[-1][1]}]")
    groups = []
    for _, _, atoms in chain:
        for g in (atoms if isinstance(atoms, dict) else {"atoms": atoms}):
            if g not in groups: groups.append(g)
    for g in groups:
        print(f"{g}:")
        for a, name, atoms in chain:
            if isinstance(atoms, dict) and g in atoms:
                print(f"  # {a} {name}"); _dump(atoms[g], 1)

def cmd_find(c, text):
    t = f"%{text.lower()}%"
    for L, name in c.execute("select letter, name from letters where lower(coalesce(name,'')||' '||coalesce(notes,'')||' '||coalesce(atoms,'')) like ?", (t,)):
        print(f"{L}  {name}")
    for a, name in c.execute("select addr, name from statues where lower(coalesce(name,'')||' '||coalesce(notes,'')||' '||coalesce(atoms,'')||' '||coalesce(extra,'')) like ? order by letter, path", (t,)):
        print(f"{a}  {name}")

# ---- writing ----
def cmd_add(c, addr, name, o):
    parts = addr.split("/"); parent = "/".join(parts[:-1])
    if parts[-1] == "+":
        used = {int(a.split("/")[-1]) for (a,) in c.execute("select addr from statues where parent=?", (parent,))}
        free = [i for i in range(MAX + 1) if i not in used]
        if not free: sys.exit(f"{parent} is full (26 slots)")
        addr = f"{parent}/{free[0]}"; parts = addr.split("/")
    if parts[0].upper() not in LETTERS or len(parts) < 2: sys.exit("address is LETTER/slot[/slot...], like A/4")
    for p in parts[1:]:
        if not p.isdigit() or int(p) > MAX: sys.exit(f"slot must be 0-{MAX}: {addr}")
    if get(c, addr): sys.exit(f"{addr} is taken. Places never move.")
    if "/" in parent and not get(c, parent): sys.exit(f"no parent at {parent}")
    d = {"addr": addr, "name": name, "figure": o.get("figure", ""), "notes": o.get("notes", ""), "source": o.get("source", today())}
    if "atoms" in o: d["atoms"] = json.loads(o["atoms"])
    put(c, d); c.commit(); print(f"added {addr}  {name}")

def cmd_set(c, addr, field, value):
    try: value = json.loads(value)
    except ValueError: pass
    if "/" not in addr:
        if field not in ("name", "figure", "notes", "atoms"): sys.exit("letters have name, figure, notes, atoms")
        v = json.dumps(value, ensure_ascii=False) if field == "atoms" else value
        c.execute(f"update letters set {field}=? where letter=?", (v, addr.upper()))
    else:
        d = get(c, addr)
        if not d: sys.exit(f"nothing at {addr}")
        d[field] = value; put(c, d)
    c.commit(); print(f"{addr}.{field} set")

def cmd_foyer(c, text):
    if not text:
        for i, d, t, s in c.execute("select * from foyer order by id"): print(f"{i}  {d}  {t}" + (f"  -> {s}" if s else ""))
        return
    c.execute("insert into foyer(date, text) values (?, ?)", (today(), text)); c.commit(); print("in the foyer")

def cmd_import(c, folder):
    for L in LETTERS:
        p = os.path.join(folder, L + ".jsonl")
        if not os.path.exists(p): continue
        lines = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
        m = lines[0]
        c.execute("update letters set name=?, figure=?, notes=?, atoms=? where letter=?",
                  (m.get("name", ""), m.get("figure", ""), m.get("notes"), json.dumps(m["atoms"], ensure_ascii=False) if m.get("atoms") else None, L))
        for d in lines[1:]: put(c, d)
    c.commit(); print("imported")

def cmd_build(c, path, out):
    if not out:
        home = os.path.dirname(path)
        if os.path.basename(home) == "data": home = os.path.dirname(home)
        out = os.path.join(home, "ui", "data", "palace")
    os.makedirs(out, exist_ok=True)
    for L, name, fig, notes, atoms in c.execute("select * from letters order by letter").fetchall():
        pal = {"name": name or "", "figure": fig or ""}
        if notes: pal["notes"] = notes
        if atoms: pal["atoms"] = json.loads(atoms)
        pal["rows"] = [row_dict(r) for r in c.execute("select addr, figure, name, notes, source, atoms, extra from statues where letter=? order by path", (L,))]
        with open(os.path.join(out, L + ".js"), "w", encoding="utf-8") as f:
            f.write("// GENERATED by palace build. Don't edit.\n(window.PAL = window.PAL || {}).palace = (window.PAL.palace || {});\n"
                    f"PAL.palace.{L} = " + json.dumps(pal, ensure_ascii=False, indent=1) + ";\n")
    nodes, links = net.rows(net.setup(c))
    with open(os.path.join(out, "network.js"), "w", encoding="utf-8") as f:
        f.write("// GENERATED by palace build. Don't edit.\n(window.PAL = window.PAL || {}).network = "
                + json.dumps({"nodes": nodes, "links": links}, ensure_ascii=False, indent=1) + ";\n")
    viewer = os.path.join(os.path.dirname(os.path.abspath(__file__)), "viewer")
    for f in os.listdir(viewer): shutil.copy(os.path.join(viewer, f), out)
    print(f"built 26 letter files + network + viewer -> {out}\nopen {os.path.join(out, 'index.html')} to see the palace")

def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    explicit = None
    if "--palace" in a:
        i = a.index("--palace"); explicit = a[i + 1]; del a[i:i + 2]
    if not a or a[0] in ("help", "-h", "--help"): print(__doc__); return
    if a[0] in ("version", "--version"): print(__version__); return
    cmd, rest = a[0], a[1:]
    if cmd == "init": return cmd_init(rest[0] if rest else explicit)
    if cmd == "update": return cmd_update()
    path = find(explicit)
    if cmd == "where": return cmd_where(path)
    c = connect(path)
    if cmd == "list": cmd_list(c, rest[0] if rest else None)
    elif cmd == "show": cmd_show(c, rest[0])
    elif cmd == "find": cmd_find(c, " ".join(rest))
    elif cmd == "brief": cmd_brief(c, rest[0])
    elif cmd == "add": cmd_add(c, rest[0], rest[1], opts(rest[2:]))
    elif cmd == "set": cmd_set(c, rest[0], rest[1], " ".join(rest[2:]))
    elif cmd == "foyer": cmd_foyer(c, " ".join(rest))
    elif cmd == "import": cmd_import(c, rest[0])
    elif cmd == "build": cmd_build(c, path, opts(rest).get("out"))
    elif cmd == "net": net.run(c, rest, opts)
    else: print(__doc__)

if __name__ == "__main__":
    main()
