// The ancestor the home page introduces each day: someone with a face, else with their own name in a register, and
// one human sentence. The build renders a pool from every line; scripts/home.ts shows the visitor's day and only
// people the visitor descends from. A family without any picture yet meets people by what is known about them.
import { isLivingSlug, knownAncestors, portraitOf, records, VIEWER_IDS } from './people';
import { site, type Person, type RecordEntry } from './site';
import { under } from './home-data';
import { leadMemory } from './memories';
import { moments } from './moments';
import { nameBox } from './reading';

export interface Meeting { p: Person; portrait: string | null; entry: RecordEntry | null; viewers: string[] }
const PER_LINE = 8;

/** The same shuffle on every build, so the days do not walk down one line. */
const mixed = (s: string) => [...s].reduce((h, c) => Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0, 2166136261);

export function meetings(): Meeting[] {
  const dead = knownAncestors().filter((p) => !isLivingSlug(p.slug));
  const own = (p: Person) => p.records.map((k) => records.get(k)).find((r) => r?.img && nameBox(r, p.slug)) ?? null;
  const all = dead.map((p) => ({ p, portrait: portraitOf(p.slug)?.src ?? null, entry: own(p) }));
  const seen = all.filter((x) => x.portrait || x.entry);
  const recalled = all.filter((x) => leadMemory(x.p.slug));
  const from = seen.length ? seen : recalled.length ? recalled : all.filter((x) => moments(x.p, 'cs').some((m) => m.kind !== 'death' && m.head.includes('<b>')));
  const lines = Map.groupBy(from, (x) => x.p.line ?? 0);
  const strength = (x: (typeof all)[number]) => (leadMemory(x.p.slug) ? 2 : 0) + (x.portrait ? 1 : 0);
  return [...lines.values()].flatMap((l) => l.sort((a, b) => strength(b) - strength(a) || mixed(a.p.slug) - mixed(b.p.slug)).slice(0, PER_LINE))
    .sort((a, b) => mixed(a.p.slug) - mixed(b.p.slug))
    .map((x) => ({ ...x, viewers: VIEWER_IDS.filter((id) => {
      const anchors = site.viewers.find((v) => v.id === id)?.anchors ?? [];
      return !anchors.length || anchors.some((a) => under(x.p.k, a));
    }) }));
}
