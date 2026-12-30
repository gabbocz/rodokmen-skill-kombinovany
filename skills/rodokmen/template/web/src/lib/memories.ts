// Who told a family memory, as the credit under the quote ("Vypráví maminka Jana"): the person page,
// Vzpomínky and the home page all use it, so a credit reads the same everywhere. The relation word sits in a
// data-rel="mem:<teller>" span that person.ts swaps per viewer (people.ts addMemRel fills those keys); for "one of us
// three" it stays hidden for the cold visitor, as it would not read as a credit.
import { relationText, ROOTS, who } from './people';
import { site, type Memory } from './site';
import { link } from './links';
import { esc } from './plain';
import type { Lang } from '../i18n';

export function memoryCredit(teller: { slug?: string; name?: string }, lang: Lang): string {
  const w = who(teller.slug);
  if (!w) return esc(teller.name ?? '');
  const rel = ROOTS.includes(w.slug) ? undefined : relationText('nobody', w.slug, lang)?.[0];
  return `<span class="mem-rel" data-rel="mem:${w.slug}"${rel ? '' : ' hidden'}>${esc(rel ?? '')}</span> <a href="${link.person(lang, w.slug)}">${esc(w.called)}</a>`;
}

/** The memory that opens a person's page: about them alone before a shared one, then one that names them, then the
 *  fullest that still reads as a paragraph. */
export function leadMemory(slug: string): Memory | undefined {
  const given = (site.people[slug]?.given ?? '').split(' ')[0].slice(0, 4);
  const fit = (m: Memory) => m.people.length * 1000 - (given.length > 2 && m.text.includes(given) ? 500 : 0) - m.text.length;
  return (site.memories ?? []).filter((m) => m.people.includes(slug) && m.text.length >= 30 && m.text.length <= 420).sort((a, b) => fit(a) - fit(b))[0];
}
