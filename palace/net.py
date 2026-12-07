"""The network: people (nodes) and how they connect (links). Plain tables, no 26 cap, no JSON blobs."""
import json, sys
from .store import today

FIELDS = ("kind", "relationship", "met", "last_contact", "together", "wants", "open", "note", "aka", "core")
HELP = "net list [kind] | show NAME | add NAME --kind K [--field V] | set NAME FIELD VALUE | link A B [--kind K] | unlink A B | remove NAME | export"

def setup(c, owner="me"):
    c.executescript("""
      create table if not exists net_nodes (id integer primary key, name text unique collate nocase, kind text,
        relationship text, met text, last_contact text, together text, wants text, open text, note text, aka text,
        core int default 0, created text, updated text);
      create table if not exists net_links (id integer primary key, a int, b int, kind text, note text, created text,
        unique(a, b));""")
    if not c.execute("select 1 from net_nodes where id=1").fetchone():
        c.execute("insert into net_nodes(id, name, kind, created, updated) values (1, ?, 'me', ?, ?)", (owner, today(), today()))
    return c

def node_id(c, ref):
    r = c.execute("select id from net_nodes where id=? or name=? collate nocase", (ref, ref)).fetchone()
    if not r: sys.exit(f"no node: {ref}")
    return r[0]

def rows(c):
    cols = ("id", "name") + FIELDS
    nodes = [dict(zip(cols, r)) for r in c.execute("select " + ",".join(cols) + " from net_nodes order by id")]
    for n in nodes:
        for k in list(n):
            if n[k] in (None, "", 0) and k != "id": n.pop(k)
    links = [dict(zip(("a", "b", "kind", "note"), r)) for r in c.execute("select a, b, kind, note from net_links order by id")]
    for l in links:
        for k in ("kind", "note"):
            if not l[k]: l.pop(k)
    return nodes, links

def run(c, a, opts):
    setup(c); sub = a[0] if a else "list"
    if sub == "list":
        q = "select id, name, kind from net_nodes" + (" where kind=?" if len(a) > 1 else "") + " order by kind, name"
        for i, n, k in c.execute(q, (a[1],) if len(a) > 1 else ()): print(f"{i:>3}  {k or '-':<9} {n}")
    elif sub == "show":
        i = node_id(c, a[1]); nodes, links = rows(c); n = next(x for x in nodes if x["id"] == i)
        names = {x["id"]: x["name"] for x in nodes}
        n["links"] = [names[l["b"] if l["a"] == i else l["a"]] + (f" ({l['kind']})" if l.get("kind") else "") for l in links if i in (l["a"], l["b"])]
        print(json.dumps(n, indent=2, ensure_ascii=False))
    elif sub == "add":
        o = opts(a[2:]); bad = [k for k in o if k not in FIELDS]
        if bad: sys.exit(f"unknown fields: {bad}. fields: {FIELDS}")
        ks = ["name", "created", "updated"] + list(o)
        c.execute(f"insert into net_nodes({','.join(ks)}) values ({','.join('?' * len(ks))})", [a[1], today(), today()] + list(o.values()))
        c.commit(); print("added", a[1])
    elif sub == "set":
        if a[2] not in FIELDS + ("name",): sys.exit(f"fields: {FIELDS}")
        c.execute(f"update net_nodes set {a[2]}=?, updated=? where id=?", (" ".join(a[3:]), today(), node_id(c, a[1]))); c.commit(); print("set")
    elif sub == "link":
        x, y = sorted((node_id(c, a[1]), node_id(c, a[2]))); o = opts(a[3:])
        c.execute("insert or ignore into net_links(a, b, kind, note, created) values (?,?,?,?,?)", (x, y, o.get("kind"), o.get("note"), today()))
        c.commit(); print("linked", a[1], "-", a[2])
    elif sub == "unlink":
        x, y = sorted((node_id(c, a[1]), node_id(c, a[2]))); c.execute("delete from net_links where a=? and b=?", (x, y)); c.commit(); print("unlinked")
    elif sub == "remove":
        i = node_id(c, a[1])
        if i == 1: sys.exit("node 1 is the owner; never removed")
        c.execute("delete from net_links where a=? or b=?", (i, i)); c.execute("delete from net_nodes where id=?", (i,)); c.commit(); print("removed", a[1])
    elif sub == "export":
        nodes, links = rows(c); print(json.dumps({"nodes": nodes, "links": links}, ensure_ascii=False))
    else: print(HELP)
