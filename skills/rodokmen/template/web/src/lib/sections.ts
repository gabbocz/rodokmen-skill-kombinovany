// The tabs of Příběhy that have something in them, in order. A family without stories, memories or enough for "U nás v
// rodině" gets no empty tab, and the menu, the phone bar and the home card all open the first one there is.
import { site } from './site';
import { FACTS } from './facts';
import { LIVED, STORIES } from './stories';
import { UNAS } from './unas';
import type { Key } from '../i18n';

export interface Tab { id: string; label: Key; path: string }
const all: (Tab & { has: boolean })[] = [
  { id: 'facts', label: 'unas.title', path: '/pribehy/zajimavosti/', has: UNAS || FACTS.length > 0 || site.names.prijmeni.length > 0 },
  { id: 'lines', label: 'sub.stories_lines', path: '/pribehy/', has: STORIES.length + LIVED.length > 0 },
  { id: 'memories', label: 'sub.stories_memories', path: '/pribehy/vzpominky/', has: (site.memories ?? []).length > 0 },
  { id: 'times', label: 'sub.stories_times', path: '/pribehy/doby/', has: true },
];
export const STORY_TABS: Tab[] = all.filter((x) => x.has);
export const ARCHIVE_TABS: Tab[] = [
  { id: 'records', label: 'sub.archive_records', path: '/archiv/zapisy/' },
  { id: 'photos', label: 'sub.archive_photos', path: '/archiv/fotky/' },
  { id: 'open', label: 'sub.archive_open', path: '/archiv/hledame/' },
  { id: 'tasks', label: 'sub.archive_tasks', path: '/archiv/ukoly/' },   // ours
  { id: 'news', label: 'sub.archive_news', path: '/archiv/co-pribylo/' },
];
