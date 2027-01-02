// Where everybody stands in the family tree (src/scripts/tree.ts): one row per generation, every couple centred above
// its child, tiles a little smaller with each generation back. No drawing here, only numbers.
export type Id = string | number;
/** a ancestor, u unknown half of a couple, o the root row, s brother or sister, c their child. x = middle, y = top. */
export interface Node { id: string; t: 'a' | 'u' | 'o' | 's' | 'c'; pid: Id; k: number; g: number; x: number; y: number; s: number; w: number; h: number; of?: string; line?: number }
export interface Box { x0: number; y0: number; x1: number; y1: number }
export interface Plan { nodes: Map<string, Node>; box: Box }
export const W = 200, H = 88, SW = 184, SH = 30, KW = 160, KH = 27;
const STEP = [1, 1, .78, .5, .29, .165, .1, .062, .045, .04], TALL = 480;
export const size = (g: number) => STEP[Math.min(g, STEP.length - 1)];
export const gen = (k: number) => 31 - Math.clz32(k);

/** level: 1 ancestors only, 2 with their brothers and sisters, 3 with those people's children. The root row (person 1
 *  and their siblings) is always drawn; sibOf and kidsOf return them in birth order. */
export function plan(known: (k: number) => boolean, sibOf: (k: number) => { id: string; b: number | null }[],
  kidsOf: (id: string) => { id: string }[], level: number, rootBorn: number | null): Plan {
  type Item = { id: string; kids: { id: string }[]; h: number }; type Block = { cols: Item[][]; w: number; h: number };
  const blocks = new Map<number, Block | null>();
  const block = (k: number) => {
    if (blocks.has(k)) return blocks.get(k)!;
    const ss = level < 2 || k === 1 ? [] : sibOf(k); let b: Block | null = null;
    if (ss.length) {
      const items = ss.map((s) => { const kids = level > 2 ? kidsOf(s.id) : []; return { id: s.id, kids, h: SH + (kids.length ? 4 + kids.length * (KH + 3) : 0) }; });
      const total = items.reduce((n, i) => n + i.h + 5, 0), cols: Item[][] = [[]]; let y = 0;
      const lim = Math.max(TALL, total / Math.ceil(total / TALL));
      for (const i of items) { if (y && y + i.h > lim) { cols.push([]); y = 0; } cols[cols.length - 1].push(i); y += i.h + 5; }
      b = { cols, w: cols.length * (SW + 24), h: Math.max(...cols.map((c) => c.reduce((n, i) => n + i.h + 5, -5))) };
    }
    blocks.set(k, b); return b;
  };
  const people: number[] = []; let last = 0;
  const walk = (k: number) => { people.push(k); last = Math.max(last, gen(k)); if (known(2 * k) || known(2 * k + 1)) for (const x of [2 * k, 2 * k + 1]) if (known(x)) walk(x); else { people.push(x); last = Math.max(last, gen(x)); } };
  walk(1);

  // Sideways: each branch keeps its outline row by row, and two branches are pushed together until they would touch.
  type Shape = { l: number[]; r: number[]; at: Map<number, number> };
  const shape = (k: number): Shape => {
    const g = gen(k), s = size(g), b = known(k) ? block(k) : null, l: number[] = [], r: number[] = [], at = new Map([[k, 0]]);
    l[g] = -(k === 1 ? 276 : W / 2 + (k % 2 ? 0 : b?.w ?? 0)) * s; r[g] = (k === 1 ? 276 : W / 2 + (k % 2 ? b?.w ?? 0 : 0)) * s;
    if (!known(k) || !(known(2 * k) || known(2 * k + 1))) return { l, r, at };
    const f = shape(2 * k), m = shape(2 * k + 1); let d = (W + 40) * size(g + 1);
    for (let q = g + 1; q < f.r.length && q < m.l.length; q++) d = Math.max(d, f.r[q] - m.l[q] + (q === g + 1 ? 40 : 34) * size(q));
    for (const [part, dx] of [[f, -d / 2], [m, d / 2]] as [Shape, number][]) {
      part.at.forEach((v, q) => at.set(q, v + dx));
      part.l.forEach((v, q) => { l[q] = Math.min(l[q] ?? Infinity, v + dx); }); part.r.forEach((v, q) => { r[q] = Math.max(r[q] ?? -Infinity, v + dx); });
    }
    return { l, r, at };
  };
  const all = shape(1), top: number[] = [0];
  for (let g = 1; g <= last; g++) top[g] = top[g - 1] - 60 * (size(g - 1) + size(g)) - Math.max(H, ...people.filter((k) => gen(k) === g && known(k)).map((k) => block(k)?.h ?? 0)) * size(g);

  const nodes = new Map<string, Node>(), put = (n: Node) => nodes.set(n.id, n);
  for (const k of people) {
    const g = gen(k), s = size(g), x = all.at.get(k)!, y = top[g];
    if (k > 1) put({ id: `${known(k) ? 'a' : 'u'}${k}`, t: known(k) ? 'a' : 'u', pid: k, k, g, x, y, s, w: W, h: H });
    const b = known(k) ? block(k) : null; if (!b) continue;
    b.cols.forEach((col, i) => {
      const left = !(k % 2), cx = left ? x - (W / 2 + b.w - i * (SW + 24) - SW / 2) * s : x + (W / 2 + 24 + i * (SW + 24) + SW / 2) * s; let yy = y;
      for (const it of col) {
        put({ id: it.id, t: 's', pid: it.id, k, g, x: cx, y: yy, s, w: SW, h: SH, line: cx + (left ? 1 : -1) * (SW / 2 + 12) * s });
        it.kids.forEach((c, j) => put({ id: `${c.id}@${it.id}`, t: 'c', pid: c.id, k, g, x: cx + (SW - KW) / 2 * s, y: yy + (SH + 4 + j * (KH + 3)) * s, s, w: KW, h: KH, of: it.id }));
        yy += (it.h + 5) * s;
      }
    });
  }
  const sibs = sibOf(1), us: { id: string; pid: Id; b: number | null }[] = sibs.map((s) => ({ id: s.id, pid: s.id, b: s.b }));
  const at = us.findIndex((u) => u.b !== null && rootBorn !== null && u.b > rootBorn);
  us.splice(at < 0 ? us.length : at, 0, { id: 'a1', pid: 1, b: rootBorn });
  let low = 62;
  us.forEach((u, i) => {
    const x = (i - (us.length - 1) / 2) * 184; put({ id: u.id, t: 'o', pid: u.pid, k: 1, g: 0, x, y: 0, s: 1, w: 166, h: 62 });
    if (level > 2) kidsOf(u.id).forEach((c, j) => { const y = 68 + j * (KH + 3); low = Math.max(low, y + KH); put({ id: `${c.id}@${u.id}`, t: 'c', pid: c.id, k: 1, g: 0, x: x + 10, y, s: 1, w: 146, h: KH, of: u.id }); });
  });
  const side = us.length * 92;
  return { nodes, box: { x0: Math.min(-side, ...all.l.filter((v) => v !== undefined)), x1: Math.max(side, ...all.r.filter((v) => v !== undefined)), y0: top[last], y1: low } };
}
