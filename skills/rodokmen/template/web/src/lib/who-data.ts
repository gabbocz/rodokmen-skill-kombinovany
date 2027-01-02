// What the quick look at a person says (lib/who-card.ts): the life in at most four sentences, the ones their page tells.
import { site } from './site';
import { cropOf } from './unas';
import { moments } from './moments';
import { portraitOf, records, relationText, who, yearsOf } from './people';
import { link } from './links';
import { useT, type Key, type Lang } from '../i18n';
import type { WhoCard } from './who-card';

export function whoData(slug: string, lang: Lang): WhoCard {
  const t = useT(lang), w = who(slug)!, p = site.people[slug];
  const card: WhoCard = { n: w.name, y: yearsOf(w, lang), h: link.person(lang, slug), pic: portraitOf(slug)?.src, r: relationText('nobody', slug, lang)?.[0] };
  if (!p || p.living) return card;
  const life = moments(p, lang).filter((m) => m.head), wed = life.find((m) => m.kind === 'marriage');
  card.s = life.filter((m) => m.kind !== 'marriage' || m === wed).slice(0, 4).map((m) => {
    const more = m.kind === 'marriage' || m.kind === 'death' ? m.text[0] ?? '' : '';
    return `${m.year ? `<span class="num">${m.approx || m.uncertain ? '~' : ''}${m.year}</span> ` : ''}${m.head}${more && more.length < 200 ? ` <small>${more}</small>` : ''}`;
  });
  const crop = card.pic ? null : cropOf(p), from = crop && records.get(crop.id);
  if (crop && from) card.z = [crop.src, [t(`rec.kind_${from.kind}` as Key), from.y].filter(Boolean).join(' '), link.record(lang, crop.id), crop.id];
  return card;
}
