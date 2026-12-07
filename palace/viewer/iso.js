// Iso view: the palace as packed nested boxes. No labels. A depth gauge, not an interface.
// Children flow in spot order, 3 per row, no gaps, from the left corner (ragged like left-aligned text).
(window.PAL = window.PAL || {}).isoView = function (canvas, tree, opts = {}) {
  const T = PAL.theme || {};
  const C = Object.assign({ cols: 3, accent: T.accentRGB || [200, 96, 42], base: T.baseRGB || [70, 72, 76], pad: 8, gap: T.bg || "#18191b" }, opts);
  const g = canvas.getContext("2d");
  const iso = (x, y, z) => [(x - y) * 0.866, (x + y) * 0.5 - z];

  function draw(st = {}) {
    // v3: zoom to letter when inside, show 26-grid only at root
    const letter = st.focus ? st.focus[0] : null;
    const rootNode = (st.focus === "" || !st.focus) ? tree.root : tree.get(letter);
    if (!rootNode) return;
    const boxes = [];
    const H0 = rootNode === tree.root ? 0.05 : 0.08;
    (function layout(node, x, y, s, z) {
      if (!node) return;
      const empty = node.depth === 1 && (!node.children || node.children.length === 0);
      const h = node.addr === "" ? 0.01 : (empty ? 0.004 : H0);
      boxes.push({ addr: node.addr, x, y, s, z, h, empty });
      const cols = node.addr === "" ? Math.ceil(Math.sqrt(26)) : C.cols;
      const cs = s / cols;
      if (node.children) {
        node.children.forEach((c, r) => layout(c, x + (r % cols) * cs, y + Math.floor(r / cols) * cs, cs, z + h));
      }
    })(rootNode, 0, 0, 1, 0);
    boxes.sort((a, b) => a.z - b.z || (a.x + a.y) - (b.x + b.y));
    let xs = [], ys = [];
    boxes.forEach(b => [[b.x, b.y, b.z], [b.x + b.s, b.y + b.s, b.z], [b.x + b.s, b.y, b.z], [b.x, b.y + b.s, b.z], [b.x, b.y, b.z + b.h]]
      .forEach(p => { const q = iso(...p); xs.push(q[0]); ys.push(q[1]); }));
    const minX = Math.min(...xs), minY = Math.min(...ys), spanX = Math.max(...xs) - minX, spanY = Math.max(...ys) - minY;
    const d = window.devicePixelRatio || 1, W = canvas.clientWidth || 200, H = canvas.clientHeight || 150;
    canvas.width = W * d; canvas.height = H * d; g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, W, H);
    const S = Math.min((W - 2 * C.pad) / (spanX || 1), (H - 2 * C.pad) / (spanY || 1));
    const P = (x, y, z) => { const q = iso(x, y, z); return [C.pad + (q[0] - minX) * S, C.pad + (q[1] - minY) * S]; };
    const path = new Set(st.focus != null && tree.ancestors ? tree.ancestors(st.focus) : []);
    const fNode = st.focus ? tree.get(st.focus) : null;
    const focusKids = new Set(fNode && fNode.children ? fNode.children.map(c => c.addr) : []);
    const under = a => st.hover != null && (st.hover === "" ? a !== "" : (a === st.hover || a.startsWith(st.hover + "/")));
    boxes.forEach(b => {
      const { x, y, s, z, h, empty } = b, top = z + h;
      const hov = under(b.addr);
      const lit = st.lit && st.lit.has(b.addr), here = b.addr === st.focus && b.addr !== "", kid = focusKids.has(b.addr);
      const col = (lit || here || hov) ? C.accent : (empty ? C.base.map(v => v * 0.5) : C.base);
      const rgb = m => `rgb(${col.map(v => Math.round(v * m)).join(",")})`;
      face([[x, y + s, top], [x + s, y + s, top], [x + s, y + s, z], [x, y + s, z]], rgb(0.55));
      face([[x + s, y, top], [x + s, y + s, top], [x + s, y + s, z], [x + s, y, z]], rgb(0.4));
      const edge = hov ? "#000000" : kid || path.has(b.addr) ? `rgb(${C.accent})` : C.gap;
      face([[x, y, top], [x + s, y, top], [x + s, y + s, top], [x, y + s, top]], rgb(lit || here || hov ? 1 : 0.8), edge);
    });
    function face(pts, fill, stroke) {
      g.beginPath(); pts.forEach((p, i) => { const q = P(...p); i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]); });
      g.closePath(); g.fillStyle = fill; g.fill(); g.strokeStyle = stroke || C.gap; g.lineWidth = 1; g.stroke();
    }
  }
  return { draw };
};
