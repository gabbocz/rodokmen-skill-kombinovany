// Which houses have a page of their own (/misto/<village>/dum-<number>/): every house in data/domy.json, and any other
// house number the ancestors' records name at least twice. Only the data, so links.ts can ask.
import { site, type LifeEvent, type Person } from './site';
import { numbersOf } from './house-text.ts';

export type HouseData = (typeof site.houses.domy)[number] & {
  doba?: string; kontext?: string; lat?: number; lon?: number;
  mapa?: { obrazek?: string; popis?: string; zdroj?: string; odkaz?: string; georef?: unknown } | null;
  udalosti?: { rok?: number; co: string; zdroj?: string }[];
};
export interface Later { place?: string; cp: string | number; text: string }
export interface HouseKey { place: string; cp: string; data?: HouseData; later?: Later[]; events: { p: Person; e: LifeEvent }[] }

// "5/7" is house 5 at street number 7; of "94, 176" the first number names the page and the others lead to it
const cpSlug = (cp: string | number) => (numbersOf(cp)[0] ?? '').toLowerCase().replace(/\/.*$/, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const key = (place: string, cp: string | number) => `${place}/${cpSlug(cp)}`;

export const HOUSE_KEYS: Map<string, HouseKey> = (() => {
  const all = new Map<string, HouseKey>(), villages = new Set(site.places.map((p) => p.slug));
  const at = (place: string, cp: string | number) => { const k = key(place, cp); return all.get(k) ?? all.set(k, { place, cp: String(cp), events: [] }).get(k)!; };
  for (const h of site.houses.domy as HouseData[]) if (h.place && h.cp) {
    const x = at(h.place, h.cp); x.data ??= h;
    for (const n of numbersOf(h.cp)) if (!all.has(key(h.place, n))) all.set(key(h.place, n), x);
  }
  for (const h of (site.houses as unknown as { pozdejsi?: Later[] }).pozdejsi ?? []) if (h.place && h.cp) { const x = at(h.place, h.cp); (x.later ??= []).push(h); }
  for (const p of Object.values(site.people)) {
    if (p.living) continue;
    for (const e of p.events) if (e.house && e.place && !e.placeUncertain) at(e.place, e.house).events.push({ p, e });
  }
  for (const [k, h] of all) if (!cpSlug(h.cp) || !villages.has(h.place) || (!h.data && !h.later && h.events.length < 2)) all.delete(k);
  return all;
})();
export const houseKey = (place: string | null | undefined, cp: string | number | null | undefined) => (place && cp ? HOUSE_KEYS.get(key(place, cp)) ?? null : null);
export const housePath = (h: HouseKey) => `/misto/${h.place}/dum-${cpSlug(h.cp)}/`;
export const HOUSES = [...new Set(HOUSE_KEYS.values())];
export const housesOf = (place: string) => HOUSES.filter((h) => h.place === place)
  .sort((a, b) => Number(!!b.data) - Number(!!a.data) || b.events.length - a.events.length || parseInt(a.cp, 10) - parseInt(b.cp, 10));
