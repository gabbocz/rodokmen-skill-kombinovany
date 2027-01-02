// Brothers and sisters of ancestors, and their children, from two sources: the export's `kin` (osoby.py SOUROZENCI,
// the dead) and site.living (ZIJICI, PARTNERI) by the same parents. The older `side` notes are never read here.
// Pure, so it can be tested: Seznam (fan-core) and the tree (scripts/tree.ts) share the result.
export interface Relative {
  id: string; name: string; given: string; sex: 'M' | 'F';
  born: number | null; yrs: string; url?: string;
  half?: boolean; unsure?: 'prob' | 'fam' | 'mh';
}
export interface Sibling extends Relative { k: number }
export interface Child extends Relative { p: string[] }
export interface Kin { sibs: Sibling[]; kids: Child[] }
export interface Found extends Relative { parents: (number | string | null)[] }

/** `slots`: every known ancestor number with the number of the person standing there (repeated ancestors differ). */
export function sortKin(found: Found[], slots: Map<number, number>): Kin {
  const couple = new Map<string, number>(), byParent = new Map<number, number>();
  for (const k of [...slots.keys()].sort((a, b) => a - b)) {
    const child = k >> 1;
    if (!child || !slots.has(child)) continue;
    const own = slots.get(k)!, other = slots.get(k ^ 1);
    if (!byParent.has(own)) byParent.set(own, child);
    if (other === undefined) continue;
    const pair = [own, other].sort((a, b) => a - b).join();
    if (!couple.has(pair)) couple.set(pair, child);
  }
  const sibs: Sibling[] = [], rest: Found[] = [];
  for (const { parents, ...r } of found) {
    const nums = parents.filter((p): p is number => typeof p === 'number');
    let k: number | undefined;
    if (nums.length === 2) k = couple.get([...nums].sort((a, b) => a - b).join());
    else if (nums.length === 1 && !parents.some((p) => typeof p === 'string')) k = byParent.get(nums[0]);
    if (k !== undefined) sibs.push({ ...r, k });   // one parent given = the other is unknown; only the data says "half"
    else rest.push({ parents, ...r });
  }
  const ids = new Set(sibs.map((s) => s.id));
  const kids: Child[] = rest.flatMap(({ parents, ...r }) => {
    const p = parents.filter((x): x is string => typeof x === 'string' && ids.has(x));
    return p.length ? [{ ...r, p }] : [];
  });
  const byBirth = (a: Relative, b: Relative) => (a.born ?? 9999) - (b.born ?? 9999);
  return { sibs: sibs.sort(byBirth), kids: kids.sort(byBirth) };
}
