// Tasks and requests (Úkoly a žádosti): data/archivni_dotazy.md through tools/export_ukoly.py.
import { site } from './site';
import { plainHtml } from './plain';
import type { Lang } from '../i18n';

export type TaskStatus = 'zadano' | 'odeslano' | 'koncept' | 'napad' | 'vyrizeno';
export interface Task {
  id: string; title: string; status: TaskStatus; people: string[]; owners: string[];
  who: string; to: string; sent: string; remind: string;
  notes: { kind: 'li' | 'box' | 'p'; done: boolean; text: string }[];
  letters: string[];
}
export const STATUSES: TaskStatus[] = ['zadano', 'odeslano', 'koncept', 'napad', 'vyrizeno'];
export const TASKS: Task[] = ((site as unknown as { ukoly?: Task[] }).ukoly ?? [])
  .slice().sort((a, b) => STATUSES.indexOf(a.status) - STATUSES.indexOf(b.status));
export const byStatus = STATUSES.map((status) => ({ status, items: TASKS.filter((x) => x.status === status) })).filter((g) => g.items.length);
/** Tasks about an ancestor. */
export const tasksOf = (slug: string) => TASKS.filter((x) => x.people.includes(slug));
/** Tasks about a living relative, then the unfinished ones that relative looks after. */
export const tasksFor = (slug: string) => TASKS.filter((x) => x.people.includes(slug) || (x.owners.includes(slug) && x.status !== 'vyrizeno'));
/** Everyone with a task, in the order of the tree (nearest generation first). */
export const taskPeople = [...new Set(TASKS.flatMap((x) => x.people))]
  .sort((a, b) => (site.people[a]?.k ?? 1e9) - (site.people[b]?.k ?? 1e9));

/** A note as HTML: plain words like the rest of the site, plus **bold**. */
export const noteHtml = (text: string, lang: Lang) => text.split('**')
  .map((s, i) => (i % 2 ? `<strong>${plainHtml(s, lang)}</strong>` : plainHtml(s, lang))).join('');
