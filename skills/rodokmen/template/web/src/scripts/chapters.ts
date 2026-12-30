// ChapterNav.astro: the dot follows the reader. Read from positions, not from what crosses a band: a jump (Home, End, a
// link) crosses nothing.
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const nav = document.querySelector<HTMLElement>('.chapters')!;
const links = [...nav.querySelectorAll<HTMLAnchorElement>('a')];
const marks = links.map((a) => document.getElementById(decodeURIComponent(a.hash.slice(1))));
let at = -1, queued = false;

function follow() {
  queued = false;
  const now = Math.max(0, marks.findLastIndex((m) => !!m && m.getBoundingClientRect().top < innerHeight * 0.4));
  if (now === at) return;
  at = now;
  links.forEach((a, i) => {
    a.parentElement!.classList.toggle('is-past', i < at);
    if (i === at) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
  });
  const row = nav.querySelector('ol')!, a = links[at].getBoundingClientRect(), r = row.getBoundingClientRect(), box = nav.getBoundingClientRect();
  if (row.scrollWidth > row.clientWidth) row.scrollTo({ left: row.scrollLeft + a.left - r.left - 16, behavior: calm ? 'auto' : 'smooth' });
  else if (nav.scrollHeight > nav.clientHeight) nav.scrollTo({ top: nav.scrollTop + a.top - box.top - nav.clientHeight / 2, behavior: calm ? 'auto' : 'smooth' });
}
nav.addEventListener('click', (e) => {
  const a = (e.target as HTMLElement).closest('a'), mark = a && marks[links.indexOf(a)];
  if (!mark || e.ctrlKey || e.metaKey || e.shiftKey) return;
  e.preventDefault();
  mark.scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'start' });
  history.replaceState(history.state, '', a.hash);
});
addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(follow); } }, { passive: true });
follow();
