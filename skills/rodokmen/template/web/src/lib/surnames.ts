// One surname in its men's and women's forms ("Hrubý" and "Hrubá", "Dvořák" and "Dvořáková"), so that a family counts as one.
// A woman's form joins a man's only when that man's name stands in the same list; the rest stay as written.
export const plainSurname = (s: string | null | undefined) => (s ?? '').replace(/\s*\(.*?\)/g, '').trim();

export function womensForms(man: string): string[] {
  if (/ý$/.test(man)) return [man.replace(/ý$/, 'á')];
  if (/[aoe]$/.test(man)) return [man.replace(/.$/, 'ová')];
  const out = [`${man}ová`], short = man.replace(/[eě]([^aeiouyáéíóúůýěě]+)$/, '$1');
  if (short !== man) out.push(`${short}ová`);
  return out;
}

/** surname as written -> the name of its family (the men's form when there is one). */
export function surnameFamilies(all: string[]): Map<string, string> {
  const names = [...new Set(all.map(plainSurname).filter(Boolean))], women = new Map<string, string>();
  for (const n of names) if (!/á$/.test(n)) for (const f of womensForms(n)) if (!women.has(f)) women.set(f, n);
  return new Map(names.map((n) => [n, women.get(n) ?? n]));
}
