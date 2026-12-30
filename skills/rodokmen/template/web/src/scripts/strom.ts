// Strom island: takes over the build-time fan and ladder (src/views/StromView.astro) and adds re-rooting with the
// animated (a0, a1, r0, r1) transition, hover path dimming, search, the
// keyboard model, Seznam mode, ?osoba= history, and on phones the ladder with a FLIP re-root and the compass.
// Geometry, labels and markup come from src/lib/fan-core.ts, the same code the build ran.
// Motion: durations and curves read from the CSS tokens).
import { whenShown } from './shown';
import { bezier, createFan, type FanData, type FanPerson, type Frame, type Geo, type Item } from '../lib/fan-core';
import './person';          // the record drawer
import { familyTree, type Hit, type Mode } from './tree';

const root = document.getElementById('strom')!;
const data = JSON.parse(document.getElementById('fan-data')!.textContent!) as FanData;
const F = createFan(data);
const S = F.s;
const html = document.documentElement;
F.setViewer(html.dataset.viewer);

/* ---------------------------------------------------------------- motion tokens */
const cubicInOut = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2);
function timing() {
  const cs = getComputedStyle(html);
  const get = (n: string, d: string) => cs.getPropertyValue(n).trim() || d;
  const ms = (v: string) => { const n = parseFloat(v); return /ms$/.test(v) ? n : /s$/.test(v) ? n * 1000 : n; };
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const t = {
    move: ms(get('--dur-chart', '650ms')), enter: ms(get('--dur-chart-enter', '480ms')),
    cMove: get('--ease-move', 'cubic-bezier(.65, 0, .35, 1)'), cEnter: get('--ease-enter', 'cubic-bezier(.16, 1, .3, 1)'),
    travel: parseFloat(get('--travel-m', '12px')) || 0, reduce,
  };
  if (reduce) Object.assign(t, { move: 0, enter: 120, travel: 0 });
  return { ...t, eMove: bezier(t.cMove, cubicInOut) };
}

/* ---------------------------------------------------------------- shared state, URL and history */
const kOfSlug = (slug: string | null) => (slug && F.bySlug.get(slug)?.k) || 1;
// Without ?osoba= the tree opens where the viewer's own line starts (a parent on herself, an aunt on her sister).
const homeK = () => data.me?.[html.dataset.viewer ?? ''] ?? 1;
const asked = new URLSearchParams(location.search).get('osoba');
// A repeated ancestor has one address for both places; the entry's state remembers which one was open (reload, Back).
const kept = history.state?.ftK as number | undefined;
const params = new URLSearchParams(location.search);    // replaceState below drops the view's own
const askedK = kept && F.byK.get(kept)?.slug === asked ? kept : kOfSlug(asked);
const st = { k: asked ? askedK : homeK(), hist: [] as number[], mode: 'fan' as Mode, unk: false, auto: !asked };
const urlOf = (k: number) => F.treeUrl(F.byK.get(k) ?? null);
history.replaceState({ ...(history.state ?? {}), ftK: st.k }, '', urlOf(st.k) + location.hash);

interface View { paint(): void; pick(p: FanPerson): void; mark?(set: Set<number> | null): void; show(k: number, how: 'init' | 'none' | 'move', o?: { after?: () => void; fromEl?: Element | null; dir?: string }): void; refresh(): void }
let active: View;

/** Re-root on a person: history entry, then the visible view animates. */
function go(k: number, o: { after?: () => void; fromEl?: Element | null; dir?: string } = {}) {
  if (!F.byK.has(k) || k === st.k) { o.after?.(); return; }
  st.hist.push(st.k);
  st.k = k;
  history.pushState({ ftK: k }, '', urlOf(k));
  active.show(k, 'move', o);
}
let afterPop: (() => void) | null = null;
function back(after?: () => void) {
  if (!st.hist.length) return;
  afterPop = after ?? null;
  history.back();
}
window.addEventListener('popstate', (e) => {
  const k = (e.state && e.state.ftK) || kOfSlug(new URLSearchParams(location.search).get('osoba'));
  if (k === st.k) return;
  if (st.hist[st.hist.length - 1] === k) st.hist.pop(); else st.hist.push(st.k);
  st.k = k;
  const after = afterPop; afterPop = null;
  active.show(k, 'move', { after: after ?? undefined, dir: 'present' });
});

/* ---------------------------------------------------------------- search combobox (fan and ladder) */
let uid = 0;
function searchBox() {
  const id = `tr-s${++uid}`;
  const wrap = document.createElement('div');
  wrap.className = 'tr-search';
  wrap.innerHTML = `<button type="button" class="tr-find" aria-label="${S.search_label}"></button><label class="tr-sr" for="${id}i"></label><input id="${id}i" type="search" role="combobox" aria-autocomplete="list"
    aria-expanded="false" aria-controls="${id}l" autocomplete="off" spellcheck="false"><ul id="${id}l" role="listbox" class="tr-results" hidden></ul>`;
  const input = wrap.querySelector('input')!, list = wrap.querySelector('ul')!;
  wrap.querySelector('label')!.textContent = S.search_label;
  input.placeholder = S.search;
  let hits: (FanPerson | Hit)[] = [], act = -1;
  const close = () => { list.hidden = true; input.setAttribute('aria-expanded', 'false'); input.removeAttribute('aria-activedescendant'); act = -1; };
  const paint = () => {
    list.innerHTML = hits.length
      ? hits.map((p, i) => `<li role="option" id="${id}o${i}" data-i="${i}" aria-selected="${i === act}">
          <span class="tr-res-dot" style="background:${'run' in p ? p.dot : F.lineColour(p)}" aria-hidden="true"></span>
          <span class="tr-res-name"></span><span class="tr-res-meta"></span></li>`).join('')
      : `<li class="tr-res-none" role="option" aria-disabled="true"></li>`;
    if (hits.length) list.querySelectorAll('li').forEach((li, i) => {
      const p = hits[i];
      li.querySelector('.tr-res-name')!.textContent = 'run' in p ? p.name : F.full(p);
      li.querySelector('.tr-res-meta')!.textContent = 'run' in p ? p.meta : [p.yrs, F.rel(p)].filter(Boolean).join(' · ');
    });
    else list.firstElementChild!.textContent = S.no_hit;
    list.hidden = false;
    input.setAttribute('aria-expanded', 'true');
    if (act >= 0) input.setAttribute('aria-activedescendant', `${id}o${act}`); else input.removeAttribute('aria-activedescendant');
  };
  const pick = (i: number) => { const p = hits[i]; if (!p) return; input.value = ''; close(); if ('run' in p) p.run(); else if (st.mode === 'tree') tree.jump(p); else { if (st.mode === 'list') setMode('fan'); active.pick(p); } };
  input.addEventListener('input', () => {
    if (!input.value.trim()) { close(); return; }
    hits = [...tree.search(input.value), ...F.search(input.value)].slice(0, 9);
    act = hits.length ? 0 : -1;
    paint();
  });
  input.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowDown' && hits.length) { e.preventDefault(); act = (act + 1) % hits.length; paint(); }
    else if (e.key === 'ArrowUp' && hits.length) { e.preventDefault(); act = (act - 1 + hits.length) % hits.length; paint(); }
    else if (e.key === 'Enter') { e.preventDefault(); if (!list.hidden) pick(Math.max(0, act)); }
    else if (e.key === 'Escape') { e.stopPropagation(); if (!list.hidden) close(); else input.value = ''; }
  });
  input.addEventListener('blur', () => setTimeout(() => { close(); wrap.classList.remove('is-open'); }, 160));
  list.addEventListener('mousedown', (e) => {
    const li = (e.target as Element).closest<HTMLElement>('li[data-i]');
    if (li) { e.preventDefault(); pick(Number(li.dataset.i)); }
  });
  return wrap;
}

/* =====================================================================================================
   DESKTOP: half fan that re-roots on focus
   ===================================================================================================== */
type SegNode = SVGElement & { __geo: Geo; __op: number; __item: Item; __exit?: boolean };
const SVGNS = 'http://www.w3.org/2000/svg';
const lerp = (a: Geo, b: Geo, t: number): Geo => ({ a0: a.a0 + (b.a0 - a.a0) * t, a1: a.a1 + (b.a1 - a.a1) * t, r0: a.r0 + (b.r0 - a.r0) * t, r1: a.r1 + (b.r1 - a.r1) * t });

function fanView(): View {
  const sec = root.querySelector<HTMLElement>('.tr')!;
  const stage = sec.querySelector<HTMLElement>('.tr-stage')!;
  const svg = stage.querySelector<SVGSVGElement>('svg.tr-fan')!;
  const gSegs = svg.querySelector('.segs')!, gLabels = svg.querySelector('.labels')!, gOver = svg.querySelector('.overlay')!;
  const hubEl = stage.querySelector<HTMLAnchorElement>('.tr-hub')!;
  const tip = stage.querySelector<HTMLElement>('.tr-tip')!;
  const cardEl = sec.querySelector<HTMLElement>('.tr-card')!;
  const stemSlot = cardEl.querySelector<HTMLElement>('.tr-stemslot')!;
  const cardIn = cardEl.querySelector<HTMLElement>('.tr-card-in')!;
  const listEl = sec.querySelector<HTMLElement>('.tr-list')!;
  const live = sec.querySelector<HTMLElement>('#tr-live')!;

  let R = 580, frame: Frame = F.makeFrame(1, 580), run = 0, kbK = 1, marked: Set<number> | null = null, seq = 1;
  let raf = 0, settle = 0;
  const nodes = new Map<string, SegNode>();

  // Adopt the build-time segments: same keys, same geometry.
  {
    const items = new Map(F.itemsFor(frame).map((it) => [it.key, it]));
    gSegs.querySelectorAll<SVGElement>('.seg').forEach((el) => {
      const n = el as SegNode, it = items.get(`k${el.dataset.k}`);
      if (!it) { el.remove(); return; }
      n.__item = it; n.__geo = F.geoIn(frame, it.k); n.__op = 1;
      nodes.set(it.key, n);
    });
  }

  function sizeUp() {
    const W = stage.clientWidth || 1000, widest = Math.min(W / 2 - 44, 600);
    R = Math.round(Math.max(260, Math.min(widest, window.innerHeight - (stage.getBoundingClientRect().top + scrollY) - 44)));
    // a low window scrolls a little rather than lose a generation
    const every = F.makeFrame(1, R, true).D;
    for (let r = R; r <= Math.min(widest, R + 180); r += 10) if (F.makeFrame(1, r).D === every) { R = r; break; }
    const w = 2 * (R + 44), h = R + 42, cy = R + 36;
    svg.setAttribute('width', String(w));
    svg.setAttribute('height', String(h));
    svg.setAttribute('viewBox', `${-w / 2} ${-cy} ${w} ${h}`);
  }
  function draw(n: SegNode, g: Geo) {
    n.__geo = g;
    const d = F.fillPath(g);
    for (const c of Array.from(n.children)) {
      const cls = c.getAttribute('class');
      c.setAttribute('d', cls === 'band' ? F.bandPath(g) : cls === 'cap' ? F.capPath(g) : d);
    }
  }
  const setOp = (n: SegNode, op: number) => { n.__op = op; n.style.opacity = op >= 1 ? '' : String(op); };
  function makeNode(it: Item, g: Geo) {
    const tmp = document.createElementNS(SVGNS, 'g');
    tmp.innerHTML = F.segMarkup(it, g, frame.k);
    const n = tmp.firstElementChild as SegNode;
    n.__item = it; n.__geo = g; n.__op = 1;
    return n;
  }
  function restyle(n: SegNode) {
    const it = n.__item;
    n.classList.toggle('is-hub', it.rel === 0);
    if (it.kind === 'known') {
      n.setAttribute('aria-label', F.aria(it.p));
      n.setAttribute('tabindex', it.k === kbK ? '0' : '-1');
    }
  }

  /** Main update: plain redraw, or the re-root transition (segments tween, labels fade out and back). */
  function update(newK: number, how: 'init' | 'none' | 'move', after?: () => void) {
    const T = timing();
    const old = frame;
    frame = F.makeFrame(newK, R, true);
    const myRun = ++run;
    clearMarks(); hoverOff(); gOver.querySelectorAll('.ring-focus').forEach((el) => el.remove());   // the ring belongs to the old layout
    const animate = how === 'move' && T.move > 0;
    const want = new Set<string>();
    for (const it of F.itemsFor(frame)) {
      want.add(it.key);
      let n = nodes.get(it.key);
      if (!n) {
        n = makeNode(it, animate ? F.geoIn(old, it.k) : F.geoIn(frame, it.k));
        if (animate) setOp(n, 0);
        gSegs.append(n);
        nodes.set(it.key, n);
      }
      n.__item = it; n.__exit = false;
    }
    for (const [key, n] of nodes) if (!want.has(key)) n.__exit = true;
    kbK = frame.k;
    nodes.forEach(restyle);
    cancelAnimationFrame(raf); clearTimeout(settle);
    const finishNodes = () => {
      for (const [key, n] of nodes) {
        if (n.__exit) { n.remove(); nodes.delete(key); continue; }
        draw(n, F.geoIn(frame, n.__item.k)); setOp(n, 1);
      }
    };
    if (animate) {
      const entries = [...nodes.values()].map((n) => ({ n, from: { ...n.__geo }, to: F.geoIn(frame, n.__item.k), o0: n.__op, o1: n.__exit ? 0 : 1 }));
      gLabels.classList.add('is-out');
      hubEl.classList.add('is-fading');
      const t0 = performance.now();
      let done = false;
      const finish = () => {
        if (done || myRun !== run) return;
        done = true;
        cancelAnimationFrame(raf);
        finishNodes();
        renderLabels(true); paintHub(); hubEl.classList.remove('is-fading');
        after?.();
      };
      const step = (now: number) => {
        if (myRun !== run) return;
        const t = Math.min(1, (now - t0) / T.move), e = T.eMove(t);
        for (const x of entries) { draw(x.n, lerp(x.from, x.to, e)); setOp(x.n, x.o0 + (x.o1 - x.o0) * e); }
        if (t < 1) raf = requestAnimationFrame(step); else finish();
      };
      raf = requestAnimationFrame(step);
      settle = window.setTimeout(finish, T.move + 120);   // rAF sleeps in background tabs; the state must settle
    } else {
      finishNodes();
      if (how === 'move') svg.animate([{ opacity: 0.2 }, { opacity: 1 }], { duration: T.enter });   // reduced motion: fade only
      renderLabels(false); paintHub(); hubEl.classList.remove('is-fading');
      after?.();
    }
    paintCard(); paintBar(); paintList(); announce(how); tree?.onFrame();
  }

  function renderLabels(animate: boolean) {
    gLabels.classList.remove('is-out');
    gLabels.innerHTML = F.labelsMarkup(frame, seq++);
    if (animate) gLabels.querySelectorAll('.lab, .rim').forEach((el) => el.classList.add('is-in'));
    if (marked) applyOn(marked);
  }
  function paintHub() {
    const h = F.hub(frame);
    hubEl.style.top = `${R + 36}px`;
    hubEl.style.width = `${Math.round(frame.hub * 1.85)}px`;
    hubEl.style.maxHeight = `${Math.round(Math.max(frame.hub * 0.95, 62))}px`;
    hubEl.style.setProperty('--hub-fg', h.fg);
    hubEl.classList.toggle('is-root', frame.k === 1);
    hubEl.classList.toggle('is-small', h.small);
    hubEl.innerHTML = h.html;
    if (h.href) { hubEl.href = h.href; hubEl.dataset.dir = 'past'; } else hubEl.removeAttribute('href');
  }
  function paintCard() {
    stemSlot.innerHTML = F.stemMarkup(frame.k, 'tr-stem');
    cardIn.innerHTML = frame.k === 1 ? F.rootCard() : '';
  }
  function paintList() { if (st.mode === 'list') listEl.innerHTML = F.listMarkup(frame.k, { unk: st.unk, goto: true }); }
  function announce(how: string) {
    if (how === 'init' && frame.k === 1) return;
    const p = F.byK.get(frame.k)!;
    live.textContent = frame.k === 1 ? S.us : F.fill(S.now, { name: [F.full(p), p.yrs, F.rel(p)].filter(Boolean).join(', ') });
  }

  /* hover, tooltip, path marks */
  function chainOf(it: { k: number; kind: string }) {
    const set = new Set([it.k]);
    let x = it.kind === 'known' ? it.k : it.k >> 1;
    while (x >= frame.k) { set.add(x); if (x === frame.k) break; x >>= 1; }
    return set;
  }
  function applyOn(set: Set<number>) {
    svg.classList.add('hovering');
    svg.querySelectorAll<SVGElement>('.seg, .lab').forEach((el) => el.classList.toggle('on', set.has(Number(el.dataset.k))));
  }
  function hoverOn(n: SegNode, e?: PointerEvent) {
    const it = n.__item;
    applyOn(chainOf(it));
    tip.replaceChildren();
    const line = (txt: string, tag: 'b' | 'span') => { const el = document.createElement(tag); el.textContent = txt; tip.append(el, document.createElement('br')); };
    if (it.kind === 'known') {
      document.dispatchEvent(new CustomEvent('rodokmen:person-hover', { detail: { slug: it.p.slug } }));
      if (it.k === 1) { line(S.us, 'b'); line(S.us_life, 'span'); }
      else {
        line(F.full(it.p), 'b');
        const meta = [it.p.yrs, F.rel(it.p)].filter(Boolean).join(' · ');
        if (meta) line(meta, 'span');
        if (it.p.st !== 'doc') line(S[`st_${it.p.st}`], 'span');
      }
    } else line(F.slotText(it), 'b');
    tip.lastElementChild?.remove();
    tip.hidden = false;
    if (e) moveTip(e);
    else {
      const g = F.geoIn(frame, it.k), rm = (g.r0 + g.r1) / 2, a = (g.a0 + g.a1) / 2;
      const box = svg.getBoundingClientRect(), sb = stage.getBoundingClientRect();
      placeTip(box.left - sb.left + box.width / 2 + rm * Math.sin(a), box.top - sb.top + (R + 36) - rm * Math.cos(a));
    }
  }
  function moveTip(e: PointerEvent) { const r = stage.getBoundingClientRect(); placeTip(e.clientX - r.left, e.clientY - r.top); }
  function placeTip(x: number, y: number) {
    const w = tip.offsetWidth || 220;
    tip.style.left = `${Math.min(Math.max(8, x + 16), stage.clientWidth - w - 8)}px`;
    tip.style.top = `${y + 18}px`;
  }
  function hoverOff() {
    if (marked) applyOn(marked);
    else { svg.classList.remove('hovering'); svg.querySelectorAll('.on').forEach((el) => el.classList.remove('on')); }
    tip.hidden = true;
  }
  function clearMarks() { marked = null; gOver.querySelectorAll('.pathmark').forEach((el) => el.remove()); svg.classList.remove('hovering'); }
  function markPath(k: number) {
    marked = chainOf({ k, kind: 'known' });
    gOver.querySelectorAll('.pathmark').forEach((el) => el.remove());
    for (const x of marked) {
      if (!nodes.has(`k${x}`)) continue;
      const p = document.createElementNS(SVGNS, 'path');
      p.setAttribute('class', `pathmark${x === k ? ' pulse' : ''}`);
      p.setAttribute('d', F.fillPath(F.geoIn(frame, x)));
      gOver.append(p);
    }
    applyOn(marked);
    kbTo(k, false);
  }
  function ringOn(n: SegNode) {
    gOver.querySelectorAll('.ring-focus').forEach((el) => el.remove());
    const p = document.createElementNS(SVGNS, 'path');
    p.setAttribute('class', 'ring-focus');
    p.setAttribute('d', F.fillPath(F.geoIn(frame, n.__item.k)));
    gOver.append(p);
  }

  /* navigation inside the fan */
  const segOf = (k: number) => nodes.get(`k${k}`) ?? null;
  const known = (k: number) => segOf(k)?.__item.kind === 'known' && !segOf(k)!.__exit;
  function kbTo(k: number, focus = true) {
    const n = segOf(k);
    if (!n || !known(k)) return;
    nodes.forEach((x) => { if (x.__item.kind === 'known') x.setAttribute('tabindex', '-1'); });
    n.setAttribute('tabindex', '0');
    kbK = k;
    if (focus) (n as unknown as HTMLElement).focus({ preventScroll: true });
  }
  /** One press: the path to us lights up and the person's quick card opens; a second press opens their page. */
  function look(k: number, keyboard = false) { markPath(k); tree.open(k, segOf(k), keyboard); }
  function pick(p: FanPerson) {
    const k = p.k, f = frame.k, dd = (31 - Math.clz32(k)) - (31 - Math.clz32(f));
    if (k === f || (dd >= 1 && dd <= Math.min(3, frame.D) && (k >> dd) === f)) { look(k); return; }
    const target = k >= 4 ? k >> 2 : 1;                       // land them in ring 2, fully labelled
    if (target === f) { look(k); return; }
    go(target, { after: () => look(k) });
  }
  const openPage = (k: number) => { const p = F.byK.get(k); if (p && k !== 1) location.href = F.personUrl(p); };

  svg.addEventListener('click', (e) => {
    const a = (e.target as Element).closest<SVGElement>('a.seg');
    if (!a) return;
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;    // new tab: let the link work
    const k = Number(a.dataset.k);
    e.preventDefault();
    if (k > 1) look(k, !e.detail);
  });
  svg.addEventListener('dblclick', (e) => { const a = (e.target as Element).closest<SVGElement>('a.seg'); if (a) openPage(Number(a.dataset.k)); });
  hubEl.addEventListener('click', (e) => { if (e.ctrlKey || e.metaKey || frame.k === 1) return; e.preventDefault(); look(frame.k); });
  svg.addEventListener('pointerover', (e) => {
    const n = (e.target as Element).closest<SVGElement>('.seg') as SegNode | null;
    if (n && !n.__exit) hoverOn(n, e as PointerEvent);
  });
  svg.addEventListener('pointermove', (e) => { if (!tip.hidden) moveTip(e); });
  svg.addEventListener('pointerout', (e) => {
    const to = (e.relatedTarget as Element | null)?.closest?.('.seg');
    if (!to) hoverOff();
  });
  svg.addEventListener('focusin', (e) => {
    const n = (e.target as Element).closest<SVGElement>('a.seg') as SegNode | null;
    // keyboard focus only: a mouse click also focuses the link, and its ring would stay where the segment was
    if (n) { kbK = n.__item.k; if (n.matches(':focus-visible')) { ringOn(n); hoverOn(n); } }
  });
  svg.addEventListener('focusout', () => { gOver.querySelectorAll('.ring-focus').forEach((el) => el.remove()); hoverOff(); });
  svg.addEventListener('keydown', (e) => {
    if (!(e.target as Element).closest?.('a.seg')) return;
    const cur = kbK || frame.k;
    let next: number | null = null;
    if (e.key === 'ArrowUp') next = known(2 * cur) ? 2 * cur : known(2 * cur + 1) ? 2 * cur + 1 : null;
    else if (e.key === 'ArrowDown') next = cur > frame.k ? cur >> 1 : null;
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      const g = 31 - Math.clz32(cur);
      const ring = [...nodes.values()].filter((n) => n.__item.kind === 'known' && !n.__exit && 31 - Math.clz32(n.__item.k) === g)
        .map((n) => n.__item.k).sort((a, b) => a - b);
      next = ring[ring.indexOf(cur) + (e.key === 'ArrowRight' ? 1 : -1)] ?? null;
    } else if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      if (e.shiftKey) openPage(cur); else if (cur > 1) look(cur, true);
      return;
    } else if (e.key === 'Escape') { if (!document.querySelector('.who-card:not([hidden])')) { e.preventDefault(); back(() => kbTo(frame.k)); } return; }
    else if (e.key === 'Home') { e.preventDefault(); if (frame.k !== 1) go(1, { after: () => kbTo(1) }); return; }
    else return;
    e.preventDefault();
    if (next) kbTo(next);
  });

  sec.addEventListener('click', (e) => {
    const el = e.target as Element;
    const g = el.closest<HTMLElement>('[data-goto]');
    if (g) {
      if ((e as MouseEvent).metaKey || (e as MouseEvent).ctrlKey) return;
      e.preventDefault();
      if (st.mode !== 'fan') { setMode('fan'); window.scrollTo({ top: 0, behavior: 'instant' as ScrollBehavior }); }
      go(kOfSlug(g.dataset.goto!));
      return;
    }
  });

  let rsT = 0, lastW = 0, lastH = 0;
  const onResize = () => {
    if (root.offsetParent === null || sec.offsetParent === null) return;              // hidden (phone layout)
    const top = Math.round(stage.getBoundingClientRect().top + scrollY);
    if (stage.clientWidth === lastW && window.innerHeight - top === lastH) return;
    clearTimeout(rsT);
    rsT = window.setTimeout(() => { lastW = stage.clientWidth; lastH = window.innerHeight - top; sizeUp(); update(frame.k, 'none'); }, 120);
  };
  new ResizeObserver(onResize).observe(stage);
  window.addEventListener('resize', onResize);
  document.fonts?.ready.then(() => { /* labels use the width table, nothing to re-measure */ });

  return {
    paint: paintList, pick,
    mark(set) { clearMarks(); if (set) { marked = set; applyOn(set); } },
    show(k, how, o = {}) {
      if (how !== 'move') { sizeUp(); lastW = stage.clientWidth; lastH = window.innerHeight - Math.round(stage.getBoundingClientRect().top + scrollY); }
      update(k, how, o.after);
      if (how === 'init') unfold(svg);
    },
    refresh() {
      nodes.forEach(restyle);
      paintHub(); paintList();
      stemSlot.innerHTML = F.stemMarkup(frame.k, 'tr-stem');
    },
  };
}

/* =====================================================================================================
   PHONE: re-rootable ladder (focus, parents, grandparents, great-grandparents) + mini-fan compass
   ===================================================================================================== */
function ladderView(): View {
  const sec = root.querySelector<HTMLElement>('.ld')!;
  const body = sec.querySelector<HTMLElement>('.ld-body')!;
  const stemSlot = sec.querySelector<HTMLElement>('.ld-stemslot')!;
  const dlg = sec.querySelector<HTMLDialogElement>('.ld-dlg')!;
  const compass = sec.querySelector<SVGSVGElement>('.ld-fan svg')!;
  const listEl = sec.querySelector<HTMLElement>('.ld-list')!;
  let shown = 0;

  function paintList() { if (st.mode === 'list') listEl.innerHTML = F.listMarkup(shown || st.k, { unk: st.unk }); }
  function render(k: number) {
    shown = k;
    paintList();
    stemSlot.innerHTML = F.stemMarkup(k, 'ld-stem');
    const nav = stemSlot.querySelector<HTMLElement>('.ld-stem');
    if (nav) requestAnimationFrame(() => { nav.scrollLeft = nav.scrollWidth; });   // the current person ends the chain
    body.innerHTML = F.ladderMarkup(k);
    compass.innerHTML = F.phoneFan(k);
  }
  function show(k: number, how: 'init' | 'none' | 'move', o: { after?: () => void; fromEl?: Element | null; dir?: string } = {}) {
    if (how === 'init') unfold(compass);
    if (how === 'init' && k === 1 && shown === 0) { shown = 1; paintList(); paintBar(); o.after?.(); return; }   // the build drew the ladder
    const T = timing();
    const first = o.fromEl ? (o.fromEl.querySelector('.ld-cname, b') ?? o.fromEl).getBoundingClientRect() : null;
    render(k);
    paintBar();
    if (how !== 'move' || st.mode === 'tree') { o.after?.(); tree?.onFrame(); return; }
    tree?.onFrame();
    const top = sec.getBoundingClientRect().top + window.scrollY - 8;
    if (window.scrollY > top) window.scrollTo({ top, behavior: 'instant' as ScrollBehavior });
    if (st.mode === 'list') { o.after?.(); return; }
    const name = body.querySelector<HTMLElement>('.ld-fname span');
    if (first && name && !T.reduce && T.move > 0) {                       // FLIP: the tapped name flies to the focus
      const last = name.getBoundingClientRect();
      const s = first.height / (last.height || 1);
      name.animate([{ transformOrigin: '0 0', transform: `translate(${first.left - last.left}px, ${first.top - last.top}px) scale(${s})` },
        { transformOrigin: '0 0', transform: 'none' }], { duration: T.move, easing: T.cMove });
    }
    const dy = o.dir === 'present' ? T.travel : -T.travel;               // up means back in time
    body.querySelectorAll('.ld-anim').forEach((n, i) => n.animate([{ opacity: 0, transform: `translateY(${dy}px)` }, { opacity: 1, transform: 'none' }],
      { duration: T.enter, delay: T.reduce ? 0 : 120 + Math.min(i, 8) * 40, easing: T.cEnter, fill: 'backwards' }));
    o.after?.();
  }
  function openBig() {
    const W = Math.min(window.innerWidth - 48, 620), Rr = Math.round(W / 2 - 24);
    const big = dlg.querySelector<SVGSVGElement>('svg')!;
    big.setAttribute('width', String(W)); big.setAttribute('height', String(Rr + 34)); big.setAttribute('viewBox', `0 0 ${W} ${Rr + 34}`);
    big.innerHTML = F.compassMarkup(Rr, st.k, { cx: W / 2, cy: Rr + 30, rim: 'ld-rim', tint: true });
    dlg.showModal();
  }
  sec.addEventListener('click', (e) => {
    const el = e.target as Element, me = e as MouseEvent;
    const card = el.closest<HTMLElement>('.ld-card');
    if (card) { if (me.metaKey || me.ctrlKey) return; e.preventDefault(); go(Number(card.dataset.k), { fromEl: card, dir: 'past' }); return; }
    const chip = el.closest<HTMLElement>('[data-goto]');
    if (chip) { e.preventDefault(); go(kOfSlug(chip.dataset.goto!), { fromEl: chip, dir: 'present' }); return; }
    const seg = el.closest<SVGElement>('.ld-bigfan .cseg');
    if (seg) { dlg.close(); go(Number(seg.dataset.k), { dir: 'past' }); return; }
    if (el.closest('.ld-fan')) openBig();
    if (el.closest('.ld-dlg-close') || el === dlg) dlg.close();
  });
  return { show, paint: paintList, pick: (p) => go(p.k, { dir: 'past' }), refresh() { if (shown) render(shown); } };
}

/* ---------------------------------------------------------------- fan, list or family tree */
function paintBar() {
  root.querySelectorAll<HTMLButtonElement>('[data-mode]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.mode === st.mode)));
}
function setMode(mode: Mode) {
  st.mode = mode;
  root.classList.toggle('is-list', mode === 'list');
  root.classList.toggle('is-tree', mode === 'tree');
  paintBar(); active.paint(); tree.onMode();
}

/* ---------------------------------------------------------------- the fan opens (strom.css, art review item 3) */
// Once per fresh visit (StromView's inline script sets fan-will-open), for whichever view mounts first. Both fans put
// the hub at (0, 0) of their viewBox, so its height share is -y / height.
function unfold(svg: SVGSVGElement) {
  if (!root.classList.contains('fan-will-open')) return;
  const done = () => root.classList.remove('fan-will-open', 'fan-opening');
  whenShown(() => requestAnimationFrame(() => {
    const vb = svg.viewBox.baseVal, hub = svg.querySelector('.seg.is-hub');
    svg.style.setProperty('--hub-y', `${(-vb.y / vb.height) * 100}%`);
    svg.style.setProperty('--hub-r', `${hub ? Math.round(hub.getBoundingClientRect().width / 2 + 2) : 0}px`);
    root.classList.add('fan-opening');
    svg.addEventListener('animationend', done, { once: true });
    window.setTimeout(done, 2000);
  }));
}

/* ---------------------------------------------------------------- start */
const views: { fan?: View; ladder?: View } = {};
const mq = matchMedia('(min-width: 768px)');
function mount() {
  active = mq.matches ? (views.fan ??= fanView()) : (views.ladder ??= ladderView());
  active.show(st.k, 'init');
  root.classList.remove('is-pending');
}
let tree!: ReturnType<typeof familyTree>;
root.querySelector('.tr-searchslot')!.append(searchBox());
root.querySelector('.tr-head')!.addEventListener('click', (e) => {
  const at = (css: string) => (e.target as Element).closest<HTMLElement>(css);
  const m = at('[data-mode]'); if (m) { setMode(m.dataset.mode as Mode); return; }
  if (at('.tr-find')) { const w = root.querySelector('.tr-search')!; w.classList.toggle('is-open'); if (w.classList.contains('is-open')) w.querySelector('input')!.focus(); }
});
mount();
tree = familyTree({ root, fan: data, F, st, go: (k) => go(k), setMode, params, markFan: (set) => views.fan?.mark?.(set) });
const wanted = params.get('pohled');
if (wanted === 'strom') setMode('tree'); else if (wanted === 'seznam') setMode('list'); else tree.onFrame();
tree.start();
mq.addEventListener('change', () => { mount(); active.paint(); tree.onFrame(); });
root.addEventListener('change', (e) => {
  const box = (e.target as Element).closest<HTMLInputElement>('.tr-unk-in');
  if (box) st.unk = box.checked;
});
document.addEventListener('rodokmen:viewer', (e) => {
  F.setViewer((e as CustomEvent<{ id: string | null }>).detail.id);
  views.fan?.refresh(); views.ladder?.refresh(); tree.onViewer();
  // Still where the page opened for the previous viewer: move to the new viewer's own line.
  const k = homeK();
  if (st.auto && !st.hist.length && k !== st.k) {
    st.k = k;
    history.replaceState({ ...(history.state ?? {}), ftK: k }, '', urlOf(k) + location.hash);
    active.show(k, 'move');
  }
});
// Back/forward from another page restores this one from memory: catch up with a viewer picked since.
window.addEventListener('pageshow', (e) => {
  if (e.persisted && F.viewer !== (html.dataset.viewer ?? 'nobody')) { F.setViewer(html.dataset.viewer); views.fan?.refresh(); views.ladder?.refresh(); }
});
