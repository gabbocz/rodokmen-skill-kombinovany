// Story page: ?osoba=<slug> scrolls to where the story first names that person and underlines it in red pencil.
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const osoba = new URLSearchParams(location.search).get('osoba');
if (osoba) {
  const hit = document.querySelector<HTMLElement>(`.st-body a.plink[data-slug="${CSS.escape(osoba)}"]`);
  if (hit) setTimeout(() => { hit.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'center' }); hit.classList.add('st-hit'); }, 350);
}
