// The five destinations. Paths are Czech and shared by all languages (/sk/ or /en/ in
// front). A sixth tab is never added: new content gets a slot inside one of these.
import type { Key } from '../i18n';
import { ARCHIVE_TABS, STORY_TABS } from './sections';

export type NavId = 'home' | 'tree' | 'stories' | 'places' | 'archive';

export const NAV: { id: NavId; path: string; label: Key }[] = [
  { id: 'home', path: '/', label: 'nav.home' },
  { id: 'tree', path: '/strom/', label: 'nav.tree' },
  { id: 'stories', path: STORY_TABS[0].path, label: 'nav.stories' },
  { id: 'places', path: '/mista/', label: 'nav.places' },
  { id: 'archive', path: ARCHIVE_TABS[0].path, label: 'nav.archive' },
];
