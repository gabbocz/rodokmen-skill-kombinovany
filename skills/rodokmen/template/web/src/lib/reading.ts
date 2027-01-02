// A register entry as the picture of a moment: where the person's own name stands on it, and what it says in a
// sentence or two. Both come from the lists `npm run data` writes; without them the strip shows the boxed entry.
import { INK } from './ink';
import { plainHtml, sentences } from './plain';
import { fittingFields, type Marked } from './spots';
import type { RecordEntry } from './site';

type Box = [number, number, number, number];
const lists = <T,>(m: Record<string, unknown>) => (Object.values(m)[0] ?? {}) as T;
const SIZES = lists<Record<string, [number, number]>>(import.meta.glob('../generated/scans.json', { import: 'default', eager: true }));
const MARKS = lists<Record<string, Marked>>(import.meta.glob('../generated/pole_zapisu.json', { import: 'default', eager: true }));

export function nameBox(r: RecordEntry, slug: string): Box | undefined {
  const size = SIZES[r.key], field = Object.entries(INK[r.key]?.names ?? {}).find(([, n]) => n.who === slug)?.[0];
  return size && field ? fittingFields(MARKS[r.key], size).find((f) => f.id === field)?.boxes[0] : undefined;
}

export function says(r: RecordEntry, most: number): { html: string; more: boolean } {
  const all = sentences(r.cs || r.summary || ''), some = all.slice(0, most);
  return { html: plainHtml(some.join(' '), 'cs'), more: all.length > some.length };
}
