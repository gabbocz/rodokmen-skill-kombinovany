// The third view of /strom/: one whole family tree, every generation, both sides alike. lib/tree-plan.ts says where
// people stand, tree-stage.ts moves the canvas. All three views share what else is here: the quick card of a pressed
// person, search, and what "Ukaž mi" (explore.ts) lights up.
import { esc, fold, type createFan, type FanData, type FanPerson } from '../lib/fan-core';
import { plan, type Id, type Node } from '../lib/tree-plan';
import { stage, type View } from './tree-stage';
import type { TreeData, Thread } from '../lib/tree-data';
import { personTile } from '../lib/tree-tile';
import { whoCardHtml } from '../lib/who-card';
import { whoPanel } from './who-card';
import { explorer, lineOfK } from './explore';
import type { Child, Sibling } from '../lib/tree-kin';

export type Mode = 'fan' | 'list' | 'tree';
export interface Hit { name: string; meta: string; dot: string; run: () => void }
interface Api {
  root: HTMLElement; fan: FanData; F: ReturnType<typeof createFan>; st: { k: number; mode: Mode; auto: boolean };
  go: (k: number) => void; setMode: (mode: Mode) => void; params: URLSearchParams;
  markFan: (set: Set<number> | null) => void;
}
const VIEWS = { tree: 'strom', list: 'seznam' } as const;

export function familyTree({ root, fan, F, st, go, setMode, params, markFan }: Api) {
  const data = JSON.parse(document.getElementById('tree-data')!.textContent!) as TreeData;
  const s = data.s, box = root.querySelector<HTMLElement>('.rd')!;
  const sibs = fan.kin?.sibs ?? [], kids = fan.kin?.kids ?? [];
  const sibById = new Map(sibs.map((x) => [x.id, x])), kidById = new Map(kids.map((x) => [x.id, x]));
  const sibOf = (k: number) => sibs.filter((x) => x.k === k);
  const kidsOf = (id: string) => kids.filter((c) => c.p.includes(id));
  const main = new Map(fan.also ?? []);
  const canon = (id: Id) => (typeof id === 'number' ? main.get(id) ?? id : id);
  const known = (k: number) => F.byK.has(k);
  const levels = [1, sibs.some((x) => x.k > 1) ? 2 : 0, kids.length ? 3 : 0].filter(Boolean);
  const asked = Number(params.get('okruh'));
  const state = { trace: null as Thread | null, who: null as Id | null, level: levels.includes(asked) ? asked : levels[levels.length - 1] };
  const plural = new Intl.PluralRules(fan.lang);
  const count = (key: string, n: number) => (s[`n_${key}_${plural.select(n)}`] ?? s[`n_${key}_other`]).replace('{n}', String(n));
  const fill = (str: string, vars: Record<string, string>) => str.replace(/\{(\w+)\}/g, (m, n) => vars[n] ?? m);
  const lit = (id: Id) => (state.trace ? (state.trace.ids.includes(canon(id)) ? ' is-lit' : ' is-dim') : '');
  const kindOf = (x: Sibling) => (x.half ? (x.k === 1 ? s.half_1 : s.half) : x.sex === 'F' ? (x.k === 1 ? s.sister_1 : s.sister) : x.k === 1 ? s.brother_1 : s.brother);
  const relative = (id: string) => sibById.get(id) ?? kidById.get(id);
  const nodeOf = (id: string) => { const c = kidById.get(id); return c ? `${id}@${c.p[0]}` : id; };
  const kOf = (id: string) => (sibById.get(id) ?? sibById.get(kidById.get(id)!.p[0])!).k;

  /** Where "back to me" goes: the viewer's own place, else person 1. */
  function home(): { k: number; node?: string } {
    const v = F.viewer, own = data.viewers[v];
    if (own) return { k: kOf(own), node: nodeOf(own) };
    return { k: fan.self?.[v] ?? fan.me?.[v] ?? 1 };
  }

  /* ---------------------------------------------------------------- pieces */
  function tile(k: number) {
    const p = F.byK.get(k)!;
    return personTile(data.cards, {
      id: k, card: canon(k), name: F.full(p), yrs: p.yrs, rel: F.rel(p), style: `--f:${F.fillFor(k, p.st)};--fg:${F.labelColor(k, p.st)}`,
      cls: `${F.doubtful(p.st) ? ' is-doubt' : ''}${k === st.k ? ' is-focus' : ''}${k === state.who ? ' is-open' : ''}${lit(k)}`,
    });
  }
  const shaky = (x: Sibling | Child) => x.unsure === 'prob' || x.unsure === 'mh';
  const label = (x: Sibling | Child) => `<b>${esc(x.given)}</b> <span>${esc([x.yrs, shaky(x) ? s.unsure : ''].filter(Boolean).join(', '))}</span>`;
  function html(n: Node) {
    const mark = `style="--lc:${F.markFor(n.k === 1 ? 3 : n.k)}"`, open = n.pid === state.who ? ' is-open' : '';
    if (n.t === 'a') return tile(n.k);
    if (n.t === 'u') {
      const child = F.byK.get(n.k >> 1)!, closed = n.k % 2 ? child.mu : child.fu;
      return `<span class="rk-tile is-unknown"><span class="rk-t"><span>${esc(s[`chip_${closed ? 'closed' : 'unk'}_${n.k % 2 ? 'm' : 'f'}`])}</span></span></span>`;
    }
    if (n.t === 'o') {
      const x = n.pid === 1 ? F.byK.get(1)! : sibById.get(n.id)!;
      return personTile(data.cards, { id: n.pid, card: n.pid, name: x.given, yrs: x.yrs, us: true, cls: `${open}${lit(n.pid)}` });
    }
    const x = relative(String(n.pid))!;
    return `<button type="button" class="${n.t === 's' ? 'rk-sib' : 'rk-kid'}${shaky(x) ? ' is-doubt' : ''}${open}${lit(x.id)}" data-id="${esc(x.id)}" ${mark}>${label(x)}</button>`;
  }
  const levelText = () => s[state.level === 1 ? 'level_all' : 'level_1'];

  /* ---------------------------------------------------------------- the canvas */
  const view: View = { focus: 1, lit: null, tap: (n) => { if (n.t === 'a') pick(n.k); else fly(T!.to(n.id)); } };
  let T: ReturnType<typeof stage> | null = null;
  const fly = (c: { x: number; y: number; z: number } | null) => { if (c) T!.go(c); };
  const lay = () => plan(known, sibOf, kidsOf, state.level, data.born);
  function rowName(g: number) { return g < 5 ? s[`gen_${g}`] ?? '' : fill(s.gen_up, { n: String(g - 2) }); }
  function setLit() {
    view.focus = st.k;
    view.lit = state.trace ? new Set([...state.trace.ids, ...(fan.also ?? []).filter(([, m]) => state.trace!.ids.includes(m)).map(([k]) => k)]) : null;
  }
  function draw() {
    if (st.mode !== 'tree') return;
    setLit();
    if (T) { const lv = box.querySelector('[data-level]'); if (lv) lv.textContent = levelText(); box.classList.toggle('is-tracing', !!state.trace); room(); paintMe(); T.redo(); return; }
    box.innerHTML = `<div class="rk-stage" tabindex="0" role="group" aria-label="${esc(s.canvas)}"><canvas class="rk-cv" aria-hidden="true"></canvas><div class="rk-world"></div><div class="rk-tip" hidden></div><p class="rk-hint">${esc(s.hint)}</p><canvas class="rk-mini" aria-hidden="true"></canvas><div class="rk-ctl">${levels.length > 1 ? `<button type="button" data-level>${esc(levelText())}</button>` : ''}<button type="button" data-cam="in" aria-label="${esc(s.zoom_in)}">+</button><button type="button" data-cam="out" aria-label="${esc(s.zoom_out)}">−</button><button type="button" data-cam="all">${esc(s.whole)}</button><button type="button" data-cam="me"></button></div></div>`;
    box.classList.toggle('is-tracing', !!state.trace); paintMe(); room();
    T = stage(box.querySelector<HTMLElement>('.rk-stage')!, {
      fill: (n) => {
        if (n.t === 'a') return F.fillFor(n.k, F.byK.get(n.k)!.st);
        if (n.t === 'o') return 'var(--ink-3)';
        return `color-mix(in oklab, ${F.markFor(n.k === 1 ? 3 : n.k)} ${n.t === 's' ? 42 : 24}%, var(--paper))`;
      },
      mark: (k) => F.markFor(k), html, labels: fan.lines, row: rowName,
      // Dashed = a guess or somebody else's tree. What the family itself says is drawn whole; the card names the source.
      unsure: (id) => { const x = typeof id === 'number' ? null : relative(id); return typeof id === 'number' ? id > 1 && known(id) && F.doubtful(F.byK.get(id)!.st) : !!x && shaky(x); },
      name: (n) => {
        if (n.t === 'a' || n.pid === 1) { const p = F.byK.get(n.t === 'a' ? n.k : 1)!; return [F.full(p), p.yrs, F.rel(p)].filter(Boolean).join(' · '); }
        const x = relative(String(n.pid))!; return [x.name, x.yrs].filter(Boolean).join(' · ');
      },
    }, view);
    T.resize(); T.set(lay(), 'first');
    T.jumpTo(T.whole());
    const me = home();
    fly(state.trace ? T.lit() : st.auto ? (box.clientWidth < 700 ? T.whole() : T.seat(me.k, me.node)) : T.seat(st.k));   // a phone cannot hold two parents side by side: it opens on the whole tree
  }
  const paintMe = () => { const b = box.querySelector('[data-cam="me"]'); if (b) b.textContent = F.viewer === 'nobody' ? s.start : s.me; };
  /** The canvas takes the rest of the window. */
  function room() {
    const el = box.querySelector<HTMLElement>('.rk-stage'); if (!el) return;
    const tab = matchMedia('(max-width: 767.98px)').matches ? 60 : 0;
    el.style.height = `${Math.max(420, innerHeight - (el.getBoundingClientRect().top + scrollY) - tab)}px`;
    T?.resize();
  }
  /** Too small to read: go closer. Readable: open the card. Either way the person is then chosen in the fan and list too. */
  function pick(k: number) {
    lastK = k;
    const far = T!.wide(k === 1 ? 'a1' : `a${k}`) < 112;
    go(k); if (far) close(); else open(k); draw(); url(); if (far) fly(T!.seat(k));
  }
  function setLevel(n: number) { state.level = n; if (!T || st.mode !== 'tree') return; draw(); T.set(lay(), 'move', `a${st.k}`); url(); }

  /* ---------------------------------------------------------------- one press: a person's quick card */
  /** The fan steps aside for the card once and stays there while people are pressed; it comes back when the card closes. */
  function aside() {
    const at = root.querySelector<HTMLElement>('.tr-stage')!, fanW = at.querySelector('svg')!.clientWidth, mid = at.getBoundingClientRect().left - moved + at.clientWidth / 2;
    moved = panel.shown && st.mode === 'fan' && innerWidth >= 768 ? -Math.max(0, Math.min(mid + fanW / 2 - (innerWidth - panel.el.offsetWidth - 32), mid - fanW / 2 - 8)) : 0;
    at.style.translate = moved ? `${Math.round(moved)}px` : '';
  }
  let moved = 0;
  const panel = whoPanel(s.about, () => { setTimeout(() => { if (!panel.shown) aside(); }); state.who = null; box.querySelectorAll('.is-open').forEach((e) => e.classList.remove('is-open')); mark(); });
  const parentsLine = (c: Child) => c.p.map((id) => sibById.get(id)!).map((x) => `${x.sex === 'F' ? s.mother : s.father} ${x.name}`).join(', ');
  function open(id: Id, from: Element | null = box.querySelector(`[data-id="${CSS.escape(String(id))}"]`), keyboard = false) {
    const x = typeof id === 'string' ? relative(id)! : null, p = x ? null : F.byK.get(id as number)!, card = data.cards[canon(id)];
    const sib = x && sibById.get(x.id), child = x && kidById.get(x.id);
    const doubt = x ? (x.unsure ? s[`kin_${x.unsure}`] : '') : (id as number) > 1 && p!.st !== 'doc' ? s[`link_${p!.st}`] : '';
    const k = id as number, more = p && k > 1 && (known(2 * k) || known(2 * k + 1));
    const acts = st.mode === 'tree' ? '' : more && k !== st.k ? `<button type="button" class="btn ghost" data-root="${k}">${esc(s[`root_${p!.sex === 'F' ? 'f' : 'm'}`])}</button>` : x ? `<button type="button" class="btn ghost" data-in-tree="${esc(x.id)}">${esc(s.in_tree)}</button>` : '';
    panel.close();
    panel.open(whoCardHtml(x ? { ...card, h: x.url } : card, { close: s.close, open: s.open }, {
      rel: p ? F.rel(p) : sib ? kindOf(sib) : child ? parentsLine(child) : '', acts, foot: doubt ? `<p class="wc-doubt">${esc(doubt)}</p>` : '',
    }), from, { keyboard, preview: x ? x.url : card.h });
    state.who = id;
    if (!moved) aside();
    if (st.mode === 'tree' && T && from?.closest('.rk-stage') && from.getBoundingClientRect().right > panel.el.getBoundingClientRect().left && innerWidth >= 768) fly(T.to(nodeOf(id)));
    box.querySelectorAll(`[data-id="${CSS.escape(String(id))}"]`).forEach((e) => e.classList.add('is-open'));
  }
  const close = (focus = false) => panel.close(focus);
  panel.el.addEventListener('click', (ev) => {
    const at = (css: string) => (ev.target as Element).closest<HTMLElement>(css);
    const up = at('[data-root]'); if (up) { close(); if (st.mode === 'list') setMode('fan'); go(Number(up.dataset.root)); return; }
    const rel = at('[data-in-tree]'); if (rel) { close(); openRelative(rel.dataset.inTree!); }
  });

  /* ---------------------------------------------------------------- the fan and the list */
  function decorate() {
    list(); mark();
  }
  function mark() {
    if (st.mode !== 'fan') return;
    const on = new Set((state.trace?.ids ?? []).filter((x): x is number => typeof x === 'number'));
    markFan(state.trace ? on : null);
    const small = root.querySelector('.ld-fan svg');
    small?.classList.toggle('is-tracing', !!state.trace);
    root.querySelectorAll<HTMLElement>('.ld-card').forEach((e) => e.classList.toggle('is-hit', on.has(canon(Number(e.dataset.k)) as number)));
    small?.querySelectorAll<SVGElement>('.cseg').forEach((e) => e.classList.toggle('on', on.has(Number(e.dataset.k))));
  }
  function list() {
    if (st.mode !== 'list') return;
    root.querySelectorAll('.tr-list').forEach((l) => l.classList.toggle('is-asked', !!state.trace));
    root.querySelectorAll<HTMLElement>('.tr-list [data-sib]').forEach((b) => b.classList.toggle('is-hit', !!state.trace?.ids.includes(b.dataset.sib!)));
    root.querySelectorAll<HTMLDetailsElement>('.tr-sibs').forEach((d) => { d.open = !!state.trace && !!d.querySelector('.is-hit'); });
    root.querySelectorAll<HTMLElement>('.tr-list li[data-k]').forEach((li) => {
      const hit = !!state.trace && (state.trace.ids.includes(canon(Number(li.dataset.k))) || !!li.querySelector('.is-hit'));
      li.classList.toggle('is-off', !!state.trace && !hit);
    });
  }

  /* ---------------------------------------------------------------- one state, one address */
  function url() {
    const u = new URL(location.href), q = u.searchParams, set = (n: string, v: string | null) => (v ? q.set(n, v) : q.delete(n));
    set('pohled', st.mode === 'fan' ? null : VIEWS[st.mode]); set('stopa', state.trace?.id ?? null); set('ukaz', null);
    set('okruh', st.mode === 'tree' && state.level !== levels[levels.length - 1] ? String(state.level) : null);
    history.replaceState(history.state, '', u.pathname + (q.size ? `?${q}` : '') + u.hash);
  }
  let last: Mode = 'fan', lastK = st.k;
  function onMode() {
    if (st.mode === last) return;
    last = st.mode; close(); decorate(); ask.paint();
    if (st.mode === 'tree') {
      const had = !!T; draw();
      if (had) { fly(state.trace ? T!.lit() : T!.seat(st.k)); }
    }
    url();
  }
  function onFrame() {
    if (st.k !== lastK) { lastK = st.k; close(); if (st.mode === 'tree' && T) { draw(); fly(T.seat(st.k)); } }
    decorate(); url();
  }
  function trace(t: Thread | null) {
    state.trace = t;
    if (t) {
      const need = t.ids.some((x) => kidById.has(String(x))) ? 3 : t.ids.some((x) => typeof x === 'string') ? 2 : 1;
      if (state.level < need) setLevel(need);
      if (st.mode === 'fan' && st.k !== 1) { go(1); return; }   // the whole fan, or half of them would be missing
    }
    if (st.mode === 'tree') { draw(); if (t) fly(T!.lit()); } else decorate();
    url();
  }
  /** Whose side of the visitor's own family: the father's, the mother's, or neither. */
  function sideOf(k: number): 'f' | 'm' | '' {
    const me = home().k;
    while (k > 2 * me + 1) k >>= 1;
    return k === 2 * me ? 'f' : k === 2 * me + 1 ? 'm' : '';
  }
  const lineAt = (id: Id) => lineOfK(typeof id === 'number' ? id : kOf(id));
  const ask = explorer({
    box: root.querySelector<HTMLElement>('.xp')!, data, fan, onTrace: trace,
    inFan: (ids) => (st.mode === 'fan' ? ids.filter((id) => root.querySelector(`${matchMedia('(max-width: 767.98px)').matches ? '.ld-fan .cseg' : '.tr-fan .seg'}[data-k="${id}"]`)).length : st.mode === 'list' ? ids.filter((id) => typeof id === 'number' || sibById.has(String(id))).length : ids.length), onWhole: () => setMode('tree'),
    onSide(open) {   // the card stands beside the picture, never on it
      if (root.classList.contains('has-side') === open) return;
      root.classList.toggle('has-side', open);
      if (st.mode === 'tree' && T) { room(); if (open && state.trace) fly(T.lit()); }   // closing must not undo the press that closed it (Zpět ke mně)
    },
    onOpen: (id, from, keyboard) => open(id, from, keyboard),
    person(id) {
      const x = typeof id === 'string' ? relative(id)! : null, p = x ? null : F.byK.get(id as number)!;
      const year = (y: string) => Number(y.match(/\d{4}/)?.[0] ?? 9999), sib = x && sibById.get(x.id);
      const rel = p ? F.rel(p) : sib ? kindOf(sib) : '';
      return { rel, sex: (x ?? p!).sex, side: sideOf(typeof id === 'number' ? id : kOf(id)), name: x ? x.name : F.full(p!), yrs: x ? x.yrs : p!.yrs, born: x?.born ?? year(x ? x.yrs : p!.yrs), line: lineAt(id),
        parents: x ? (sib ? [2 * sib.k, 2 * sib.k + 1] : (x as Child).p) : [2 * (id as number), 2 * (id as number) + 1] };
    },
  });
  function openRelative(id: string) {
    const k = kOf(id), need = kidById.has(id) ? 3 : k === 1 ? state.level : 2;
    if (st.k !== k) { lastK = k; go(k); }
    if (state.level < need) state.level = need;
    if (st.mode !== 'tree') setMode('tree'); else { draw(); T!.set(lay(), 'still'); url(); }
    setTimeout(() => { fly(T!.to(nodeOf(id))); open(id); draw(); }, 60);
  }
  root.addEventListener('click', (ev) => {
    const q = (sel: string) => (ev.target as Element).closest<HTMLElement>(sel);
    const sb = q('[data-sib]'); if (sb) { openRelative(sb.dataset.sib!); return; }
    if (q('[data-level]')) { setLevel(state.level === 1 ? levels[levels.length - 1] : 1); return; }
    const cm = q('[data-cam]');
    if (cm) {
      const c = cm.dataset.cam;
      if (c === 'in' || c === 'out') { T!.zoom(c === 'in' ? 1.6 : 1 / 1.6, undefined, undefined, true); return; }
      close();
      if (c === 'all') { setTimeout(() => fly(T!.whole())); return; }   // once an open list has closed and given its room back
      const me = home(); if (st.k !== me.k) { lastK = me.k; go(me.k); draw(); } url(); setTimeout(() => fly(T!.seat(me.k, me.node)));
      return;
    }
    const hit = q('.rd button[data-id]');
    if (hit) {
      const raw = hit.dataset.id!, id = /^\d+$/.test(raw) ? Number(raw) : raw;
      if (state.who === id) close(); else if (typeof id === 'number') pick(id); else open(id);
    }
  });
  addEventListener('resize', () => { if (st.mode === 'tree') room(); });

  /* ---------------------------------------------------------------- the one search also finds relatives and threads */
  function search(query: string): Hit[] {
    const toks = fold(query.trim()).split(/\s+/).filter(Boolean); if (!toks.length) return [];
    const has = (text: string) => toks.every((x) => fold(text).includes(x));
    const th = data.threads.filter((t) => fold(t.label).split(' ').some((x) => x.startsWith(toks[0])) && has(t.label))
      .sort((a, b) => Number(!!a.name) - Number(!!b.name) || b.ids.length - a.ids.length).slice(0, 1)
      .map((t) => ({ name: t.name ? fill(s.all_named, { name: t.label }) : t.label, meta: count('people', t.ids.length), dot: 'var(--accent)', run: () => ask.set(t.id) }));
    const line = (k: number) => fan.lines.find((l) => l.k === (genOf(k) >= 3 ? k >> (genOf(k) - 3) : 0))?.name;
    const found = [...sibs, ...kids].filter((x) => has(`${x.name} ${x.yrs}`)).slice(0, 5).map((x) => {
      const sib = sibById.get(x.id), k = kOf(x.id);
      return {
        name: x.name, meta: [x.yrs, sib ? kindOf(sib) : parentsLine(x as Child), sib ? line(k) : ''].filter(Boolean).join(' · '),
        dot: `color-mix(in oklab, ${F.markFor(k === 1 ? 3 : k)} ${sib ? 40 : 22}%, var(--paper))`, run: () => openRelative(x.id),
      };
    });
    return [...th, ...found];
  }

  function onViewer() { if (st.mode !== 'tree' || !T) return; draw(); const me = home(); if (st.auto) fly(T.seat(me.k, me.node)); }

  return {
    onMode, onFrame, onViewer, search, open, close, start: () => { const id = params.get('stopa'); if (id) ask.set(id); else ask.show(params.get('ukaz')); }, jump: (p: FanPerson) => { lastK = p.k; go(p.k); draw(); url(); fly(T!.seat(p.k)); },
  };
}
