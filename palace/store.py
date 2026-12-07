"""Where a palace lives and how it opens.

A palace is one folder holding one file: palace.db (SQLite).
The engine (this code) and the palace (your data) are separate. Many palaces, one engine.
"""
import datetime, json, os, sqlite3, sys

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
MAX = 25                      # slots 0-25 below every letter: 26, like the alphabet
DB_NAME = "palace.db"
CORE = ("addr", "figure", "name", "notes", "source", "atoms")

SCHEMA = """
create table if not exists letters (letter text primary key, name text, figure text, notes text, atoms text);
create table if not exists statues (addr text primary key, letter text, parent text, depth int, path text,
  figure text, name text, notes text, source text, atoms text, extra text, created text);
create table if not exists foyer (id integer primary key, date text, text text, sorted_to text);
"""

def _db_in(folder):
    for cand in (os.path.join(folder, DB_NAME), os.path.join(folder, "data", DB_NAME)):
        if os.path.isfile(cand): return cand
    return None

def find(explicit=None):
    """Which palace.db to use. First match wins:
    1. --palace PATH   2. $PALACE   3. walk up from the current folder (like git finds .git).
    In each folder it looks for palace.db, then data/palace.db."""
    for p in (explicit, os.environ.get("PALACE")):
        if p:
            p = os.path.abspath(os.path.expanduser(p))
            if p.endswith(".db"): return p
            return _db_in(p) or os.path.join(p, DB_NAME)
    d = os.getcwd()
    while True:
        hit = _db_in(d)
        if hit: return hit
        up = os.path.dirname(d)
        if up == d:
            sys.exit("no palace here. Make one with:  palace init  (or pass --palace PATH, or set PALACE)")
        d = up

def connect(path):
    """Open (and if needed create) the tables. On Windows a normal file.
    On Linux views of a Windows drive, file locks fail, so: no lock, journal in memory."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    if os.name == "nt": c = sqlite3.connect(path)
    else:
        c = sqlite3.connect("file:" + os.path.abspath(path) + "?nolock=1", uri=True)
        c.execute("pragma journal_mode=memory")
    c.executescript(SCHEMA)
    for L in LETTERS: c.execute("insert or ignore into letters(letter, name, figure) values (?, '', '')", (L,))
    return c

def today(): return datetime.date.today().isoformat()
def sort_key(addr): return ".".join(f"{int(p):02d}" for p in addr.split("/")[1:])

def row_dict(r):
    addr, figure, name, notes, source, atoms, extra = r
    d = {"addr": addr, "figure": figure or "", "name": name or "", "notes": notes or ""}
    if source: d["source"] = source
    if atoms: d["atoms"] = json.loads(atoms)
    if extra: d.update(json.loads(extra))
    return d

def get(c, addr):
    r = c.execute("select addr, figure, name, notes, source, atoms, extra from statues where addr=?", (addr,)).fetchone()
    return row_dict(r) if r else None

def put(c, d):
    """Write one statue. Keeps its original created date."""
    addr = d["addr"]; parts = addr.split("/")
    extra = {k: v for k, v in d.items() if k not in CORE}
    c.execute("insert or replace into statues values (?,?,?,?,?,?,?,?,?,?,?, coalesce((select created from statues where addr=?), ?))",
              (addr, parts[0], "/".join(parts[:-1]), len(parts), sort_key(addr), d.get("figure", ""), d.get("name", ""),
               d.get("notes", ""), d.get("source", ""), json.dumps(d["atoms"], ensure_ascii=False) if d.get("atoms") else None,
               json.dumps(extra, ensure_ascii=False) if extra else None, addr, today()))
