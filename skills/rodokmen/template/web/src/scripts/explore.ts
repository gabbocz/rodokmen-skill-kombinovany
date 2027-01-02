// "Ukaž mi": what people in the family share. One line under the title: a kind (illnesses, trades, names, birthplaces,
// ages) opens a side card with its words, a word or an age lights its people up in the fan, the tree and the list alike,
// and the line becomes the answer.
import { esc, genOf, type FanData } from '../lib/fan-core.ts';
import type { Kind, Thread, TreeData } from '../lib/tree-data.ts';
import { whoPanel } from './who-card.ts';

type Id = number | string;
const KINDS: Kind[] = ['cause', 'job', 'name', 'place', 'age'];
interface Api {
  box: HTMLElement; data: TreeData; fan: FanData;
  person: (id: Id) => { name: string; yrs: string; born: number; line: number; parents: Id[]; rel: string; sex: string; side: 'f' | 'm' | '' };
  inFan: (ids: Id[]) => number;                // how many of them the open view shows
  onTrace: (t: Thread | null) => void; onSide: (open: boolean) => void; onWhole: () => void; onOpen: (id: Id, from: Element, keyboard: boolean) => void;
}

export function explorer({ box, data, fan, person, inFan, onWhole, onTrace, onSide, onOpen }: Api) {
  const s = data.s, fill = (str: string, vars: Record<string, string>) => str.replace(/\{(\w+)\}/g, (m, n) => vars[n] ?? m);
  const plural = new Intl.PluralRules(fan.lang);
  const people = (n: number) => (s[`n_people_${plural.select(n)}`] ?? s.n_people_other).replace('{n}', String(n));
  const top = Math.floor(Math.max(0, ...data.ages.map(([, a]) => a)) / 5) * 5;
  const kinds = KINDS.filter((k) => (k === 'age' ? data.ages.length > 4 : data.threads.some((t) => t.kind === k)));
  const ages = new Map(data.ages), years = (n: number) => (s[`n_age_${plural.select(n)}`] ?? s.n_age_other).replace('{n}', String(n));
  let kind: Kind | null = null, trace: Thread | null = null, all = false;
  /** "age:80" is made on the spot, every other thread came with the page. */
  function find(id: string | null): Thread | null {
    const n = Number(id?.match(/^age:(\d+)$/)?.[1]);
    if (!n) return data.threads.find((t) => t.id === id) ?? null;
    return { id: id!, kind: 'age', label: fill(s.age_least, { n: String(n) }), ids: data.ages.filter(([, a]) => a >= n).map(([k]) => k) };
  }
  const head = (t: Thread) => { const x = t.kind === 'place' ? fill(s.born_in, { place: t.label }) : t.label; return x[0].toLocaleUpperCase() + x.slice(1); };

  const word = (t: Thread, most: number) => `<button type="button" class="xp-word" data-trace="${esc(t.id)}" style="--s:${(t.ids.length / most).toFixed(2)}">${esc(t.label)}<small class="num">${t.ids.length}</small></button>`;
  /** The kind's words, the most common first and the rare ones a press away; names apart for women and men. */
  function words() {
    const own = data.threads.filter((t) => t.kind === kind).sort((a, b) => b.ids.length - a.ids.length || a.label.localeCompare(b.label, fan.lang)), most = own[0]?.ids.length ?? 1;
    const groups = kind === 'name' ? ([['F', s.women], ['M', s.men]] as const).map(([sex, head]) => ({ head, list: own.filter((t) => t.sex === sex) })) : [{ head: '', list: own }];
    const least = groups.length > 1 ? 14 : 24, hidden = !all && groups.some((g) => g.list.length > least + 3);
    return `${groups.map((g) => (g.list.length ? `${g.head ? `<h3 class="xp-g">${esc(g.head)}</h3>` : ''}<div class="xp-words">${(hidden ? g.list.slice(0, least) : g.list).map((t) => word(t, most)).join('')}</div>` : '')).join('')}${
      hidden ? `<p class="xp-say"><button type="button" class="xp-more" data-all>${esc(s.all_words)}</button></p>` : ''}`;
  }
  function slider() {
    const now = Number(trace?.id.match(/^age:(\d+)$/)?.[1]) || Math.min(80, top), young = data.threads.find((t) => t.id === 'young');
    return `<label class="xp-age"><output>${esc(fill(s.age_least, { n: String(now) }))}</output><input type="range" min="20" max="${top}" step="5" value="${now}"></label>${young ? `<div class="xp-words">${word(young, 1e3)}</div>` : ''}`;
  }

  /** Who they are, by the father's and the mother's side of whoever is looking, the nearest first; a parent who shares it is named. */
  function answer(t: Thread) {
    const ids = new Set(t.ids), who = t.ids.map((id) => ({ id, ...person(id) })).sort((a, b) => b.born - a.born);
    const of = t.kind === 'cause' ? data.causes : t.kind === 'age' && t.id !== 'young' ? data.ages.length : 0;
    const sides = (['f', 'm', ''] as const).map((side) => ({ side, list: who.filter((p) => p.side === side) })).filter((g) => g.list.length);
    const row = (p: (typeof who)[number]) => {
      const up = t.kind === 'cause' || t.kind === 'age' ? p.parents.map((x) => ids.has(x)) : [], also = up[0] && up[1] ? s.like_both : up[0] || up[1] ? fill(up[0] ? s.like_f : s.like_m, { own: p.sex === 'F' ? s.own_f : s.own_m }) : '';
      const under = [p.rel, also].filter(Boolean).join(' · ');
      return `<li><button type="button" data-xp="${esc(p.id)}"><i class="line-dot" style="--lc:${p.line ? `var(--line-${p.line - 7})` : 'var(--line-0)'}"></i><span class="xp-n">${esc(p.name)}${under ? `<small>${esc(under)}</small>` : ''}</span><span class="num">${esc(t.kind === 'age' && ages.has(p.id) ? years(ages.get(p.id)!) : p.yrs)}</span></button></li>`;
    };
    const both = sides.some((g) => g.side);
    return `${of ? `<p class="xp-say">${esc(`${people(who.length)} ${fill(s.of_known, { all: String(of) })}`)}</p>` : ''}${
      inFan(t.ids) < who.length ? `<p class="xp-say"><button type="button" class="xp-more" data-whole>${esc(fill(s.in_fan_only, { n: String(who.length) }))}</button></p>` : ''}${
      sides.map((g) => `${both ? `<h3 class="xp-g">${esc(s[`side_${g.side || 'else'}`])}<span class="num">${g.list.length}</span></h3>` : ''}<ul class="xp-who">${g.list.map(row).join('')}</ul>`).join('')}`;
  }

  const panel = whoPanel(s.ask, () => { paint(); onSide(false); });
  function paint() {
    if (!kinds.length) return;
    box.innerHTML = trace
      ? `<p class="xp-line"><button type="button" class="xp-on" data-kind="${trace.kind}" aria-expanded="${panel.shown}">${esc(head(trace))}: ${esc(people(trace.ids.length))}</button><button type="button" class="xp-off" data-trace="" aria-label="${esc(s.clear)}">×</button></p>`
      : `<p class="xp-line">${esc(s.ask)} ${kinds.map((k) => `<button type="button" data-kind="${k}" aria-expanded="${panel.shown && k === kind}">${esc(s[`ask_${k}`])}</button>`).join('<i aria-hidden="true">·</i>')}</p>`;
  }
  /** The side card: the kind's words; once one is chosen, who they are, with the way back to the words. */
  function card(keep = false) {
    const at = panel.el.scrollTop;
    const name = esc(s[`ask_${kind}`]), back = trace && (kind !== 'age' || trace.id === 'young');
    panel.open(`<button type="button" class="wc-x" aria-label="${esc(s.close)}">×</button>${back ? `<button type="button" class="xp-back" data-words>‹ ${name}</button><h2 class="xp-h">${esc(head(trace!))}<small class="num">${trace!.ids.length}</small></h2>` : `<h2 class="xp-h">${name}</h2>${kind === 'age' ? slider() : words()}`}${trace ? answer(trace) : ''}`, box.querySelector('[data-kind]'), { left: true });
    panel.el.scrollTop = keep ? at : 0; paint(); onSide(true);
  }
  function set(id: string | null, open = false) {
    trace = find(id); if (trace) kind = trace.kind;
    onTrace(trace);
    if (open) card(); else { if (!trace) panel.close(); paint(); }
  }
  function show(k: string | null) {
    kind = kinds.find((x) => x === k) ?? null;
    if (!kind) { paint(); return; }
    if (kind === 'age' && trace?.kind !== 'age') set(`age:${Math.min(80, top)}`, true); else card();
  }
  const press = (ev: Event) => {
    const at = (css: string) => (ev.target as Element).closest<HTMLElement>(css);
    const k = at('[data-kind]'); if (k) { if (panel.shown && k.dataset.kind === kind) panel.close(true); else show(k.dataset.kind!); return; }
    if (at('[data-whole]')) { onWhole(); if (trace) card(true); return; }
    if (at('[data-all]')) { all = true; card(true); return; }
    if (at('[data-words]')) { set(kind === 'age' ? `age:${Math.min(80, top)}` : null, true); return; }
    const t = at('[data-trace]');
    if (t) { const id = t.dataset.trace!; set(id && id !== trace?.id ? id : null, !!id); return; }
    const p = at('[data-xp]'); if (p) { if (innerWidth < 768) panel.close(); const raw = p.dataset.xp!; onOpen(/^\d+$/.test(raw) ? Number(raw) : raw, p, !(ev as MouseEvent).detail); }
  };
  box.addEventListener('click', press); panel.el.addEventListener('click', press);
  // While the slider moves its own line stays put; only the picture and the names follow.
  panel.el.addEventListener('input', (ev) => {
    const r = (ev.target as Element).closest<HTMLInputElement>('.xp-age input'); if (!r) return;
    trace = find(`age:${r.value}`); r.previousElementSibling!.textContent = trace!.label;
    panel.el.querySelectorAll('.xp-say, .xp-who, .xp-g').forEach((e) => e.remove()); panel.el.insertAdjacentHTML('beforeend', answer(trace!));
    paint(); onTrace(trace);
  });
  return { paint, set, show, get trace() { return trace; } };
}
export const lineOfK = (k: number) => (genOf(k) >= 3 ? k >> (genOf(k) - 3) : 0);
