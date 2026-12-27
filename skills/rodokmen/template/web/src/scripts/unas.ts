// "U nás v rodině": the switches (names, trades, houses, months), the small card of a pressed person, the thread on the
// left that follows the reader. Without this script every person is a plain link to their page.
import type { Card } from '../lib/unas';

const all = <T extends HTMLElement>(css: string, root: ParentNode = document) => [...root.querySelectorAll<T>(css)];
const page = document.querySelector<HTMLElement>('.un-page')!, chapters = all('.un-chapters > section');
const box = document.getElementById('un-card')!;
const people = JSON.parse(document.getElementById('un-people')!.textContent!) as Record<string, Card>;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ------------------------------------------------------------------ switches */
function open(id: string) {
  const pane = document.getElementById(id), own = pane?.parentElement?.closest<HTMLElement>('.un-switch');
  if (!pane || !own) return;
  const mine = (el: HTMLElement) => el.parentElement!.closest('.un-switch') === own;
  all('.un-pane', own).filter(mine).forEach((p) => { p.hidden = p !== pane; });
  all('[data-pane]', own).filter(mine).forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.pane === id)));
}
page.addEventListener('click', (e) => {
  const b = (e.target as HTMLElement).closest<HTMLElement>('[data-pane]');
  if (!b) return;
  const again = b.classList.contains('un-word') && b.getAttribute('aria-pressed') === 'true';   // a second press goes back
  open(again ? b.closest<HTMLElement>('.un-switch')!.dataset.default! : b.dataset.pane!);
});

/* ------------------------------------------------------------------ the card */
function el(tag: string, props: Record<string, string | undefined> = {}, ...kids: (Node | string)[]) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) if (v !== undefined) n.setAttribute(k, v);
  n.append(...kids);
  return n;
}
const marks = (slug: string, root: ParentNode = page) => all(`[data-who="${CSS.escape(slug)}"]`, root);

function show(from: HTMLElement) {
  const slug = from.dataset.who!, p = people[slug], here = from.closest('.un-chapters > section');
  const oval = el('span', { class: `un-oval is-${p.o.kind}`, style: p.l, 'aria-hidden': 'true' }, p.o.src ? el('img', { src: p.o.src, alt: '' }) : p.o.text);
  const rel = el('span', { 'data-rel': slug }, p.r);
  rel.hidden = !p.r;
  const life = [p.j ? el('span', { lang: p.j.cz ? 'cs' : undefined }, p.j.t) : '', p.p ?? ''].filter(Boolean).flatMap((x, i) => (i ? [' · ', x] : [x]));
  const also = chapters.filter((s) => s !== here && marks(slug, s).length);
  const x = el('button', { type: 'button', class: 'pop-x', 'aria-label': box.dataset.close }, '×');
  x.addEventListener('click', () => box.hidePopover());
  box.replaceChildren(x,
    el('div', { class: 'un-card-h' }, oval, el('div', {}, el('b', {}, p.n), el('span', { class: 'num' }, p.y), rel)),
    ...(life.length || p.m ? [el('p', {}, ...life, ...(life.length && p.m ? [el('br')] : []), p.m ?? '')] : []),
    ...(p.z ? [el('figure', {}, el('img', { src: p.z[0], alt: '' }), el('figcaption', {}, p.z[1]))] : []),
    ...(also.length ? [el('p', { class: 'un-also' }, `${box.dataset.also} `, ...also.flatMap((s, i) => {
      const a = el('a', { href: `#${s.id}` }, s.dataset.label!);
      a.addEventListener('click', (e) => { e.preventDefault(); goTo(slug, s); });
      return i ? [', ', a] : [a];
    }))] : []),
    el('a', { class: 'more', href: p.h }, box.dataset.open!, el('span', { class: 'arrow', 'aria-hidden': 'true' })));
  marks(slug).forEach((m) => m.classList.add('is-on'));
  const viewer = document.documentElement.dataset.viewer;
  if (viewer) (window as unknown as { ftApplyViewer(id: string): void }).ftApplyViewer(viewer);
  box.style.left = box.style.top = '';
  box.showPopover();
  x.focus({ preventScroll: true });   // the card is at the end of the page; closing it returns the focus by itself
  if (innerWidth >= 768) {
    const r = from.getBoundingClientRect(), w = box.offsetWidth, h = box.offsetHeight;
    let left = r.right + 14, top = r.top - 20;
    if (left + w > innerWidth - 16) left = r.left - w - 14;
    if (left < 16) { left = Math.min(Math.max(16, r.left), innerWidth - w - 16); top = r.bottom + 12; }
    box.style.left = `${left + scrollX}px`;
    box.style.top = `${Math.max(12, Math.min(top, innerHeight - h - 12)) + scrollY}px`;
  }
}
box.addEventListener('beforetoggle', (e) => { if ((e as ToggleEvent).newState === 'closed') all('.is-on', page).forEach((m) => m.classList.remove('is-on')); });

/** The same person in another chapter: open the panes they are in, bring them into view, ring them. */
function goTo(slug: string, section: HTMLElement) {
  box.hidePopover();
  const seen = marks(slug, section), mark = seen.find((m) => m.offsetParent) ?? seen.find((m) => !m.closest('.un-scene')) ?? seen[0];
  const panes: string[] = [];
  for (let p = mark.closest<HTMLElement>('.un-pane'); p; p = p.parentElement!.closest<HTMLElement>('.un-pane')) panes.push(p.id);
  panes.reverse().forEach(open);
  marks(slug).forEach((m) => m.classList.add('is-on'));
  mark.scrollIntoView({ block: 'center', behavior: calm ? 'auto' : 'smooth' });
  mark.focus({ preventScroll: true });
}

page.addEventListener('click', (e) => {
  if (e.defaultPrevented || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;   // a new tab stays a new tab
  all('.is-on', page).forEach((m) => m.classList.remove('is-on'));
  const a = (e.target as HTMLElement).closest<HTMLElement>('[data-who]');
  if (!a) return;
  e.preventDefault();
  show(a);
});

/* ------------------------------------------------------------------ the thread */
const steps = all('.un-rail li');
let queued = false;
function follow() {
  queued = false;
  const at = Math.max(0, chapters.findLastIndex((c) => c.getBoundingClientRect().top < innerHeight * 0.45));
  steps.forEach((s, i) => {
    s.classList.toggle('is-past', i < at);
    if (i === at) s.firstElementChild!.setAttribute('aria-current', 'true'); else s.firstElementChild!.removeAttribute('aria-current');
  });
}
addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(follow); } }, { passive: true });
follow();
