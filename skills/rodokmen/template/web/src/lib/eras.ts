// Eras and history events for the build: doby.json (texts, images, sources) + timeline.events from site.json,
// each event in the era its date falls in, or the one it names where eras overlap (eras-core.ts). Era pages, the timeline and links read this.
import doby from '../data/doby.json';
import { site, type TimelineEvent } from './site';
import { ERA_SPANS, dec, eraIdAt } from './eras-core';
import { who } from './people';
import { localized, type Localized } from './translations';
import type { Lang } from '../i18n';

export interface EraImage { key: string; soubor: string; popis: string; autor?: string; datum?: string; licence?: string; zdroj_url?: string }
export interface Era {
  id: string; i: number; name: string; roky: string; perex: string; text: string[]; misto?: string;
  a: number; b: number;            // decimal start and end
  y: number;                       // the year "who was alive" is counted for (doby.json "d")
  images: EraImage[];
  sources: { t: string; url?: string; typ?: string }[];
}
export interface EraEvent extends TimelineEvent { n: number; x: number; era: string; y: number }

interface DobyEra { id: string; nazev: string; roky: string; d: string; perex: string; text: string[]; misto?: string; obrazky?: string[]; zdroje?: { t: string; url?: string; typ?: string }[] }
const D = doby as unknown as { epochy: DobyEra[]; obrazky: Record<string, Omit<EraImage, 'key'>>; uvod?: string[]; zdroje?: string[] };

export const ERAS: Era[] = ERA_SPANS.map((s) => ({ s, e: D.epochy.find((x) => x.id === s.id)! })).map(({ s, e }, i) => ({
  id: e.id, i, name: e.nazev, roky: e.roky, perex: e.perex, text: e.text ?? [], misto: e.misto,
  a: s.a, b: s.b,
  y: Number(String(e.d).slice(0, 4)),
  images: (e.obrazky ?? []).filter((k) => D.obrazky[k]).map((k) => ({ key: k, ...D.obrazky[k] })),
  sources: e.zdroje ?? [],
}));
export const eraById = new Map(ERAS.map((e) => [e.id, e]));
/** A period image from doby.json by key (stories and the home page borrow them), with its credit fields and the
 *  caption in the page's language when preklady/doby.en.json has one. */
export const dobyImage = (key: string, lang: Lang = 'cs'): Localized<EraImage> | null =>
  (D.obrazky[key] ? localized(`doby:img:${key}`, { key, ...D.obrazky[key] }, lang) : null);
export const dobyIntro = D.uvod ?? [];

export type EraL = Era & { cz: boolean; draft: boolean; images: Localized<EraImage>[] };
/** An era with its name and texts in the page's language (a translation when there is one). */
export function eraIn(e: Era, lang: Lang): EraL {
  const l = localized(`doby:era:${e.id}`, { nazev: e.name, perex: e.perex, text: e.text, misto: e.misto }, lang);
  return { ...e, name: l.nazev, perex: l.perex, text: l.text, misto: l.misto, cz: l.cz, draft: l.draft,
    images: e.images.map((im) => dobyImage(im.key, lang)!) };
}
export const erasIn = (lang: Lang) => ERAS.map((e) => eraIn(e, lang));

export const EVENTS: EraEvent[] = site.timeline.events
  .filter((e) => e.date)
  .map((e) => ({ ...e, x: dec(e.date!), y: e.date!.y, era: eraIdAt(dec(e.date!), e.epocha), n: 0 }))
  .sort((a, b) => a.x - b.x)
  .map((e, n) => ({ ...e, n }));

export const eventsOf = (id: string) => EVENTS.filter((e) => e.era === id);

/** doby.json "misto" still names people by their tree number ("{120}"), the timeline by slug ("{slug}"); both
 *  resolve to a person here. */
const byK = new Map(Object.values(site.people).map((p) => [String(p.k), p.slug]));
export function refSlug(ref: string): string | null {
  if (/^\d+$/.test(ref)) return byK.get(ref) ?? null;
  return who(ref) ? ref : null;
}
