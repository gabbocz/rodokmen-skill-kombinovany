// "U nás v rodině": the switches (names, trades, houses, months) and the small card of a pressed person. Without this script every person is a plain link to their page.
import { whoCardHtml, type WhoCard } from '../lib/who-card';
import { esc } from '../lib/plain';
import { whoPanel } from './who-card';

const all = <T extends HTMLElement>(css: string, root: ParentNode = document) => [...root.querySelectorAll<T>(css)];
const page = document.querySelector<HTMLElement>('.un-page')!, chapters = all('.un-chapters > section');
const { people, words: W } = JSON.parse(document.getElementById('un-people')!.textContent!) as { people: Record<string, WhoCard>; words: { close: string; open: string; also: string } };
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ------------------------------------------------------------------ switches */
function open(id: string) {
  const pane = document.getElementById(id), own = pane?.parentElement?.closest<HTMLElement>('.un-switch');
  if (!pane || !own) return;
  const mine = (el: HTMLElement) => el.parentElement!.closest('.un-switch') === own;
  all('.un-pane', own).filter(mine).forEach((p) => { p.hidden = p !== pane; });
  all('[data-pane]', own).filter(mine).forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.pane === id)));
}
/** Open every pane this stands in. */
function reveal(el: HTMLElement) {
  const panes: string[] = [];
  for (let p = el.closest<HTMLElement>('.un-pane'); p; p = p.parentElement!.closest<HTMLElement>('.un-pane')) panes.push(p.id);
  panes.reverse().forEach(open);
}
/** A link to a surname (#novak) from another page. */
function fromHash() {
  const at = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1))), pane = at && at.closest<HTMLElement>('.un-pane');
  if (!pane || !page.contains(pane)) return;
  reveal(at);
  pane.scrollIntoView({ block: 'center' });
}
fromHash();
addEventListener('hashchange', fromHash);

page.addEventListener('click', (e) => {
  const b = (e.target as HTMLElement).closest<HTMLElement>('[data-pane]');
  if (!b) return;
  const again = b.classList.contains('un-word') && b.getAttribute('aria-pressed') === 'true';   // a second press goes back
  open(again ? b.closest<HTMLElement>('.un-switch')!.dataset.default! : b.dataset.pane!);
  const pane = document.getElementById(b.dataset.pane!)!;   // what opened may lie under a long list of words
  if (!again && pane.getBoundingClientRect().top > innerHeight - 160) pane.scrollIntoView({ block: 'nearest', behavior: calm ? 'auto' : 'smooth' });
});

/* ------------------------------------------------------------------ the quick card */
const marks = (slug: string, root: ParentNode = page) => all(`[data-who="${CSS.escape(slug)}"]`, root);
const unmark = () => all('.is-on', page).forEach((m) => m.classList.remove('is-on'));
const panel = whoPanel(W.close, unmark);

function show(from: HTMLElement, keyboard: boolean) {
  const slug = from.dataset.who!, here = from.closest('.un-chapters > section');
  const also = chapters.filter((x) => x !== here && marks(slug, x).length);
  panel.close();
  panel.open(whoCardHtml(people[slug], W, {
    slug, foot: also.length ? `<p class="wc-more">${esc(W.also)} ${also.map((x) => `<a href="#${x.id}" data-also="${esc(slug)}">${esc(x.dataset.label)}</a>`).join(', ')}</p>` : '',
  }), from, { beside: true, keyboard, preview: people[slug].h });
  marks(slug).forEach((m) => m.classList.add('is-on'));
  const viewer = document.documentElement.dataset.viewer;
  if (viewer) (window as unknown as { ftApplyViewer(id: string): void }).ftApplyViewer(viewer);
}
panel.el.addEventListener('click', (e) => {
  const a = (e.target as HTMLElement).closest<HTMLAnchorElement>('[data-also]');
  if (a) { e.preventDefault(); goTo(a.dataset.also!, document.getElementById(a.hash.slice(1))!); }
});

/** The same person in another chapter: open the panes they are in, bring them into view, ring them. */
function goTo(slug: string, section: HTMLElement) {
  panel.close();
  const seen = marks(slug, section), mark = seen.find((m) => m.offsetParent) ?? seen.find((m) => !m.closest('.un-scene')) ?? seen[0];
  reveal(mark);
  marks(slug).forEach((m) => m.classList.add('is-on'));
  mark.scrollIntoView({ block: 'center', behavior: calm ? 'auto' : 'smooth' });
  mark.focus({ preventScroll: true });
}

page.addEventListener('click', (e) => {
  if (e.defaultPrevented || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;   // a new tab stays a new tab
  const a = (e.target as HTMLElement).closest<HTMLElement>('[data-who]');
  if (!a) return;
  e.preventDefault();
  show(a, !e.detail);
});
