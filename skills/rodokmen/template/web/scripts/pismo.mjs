// Names in the registers' own handwriting, for "U nás v rodině": wherever data/pole_zapisu.json marks a person's name on
// a scan (field ids dite, otec, matka, zenich, nevesta, jmeno), cut it out twice into public/img/p/ (gitignored). The
// cause of death (pricina) is cut in ink only, and only for those the export gives a `cause`:
//   <record>-<field>.png   the ink alone on a transparent ground, only when it is one clean word
//   <record>-<field>.webp  the paper as it is, for the oval of a person without a photo
// and list them in src/generated/pismo.json, which lib/unas.ts reads. `npm run data` runs it for new or changed
// entries; alone: `node scripts/pismo.mjs`. Needs ImageMagick 7; without it, or without marked words, the page shows
// neither.
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { crc32, deflateSync } from 'node:zlib';
import { magick } from './thumbs.mjs';
import { readMarks, scanOf } from './scans.mjs';

const NAMES = new Set(['dite', 'otec', 'matka', 'zenich', 'nevesta', 'jmeno', 'pricina']);
const VERSION = 1;          // raise it when the cut changes, so every project cuts again
const H = 220, OUT = 130;   // working and final height in px
const INK = [52, 26, 18];

/** A crop [x, y, w, h] of a one-channel picture at height `to`: averaged when it shrinks, smoothed when it grows. */
export function resize(src, sw, [x0, y0, w, h], to) {
  const s = h / to, tw = Math.max(1, Math.round(w / s)), sx = w / tw, out = new Float32Array(tw * to);
  const px = (u, v) => src[(y0 + Math.min(h - 1, Math.max(0, v))) * sw + x0 + Math.min(w - 1, Math.max(0, u))];
  if (s < 1) {
    for (let y = 0; y < to; y++) for (let x = 0; x < tw; x++) {
      const v = (y + 0.5) * s - 0.5, u = (x + 0.5) * sx - 0.5, j = Math.floor(v), i = Math.floor(u), b = v - j, a = u - i;
      out[y * tw + x] = (px(i, j) * (1 - a) + px(i + 1, j) * a) * (1 - b) + (px(i, j + 1) * (1 - a) + px(i + 1, j + 1) * a) * b;
    }
    return { data: out, w: tw, h: to };
  }
  for (let y = 0; y < to; y++) for (let x = 0; x < tw; x++) {
    const ya = y0 + y * s, yb = ya + s, xa = x0 + x * sx, xb = xa + sx;
    let sum = 0, n = 0;
    for (let v = Math.floor(ya); v < yb; v++) for (let u = Math.floor(xa); u < xb; u++) {
      const a = (Math.min(v + 1, yb) - Math.max(v, ya)) * (Math.min(u + 1, xb) - Math.max(u, xa));
      sum += a * src[Math.min(v, y0 + h - 1) * sw + Math.min(u, x0 + w - 1)];
      n += a;
    }
    out[y * tw + x] = sum / n;
  }
  return { data: out, w: tw, h: to };
}

/** fn over every row, then over every column. */
function lines(a, w, h, fn) {
  for (const [n, len, at] of [[h, w, (i, j) => i * w + j], [w, h, (i, j) => j * w + i]]) {
    for (let i = 0; i < n; i++) {
      const row = Float32Array.from({ length: len }, (_, j) => a[at(i, j)]);
      fn(row).forEach((v, j) => { a[at(i, j)] = v; });
    }
  }
  return a;
}
const lightest = (r) => (row) => row.map((_, i) => {
  let m = 0;
  for (let j = Math.max(0, i - r); j <= Math.min(row.length - 1, i + r); j++) m = Math.max(m, row[j]);
  return m;
});
const blur = (r) => (row) => {
  const at = (i) => row[Math.min(row.length - 1, Math.max(0, i))];
  let sum = 0;
  for (let j = -r; j <= r; j++) sum += at(j);
  return row.map((_, i) => { const v = sum / (2 * r + 1); sum += at(i + r + 1) - at(i - r); return v; });
};
const part = (a, p) => { const s = Float32Array.from(a).sort(); return s[Math.round((s.length - 1) * p)]; };

/** Joined groups of dark points: specks and the feet of the line above go, the word stays. */
function withoutSpecks(a, w, h) {
  const seen = new Uint8Array(w * h), groups = [];
  for (let i = 0; i < a.length; i++) {
    if (seen[i] || a[i] <= 0.3) continue;
    const g = [i];
    seen[i] = 1;
    let top = h, end = 0;
    for (let n = 0; n < g.length; n++) {
      const y = Math.floor(g[n] / w), x = g[n] % w;
      top = Math.min(top, y);
      end = Math.max(end, y);
      for (let v = Math.max(0, y - 1); v <= Math.min(h - 1, y + 1); v++) {
        for (let u = Math.max(0, x - 1); u <= Math.min(w - 1, x + 1); u++) {
          const j = v * w + u;
          if (!seen[j] && a[j] > 0.3) { seen[j] = 1; g.push(j); }
        }
      }
    }
    groups.push({ g, stray: (top < 3 || end > h - 4) && end - top < h * 0.3 });
  }
  const limit = Math.max(60, groups.reduce((m, x) => Math.max(m, x.g.length), 0) * 0.02), keep = new Uint8Array(w * h);
  for (const { g, stray } of groups) if (g.length >= limit && !stray) for (const i of g) {
    const y = Math.floor(i / w), x = i % w;
    for (let v = Math.max(0, y - 2); v <= Math.min(h - 1, y + 2); v++) {
      for (let u = Math.max(0, x - 2); u <= Math.min(w - 1, x + 2); u++) keep[v * w + u] = 1;
    }
  }
  return { ink: a.map((v, i) => (keep[i] ? v : 0)), pieces: groups.filter((x) => x.g.length >= limit && !x.stray).length };
}

/** The ink of one word of so many letters: { alpha 0..1, w, h }, or null when nothing clean is left (two lines, a word
 *  cut in half, a faint hand that falls apart into single letters). A cause of death may stand on two or three lines. */
export function inkOf({ data, w, h }, letters = 9, cause = false) {
  const paper = lines(Float32Array.from(data), w, h, lightest(7));
  for (let i = 0; i < 3; i++) lines(paper, w, h, blur(21));
  const r = data.map((v, i) => v / Math.max(paper[i], 1));
  const dark = part(r, 0.03), light = part(r, 0.62);
  let a = r.map((v) => Math.min(1, Math.max(0, (light - 0.07 - v) / Math.max(0.12, (light - dark) * 0.62))));
  const dots = (n, len, at, over) => Array.from({ length: n }, (_, i) => { let s = 0; for (let j = 0; j < len; j++) s += a[at(i, j)] > over; return s; });
  const col = (i, j) => j * w + i, row = (i, j) => i * w + j;
  // The table's ruling: a column or row that is dark nearly all along, near the edge sooner.
  for (const [n, len, at, all, edge] of [[w, h, col, 0.8, 0.4], [h, w, row, 0.86, 0.55]]) {
    const m = Math.floor(n * 0.09), bad = dots(n, len, at, 0.45).map((v, i) => v / len > all || ((i < m || i >= n - m) && v / len > edge));
    for (let i = 0; i < n; i++) if (bad.slice(Math.max(0, i - 4), i + 5).some(Boolean)) for (let j = 0; j < len; j++) a[at(i, j)] = 0;
  }
  const clean = withoutSpecks(a, w, h);
  if (clean.pieces > 1.7 * Math.max(5, letters)) return null;
  a = clean.ink;
  const rows = dots(h, w, row, 0.5), cols = dots(w, h, col, 0.5);
  const ys = rows.flatMap((n, i) => (n > 2 ? [i] : [])), xs = cols.flatMap((n, i) => (n > 1 ? [i] : []));
  if (ys.length < 20 || xs.length < 30) return null;
  const y0 = Math.max(0, ys[0] - 5), y1 = Math.min(h, ys.at(-1) + 6), x0 = Math.max(0, xs[0] - 5), x1 = Math.min(w, xs.at(-1) + 6);
  const tw = x1 - x0, th = y1 - y0, alpha = new Float32Array(tw * th);
  for (let y = 0; y < th; y++) for (let x = 0; x < tw; x++) alpha[y * tw + x] = a[(y0 + y) * w + x0 + x];
  const own = rows.slice(y0, y1), soft = own.map((_, i) => own.slice(Math.max(0, i - 3), i + 4).reduce((s, v) => s + v, 0) / 7);
  const twoLines = Math.min(...soft.slice(Math.floor(th * 0.3), Math.floor(th * 0.7))) < Math.max(...soft) * 0.03;
  const side = (from) => {
    let n = 0;
    for (let y = 0; y < th; y++) n += alpha.subarray(y * tw + from, y * tw + from + 9).some((v) => v > 0.5);
    return n / th;
  };
  const cut = Math.max(...own.slice(0, 3), ...own.slice(-3)) >= tw * 0.2 || side(0) >= 0.75 || side(tw - 9) >= 0.75;
  return (twoLines && !cause) || cut || tw / th <= (cause ? 1.1 : 1.5) ? null : { alpha, w: tw, h: th };
}

/** A PNG of one colour in 16 steps of transparency. */
export function inkPng({ alpha, w, h }) {
  const chunk = (type, body) => {
    const b = Buffer.concat([Buffer.from(type, 'latin1'), body]), len = Buffer.alloc(4), crc = Buffer.alloc(4);
    len.writeUInt32BE(body.length);
    crc.writeUInt32BE(crc32(b) >>> 0);
    return Buffer.concat([len, b, crc]);
  };
  const steps = Array.from({ length: 16 }, (_, i) => i), head = Buffer.alloc(13), line = Math.ceil(w / 2) + 1, raw = Buffer.alloc(line * h);
  head.writeUInt32BE(w, 0);
  head.writeUInt32BE(h, 4);
  head.set([4, 3, 0, 0, 0], 8);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) raw[y * line + 1 + (x >> 1)] |= Math.round(alpha[y * w + x] ** 0.85 * 15) << (x % 2 ? 0 : 4);
  return Buffer.concat([Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]), chunk('IHDR', head), chunk('PLTE', Buffer.from(steps.flatMap(() => INK))),
    chunk('tRNS', Buffer.from(steps.map((i) => i * 17))), chunk('IDAT', deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0))]);
}

const textOf = (orig) => orig.map((o) => (Array.isArray(o) ? o[0] : o)).join(' ');

/** How many words the box holds, 0 when it is not a name alone: one word, or two short ones, filling the box. */
export function nameAlone(orig, aspect, height) {
  const text = textOf(orig), words = Math.max(1, (text.match(/\p{L}+/gu) ?? []).length);
  return words > 2 || (words === 2 && (text.includes(',') || aspect > 5)) || aspect < 1.9 * words || height < 34 ? 0 : words;
}

/** A cause of death worth cutting out: up to four words in one box, written large enough. */
export const causeAlone = ({ orig, boxes }, height) => (boxes.length === 1 && (textOf(orig).match(/\p{L}+/gu) ?? []).length <= 4 && height >= 30 ? 1 : 0);

/** Whose name each marked field holds. Only ancestors who have died: a living person's name is never cut out. */
export function ownersOf(people, id) {
  const dead = Object.values(people).filter((p) => !p.living && p.gen >= 1), bySlug = (slug) => dead.find((p) => p.slug === slug);
  const at = (type, sex) => dead.find((p) => (!sex || p.sex === sex) && p.events.some((e) => e.type === type && e.record === id));
  const child = dead.find((p) => p.birth?.record === id);
  return { dite: child, otec: bySlug(child?.father), matka: bySlug(child?.mother), zenich: at('marriage', 'M'), nevesta: at('marriage', 'F'), jmeno: at('death'),
    pricina: dead.find((p) => p.cause?.record === id) };
}

export function makeHandwriting(web = new URL('../', import.meta.url)) {
  const project = new URL('../', web), dir = new URL('public/img/p/', web), listFile = new URL('src/generated/pismo.json', web);
  const file = (name) => fileURLToPath(new URL(name, dir));
  const { records, people } = JSON.parse(readFileSync(new URL('src/data/site.json', web), 'utf8'));
  const shown = new Set(records.filter((x) => x.img).map(({ key }) => key));
  const old = existsSync(listFile) ? JSON.parse(readFileSync(listFile, 'utf8')) : {}, list = {}, keep = new Set(), bin = magick();
  const filesOf = (id, entry) => Object.entries(entry.names).flatMap(([f, n]) => [...(f === 'pricina' ? [] : [`${id}-${f}.webp`]), ...(n.ink ? [`${id}-${f}.png`] : [])]);
  let made = 0, skipped = 0;
  mkdirSync(dir, { recursive: true });
  mkdirSync(new URL('src/generated/', web), { recursive: true });
  for (const [id, mark] of Object.entries(readMarks(project))) {
    const owner = ownersOf(people, id), fields = mark.fields.filter((f) => NAMES.has(f.id) && owner[f.id]), from = shown.has(id) && fields.length ? scanOf(project, `${id}.jpg`) : null;
    if (!from?.size) continue;
    const at = JSON.stringify([VERSION, from.size, statSync(from.file).mtimeMs, fields.map((f) => [f.id, f.id === 'pricina' ? f.boxes : f.boxes[0], f.orig, owner[f.id].slug])]);
    if (old[id]?.at === at && filesOf(id, old[id]).every((f) => existsSync(new URL(f, dir)))) list[id] = old[id];
    else {
      if (!bin) { skipped++; continue; }
      const [W, full] = from.size, names = {}, args = [fileURLToPath(from.file), '-auto-orient'];
      const px = ([x0, y0, x1, y1], pad = 0) => {
        const dy = (y1 - y0) * pad, x = Math.floor(x0 * W), y = Math.floor(Math.max(0, y0 - dy) * full);
        return [x, y, Math.min(W, Math.ceil(x1 * W)) - x, Math.min(full, Math.ceil((y1 + dy) * full)) - y];
      };
      for (const f of fields) {
        const [x, y, w, h] = px(f.boxes[0]), s = Math.min(w, h);
        if (s < 12) continue;
        names[f.id] = { who: owner[f.id].slug };
        if (f.id !== 'pricina') args.push('(', '+clone', '-crop', `${Math.min(w, Math.round(s * 1.15))}x${s}+${x}+${y}`, '+repage', '-colorspace', 'Gray', '-resize', '150x188^',
          '-gravity', 'center', '-extent', '150x188', '+gravity', '-strip', '-quality', '70', '-write', file(`${id}-${f.id}.webp`), '+delete', ')');
      }
      const run = spawnSync(bin, [...args, '-colorspace', 'Gray', '-depth', '8', 'gray:-'], { maxBuffer: 2 ** 30 });
      if (run.status !== 0 || run.stdout.length !== W * full) { console.warn(`pismo: ${id} failed, its names stay in print`); continue; }
      for (const f of fields.filter((x) => names[x.id])) {
        const [, , w, h] = px(f.boxes[0]), cause = f.id === 'pricina', words = cause ? causeAlone(f, h) : nameAlone(f.orig, w / h, h);
        const ink = words && inkOf(resize(run.stdout, W, px(f.boxes[0], 0.07), H), (textOf(f.orig).match(/\p{L}/gu) ?? []).length, cause);
        if (!ink) continue;
        const small = resize(ink.alpha, ink.w, [0, 0, ink.w, ink.h], OUT);
        writeFileSync(new URL(`${id}-${f.id}.png`, dir), inkPng({ alpha: small.data, w: small.w, h: small.h }));
        names[f.id].ink = [small.w, small.h, h - 1000 * (words - 1)];   // width, height, and how good the source is
      }
      list[id] = { at, names };
      made++;
    }
    filesOf(id, list[id]).forEach((f) => keep.add(f));
  }
  for (const f of readdirSync(dir)) if (!keep.has(f)) rmSync(new URL(f, dir));
  writeFileSync(listFile, JSON.stringify(list));
  if (skipped) console.warn(`pismo: ImageMagick 7 (magick) not found, ${skipped} records without handwriting`);
  const inked = Object.values(list).flatMap((e) => Object.values(e.names)).filter((n) => n.ink).length;
  console.log(`pismo: ${inked} names in ink from ${Object.keys(list).length} records (${made} new or changed)`);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) makeHandwriting();
