// How big the family tree is drawn at each height while someone walks through it. Older generations are drawn smaller, so
// the zoom has to follow the height. It depends on the height alone, never on the way there: whoever walks back to where
// they began sees it exactly as they left it.
export interface Row { y: number; s: number }                         // from us up: y falls, s shrinks
const NEAR = .72, CLOSE = 1.5, EASE = 240;                            // readable sizes (1 = full size); screen pixels it takes to get most of the way there
export const readable = (u: number) => Math.min(CLOSE, Math.max(NEAR, u));

export function depths(rows: Row[]) {
  const seg = (y: number) => { let i = 1; while (i < rows.length - 1 && y < rows[i].y) i++; return i; };
  const pace = (a: Row, b: Row) => Math.log(a.s / b.s) / (a.y - b.y), stretch = (a: Row, g: number, l: number) => (Math.abs(g * l) < 1e-9 ? l / a.s : (Math.exp(g * l) - 1) / (g * a.s));
  /** The size people have at this height. */
  const at = (y: number) => { if (rows.length < 2) return rows[0]?.s ?? 1; const i = seg(y), a = rows[i - 1], b = rows[i]; return a.s * Math.exp(-pace(a, b) * Math.max(0, Math.min(a.y - b.y, a.y - y))); };
  const sums = [0]; for (let i = 1; i < rows.length; i++) sums.push(sums[i - 1] + stretch(rows[i - 1], pace(rows[i - 1], rows[i]), rows[i - 1].y - rows[i].y));
  /** The way up to this height, measured in people drawn at full size. */
  const way = (y: number) => { const top = rows[rows.length - 1]; if (rows.length < 2 || y > rows[0].y) return ((rows[0]?.y ?? 0) - y) / (rows[0]?.s ?? 1); if (y < top.y) return sums[rows.length - 1] + (top.y - y) / top.s; const i = seg(y); return sums[i - 1] + stretch(rows[i - 1], pace(rows[i - 1], rows[i]), rows[i - 1].y - y); };
  return { at, way };
}

/** The zoom at any height for a walk that begins at y0 with zoom z0: the size we had, easing to a readable one with distance. */
export function pace(d: ReturnType<typeof depths>, y0: number, z0: number) {
  const u0 = z0 * d.at(y0), aim = readable(u0), w0 = d.way(y0), step = 8, size = (px: number) => aim * (u0 / aim) ** Math.exp(-px / EASE), marks = [0];
  if (aim !== u0) while (marks.length < 250) marks.push(marks[marks.length - 1] + step / size((marks.length - .5) * step));
  return (y: number) => {
    if (aim === u0) return u0 / d.at(y);
    const far = Math.abs(d.way(y) - w0); let i = 1, j = marks.length - 1; if (far >= marks[j]) return aim / d.at(y);
    while (i < j) { const m = (i + j) >> 1; if (marks[m] < far) i = m + 1; else j = m; }
    return size((i - 1 + (far - marks[i - 1]) / (marks[i] - marks[i - 1])) * step) / d.at(y);
  };
}
