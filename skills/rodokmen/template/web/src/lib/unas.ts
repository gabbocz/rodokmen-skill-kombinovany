// "U nás v rodině" (/pribehy/zajimavosti/): what this family's own data says about its names, work, houses, weddings
// and ages. Everything is computed here from the export at build time, so `npm run data` + build always refreshes it and
// there is no text to keep up to date. Rules of the page: only people who have died; a chapter without enough data is
// left out (thresholds in unas-core.ts), and a family with too few chapters keeps the plain Zajímavosti (UNAS = false).
import { site, type Cause, type Person, type Site } from './site';
import { INK, causeInk, type CauseInk } from './ink';
import { isLivingSlug, ownRecord, portraitOf, who } from './people';
import { recordCrop } from './thumbs';
import { ageAtDeath, type DateValue } from './dates';
import { esc, initials } from './plain';
import { FACTS } from './facts';
import { kinOf } from './kin';
import type { Relative } from './tree-kin';
import { link } from './links';
import { plainSurname, surnameFamilies } from './surnames';
import { useT, type Key, type Lang } from '../i18n';
import { tradeSk } from '../i18n/trades';
import { CAUSE, ORIGIN, TRADE, decadeWord, inMonth, numberWord } from '../i18n/unas';
import * as core from './unas-core';
import { MIN } from './unas-core';

interface Family { father: string | null; mother: string | null; wedding?: { date?: DateValue } | null }
interface RawPlace { slug: string; name: string; lat?: number; lon?: number }
const FAMILIES = Object.values((site as unknown as { families?: Record<string, Family> }).families ?? {});
const PLACES = new Map((site.places as RawPlace[]).map((p) => [p.slug, p]));
const PEOPLE = Object.values(site.people).filter((p) => !p.living && p.gen >= 1);
const BY_SLUG = new Map(PEOPLE.map((p) => [p.slug, p]));
const BY_K = new Map(PEOPLE.map((p) => [p.k, p]));
const dead = (slug: string | null | undefined) => (slug && BY_SLUG.get(slug)) || null;

const exact = (d?: DateValue | null) => (d?.q === 'exact' && !d.uncertain && d.m && d.d ? { y: d.y, m: d.m, d: d.d } : null);
const known = (d?: DateValue | null) => (d?.q === 'exact' && !d.uncertain ? d.y : null);
const yearOf = (p: Person) => p.birth?.date.y ?? p.lifeEst?.from ?? p.death?.date.y ?? 9999 - p.gen * 200;
const older = (a: Person, b: Person) => yearOf(a) - yearOf(b) || b.k - a.k;

/** First given name, "" when it is not known. */
const first = (p: Person) => (p.given ?? '').split(/\s+/)[0].replace(/[(),?„“]/g, '');
const sameName = (p: Person) => p.sex + core.nameKey(first(p));
const spelling = new Map(core.countBy(PEOPLE.filter(first), sameName).map(([name, all]) => [name, core.countBy(all, first)[0][0]]));
/** The name in the spelling this family used most. */
const nameOf = (p: Person) => spelling.get(sameName(p)) ?? first(p);
/** Every ancestor's surname with its family, and how many of them carried it. */
const familyNames = surnameFamilies(PEOPLE.map((p) => p.surname ?? ''));
export const familyOf = (p: Person) => familyNames.get(plainSurname(p.surname)) ?? '';
const carried = new Map(core.countBy(PEOPLE.filter(familyOf), familyOf).map(([name, all]) => [name, all.length]));
export const carriers = (surname: string) => carried.get(familyNames.get(plainSurname(surname)) ?? plainSurname(surname)) ?? 0;
export { dead as ancestor };
export const shortName = (p: Person) => first(p) || who(p.slug)!.called;

/* ------------------------------------------------------------------ handwriting (scripts/pismo.mjs) */
const RECORD = new Map(site.records.map((rec) => [rec.key, rec]));
export interface Hand { person: Person; img: string; ratio: number; y?: number; quality: number }
const hands: Hand[] = [];
const ovals = new Map<string, string>();
for (const [id, { names }] of Object.entries(INK)) {
  for (const [field, { ink, who: slug }] of Object.entries(names)) {
    const person = dead(slug);
    if (!person || field === 'pricina') continue;
    if (!ovals.has(person.slug)) ovals.set(person.slug, `/img/p/${id}-${field}.webp`);
    if (ink) hands.push({ person, img: `/img/p/${id}-${field}.png`, ratio: ink[0] / ink[1], y: RECORD.get(id)?.y, quality: ink[2] });
  }
}

export interface Oval { kind: 'photo' | 'ink' | 'mono'; src: string; text: string }
/** What stands in a person's oval: their photo, else their name as the register wrote it, else initials. */
export function ovalOf(slug: string): Oval {
  const photo = portraitOf(slug)?.src, ink = ovals.get(slug);
  return { kind: photo ? 'photo' : ink ? 'ink' : 'mono', src: photo ?? ink ?? '', text: initials(who(slug)!.name) };
}
const alive = (slug?: string | null) => !!slug && isLivingSlug(slug);
/** A strip of an entry about this very person: one that only mentions them would pass for theirs. None where it could name someone living. */
export function cropOf(p: Person): { src: string; id: string } | null {
  const spouse = FAMILIES.some((f) => (f.father === p.slug && alive(f.mother)) || (f.mother === p.slug && alive(f.father)));
  if (spouse || alive(p.spouse) || alive(p.father) || alive(p.mother) || p.events.some((e) => alive(e.partner?.slug))) return null;
  const { key: own } = ownRecord(p) ?? {};
  for (const id of [own, ...p.events.map((e) => e.record)]) {
    const src = id && !RECORD.get(id)?.people?.some(isLivingSlug) && recordCrop(id);
    if (src) return { src, id };
  }
  return null;
}

/* ------------------------------------------------------------------ names */
export interface NameEntry { name: string; people: Person[]; kin: Relative[]; count: number; hands: Hand[] }
export const NAMES = (() => {
  const all = PEOPLE.filter(first).sort(older), { sibs, kids } = kinOf('cs');
  const kin = [...sibs, ...kids].filter((r) => !site.living[r.id] && /^\p{Lu}/u.test(r.given));   // the same people "Ukaž mi" counts in Strom
  const of = (sex: string): NameEntry[] => core.countBy(all.filter((p) => p.sex === sex), nameOf).map(([name, people]) => {
    const own = hands.filter((h) => h.person.sex === sex && nameOf(h.person) === name);
    const beside = kin.filter((r) => r.sex === sex && core.nameKey(r.given.split(' ')[0]) === core.nameKey(name));
    return { name, people, kin: beside, count: people.length + beside.length, hands: own.sort((a, b) => b.quality - a.quality).slice(0, 8).sort((a, b) => (a.y ?? 0) - (b.y ?? 0)) };
  }).sort((a, b) => b.count - a.count);
  const m = of('M'), f = of('F');
  const top = [m, f].map((x) => core.leaders(x.map(({ name, count }) => [name, count])));
  return all.length >= MIN.names && top[0] && top[1] ? { m, f, top: { m: top[0], f: top[1] } } : null;
})();

/* ------------------------------------------------------------------ work */
const jobs = new Map(PEOPLE.flatMap((p) => {
  const job = core.tradeOf(p.events.filter((e) => e.type === 'occupation').map((e) => e.text));
  return job ? [[p.slug, job] as const] : [];
}));
export const WORK = (() => {
  const all = PEOPLE.filter((p) => jobs.has(p.slug)).sort(older);
  if (all.length < MIN.jobs) return null;
  return core.countBy(all, (p) => jobs.get(p.slug)!.trade).map(([trade, people]) => ({
    trade: trade as core.Trade, count: people.length, words: core.countBy(people, (p) => jobs.get(p.slug)!.word).map(([word, own]) => ({ word, people: own })),
  }));
})();
/** The trade the sentence may name: a sole leader with at least three in ten. */
const LIVING = WORK && WORK[0].count > (WORK[1]?.count ?? 0) && WORK[0].count >= 0.3 * WORK.reduce((n, w) => n + w.count, 0) ? WORK[0].trade : null;
/** An occupation in the page's language, or as written, to be marked lang="cs". */
export function jobWord(word: string, lang: Lang) {
  const own = lang === 'cs' ? word : lang === 'sk' ? tradeSk(word) : null;
  return { text: own ?? word, cz: !own };
}

/* ------------------------------------------------------------------ house */
export interface House { place: string; cp: number; map?: string; people: Person[]; crops: string[] }
export const HOUSES: House[] = (() => {
  const lived = new Map(PEOPLE.map((p) => [p.k, new Set(p.events.flatMap((e) => (e.house && e.place && !e.placeUncertain ? [`${e.place}/${e.house}`] : [])))]));
  type Card = Site['houses']['domy'][number] & { mapa?: { obrazek?: string } | null };
  const maps = new Map((site.houses.domy as Card[]).map((h) => [`${h.place}/${h.cp}`, h.mapa?.obrazek]));
  return core.houseChains(lived).sort((a, b) => b.chain.length - a.chain.length || Number(!!maps.get(b.house)) - Number(!!maps.get(a.house))).slice(0, 5)
    .map(({ house, chain }) => {
      const [place, cp] = house.split('/'), people = chain.map((k) => BY_K.get(k)!).reverse();
      const crops = [...new Set(people.map((p) => cropOf(p)?.src).filter((x): x is string => !!x))];
      return { place: PLACES.get(place)?.name ?? place, cp: Number(cp), map: maps.get(house), people, crops };
    });
})();

/* ------------------------------------------------------------------ brides */
/** Where someone came from: only birth, baptism or a stated origin, never where they later lived. */
function originOf(p: Person) {
  for (const type of ['birth', 'baptism', 'origin']) for (const e of p.events) {
    const x = e.type === type && !e.placeUncertain && e.place ? PLACES.get(e.place) : null;
    if (x?.lat != null && x.lon != null) return x as RawPlace & core.At;
  }
  return null;
}
export interface Couple extends core.Bride { groom: Person; bride: Person; from: string }
export const BRIDES = (() => {
  const couples: Couple[] = FAMILIES.flatMap((f) => {
    const groom = dead(f.father), bride = dead(f.mother), a = groom && originOf(groom), b = bride && originOf(bride);
    return groom && bride && a && b ? [{ groom, bride, from: b.name, km: core.km(a, b), bearing: core.bearing(a, b) }] : [];
  });
  if (couples.length < MIN.couples) return null;
  return { couples, distance: core.distance(couples), same: couples.filter(core.sameVillage).length, far: couples.reduce((a, b) => (b.km > a.km ? b : a)) };
})();

/* ------------------------------------------------------------------ weddings */
export const WEDDINGS = (() => {
  const all = FAMILIES.flatMap((f) => {
    const day = exact(f.wedding?.date), pair = [dead(f.father), dead(f.mother)].filter((p): p is Person => !!p);
    return day && pair.length && ![f.father, f.mother].some((s) => s && isLivingSlug(s)) ? [{ ...day, pair }] : [];
  }).sort((a, b) => a.y - b.y);
  if (all.length < MIN.weddings) return null;
  const months = Array.from({ length: 12 }, (_, i) => all.filter((w) => w.m === i + 1));
  const leaders = core.leadingMonths(all.map((w) => w.m));
  return {
    count: all.length, months, leaders, open: leaders[0] ?? months.reduce((best, m, i) => (m.length > months[best].length ? i : best), 0) + 1,
    noneInLent: all.length >= MIN.lent && !all.some(core.closedSeason),
  };
})();

/* ------------------------------------------------------------------ old age */
export const AGES = (() => {
  const all = PEOPLE.flatMap((p) => {
    const age = exact(p.birth?.date) && exact(p.death?.date) ? ageAtDeath(p.birth!.date, p.death!.date) : null;
    return age && !age.approx ? [{ p, age: age.age }] : [];
  }).sort((a, b) => b.age - a.age);
  if (all.length < MIN.lives) return null;
  const from = Math.min(40, Math.floor(all.at(-1)!.age / 10) * 10), to = Math.max(90, Math.floor(all[0].age / 10) * 10);
  const steps = Array.from({ length: (to - from) / 10 + 1 }, (_, i) => ({ decade: from + i * 10, people: all.filter((x) => Math.floor(x.age / 10) === from / 10 + i) }));
  return { all, steps, ...core.reached(all.map((x) => x.age)), oldest: all[0], fullest: Math.max(...steps.map((s) => s.people.length)) };
})();

/* ------------------------------------------------------------------ causes of death */
export interface Death extends Cause { p: Person; ink?: CauseInk; age?: number }
export const CAUSES = (() => {
  const all: Death[] = PEOPLE.filter((p) => p.cause).map((p) => {
    const age = ageAtDeath(p.birth?.date, p.death?.date);
    return { ...p.cause!, p, ink: causeInk(p), age: age && !age.approx ? age.age : core.ageSaid(p.events.filter((e) => e.type === 'death').flatMap((e) => [e.text, ...(e.notes ?? [])]).join('; ')) };
  }).sort((a, b) => (a.y ?? 9999) - (b.y ?? 9999));
  if (all.length < MIN.causes) return null;
  const lead = core.leadingCause(all.map((x) => x.group), Object.keys(CAUSE.cs));
  const best = (list: Death[]) => [...list].sort((a, b) => (b.ink?.quality ?? 0) - (a.ink?.quality ?? 0));
  const first = best(all.filter((x) => x.group === lead)).slice(0, 6), others = all.filter((x) => x.group !== lead);
  const kinds = core.countBy(best(others), (x) => x.id).map(([, x]) => x);   // one of each cause before a second of any
  const second = kinds.flatMap((x) => x.slice(0, 1)).concat(kinds.flatMap((x) => x.slice(1))).slice(0, 8);
  const byYear = (list: Death[]) => list.sort((a, b) => (a.y ?? 9999) - (b.y ?? 9999));
  const unborn = all.flatMap(({ p }) => {
    const died = p.sex === 'M' && exact(p.death?.date);
    return died ? PEOPLE.filter((x) => x.father === p.slug).flatMap((child) => {
      const born = exact(child.birth?.date), months = born && core.bornAfter(died, born);
      return months ? [{ father: p, child, months }] : [];
    }) : [];
  });
  return {
    all, lead, first: byYear(first), second: byYear(second),
    kinds: all.length > first.length + second.length ? core.countBy(all, (x) => x.id) : [],   // more than the page can show in words: a list to press
    of: PEOPLE.filter((p) => p.cause || (p.death?.date.y && p.death.date.q !== 'after')).length, unborn: unborn[0],
  };
})();

/* ------------------------------------------------------------------ memory */
export const MEMORY = (() => {
  const lives = new Map(PEOPLE.flatMap((p) => {
    const from = known(p.birth?.date), to = known(p.death?.date);
    return from && to ? [[p.k, { from, to }] as const] : [];
  }));
  const chain = core.relay(lives, Array.from({ length: 14 }, (_, i) => i + 2));
  if (chain.length < MIN.relay) return null;
  const all = chain.map((k) => ({ p: BY_K.get(k)!, ...lives.get(k)! }));
  const start = all.at(-1)!.from, span = all[0].to - start, x = (y: number) => ((y - start) / span) * 100;
  return { start, lives: all.map((l, i) => {
    const next = all[i + 1], until = next && Math.min(next.to, l.to);
    return { p: l.p, left: x(l.from), width: x(l.to) - x(l.from), shared: next ? { years: until - l.from, left: x(l.from), width: x(until) - x(l.from) } : null };
  }) };
})();

/* ------------------------------------------------------------------ surnames (koreny.json) */
/** Surnames by how they arose, the most common way first and the unexplained last. */
export const ORIGINS = core.countBy([...site.names.prijmeni].sort((a, b) => carriers(b.jmeno) - carriers(a.jmeno) || a.jmeno.localeCompare(b.jmeno, 'cs')), (n) => core.originOf(n.typ))
  .sort((a, b) => Number(a[0] === 'unknown') - Number(b[0] === 'unknown'));
const fromWhat = (() => {
  const [a, b] = ORIGINS.filter(([o]) => o !== 'unknown');
  return a && a[1].length >= 3 && a[1].length > (b?.[1].length ?? 0) ? a[0] : null;
})();

/** Enough of the family is known for the page to say something; otherwise it stays the plain Zajímavosti. */
export const UNAS = [NAMES, WORK, HOUSES.length, BRIDES, WEDDINGS, AGES, MEMORY].filter(Boolean).length >= MIN.chapters;

/* ------------------------------------------------------------------ sentences and people on the page */
/** A sentence with its *bold* words as HTML; {placeholders} left by t() take ready HTML. */
export const sentence = (text: string, html: Record<string, string> = {}) =>
  esc(text).replace(/\*([^*]+)\*/g, '<b>$1</b>').replace(/<b>(\w) /g, '<b>$1\u00a0').replace(/\{(\w+)\}/g, (m, name: string) => html[name] ?? m);
export const whoLink = (p: Person, lang: Lang) => `<a class="un-who" href="${link.person(lang, p.slug)}" data-who="${p.slug}">${esc(shortName(p))}</a>`;

export interface Chapter { id: string; label: string; says: string }
/** The chapters this family has, each with its sentence, in page order. */
export function chapters(lang: Lang): Chapter[] {
  const t = useT(lang), out: Chapter[] = [];
  const add = (id: string, label: Key, says: string) => out.push({ id, label: t(label), says: sentence(says) });
  if (NAMES) add('jmeno', 'unas.nav_names', t('unas.names', { m: NAMES.top.m.join(t('unas.or')), f: NAMES.top.f.join(t('unas.or')) }));
  if (site.names.prijmeni.length) add('prijmeni', 'unas.nav_surnames', fromWhat ? ORIGIN[lang][fromWhat][0] : t('unas.surnames_any'));
  if (WORK) add('prace', 'unas.nav_work', LIVING ? TRADE[lang][LIVING][0] : t('unas.work_any'));
  if (HOUSES.length) add('dum', 'unas.nav_house', t.n('unas.house', HOUSES[0].people.length, { w: numberWord(HOUSES[0].people.length, lang) }));
  if (BRIDES) add('nevesta', 'unas.nav_brides', t(`unas.brides_${BRIDES.distance}`));
  if (WEDDINGS) add('svatba', 'unas.nav_weddings', WEDDINGS.leaders.length ? t('unas.weddings', { month: WEDDINGS.leaders.map((m) => inMonth(m, lang)).join(t('unas.and')) }) : t('unas.weddings_any'));
  if (AGES) add('stari', 'unas.nav_age', t(`unas.age_${AGES.share}`, { decade: decadeWord(AGES.decade, lang) }));
  if (CAUSES) add('smrt', 'unas.nav_cause', CAUSES.lead ? CAUSE[lang][CAUSES.lead] : t('unas.cause_any'));
  if (MEMORY) add('pamet', 'unas.nav_memory', t.n('unas.memory', MEMORY.lives.length, { w: numberWord(MEMORY.lives.length, lang), y: MEMORY.start }));
  if (FACTS.length) add('jednou', 'unas.nav_once', t('unas.once'));
  return out;
}
