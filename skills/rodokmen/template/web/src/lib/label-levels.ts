// Names above a time axis, each on one line at the start of its own span, in as few rows as they fit: the row of every
// name (0 = nearest the axis) and how far it moves left so that it does not run past the end.
export function labelRows(xs: number[], widths: number[], end: number, gap = 14): { row: number; shift: number }[] {
  const ends: number[] = [];
  return xs.map((x, i) => {
    const shift = Math.min(x, Math.max(0, x + widths[i] - end)), from = x - shift;
    let row = ends.findIndex((e) => from >= e + gap);
    if (row < 0) row = ends.length;
    ends[row] = from + widths[i];
    return { row, shift };
  });
}
