// When each era starts and ends, and which one a moment belongs to. Eras may overlap ("1820–1880" with "1848–1867"):
// an era then runs to its own last year. Eras that only share or follow on a year meet at the later one's start.
export interface When { y: number; m?: number; d?: number }
export interface Span { id: string; a: number; b: number }   // decimal years

/** Year as a decimal, for placing on the axis and for picking an era. */
export const dec = (w: When) => (w.m ? w.y + ((w.m - 1) * 30.4 + (w.d ?? 15)) / 365 : w.y + 0.5);
const day = (iso: string) => { const [y, m, d] = iso.split('-').map(Number); return dec({ y, m, d }); };

/** Spans in order of their start: "od" and "do" (YYYY-MM-DD) or else the years of "roky"; "1945–" runs to openEnd. */
export function eraSpans(eras: { id: string; roky: string; od?: string; do?: string }[], openEnd: number): Span[] {
  const xs = eras.map((e) => {
    const ys = (e.roky.match(/\d{4}/g) ?? []).map(Number);
    return { id: e.id, a: e.od ? day(e.od) : ys[0], end: e.do ? day(e.do) : null, last: /[–-]\s*$/.test(e.roky) ? null : ys[ys.length - 1] };
  }).sort((p, q) => p.a - q.a);
  return xs.map(({ id, a, end, last }, i) => {
    if (end != null) return { id, a, b: end };
    if (last == null) return { id, a, b: Math.max(a + 1, xs[i + 1]?.a ?? openEnd) };
    const starts = xs.slice(i + 1).map((x) => x.a);
    return { id, a, b: starts.find((s) => Math.floor(s) === last) ?? starts.find((s) => Math.floor(s) === last + 1) ?? last + 1 };
  });
}

/** Index of the era at x. Where eras overlap: the preferred one if it is among them, else the one that began last.
 *  Outside every era: the last one begun, or the first. */
export function eraAt(spans: { id: string; a: number; b: number }[], x: number, prefer?: string): number {
  let begun = 0, inside = -1;
  for (let i = 0; i < spans.length; i++) {
    if (spans[i].a > x) continue;
    begun = i;
    if (x < spans[i].b) { if (spans[i].id === prefer) return i; inside = i; }
  }
  return inside < 0 ? begun : inside;
}

/** Lane of every span so that overlapping ones never cover each other; 0 = nearest the axis. */
export function lanes(spans: { a: number; b: number }[]): number[] {
  const ends: number[] = [];
  return spans.map(({ a, b }) => {
    let l = ends.findIndex((e) => e <= a + 1e-6);
    if (l < 0) l = ends.length;
    ends[l] = b;
    return l;
  });
}
