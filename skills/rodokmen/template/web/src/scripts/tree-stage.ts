// The canvas the family tree lives on: drag, wheel, pinch, keys, flights. Lines and far-away people are painted,
// people close enough to read are real buttons.
import type { Box, Id, Node, Plan } from '../lib/tree-plan.ts';
import { H, size } from '../lib/tree-plan.ts';
import { depths, pace, readable } from '../lib/tree-depth.ts';
export interface Look { fill: (n: Node) => string; mark: (k: number) => string; html: (n: Node) => string; name: (n: Node) => string; labels: { k: number; name: string }[]; row: (g: number) => string; unsure: (id: Id) => boolean }
export interface View { focus: number; lit: Set<Id> | null; tap: (n: Node) => void }
type Cam = { x: number; y: number; z: number };                       // x, y = the point of the tree in the middle of the screen
type Live = Node & { a: number; el?: HTMLElement; from?: { x: number; y: number; s: number; a: number }; to?: { x: number; y: number; s: number; a: number }; gone?: boolean };
const GOLD = '#B0893C';
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches, ease = (t: number) => 1 - (1 - t) ** 3, inout = (t: number) => (t < .5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2);

export function stage(el: HTMLElement, look: Look, view: View) {
  const cv = el.querySelector<HTMLCanvasElement>('.rk-cv')!, world = el.querySelector<HTMLElement>('.rk-world')!, mini = el.querySelector<HTMLCanvasElement>('.rk-mini')!, tip = el.querySelector<HTMLElement>('.rk-tip')!;
  const c = cv.getContext('2d')!, mc = mini.getContext('2d')!, live = new Map<string, Live>();
  let box: Box = { x0: 0, y0: 0, x1: 1, y1: 1 }, w = 1, h = 1, dpr = 1, cam: Cam = { x: 0, y: 0, z: 1 }, dirty = false, mapDirty = true;
  const probe = document.createElement('i'); probe.hidden = true; el.append(probe); const cache = new Map<string, string>();
  const css = (v: string) => { let r = cache.get(v); if (!r) { probe.style.color = ''; probe.style.color = v; r = getComputedStyle(probe).color; cache.set(v, r); } return r; };
  const font = getComputedStyle(el).fontFamily;

  const FOOT = 60;   // room for the buttons and the small map

  /* ---- moving parts: one clock for flights, regrouping, growth and glide */
  let fly: { t0: number; ms: number; at: (t: number) => Cam } | null = null, shift: { t0: number; ms: number } | null = null, grow: { t0: number } | null = null, glide: { vx: number; vy: number; t: number; p: { x: number; y: number } } | null = null, roll: { z: number; x: number; y: number; t: number } | null = null;
  const wake = () => { if (!dirty) { dirty = true; if (document.hidden) setTimeout(frame, 0, performance.now()); else requestAnimationFrame(frame); } };
  function frame(now: number) {
    dirty = false;
    if (fly) { const t = Math.min(1, (now - fly.t0) / fly.ms); cam = fly.at(inout(Math.max(0, t))); if (t >= 1) fly = null; }
    if (shift) {
      const t = Math.min(1, (now - shift.t0) / shift.ms), e = ease(Math.max(0, t));
      live.forEach((n, id) => { if (n.from && n.to) { n.x = n.from.x + (n.to.x - n.from.x) * e; n.y = n.from.y + (n.to.y - n.from.y) * e; n.s = n.from.s + (n.to.s - n.from.s) * e; n.a = n.from.a + (n.to.a - n.from.a) * e; if (t >= 1) { n.from = n.to = undefined; if (n.gone) { n.el?.remove(); live.delete(id); } } place(n); } });
      if (t >= 1) { shift = null; mapDirty = true; }
    }
    if (grow) { let done = true; live.forEach((n) => { const t = Math.min(1, Math.max(0, (now - grow!.t0 - n.g * 75) / 340)); n.a = ease(t); if (t < 1) done = false; place(n); }); if (done) grow = null; }
    if (glide) { const dt = Math.min(40, now - glide.t); glide.t = now; walk(glide.vx * dt, glide.vy * dt, glide.p); const f = .994 ** dt; glide.vx *= f; glide.vy *= f; if (Math.hypot(glide.vx, glide.vy) < .02) glide = null; }
    if (roll) { const dt = Math.min(40, now - roll.t); roll.t = now; const z = cam.z * (roll.z / cam.z) ** (1 - .986 ** dt), dx = roll.x - w / 2, dy = roll.y - h / 2; cam = { z, x: cam.x + dx / cam.z - dx / z, y: cam.y + dy / cam.z - dy / z }; if (Math.abs(roll.z / z - 1) < .002) roll = null; }
    paint();
    if (fly || shift || grow || glide || roll) wake();
  }
  const place = (n: Live) => { if (n.el) { n.el.style.transform = `translate(${n.x - n.w * n.s / 2}px,${n.y}px) scale(${n.s})`; n.el.style.opacity = n.a < 1 ? String(n.a) : ''; } };
  const least = () => Math.min(w / (box.x1 - box.x0), h / (box.y1 - box.y0)) * .8, most = () => 1.6 / size(9);
  /** Never so far aside that the tree leaves the screen. */
  const tame = (q: Cam): Cam => { const z = Math.min(most(), Math.max(least(), q.z)), mx = Math.min((box.x1 - box.x0) / 2, .3 * w / z), my = Math.min((box.y1 - box.y0) / 2, .3 * h / z); return { z, x: Math.min(box.x1 - mx, Math.max(box.x0 + mx, q.x)), y: Math.min(box.y1 - my + FOOT / z, Math.max(box.y0 + my, q.y)) }; };

  /* ---- depth: older generations are further away, and pulling the tree down brings them closer (lib/tree-depth.ts) */
  let deep = depths([]), held: { zoom: (y: number) => number; z: number; y: number } | null = null;   // held = the walk under way; a zoom or a flight ends it
  const hint = el.querySelector<HTMLElement>('.rk-hint');
  /** Move by dx, dy: the zoom follows the height, and the spot under the finger keeps up with it as far as it can. */
  function walk(dx: number, dy: number, p: { x: number; y: number }) {
    if (hint && !hint.classList.contains('is-off')) hint.classList.add('is-off');
    if (Math.abs(dy) < .2 * Math.abs(dx)) dy = 0;                      // a sideways move stays at its height, even with an unsteady hand
    if (!held || Math.abs(cam.z / held.z - 1) > .002 || Math.abs(cam.y - held.y) * cam.z > 2) held = { zoom: pace(deep, cam.y, cam.z), z: cam.z, y: cam.y };
    const zoom = (y: number) => Math.min(most(), Math.max(least(), held!.zoom(y))), off = p.y - h / 2;
    const speed = (y: number) => { const z = zoom(y), e = 3 / z, grows = Math.log(zoom(y + e) / zoom(y - e)) / 6; return -1 / (z * Math.min(2, Math.max(.5, 1 - off * grows))); };
    const n = Math.ceil(Math.abs(dy) / 6), px = cam.x - dx / cam.z + (p.x - w / 2) / cam.z; let y = cam.y;
    for (let i = 0; i < n; i++) y += speed(y + speed(y) * dy / n / 2) * dy / n;
    for (let i = 0; i < 3; i++) { const z = zoom(y); cam = tame({ z, x: px - (p.x - w / 2) / z, y }); y = cam.y; }
    held.z = cam.z; held.y = cam.y;
  }
  /** Far people are paler, like hills. */
  const haze = (px: number) => .5 + .5 * Math.min(1, Math.max(0, (px - 5) / 45));

  /* ---- painting */
  const X = (x: number) => (x - cam.x) * cam.z + w / 2, Y = (y: number) => (y - cam.y) * cam.z + h / 2;
  function paint() {
    cam = tame(cam);
    c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, w, h); c.lineCap = 'round'; c.lineJoin = 'round';
    world.style.transform = `translate(${w / 2 - cam.x * cam.z}px,${h / 2 - cam.y * cam.z}px) scale(${cam.z})`;
    const dim = view.lit ? .3 : 1;
    bands(); wires(dim); if (view.focus > 1) trail();
    live.forEach((n) => {
      const sw = n.w * n.s * cam.z, sx = X(n.x) - sw / 2, sy = Y(n.y), sh = n.h * n.s * cam.z, seen = sx < w + 40 && sx + sw > -40 && sy < h + 40 && sy + sh > -40;
      const big = n.t === 's' || n.t === 'c' ? sw >= 88 : sw >= 49, el = n.el!;
      if (seen && big) { if (el.hidden) el.hidden = false; const mid = (n.t === 'a' || n.t === 'o') && n.s * cam.z < .53; if (mid !== el.classList.contains('is-mid')) el.classList.toggle('is-mid', mid); } else if (!el.hidden) el.hidden = true;
      if (!seen || big || n.t === 'u') return;
      const on = view.lit?.has(n.pid); c.globalAlpha = n.a * (on ? 1 : dim * haze(200 * n.s * cam.z)); c.fillStyle = on ? css('var(--accent)') : css(look.fill(n)); c.fillRect(sx, sy, Math.max(sw, 1.5), Math.max(sh, 1));
    });
    if (view.lit) live.forEach((n) => { if (!view.lit!.has(n.pid) || n.w * n.s * cam.z > 70) return; c.globalAlpha = n.a; c.lineWidth = 2.5; c.strokeStyle = css('var(--accent)'); c.beginPath(); const rw = Math.max(9, n.w * n.s * cam.z / 2 + 5), rh = Math.max(9, n.h * n.s * cam.z / 2 + 5); c.roundRect(X(n.x) - rw, Y(n.y + n.h * n.s / 2) - rh, 2 * rw, 2 * rh, Math.min(rw, rh)); c.stroke(); });
    const me = live.get(`a${view.focus}`); if (me && view.focus > 1 && me.w * me.s * cam.z < 49) { c.globalAlpha = 1; c.lineWidth = 2.5; c.strokeStyle = '#B0893C'; const r = me.w * me.s * cam.z; c.strokeRect(X(me.x) - r / 2 - 4, Y(me.y) - 4, r + 8, me.h * me.s * cam.z + 8); }
    names(); called(); c.globalAlpha = 1; map();
  }
  /** Which generation a row is, written at the left edge and moving with it. */
  function bands() {
    if (w < 700 || cam.z < whole().z * 1.9) return; const rows = new Map<number, number>(); live.forEach((n) => { if (n.t === 'a') rows.set(n.g, n.y); });
    c.font = `400 13px ${font}`; c.textBaseline = 'middle'; c.textAlign = 'left'; let lastY = Infinity;
    [...rows].sort((a, b) => a[0] - b[0]).forEach(([g, y]) => { const sy = Y(y + H * size(g) / 2); if (g && sy > 12 && sy < h - 12 && lastY - sy > 20) { lastY = sy; c.globalAlpha = .13; c.fillStyle = css('var(--rule-strong)'); c.fillRect(0, sy - .5, w, 1); c.globalAlpha = 1; const t = look.row(g), tw = 22 + c.measureText(t).width; let free = true; live.forEach((n) => { if (free && X(n.x - n.w * n.s / 2) < tw && X(n.x + n.w * n.s / 2) > 6 && Y(n.y) < sy && Y(n.y + n.h * n.s) > sy - 20) free = false; }); if (free) { c.fillStyle = css('var(--ink-3)'); c.fillText(t, 14, sy - 10); } } });
  }
  function names() {
    c.textBaseline = 'middle';
    const show = Math.min(1, Math.max(0, (.95 - cam.z) / .2)); if (!show || grow || view.lit) return;   // family names over the branches, only from afar
    c.textAlign = 'center'; c.font = `600 ${w < 700 ? 12 : 15}px ${font}`;
    look.labels.forEach((l, i) => { let x0 = Infinity, x1 = -Infinity, y = Infinity; live.forEach((n) => { if (n.t === 'a' && n.g >= 3 && n.k >> (n.g - 3) === l.k) { x0 = Math.min(x0, n.x); x1 = Math.max(x1, n.x); y = Math.min(y, n.y); } }); if (y === Infinity) return; const sx = X((x0 + x1) / 2), sy = Y(y) - 16 - (w < 700 && i % 2 ? 15 : 0); c.globalAlpha = show; c.lineWidth = 4; c.strokeStyle = css('var(--paper)'); c.strokeText(l.name, sx, sy); c.fillStyle = css(look.mark(l.k)); c.fillText(l.name, sx, sy); });
  }
  /** Whoever is lit but too small to read gets the name beside the ring, as many as fit without touching. */
  function called() {
    if (!view.lit || grow) return;
    c.font = `600 ${w < 700 ? 12 : 14}px ${font}`; c.textBaseline = 'middle'; c.textAlign = 'center';
    const put: [number, number, number, number][] = [];
    [...live.values()].filter((n) => view.lit!.has(n.pid) && !n.gone && n.w * n.s * cam.z <= 106 && n.el!.hidden).sort((a, b) => a.g - b.g).forEach((n) => {
      const x = X(n.x), t = look.name(n).split(' · ')[0], tw = c.measureText(t).width / 2 + 4, rh = Math.max(9, n.h * n.s * cam.z / 2 + 5), my = Y(n.y + n.h * n.s / 2);
      for (const y of [my - rh - 10, my + rh + 11]) {
        const b: [number, number, number, number] = [x - tw, y - 9, x + tw, y + 9];
        if (b[0] < 4 || b[2] > w - 4 || b[1] < 4 || put.some((q) => b[0] < q[2] && b[2] > q[0] && b[1] < q[3] && b[3] > q[1])) continue;
        put.push(b); c.globalAlpha = n.a; c.lineWidth = 5; c.lineJoin = 'round'; c.strokeStyle = css('var(--paper)'); c.strokeText(t, x, y); c.fillStyle = css('var(--accent)'); c.fillText(t, x, y); break;
      }
    });
  }
  const thick = (g: number) => Math.min(2.2, Math.max(.7, 3 * size(g) * cam.z));
  /** Down, across, down, with rounded corners; screen pixels. */
  function bend(x: number, y0: number, yb: number, x1: number, y1: number, r: number) {
    c.moveTo(x, y0); if (Math.abs(x1 - x) < .5) { c.lineTo(x1, y1); return; }
    const q = Math.max(0, Math.min(r, Math.abs(x1 - x) / 2, Math.abs(yb - y0), Math.abs(y1 - yb))); c.arcTo(x, yb, x1, yb, q); c.arcTo(x1, yb, x1, y1, q); c.lineTo(x1, y1);
  }
  const half = (k: number) => live.get(`a${k}`) ?? live.get(`u${k}`);
  const joint = (k: number) => { const f = half(2 * k), m = half(2 * k + 1); return f && m ? { f, m, x: (f.x + m.x) / 2, y: f.y + f.h * f.s / 2 } : null; };
  const dash = (on: boolean) => c.setLineDash(on ? [c.lineWidth * 2.5, c.lineWidth * 3] : []);
  /** One stroke per parent link, the dashed ones first so that a shared stretch with a documented one stays solid. */
  function links(list: { unsure: boolean; path: () => void }[]) {
    for (const l of list.sort((a, b) => Number(b.unsure) - Number(a.unsure))) { dash(l.unsure); c.beginPath(); l.path(); c.stroke(); }
    c.setLineDash([]);
  }
  function wires(dim: number) {
    const sibs = new Map<number, Live[]>(), kids = new Map<string, Live[]>();
    live.forEach((n) => { if (n.t === 's') (sibs.get(n.k) ?? sibs.set(n.k, []).get(n.k)!).push(n); if (n.t === 'c') (kids.get(n.of!) ?? kids.set(n.of!, []).get(n.of!)!).push(n); });
    live.forEach((n) => {
      if (n.t !== 'a' && n.id !== 'a1') return;
      const j = joint(n.k), ss = sibs.get(n.k), colour = css(look.mark(n.k === 1 ? 3 : n.k)), r = 11 * n.s * cam.z, yb = Y(n.y - 26 * n.s); c.lineWidth = thick(n.g);
      if (j) {
        const lo = Math.min(X(j.f.x), X(n.x)), hi = Math.max(X(j.m.x), X(n.x)); if (hi < -50 || lo > w + 50) { if (!ss) return; }
        c.globalAlpha = Math.min(j.f.a, j.m.a) * dim * haze(200 * j.f.s * cam.z); c.strokeStyle = colour;
        const known = [j.f, j.m].filter((p) => p.t === 'a'), down = !!known.length && known.every((p) => look.unsure(p.pid));
        links([
          { unsure: look.unsure(j.f.pid), path: () => { c.moveTo(X(j.f.x + j.f.w * j.f.s / 2), Y(j.y)); c.lineTo(X(j.x), Y(j.y)); } },
          { unsure: look.unsure(j.m.pid), path: () => { c.moveTo(X(j.x), Y(j.y)); c.lineTo(X(j.m.x - j.m.w * j.m.s / 2), Y(j.y)); } },
          ...(n.k === 1 ? [...live.values()].filter((o) => o.t === 'o') : [n]).map((o) => ({ unsure: down || (o.pid !== 1 && o.t === 'o' && look.unsure(o.pid)), path: () => bend(X(j.x), Y(j.y), yb, X(o.x), Y(o.y), r) })),
        ]);
        const d = Math.min(5, 6 * j.f.s * cam.z); if (d > 1.6) { c.fillStyle = css('var(--paper)'); c.beginPath(); c.arc(X(j.x), Y(j.y), d, 0, 7); c.fill(); c.stroke(); }
      }
      if (ss) {
        c.globalAlpha = Math.min(...ss.map((s) => s.a)) * dim * haze(200 * n.s * cam.z); c.strokeStyle = colour;
        links(ss.map((s) => ({ unsure: look.unsure(s.pid), path: () => {
          const off = s.line! - (s.to?.x ?? s.x), lx = X(s.x + off), my = Y(s.y + s.h * s.s / 2);
          if (!j) { c.moveTo(X(n.x), Y(n.y)); c.lineTo(X(n.x), yb); } else c.moveTo(X(n.x), yb);
          c.arcTo(lx, yb, lx, my, r); c.lineTo(lx, my - r / 2); c.arcTo(lx, my, X(s.x), my, r / 2); c.lineTo(X(s.x + Math.sign(off) * s.w * s.s / 2), my);
        } })));
      }
    });
    kids.forEach((cs, of) => { const p = live.get(of); if (!p) return; const lx = X(p.x - (p.w / 2 - 10) * p.s); c.strokeStyle = css(look.mark(p.k === 1 ? 3 : p.k)); c.lineWidth = thick(p.g) * .8; c.globalAlpha = Math.min(...cs.map((q) => q.a)) * dim;
      links(cs.map((q) => ({ unsure: look.unsure(q.pid), path: () => { const my = Y(q.y + q.h * q.s / 2); c.moveTo(lx, Y(p.y + p.h * p.s)); c.lineTo(lx, my); c.lineTo(X(q.x - q.w * q.s / 2), my); } }))); });
  }
  /** The way from the chosen person down to us. */
  function trail() {
    c.globalAlpha = view.lit ? .4 : 1; c.strokeStyle = GOLD; c.lineWidth = Math.max(3, Math.min(5, 5 * cam.z)); c.beginPath();
    for (let k = view.focus; k > 1; k >>= 1) { const j = joint(k >> 1), n = half(k), o = live.get(`a${k >> 1}`); if (!j || !n || !o) return; c.moveTo(X(n.x + (n.x < j.x ? 1 : -1) * n.w * n.s / 2), Y(j.y)); c.lineTo(X(j.x), Y(j.y)); if (k >> 1 === 1) live.forEach((u) => { if (u.t === 'o') bend(X(j.x), Y(j.y), Y(o.y - 26), X(u.x), Y(u.y), 11 * cam.z); }); else { c.lineTo(X(j.x), Y(o.y)); } }
    c.stroke();
  }
  /** Small map: where in the tree am I. */
  let paper: HTMLCanvasElement | null = null;
  function map() {
    const mw = mini.clientWidth; if (!mw) return; const f = mw / (box.x1 - box.x0), mh = Math.round((box.y1 - box.y0) * f + 6);
    if (mapDirty || !paper) { mapDirty = false; mini.style.height = `${mh}px`; paper = document.createElement('canvas'); paper.width = mini.width = mw * dpr; paper.height = mini.height = mh * dpr; const p = paper.getContext('2d')!; p.scale(dpr, dpr); live.forEach((n) => { if (n.t === 'u' || n.gone) return; p.fillStyle = css(look.fill(n)); p.fillRect((n.x - n.w * n.s / 2 - box.x0) * f, (n.y - box.y0) * f + 3, Math.max(1.4, n.w * n.s * f), Math.max(1.4, n.h * n.s * f)); }); }
    mc.setTransform(1, 0, 0, 1, 0, 0); mc.clearRect(0, 0, mini.width, mini.height); mc.globalAlpha = grow ? .3 : 1; mc.drawImage(paper, 0, 0); mc.setTransform(dpr, 0, 0, dpr, 0, 0); mc.globalAlpha = 1; mc.strokeStyle = css('var(--accent)'); mc.lineWidth = 1.5;
    const ww = w / cam.z * f, hh = h / cam.z * f; mc.strokeRect(Math.max(1, (cam.x - box.x0) * f - ww / 2), Math.max(1, (cam.y - box.y0) * f - hh / 2 + 3), Math.min(mw - 2, ww), Math.min(mh - 2, hh));
  }

  /* ---- where to look */
  const fit = (b: Box, pad: number, max = 1.3): Cam => { const z = Math.min(max, (w - 2 * pad) / (b.x1 - b.x0), (h - 2 * pad - FOOT) / (b.y1 - b.y0)); return { x: (b.x0 + b.x1) / 2, y: (b.y0 + b.y1) / 2 + FOOT / 2 / z, z }; };
  const whole = () => fit(box, w < 700 ? 8 : 26, 1);
  const around = (ns: (Live | undefined)[]): Box | null => { const v = ns.filter((n): n is Live => !!n && !n.gone).map((n) => ({ w: n.w, h: n.h, x: n.x, y: n.y, s: n.s, ...n.to })); return v.length ? { x0: Math.min(...v.map((n) => n.x - n.w * n.s / 2)), x1: Math.max(...v.map((n) => n.x + n.w * n.s / 2)), y0: Math.min(...v.map((n) => n.y)), y1: Math.max(...v.map((n) => n.y + n.h * n.s)) } : null; };
  /** A person big enough to read, with the family around them. */
  function seat(k: number, node?: string): Cam {
    const me = (node ? live.get(node) : undefined) ?? (k === 1 ? live.get('a1')! : half(k)!), own = [...live.values()].filter((n) => n.k === k), s = size(me.g), up = [2 * k, 2 * k + 1].map(half), up2 = [4 * k, 4 * k + 1, 4 * k + 2, 4 * k + 3].map(half);
    const b = around([...own, ...up, ...up2, me]) ?? box, q = fit(b, w < 700 ? 14 : 46, 215 / (200 * s)), z = Math.max(q.z, 106 / (200 * s)), mx = k === 1 && !node ? 0 : me.to?.x ?? me.x;
    return { z, x: z > q.z ? mx : q.x, y: z > q.z ? b.y1 - h * .4 / z : q.y };
  }
  /** van Wijk's smooth flight: out a little, across, in again. */
  function go(b: Cam, ms = 0) {
    b = tame(b); glide = roll = null; if (reduce || document.hidden) { cam = b; fly = null; wake(); return; }
    const a = { ...cam }, rho = 1.35, w0 = w / a.z, w1 = w / b.z, u1 = Math.hypot(b.x - a.x, b.y - a.y); let at: (t: number) => Cam, S: number;
    if (u1 < 1e-3 * w0) { S = Math.abs(Math.log(w1 / w0)) / rho; at = (t) => ({ x: b.x, y: b.y, z: w / (w0 * (w1 / w0) ** t) }); }
    else {
      const B = (q: number) => (w1 * w1 - w0 * w0 + (q ? -1 : 1) * rho ** 4 * u1 * u1) / (2 * (q ? w1 : w0) * rho * rho * u1), rr = (q: number) => { const v = B(q); return Math.log(Math.sqrt(v * v + 1) - v); }, r0 = rr(0); S = (rr(1) - r0) / rho;
      at = (t) => { const e = t * S, ch = Math.cosh(r0), u = w0 / (rho * rho) * (ch * Math.tanh(rho * e + r0) - Math.sinh(r0)) / u1; return t >= 1 ? b : { x: a.x + (b.x - a.x) * u, y: a.y + (b.y - a.y) * u, z: w / (w0 * ch / Math.cosh(rho * e + r0)) }; };
    }
    fly = { t0: performance.now(), ms: ms || Math.min(1500, Math.max(280, S * 520)), at }; wake();
  }
  function zoom(f: number, sx = w / 2, sy = h / 2, soft = false) {
    const z = Math.min(most(), Math.max(least(), cam.z * f)), px = cam.x + (sx - w / 2) / cam.z, py = cam.y + (sy - h / 2) / cam.z, b = { z, x: px - (sx - w / 2) / z, y: py - (sy - h / 2) / z };
    if (soft && !reduce) { const a = { ...cam }; fly = { t0: performance.now(), ms: 260, at: (t) => { const q = a.z * (z / a.z) ** t; return { z: q, x: px - (sx - w / 2) / q, y: py - (sy - h / 2) / q }; } }; } else { fly = null; cam = b; }
    glide = roll = null; wake();
  }

  /* ---- people in and out */
  function set(p: Plan, how: 'first' | 'move' | 'still', hold?: string) {
    const old = hold ? live.get(hold) : undefined, before = old && { x: old.x, y: old.y }; box = p.box;
    const lines = new Map<number, { y: number; s: number }>(); p.nodes.forEach((n) => { if (n.t === 'a' || n.t === 'o') lines.set(n.g, { y: n.y + n.h * n.s / 2, s: n.s }); }); deep = depths([...lines].sort((a, b) => a[0] - b[0]).map((e) => e[1])); held = null;
    live.forEach((n, id) => { if (!p.nodes.has(id)) { const home = p.nodes.get(`a${n.k}`) ?? n; n.gone = true; n.from = { x: n.x, y: n.y, s: n.s, a: n.a }; n.to = { x: home.x, y: home.y, s: n.s, a: 0 }; } });
    p.nodes.forEach((n, id) => {
      const v = live.get(id), to = { x: n.x, y: n.y, s: n.s, a: 1 };
      if (v) { v.from = { x: v.x, y: v.y, s: v.s, a: v.a }; v.to = to; v.line = n.line; v.gone = false; return; }
      const home = live.get(`a${n.k}`), e = document.createElement('div'); e.className = 'rk-n'; e.hidden = true; e.style.width = `${n.w}px`; e.style.height = `${n.h}px`; e.innerHTML = look.html(n); world.append(e);
      const x: Live = { ...n, a: 1, el: e }; live.set(id, x); if (how === 'move') { x.from = { x: home?.x ?? n.x, y: home?.y ?? n.y, s: n.s, a: 0 }; x.to = to; x.a = 0; }
    });
    if (how === 'move' && !reduce && !document.hidden) { shift = { t0: performance.now(), ms: 620 }; if (before) { const n = p.nodes.get(hold!)!; const a = { ...cam }, dx = n.x - before.x, dy = n.y - before.y; fly = { t0: performance.now(), ms: 620, at: () => { const l = live.get(hold!)!, q = Math.hypot(dx, dy) ? { x: l.x - before.x, y: l.y - before.y } : { x: 0, y: 0 }; return { z: a.z, x: a.x + q.x, y: a.y + q.y }; } }; } }
    else { live.forEach((n, id) => { if (n.gone) { n.el?.remove(); live.delete(id); return; } if (n.to) { n.x = n.to.x; n.y = n.to.y; n.s = n.to.s; n.a = 1; n.from = n.to = undefined; } }); if (before) { const n = live.get(hold!)!; cam.x += n.x - before.x; cam.y += n.y - before.y; } }
    live.forEach(place); mapDirty = true;
    if (how === 'first' && !reduce && !document.hidden) { live.forEach((n) => { n.a = 0; place(n); }); grow = { t0: performance.now() }; }
    wake();
  }
  /** Same people, new marks (who is lit, who is chosen). */
  const redo = () => { live.forEach((n) => { n.el!.innerHTML = look.html(n); }); wake(); };

  /* ---- hands */
  const pts = new Map<number, { x: number; y: number }>(); let moved = 0, pinch = 0, trailPts: { x: number; y: number; t: number }[] = [];
  const spot = (ev: { clientX: number; clientY: number }) => { const r = el.getBoundingClientRect(); return { x: ev.clientX - r.left, y: ev.clientY - r.top }; };
  const over = (p: { x: number; y: number }) => { const wx = cam.x + (p.x - w / 2) / cam.z, wy = cam.y + (p.y - h / 2) / cam.z, m = 3 / cam.z; let hit: Live | null = null; live.forEach((n) => { if (n.t !== 'u' && n.el!.hidden && Math.abs(wx - n.x) < n.w * n.s / 2 + m && wy > n.y - m && wy < n.y + n.h * n.s + m) hit = n; }); return hit as Live | null; };
  const ui = (t: EventTarget | null) => (t as Element)?.closest?.('.rk-ctl, .rk-mini');
  el.addEventListener('pointerdown', (ev) => { if (ui(ev.target) || ev.button) return; pts.set(ev.pointerId, spot(ev)); fly = null; glide = roll = null; if (pts.size === 1) { moved = 0; trailPts = []; } if (pts.size === 2) { const [a, b] = [...pts.values()]; pinch = Math.hypot(a.x - b.x, a.y - b.y); moved = 99; } });
  addEventListener('pointermove', (ev) => {
    const was = pts.get(ev.pointerId); if (!was) return; const p = spot(ev);
    if (pts.size === 1) { moved += Math.hypot(p.x - was.x, p.y - was.y); if (moved > 5) { if (!el.classList.contains('is-drag')) { el.classList.add('is-drag'); tip.hidden = true; } walk(p.x - was.x, p.y - was.y, p); trailPts.push({ ...p, t: ev.timeStamp }); if (trailPts.length > 6) trailPts.shift(); wake(); } pts.set(ev.pointerId, p); return; }
    const o = [...pts].find(([id]) => id !== ev.pointerId)![1], d = Math.hypot(p.x - o.x, p.y - o.y); cam.x -= (p.x - was.x) / 2 / cam.z; cam.y -= (p.y - was.y) / 2 / cam.z; pts.set(ev.pointerId, p); zoom(d / (pinch || d), (p.x + o.x) / 2, (p.y + o.y) / 2); pinch = d;
  });
  const lift = (ev: PointerEvent) => {
    if (!pts.delete(ev.pointerId) || pts.size) return; el.classList.remove('is-drag');
    const a = trailPts[0], b = trailPts[trailPts.length - 1]; if (moved > 5 && a && b && b.t > a.t && ev.timeStamp - b.t < 60 && !reduce) { const cap = (v: number) => Math.max(-1.8, Math.min(1.8, v)); glide = { vx: cap((b.x - a.x) / (b.t - a.t)), vy: cap((b.y - a.y) / (b.t - a.t)), t: performance.now(), p: { x: b.x, y: b.y } }; wake(); }
  };
  addEventListener('pointerup', lift); addEventListener('pointercancel', lift);
  el.addEventListener('click', (ev) => { if (ui(ev.target)) return; if (moved > 5) { ev.stopPropagation(); ev.preventDefault(); return; } if (!(ev.target as Element).closest('button')) { const n = over(spot(ev)); if (n) view.tap(n); } }, true);
  el.addEventListener('dblclick', (ev) => { if (!(ev.target as Element).closest('button') && !ui(ev.target)) { const p = spot(ev); zoom(2, p.x, p.y, true); } });
  /* Mouse wheel: zoom to the pointer. Touchpad: two fingers walk through the tree like a drag, pinch zooms. The first event
     of a gesture says which it is (a wheel turns in steps of 120), so a swipe never flips into a zoom half way. */
  let hand: 'wheel' | 'pad' = 'wheel', lastWheel = 0;
  el.addEventListener('wheel', (ev) => {
    if (ui(ev.target)) return; ev.preventDefault(); const p = spot(ev), turn = (ev as any).wheelDeltaY as number | undefined;
    if (ev.ctrlKey && !ev.deltaMode && Math.abs(ev.deltaY) < 50) { hand = 'pad'; lastWheel = ev.timeStamp; zoom(Math.exp(-ev.deltaY * .013), p.x, p.y); return; }   // pinch: Chrome sends it as a tiny wheel with ctrl
    const steps = ev.deltaMode !== 0 || !ev.deltaX && !!turn && turn % 120 === 0; if (ev.timeStamp - lastWheel > 220) hand = steps ? 'wheel' : 'pad'; else if (!steps) hand = 'pad'; lastWheel = ev.timeStamp;
    if (hand === 'pad' && !ev.ctrlKey) { fly = roll = glide = null; const k = ev.shiftKey && !ev.deltaX; walk(k ? -ev.deltaY : -ev.deltaX, k ? 0 : -ev.deltaY, p); wake(); return; }
    fly = glide = null; const f = 1.22 ** Math.max(-20, Math.min(20, (turn || -ev.deltaY * 40) / 120)); roll = { z: Math.min(most(), Math.max(least(), (roll?.z ?? cam.z) * f)), x: p.x, y: p.y, t: performance.now() }; if (reduce) zoom(roll.z / cam.z, p.x, p.y); else wake();
  }, { passive: false });
  let was = 1; for (const t of ['gesturestart', 'gesturechange']) el.addEventListener(t, (ev: any) => { ev.preventDefault(); if (t === 'gesturestart') was = 1; else { const p = spot(ev); zoom(ev.scale / was, p.x, p.y); was = ev.scale; } });   // pinch in Safari

  el.addEventListener('pointermove', (ev) => { if (pts.size || ev.pointerType === 'touch') return; const n = ui(ev.target) || (ev.target as Element).closest('button') ? null : over(spot(ev)); el.classList.toggle('is-over', !!n); tip.hidden = !n; if (n) { const p = spot(ev); tip.textContent = look.name(n); tip.style.transform = `translate(${Math.min(p.x + 14, w - tip.offsetWidth - 8)}px,${Math.min(p.y + 16, h - 34)}px)`; } });
  el.addEventListener('pointerleave', () => { tip.hidden = true; });
  el.addEventListener('keydown', (ev) => { const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[ev.code]; if (d) { go({ ...cam, x: cam.x + d[0] * w * .3 / cam.z, y: cam.y + d[1] * h * .3 / cam.z }, 240); ev.preventDefault(); } else if (['NumpadAdd', 'Equal'].includes(ev.code)) zoom(1.5, w / 2, h / 2, true); else if (['NumpadSubtract', 'Minus'].includes(ev.code)) zoom(1 / 1.5, w / 2, h / 2, true); });
  const jump = (ev: PointerEvent) => { const r = mini.getBoundingClientRect(), f = r.width / (box.x1 - box.x0); fly = null; cam.x = box.x0 + (ev.clientX - r.left) / f; cam.y = box.y0 + (ev.clientY - r.top - 3) / f; const s = deep.at(cam.y); cam.z = readable(cam.z * s) / s; wake(); };
  mini.addEventListener('pointerdown', (ev) => { mini.setPointerCapture(ev.pointerId); jump(ev); }); mini.addEventListener('pointermove', (ev) => { if (ev.buttons) jump(ev); });

  function resize() { const nw = el.clientWidth, nh = el.clientHeight; if (!nw || !nh || nw === w && nh === h) return false; w = nw; h = nh; dpr = Math.min(3, devicePixelRatio || 1); cv.width = w * dpr; cv.height = h * dpr; mapDirty = true; wake(); return true; }
  return {
    set, redo, resize, zoom, go, seat, wake, jumpTo: (q: Cam) => { fly = null; cam = tame(q); wake(); },
    whole, lit: (): Cam | null => { const b = around([...live.values()].filter((n) => view.lit?.has(n.pid))); return b && fit(b, 90, 2.2); },
    wide: (id: string) => { const n = live.get(id); return n ? n.w * n.s * cam.z : 0; }, to: (id: string): Cam | null => { const n = live.get(id); if (!n) return null; const x = { ...n, ...n.to }; return { x: x.x, y: x.y + 60 * x.s, z: Math.max(cam.z, 190 / (n.w * x.s)) }; }, info: () => ({ cam: { ...cam }, w, h, box, n: live.size, shown: [...live.values()].filter((n) => !n.el!.hidden).length }),
  };
}
