// The story of one house in time: who bought it, who was born, married and died there, and what happened to the house
// itself, put together from data/domy.json (owners, people, events of the house) and the facts of the ancestors.
import { site, type LifeEvent, type Person } from './site';
import { type HouseKey } from './house-keys';
import { fold } from './fan-core';
import { hereText, hereWords } from './house-text.ts';
import { dateWords, listWords } from './dates';
import { cap, esc, plainHtml } from './plain';
import { familyText } from './clean';
import { img, link } from './links';
import { who } from './people';
import { placeName } from './places';
import { useT, type Lang } from '../i18n';
import dnes from '../data/dnes_domy.json';

export interface HouseRow { year: number | null; when: string; html: string; rel?: string; k: number; cz: boolean; note?: string; record?: string }

const refs = (html: string, lang: Lang) => html.replace(/\{([a-z0-9-]+)@?\}/g, (m, ref: string) => {
  const w = who(ref);
  return !w ? m : w.living ? esc(w.name) : `<a href="${link.person(lang, w.slug)}">${esc(w.name)}</a>`;
});
/** Free text about a house with its {people} as links; research tags and Kekulé numbers come out. */
export const houseText = (text: string, lang: Lang, cp = '') => refs(plainHtml(hereWords(familyText(text), cp)
  .replace(/\s*\((?=[^()]*(?:zdroj J|viz Co hledáme))[^()]*\)/gi, '').replace(/\s*Zdroj [A-Z],?(?:\s*opis)?\.?/g, '')
  .replace(/\((\d{1,3}),\s/g, '(').replace(/\s+\(\d{1,3}\)/g, '').replace(/\s+([.,;:])/g, '$1').trim(), lang), lang);

const yearIn = (s: string) => Number(s.match(/\b(1[5-9]\d\d|20\d\d)\b/)?.[0]) || null;
const lineOfP = (p: Person | undefined) => p?.line ?? 0;

export function houseRows(h: HouseKey, lang: Lang): { rows: HouseRow[]; also: HouseRow[] } {
  const t = useT(lang), cz = lang !== 'cs', rows: HouseRow[] = [], also: HouseRow[] = [];
  const name = (slug: string) => `<a href="${link.person(lang, slug)}">${esc(who(slug)!.name)}</a>`;
  const said = (h.data?.lidi ?? []).filter((l) => !l.slug || !who(l.slug)?.living);
  const told = (slug: string, y: number | null) => !!y && said.some((l) => l.slug === slug && l.text.includes(String(y)));
  const seen = new Set<string>();
  for (const { p, e } of h.events) {
    const y = e.date?.y ?? e.years?.[0] ?? yearIn(e.text ?? ''), id = `${p.slug}|${e.type}|${y}`;
    const twin = { baptism: 'birth', burial: 'death' }[e.type as string];
    if (seen.has(id) || told(p.slug, y) || (twin && h.events.some((x) => x.p === p && x.e.type === twin))) continue;
    seen.add(id);
    const when = e.date ? dateWords(e.date, lang) : e.years?.length ? listWords(e.years, lang) : y ? String(y) : '';
    const own = (key: 'dum.born' | 'dum.baptised' | 'dum.died' | 'dum.buried' | 'dum.wed' | 'dum.lived') => t.g(key, p.sex, { name: '{0}' }).replace('{0}', name(p.slug));
    const text = e.type === 'birth' ? own('dum.born') : e.type === 'baptism' ? own('dum.baptised') : e.type === 'death' ? own('dum.died') : e.type === 'burial' ? own('dum.buried') : e.type === 'marriage' ? own('dum.wed') + partner(e, lang)
      : (() => { const x = hereText(e.text, h.cp, ''); return x ? `${name(p.slug)}: ${plainHtml(x, lang)}` : own('dum.lived'); })();
    rows.push({ year: y, when, html: text, rel: p.slug, k: lineOfP(p), cz: cz && text.includes(': '), record: e.record });
  }
  for (const l of said) {
    const w = l.slug ? who(l.slug) : null, y = yearIn(l.text), p = l.slug ? site.people[l.slug] : undefined;
    const had = w && rows.find((r) => r.rel === w.slug);
    if (!y && had) { had.note = houseText(l.text, lang, h.cp); continue; }
    const text = houseText(l.text, lang, h.cp), own = w ? esc(w.name) : '';
    (y ? rows : also).push({ year: y, when: y ? String(y) : '', html: !w ? cap(text) : text.startsWith(own) ? name(w.slug) + text.slice(own.length) : `${name(w.slug)}: ${text}`, rel: w?.slug, k: lineOfP(p), cz });
  }
  const stem = (s: string) => fold(s.trim().split(/\s+/).pop() ?? '').slice(0, 5);
  for (const o of h.data?.majitele?.rada ?? []) {
    const y = yearIn(String(o.rok));
    // one of ours, and the row about them already says how they came by it
    const how = String(o.jak ?? '').split(/[^\p{L}]+/u).filter((x) => x.length > 4).map((x) => fold(x).slice(0, 5));
    const ours = y && o.kdo && rows.find((r) => r.year === y && r.rel && fold(o.kdo).includes(stem(who(r.rel)!.name)) && fold(o.kdo).includes(fold(who(r.rel)!.name).slice(0, 4))
      && (!how.length || how.some((x) => fold(r.html).includes(x))));
    if (ours) { ours.note ??= o.sken ? esc(o.sken) : undefined; continue; }
    rows.push({ year: y, when: String(o.rok), html: [o.kdo, o.jak].filter(Boolean).map((x) => esc(String(x))).join(': '), k: -1, cz, note: o.sken ? esc(o.sken) : undefined });
  }
  for (const u of h.data?.udalosti ?? []) if (u?.co) rows.push({ year: u.rok ?? null, when: u.rok ? String(u.rok) : '', html: houseText(cap(u.co), lang, h.cp), k: -2, cz, note: u.zdroj ? esc(u.zdroj) : undefined });
  for (const l of h.later ?? []) (yearIn(l.text) ? rows : also).push({ year: yearIn(l.text), when: String(yearIn(l.text) ?? ''), html: cap(houseText(l.text, lang, h.cp)), k: 0, cz });
  rows.sort((a, b) => (a.year ?? 9999) - (b.year ?? 9999));
  return { rows, also };
}
function partner(e: LifeEvent, lang: Lang) {
  const w = e.partner?.slug ? who(e.partner.slug) : null;
  return !e.partner ? '' : ` × ${w && !w.living ? `<a href="${link.person(lang, w.slug)}">${esc(w.name)}</a>` : esc(e.partner.name)}`;
}

/** The ancestors a house knows, the closest first. */
export function housePeople(h: HouseKey): string[] {
  const all = new Set([...(h.data?.lidi ?? []).map((l) => l.slug), ...h.events.map((x) => x.p.slug), ...(h.later ?? []).flatMap((l) => (l as { people?: string[] }).people ?? [])]);
  return [...all].filter((s): s is string => !!s && !!who(s) && !who(s)!.living).sort((a, b) => (site.people[a]?.gen ?? 99) - (site.people[b]?.gen ?? 99));
}
export const housePhotos = (h: HouseKey) => (h.data ? site.docs.filter((d) => d.houses?.includes(h.data!.id)) : []);
/** Today's aerial photo cut like the map crop (tools/dnes_domy.py). */
export interface Today { img: string; w: number; h: number; dum: number[] | null }
export const todayOf = (h: HouseKey) => (h.data ? (dnes.domy as Record<string, Today>)[h.data.id] : undefined);
export const TODAY_SRC = dnes.zdroj;

export interface HouseCard { cp: string; href: string; years: string; people: string[]; pic: string | null }
export function houseCard(h: HouseKey, lang: Lang): HouseCard {
  // the family's years in the house: its people, and the span written down in domy.json ("od roku 1783")
  const ys = [...houseRows(h, lang).rows.filter((r) => r.k >= 0).map((r) => r.year), ...(h.data?.doba?.match(/\b(?:1[5-9]|20)\d\d\b/g) ?? []).map(Number)].filter((y): y is number => !!y);
  const ph = housePhotos(h)[0], a = Math.min(...ys), b = Math.max(...ys);
  return { cp: h.cp, href: link.house(lang, h.place, h.cp), years: ys.length ? (a === b ? String(a) : `${a}–${b}`) : '', people: housePeople(h).map((s) => who(s)!.name), pic: ph ? img(ph.img) : h.data?.mapa?.obrazek ?? null };
}
export const houseTitle = (h: HouseKey, lang: Lang) => cap(useT(lang)('mista.house_no', { cp: h.cp }));
export const houseVillage = (h: HouseKey) => placeName(h.place) || h.data?.obec || '';
