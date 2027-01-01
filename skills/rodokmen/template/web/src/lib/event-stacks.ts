// The history lane as tidy columns: every event goes over its STEP years, one above another in the order given.
export const STEP = 5;
export function stacks(years: number[], step = STEP): { from: number; level: number }[] {
  const n = new Map<number, number>();
  return years.map((y) => {
    const from = Math.floor(y / step) * step, level = n.get(from) ?? 0;
    n.set(from, level + 1);
    return { from, level };
  });
}
