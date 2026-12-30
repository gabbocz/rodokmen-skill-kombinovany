// The relatives beside the direct line: brothers and sisters of ancestors and their children, dead and living, once per language.
import { site } from './site';
import { who, yearsOf } from './people';
import { sortKin, type Found, type Kin } from './tree-kin';
import { yearShort, type DateValue } from './dates';
import { link } from './links';
import { useT, type Lang } from '../i18n';

function yearsFrom(b: DateValue | null, d: DateValue | null, lang: Lang) {
  const t = useT(lang);
  if (b && d) return b.y === d.y ? yearShort(b, lang) : `${yearShort(b, lang)}–${yearShort(d, lang)}`;
  if (b) return t('tree.born', { y: yearShort(b, lang) });
  return d ? t('tree.died', { y: yearShort(d, lang) }) : '';
}

const kinCache = new Map<Lang, Kin>();
export function kinOf(lang: Lang): Kin {
  const hit = kinCache.get(lang);
  if (hit) return hit;
  const t = useT(lang);
  const found: Found[] = (site.kin ?? []).map((x) => ({
    id: x.id, sex: x.sex, parents: x.rodice, name: x.n || t('tree.unnamed'), given: x.n.split(' ')[0] || t('tree.unnamed'),
    half: x.half, born: x.born?.y ?? null, yrs: x.stillborn ? t('tree.stillborn') : yearsFrom(x.born, x.died, lang), unsure: x.st === 'doc' ? undefined : x.st,
  }));
  for (const [slug, l] of Object.entries(site.living)) {
    if (!l.parents?.length) continue;
    const w = who(slug)!, y = l.years.match(/\d{4}/)?.[0];
    found.push({
      id: slug, sex: l.sex, name: w.name, given: w.called, born: y ? Number(y) : null, yrs: yearsOf(w, lang), url: link.person(lang, slug),
      parents: l.parents.map((r) => (!r ? null : r.k === 'a' ? site.people[r.s]?.k ?? null : r.s)),
    });
  }
  const slots = new Map<number, number>(Object.values(site.people).filter((p) => p.k).map((p) => [p.k, p.k]));
  for (const [slot, slug] of Object.entries(site.aliases ?? {})) if (site.people[slug]) slots.set(Number(slot), site.people[slug].k);
  const kin = sortKin(found, slots);
  kinCache.set(lang, kin);
  return kin;
}
