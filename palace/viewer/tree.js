// Tree core. Palaces in, tree out. Pure: no DOM.
// A row: { addr: "A/4/5", ...anything }. "" is the root, A-Z are the 26 fixed palaces.
// Below the 26 letter palaces, every slot is a number 0-25 (26 slots, like the alphabet: 11 = L).
(window.PAL = window.PAL || {}).MAX_SPOT = 25;
PAL.tree = function (palaces) {
  const byAddr = { "": { addr: "", depth: 0, children: [] } };
  // v3: 26 fixed letter nodes, always present
  "ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("").forEach(L => {
    const pal = palaces[L] || { name: "", figure: "", rows: [] };
    const node = { addr: L, depth: 1, spot: L.charCodeAt(0) - 65, children: [], name: pal.name, figure: pal.figure, atoms: pal.atoms };
    byAddr[L] = node;
    byAddr[""].children.push(node);
  });
  // build subtrees for each palace
  Object.keys(palaces).forEach(L => {
    const rows = palaces[L].rows || [];
    const sorted = rows.slice().sort((a, b) => a.addr.split("/").length - b.addr.split("/").length);
    sorted.forEach(r => {
      const parts = r.addr.split("/");
      const node = Object.assign({ depth: parts.length, spot: +parts[parts.length - 1], children: [] }, r);
      if (!(node.spot >= 0 && node.spot <= PAL.MAX_SPOT && Number.isInteger(node.spot))) throw new Error("slot must be 0-" + PAL.MAX_SPOT + ": " + r.addr);
      byAddr[r.addr] = node;
      const parent = byAddr[parts.slice(0, -1).join("/")];
      if (!parent) throw new Error("orphan row: " + r.addr);
      parent.children.push(node);
    });
  });
  Object.values(byAddr).forEach(n => n.children.sort((a, b) => a.spot - b.spot));
  const get = a => byAddr[a];
  const parentOf = a => a === "" ? null : a.split("/").slice(0, -1).join("/");
  const ancestors = a => { const out = []; let p = a; while (p !== null) { out.unshift(p); p = parentOf(p); } return out; };
  const leaves = a => { const n = get(a); return n.children.length ? n.children.flatMap(c => leaves(c.addr)) : [n]; };
  return { root: byAddr[""], get, parentOf, ancestors, leaves, all: () => Object.values(byAddr) };
};
