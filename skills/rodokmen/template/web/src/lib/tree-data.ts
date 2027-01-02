// What the family tree needs at build time, per language: relatives beside the direct line, the few lines of each
// person's card, the threads one can follow (only what the data support) and the words.
import { site } from './site';
import { fanData } from './fan-data';
import { records } from './people';
import { whoData } from './who-data';
import type { WhoCard } from './who-card';
import { placeName } from './places';
import { kinOf } from './kin';
import { nameKey } from './unas-core.ts';
import { ageAtDeath, dateWords, type DateValue } from './dates';
import { familyText } from './clean.ts';
import { plainHtml, sentences } from './plain.ts';
import { link } from './links';
import { causeName } from './ink';
import { fold, esc } from './fan-core';
import { useT, type Key, type Lang } from '../i18n';

export type Kind = 'cause' | 'job' | 'name' | 'place' | 'age';
export interface Thread { id: string; kind: Kind; label: string; ids: (number | string)[]; name?: boolean; sex?: string }
export interface TreeData {
  cards: Record<string, WhoCard>;                       // by ancestor number or relative id
  viewers: Record<string, string>;                      // viewer id -> the relative who they are
  born: number | null;                                  // of person 1
  threads: Thread[];
  ages: [id: number | string, age: number][];           // everyone whose birth and death are known well enough
  causes: number;                                       // how many people's cause of death is known
  s: Record<string, string>;
}

const cz = (html: string, lang: Lang) => (lang === 'cs' ? html : `<span lang="cs">${html}</span>`);
const prose = (text: string, lang: Lang) => cz(plainHtml(sentences(familyText(text)).slice(0, 3).join(' '), 'cs'), lang);

export function treeData(lang: Lang): TreeData {
  const t = useT(lang);
  const { sibs, kids } = kinOf(lang);
  const fan = fanData(lang);
  const cards: Record<string, WhoCard> = {};
  const people = Object.values(site.people).filter((p) => p.k);
  for (const p of people) cards[p.k] = whoData(p.slug, lang);

  const byKin = new Map((site.kin ?? []).map((x) => [x.id, x]));
  for (const r of [...sibs, ...kids]) {
    const x = byKin.get(r.id);
    if (!x) {
      const late = site.living[r.id];
      cards[r.id] = { ...whoData(r.id, lang), y: r.yrs, s: late?.died && late.text ? [prose(late.text, lang)] : [] };
      continue;
    }
    const day = (d: DateValue | null, label: Key) => (d ? `${t(label)}: ${dateWords(d, lang)}` : '');
    cards[r.id] = {
      n: r.name, y: r.yrs,
      s: [
        [day(x.born, 'tree.birth'), day(x.died, 'tree.death')].filter(Boolean).join('<br>'),
        x.text ? prose(x.text, lang) : '',
        ...x.records.flatMap((id) => { const from = records.get(id); return from ? [`<a href="${link.record(lang, id)}" data-record="${esc(id)}">${esc(from.title)}</a>`] : []; }),
      ].filter(Boolean),
    };
  }

  /* threads: what several people share (one is enough for a cause of death, which exists only where the family switched it on) */
  type Item = [string, string, number | string];
  const threads: Thread[] = [];
  const group = (items: Item[], least: number, make: (key: string, label: string, ids: (number | string)[]) => Thread) => {
    const by = new Map<string, { label: Map<string, number>; ids: (number | string)[] }>();
    for (const [key, label, id] of items) {
      const e = by.get(key) ?? { label: new Map(), ids: [] };
      e.label.set(label, (e.label.get(label) ?? 0) + 1);
      if (!e.ids.includes(id)) e.ids.push(id);
      by.set(key, e);
    }
    for (const [key, e] of by) if (e.ids.length >= least) threads.push(make(key, [...e.label].sort((a, b) => b[1] - a[1])[0][0], e.ids));
  };
  const named = [...people.filter((p) => p.k > 1 && !p.living).map((p) => [p.given, p.k] as const), ...[...sibs, ...kids].filter((r) => !site.living[r.id]).map((r) => [r.given, r.id] as const)];
  const sexOf = new Map<number | string, string>([...people.map((p) => [p.k, p.sex] as const), ...[...sibs, ...kids].map((r) => [r.id, r.sex] as const)]);
  group(named.flatMap(([n, id]): Item[] => {
    const g = n.split(' ')[0];
    return /^\p{Lu}/u.test(g) && g !== t('tree.unnamed') ? [[nameKey(g), g, id]] : [];
  }), 2, (key, label, ids) => ({ id: `n:${key}`, kind: 'name', label, ids, name: true, sex: sexOf.get(ids[0]) }));
  const young = [...sibs, ...kids].filter((r) => {
    const x = byKin.get(r.id);
    return !!x && (x.stillborn || (!!x.born && !!x.died && x.died.y - x.born.y < 15));
  }).map((r) => r.id);
  if (young.length > 1) threads.push({ id: 'young', kind: 'age', label: t('tree.young'), ids: young });
  group(people.flatMap((p) => p.events.filter((e) => e.type === 'occupation').flatMap((e): Item[] => {
    const job = e.text.split(/[,;(]| (?:v|ve|na|u) /)[0].trim();
    return /^\p{Ll}[\p{L} -]{3,30}$/u.test(job) && job.split(' ').length < 3 && !/\b(syn|dcera|otec)\b/.test(e.text) ? [[fold(job), job, p.k]] : [];
  })), 2, (key, label, ids) => ({ id: `job:${key.replaceAll(' ', '-')}`, kind: 'job', label, ids }));
  group(people.flatMap((p): Item[] => (p.cause ? [[p.cause.id, causeName(p.cause, lang).text, p.k]] : [])), 1,
    (key, label, ids) => ({ id: `cause:${key}`, kind: 'cause', label, ids }));
  group(people.flatMap((p): Item[] => (p.birth?.place && !p.living ? [[p.birth.place, placeName(p.birth.place), p.k]] : [])), 2,
    (key, label, ids) => ({ id: `place:${key}`, kind: 'place', label, ids }));
  const ages: TreeData['ages'] = [
    ...people.map((p) => [p.k, ageAtDeath(p.birth?.date, p.death?.date)?.age] as const),
    ...[...sibs, ...kids].map((r) => { const x = byKin.get(r.id); return [r.id, x && ageAtDeath(x.born, x.died)?.age] as const; }),
  ].flatMap(([id, age]) => (age ? [[id, age] as [number | string, number]] : []));

  const kinIds = new Set([...sibs, ...kids].map((r) => r.id));
  const viewers = Object.fromEntries(site.viewers.flatMap((v) => (kinIds.has(v.slug) ? [[v.id, v.slug]] : [])));
  const keys = ['region', 'canvas', 'hint', 'mode', 'level_1', 'level_all', 'zoom_in', 'zoom_out', 'whole', 'me', 'start',
    'gen_1', 'gen_2', 'gen_3', 'gen_4', 'gen_up', 'about', 'close', 'open', 'all_named', 'clear', 'unsure', 'root_m', 'root_f', 'in_tree',
    'ask', 'ask_cause', 'ask_job', 'ask_name', 'ask_place', 'ask_age', 'age_least', 'of_known', 'in_fan_only', 'side_f', 'side_m', 'side_else', 'like_f', 'like_m', 'own_f', 'own_m', 'like_both', 'women', 'men', 'all_words', 'born_in',
    'brother', 'sister', 'half', 'brother_1', 'sister_1', 'half_1', 'mother', 'father', 'and', 'unnamed', 'link_prob', 'link_fam', 'link_mh', 'kin_prob', 'kin_fam', 'kin_mh'];
  const s: Record<string, string> = Object.fromEntries(keys.map((k) => [k, t(`tree.${k}` as Key)]));
  for (const k of ['anc', 'sib', 'kid', 'people']) {
    for (const [form, text] of Object.entries(t.forms(`tree.n_${k}` as Key))) s[`n_${k}_${form}`] = text;
  }
  for (const [form, text] of Object.entries(t.forms('n.age'))) s[`n_age_${form}`] = text;
  for (const k of ['chip_unk_f', 'chip_unk_m', 'chip_closed_f', 'chip_closed_m']) s[k] = fan.s[k];
  return { cards, viewers, born: people.find((p) => p.k === 1)?.birth?.date.y ?? null, threads, ages, causes: people.filter((p) => p.cause).length, s };
}
