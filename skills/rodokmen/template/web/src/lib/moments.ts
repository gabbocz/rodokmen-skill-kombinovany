// The person page told as a life: each moment is one sentence with one oxblood phrase and the one thing that proves
// it. Birth and baptism are one moment, death and burial another, every trade of the life a third. Facts without a
// year stand before the death, never after it. The rows and their sources come from events.ts.
import { lifeRows, where, type Row } from './events';
import { link } from './links';
import { cap, esc } from './plain';
import { who, type Life } from './people';
import { site, type RecordEntry } from './site';
import { pick, type Lang } from '../i18n';

export interface Moment {
  kind: 'birth' | 'work' | 'marriage' | 'death' | 'note';
  year: number | null;
  date: string;
  approx: boolean;
  uncertain: boolean;
  head: string;            // HTML; empty for a note, which has only text
  text: string[];          // HTML lines under the sentence
  textLang?: 'cs';
  source: Row['source'];
  record?: RecordEntry;    // drawn when its picture exists
}

const strong = (s: string) => (s ? ` <b>${s.trim()}</b>` : '');
const same = (a: Row, b: Row) => a.date === b.date;

export function moments(p: Life, lang: Lang): Moment[] {
  const f = p.sex === 'F', rows = lifeRows(p, lang, false);
  const say = (cs: string, sk: string, en: string) => pick(lang, { cs, sk, en });
  const base = (r: Row): Omit<Moment, 'kind' | 'head' | 'text'> => ({
    year: r.year, date: r.date, approx: r.approx, uncertain: r.uncertain, source: r.source, record: r.source?.record,
  });
  const of = (...kinds: string[]) => rows.filter((r) => kinds.includes(r.kind));
  const place = (r: Row) => (r.event ? where(r.event, lang) : '');
  const out: Moment[] = [];

  /** A main event with its church ceremony: the ceremony alone speaks only when nothing else is known. */
  const pair = (kind: 'birth' | 'death', [main]: Row[], rites: Row[], verb: string, rite: string) => {
    const lead = main ?? rites[0];
    if (!lead) return;
    const text = [lead.sub, ...rites.filter((r) => r !== lead).map((r) => `${r.main}${same(r, lead) || !r.date ? '' : `, ${r.date}`}${r.sub ? ` · ${r.sub}` : ''}`)];
    const src = [lead, ...rites].find((r) => r.source?.record?.img)?.source ?? lead.source;
    const at = place(lead);   // a burial place is not a place of death
    out.push({ ...base(lead), kind, head: `${main ? verb : rite}${strong(at)}.`, text: text.filter(Boolean), source: src, record: src?.record });
  };

  pair('birth', of('birth'), of('baptism'), say(f ? 'Narodila se' : 'Narodil se', f ? 'Narodila sa' : 'Narodil sa', f ? 'She was born' : 'He was born'),
    say(f ? 'Pokřtěna' : 'Pokřtěn', f ? 'Pokrstená' : 'Pokrstený', 'Baptised'));

  const first = out[0], own = site.people[p.slug];   // parents enter with the birth
  const parents = [own?.father, own?.mother].map((x) => (x ? who(x) : null)).filter((w) => !!w)
    .map((w) => `<a class="plink" href="${link.person(lang, w!.slug)}"><span data-vt="person-name">${esc(w!.name)}</span></a>`);
  if (first && parents.length) first.text.unshift(`${say('Rodiče', 'Rodičia', 'Parents')}: ${parents.join(say(' a ', ' a ', ' and '))}`);

  const jobs = of('occupation');
  if (jobs.length) {
    const plain = (r: Row) => r.main.replace(/^(?:Povolanie|Occupation): /, '').replace(/^(\p{Lu})(?=\p{Ll})/u, (c) => c.toLowerCase());
    const [job, ...rest] = [...new Map(jobs.map((r) => [plain(r).toLowerCase(), r])).values()];
    const written = !!job.source?.record;   // "the records call him" only when a record says this very trade
    out.push({ ...base(job), kind: 'work', head: `${written ? say('V zápisech stojí jako', 'V zápisoch stojí ako', 'The records call ' + (f ? 'her' : 'him')) : say(f ? 'Živila se jako' : 'Živil se jako', f ? 'Živila sa ako' : 'Živil sa ako', f ? 'She worked as' : 'He worked as')}${strong(plain(job))}.`,
      text: [job.sub, ...rest.map((r) => [r.date, plain(r)].filter(Boolean).join(': '))].filter(Boolean) });
  }

  for (const r of of('marriage')) {
    const verb = say(f ? 'Vdala se' : 'Oženil se', f ? 'Vydala sa' : 'Oženil sa', f ? 'She married' : 'He married');
    const nth = r.main.match(/\(([^()]*)\)$/)?.[1];
    out.push({ ...base(r), kind: 'marriage', head: `${verb}${strong(place(r))}.`, text: [r.sub, nth && nth !== say('první sňatek', 'prvý sobáš', 'first marriage') ? cap(nth) : ''].filter((x): x is string => !!x) });
  }

  for (const r of rows.filter((x) => !['birth', 'baptism', 'occupation', 'marriage', 'death', 'burial'].includes(x.kind))) {
    const from = r.kind === 'origin' && /^(?:z|ze|od) /i.test(r.main);
    const main = from && lang !== 'en' ? `${say(f ? 'Pocházela' : 'Pocházel', f ? 'Pochádzala' : 'Pochádzal', '')} ${r.main.replace(/^\p{Lu}/u, (c) => c.toLowerCase())}` : r.main;
    const sub = r.source?.kind === 'fam' && r.sub === 'od rodiny' ? '' : r.sub;
    out.push({ ...base(r), kind: 'note', head: '', text: [[main, sub].filter(Boolean).join(' · ')], textLang: r.textLang });
  }

  pair('death', of('death'), of('burial'), say(f ? 'Zemřela' : 'Zemřel', f ? 'Zomrela' : 'Zomrel', f ? 'She died' : 'He died'),
    say(f ? 'Pohřbena' : 'Pohřben', f ? 'Pochovaná' : 'Pochovaný', 'Buried'));

  const rank = { birth: 0, work: 1, marriage: 1, note: 1, death: 3 };
  const at = (m: Moment) => (m.kind === 'birth' ? -1 : m.kind === 'death' ? 1e5 : m.year ?? 9e4);
  return out.map((m, i) => ({ m, i })).sort((a, b) => rank[a.m.kind] - rank[b.m.kind] || at(a.m) - at(b.m) || a.i - b.i).map((x) => x.m);
}
