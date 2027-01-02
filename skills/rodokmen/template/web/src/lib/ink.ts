// The words scripts/pismo.mjs cut out of the registers, and the causes of death among them.
import { site, type Cause, type Person } from './site';
import { linesOf } from './unas-core';
import type { Lang } from '../i18n';

type Ink = Record<string, { names: Record<string, { who: string; ink?: [number, number, number] }> }>;
export const INK = Object.values(import.meta.glob('../generated/pismo.json', { import: 'default', eager: true }) as Record<string, Ink>)[0] ?? {};

export interface CauseInk { img: string; ratio: number; lines: number; quality: number }
const inks = new Map(Object.entries(INK).flatMap(([id, { names }]) => {
  const { who, ink } = names.pricina ?? {}, cause = who && site.people[who]?.cause;
  return cause?.written && ink ? [[who, { img: `/img/p/${id}-pricina.png`, ratio: ink[0] / ink[1], lines: linesOf(cause.written, ink[0] / ink[1]), quality: ink[2] }] as const] : [];
}));
export const causeInk = (p: Person): CauseInk | undefined => inks.get(p.slug);

/** The register's own words, when they are not simply the name already shown. */
export const causeWritten = (c: Cause, shown: string) => (c.written?.toLowerCase() === shown.toLowerCase() ? undefined : c.written);

/** The cause in the page's language, or in Czech, to be marked lang="cs". */
export const causeName = ({ name }: Cause, lang: Lang) => ({ text: name[lang] ?? name.cs ?? '', cz: lang !== 'cs' && !name[lang] });
