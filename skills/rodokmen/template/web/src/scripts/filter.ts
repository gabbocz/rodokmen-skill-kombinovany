// Filter rows of a list by facets (zajímavosti, records index). Markup contract:
//   <form class="filters" data-filter-for="<list id>"> <select data-f="lines"> … </form>
//   items in #<list id> carry data-<facet>="token token" (space-separated); an empty select matches all.
//   <output class="f-count" data-tpl="{n} z {all}"> shows how many are left, once something is chosen.
// The page shows one button, at the right end of the row data-filter-at names (the tabs, the centuries); it opens the
// fields under that row, and what is chosen stands there as words to take off.
// Optional: a year range from the records strip arrives as the custom event "filter:range" {from, to} on the form,
// matched against data-y. The URL keeps nothing: filters are per visit.
export function wireFilters() {
  document.querySelectorAll<HTMLFormElement>('form[data-filter-for]').forEach((form) => {
    const list = document.getElementById(form.dataset.filterFor!);
    if (!list) return;
    const items = [...list.querySelectorAll<HTMLElement>('[data-filter-item]')];
    const out = form.querySelector<HTMLOutputElement>('.f-count');
    const reset = form.querySelector<HTMLButtonElement>('[type=reset]')!;
    const labels = [...form.querySelectorAll('label')];
    const fields = document.createElement('div'), chosen = document.createElement('span'), toggle = document.createElement('button');
    fields.className = 'f-fields'; fields.hidden = true; fields.id = `${list.id}-f`; fields.append(...labels);
    chosen.className = 'f-chosen';
    toggle.type = 'button'; toggle.className = 'f-toggle'; toggle.textContent = form.dataset.open ?? '';
    toggle.setAttribute('aria-controls', fields.id); toggle.setAttribute('aria-expanded', 'false');
    toggle.addEventListener('click', () => { fields.hidden = !fields.hidden; toggle.setAttribute('aria-expanded', String(!fields.hidden)); });
    form.prepend(chosen, fields);
    const row = form.dataset.filterAt ? document.querySelector(form.dataset.filterAt) : null;
    if (row) row.append(toggle); else form.prepend(toggle);
    let range: { from: number; to: number } | null = null;
    const apply = () => {
      const facets = [...form.querySelectorAll<HTMLSelectElement>('select[data-f]')].map((s) => [s.dataset.f!, s.value] as const).filter(([, v]) => v);
      let n = 0;
      for (const it of items) {
        const y = Number(it.dataset.y);
        const ok = facets.every(([f, v]) => (it.dataset[f] ?? '').split(' ').includes(v))
          && (!range || (y >= range.from && y <= range.to));
        it.hidden = !ok;
        if (ok) n++;
      }
      list.querySelectorAll<HTMLElement>('[data-filter-group]').forEach((g) => { g.hidden = !g.querySelector('[data-filter-item]:not([hidden])'); });
      const any = facets.length > 0 || !!range;
      chosen.replaceChildren(...[...form.querySelectorAll<HTMLSelectElement>('select[data-f]')].filter((x) => x.value).map((x) => {
        const b = document.createElement('button');
        b.type = 'button'; b.className = 'chip-p f-off'; b.textContent = `${x.selectedOptions[0].textContent} ×`;
        b.addEventListener('click', () => { x.value = ''; apply(); toggle.focus(); });
        return b;
      }));
      reset.hidden = !any;
      if (out) out.hidden = !any;
      if (out) out.textContent = (out.dataset.tpl ?? '{n}').replace('{n}', String(n)).replace('{all}', String(items.length));
      form.dispatchEvent(new CustomEvent('filter:applied', { detail: { shown: items.filter((i) => !i.hidden) } }));
    };
    form.addEventListener('change', apply);
    form.addEventListener('reset', () => { range = null; setTimeout(apply, 0); });
    form.addEventListener('submit', (e) => e.preventDefault());
    form.addEventListener('filter:range', ((e: CustomEvent<{ from: number; to: number } | null>) => { range = e.detail; apply(); }) as EventListener);
    form.hidden = false;
    apply();
  });
}
wireFilters();
