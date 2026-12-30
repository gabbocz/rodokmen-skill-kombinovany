// "U nás v rodině": the arithmetic behind the page, free of the export and of Astro, so `npm test` can run it.
// lib/unas.ts feeds it the family; every threshold that decides whether a chapter shows lives here.

/** A chapter needs this much data, else it is left out; the page needs this many chapters, else it stays Zajímavosti. */
export const MIN = { names: 20, jobs: 12, house: 3, couples: 8, weddings: 12, lent: 15, lives: 8, relay: 3, causes: 6, chapters: 3 };

/** One name in its spellings: "Mariana" and "Marianna", "Josef" and "Jozef". */
export const nameKey = (name: string) => name.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().replace(/(.)\1/gu, '$1').replaceAll('s', 'z');

export function countBy<T>(items: T[], key: (x: T) => string): [string, T[]][] {
  const by = new Map<string, T[]>();
  for (const x of items) by.set(key(x), [...(by.get(key(x)) ?? []), x]);
  return [...by].sort((a, b) => b[1].length - a[1].length);
}

/** How a surname arose, from the word koreny.json gives it ("typ"); anything else counts as unexplained. */
export type Origin = 'nickname' | 'craft' | 'father' | 'word' | 'place' | 'foreign' | 'unknown';
const ORIGIN_WORDS: [Origin, RegExp][] = [
  ['unknown', /^$|nejas|nezn|nevim/], ['nickname', /prezdiv|prezyv|vlastnost|vzhled/], ['craft', /remes|povolan|zamestn/], ['father', /otc|matc|krestn|rodn/],
  ['foreign', /ciz|cudz|nemec/], ['place', /puvod|povod|mist|obc|obec|kraj/], ['word', /slov/],
];
export function originOf(typ: string | undefined): Origin {
  const w = (typ ?? '').normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().trim();
  return ORIGIN_WORDS.find(([, re]) => re.test(w))?.[0] ?? 'unknown';
}

/** What a sentence may call the most common: the leader, or two that tie. Null when nothing stands out. */
export function leaders(all: [string, number][]): string[] | null {
  const top = Math.max(...all.map(([, n]) => n)), first = all.filter(([, n]) => n === top).map(([name]) => name);
  return top >= 3 && first.length <= 2 ? first : null;
}

/** How many lines a word cut from a register stands on, from its letters and its shape: a letter is about 0.3 as wide as the line is high. */
export const linesOf = (text: string, ratio: number) => Math.min(3, Math.max(1, Math.round(Math.sqrt(((text.match(/\p{L}/gu) ?? []).length * 0.3) / ratio))));

/** The kind of death a sentence may name: a sole leader with at least three in ten that has words of its own. */
export function leadingCause(groups: string[], named: string[]): string | null {
  const all = countBy(groups, (g) => g).map(([g, x]): [string, number] => [g, x.length]), top = leaders(all);
  return top?.length === 1 && named.includes(top[0]) && all[0][1] >= groups.length * 0.3 ? top[0] : null;
}

/** The age a register gives at death ("domkář, 50 let"), read from the death event's text; "po 10 let trvající nemoci" is no age. */
export const ageSaid = (text = ''): number | undefined => {
  const n = Number(text.match(/(?:^|[,;(]\s*|(?:věku|stáří|asi)\s+)(\d{1,3}) let(?!\p{L})(?!\s+\p{L})/u)?.[1]);
  return n > 0 && n <= 110 ? n : undefined;
};

/** Whole months from a father's death to the birth of a child he never saw, else null. */
export function bornAfter(death: Day, birth: Day): number | null {
  const days = (Date.UTC(birth.y, birth.m - 1, birth.d) - Date.UTC(death.y, death.m - 1, death.d)) / 864e5;
  return days > 14 && days <= 290 ? Math.max(1, Math.round(days / 30.44)) : null;
}

/* ------------------------------------------------------------------ work */
export const TRADES = ['office', 'craft', 'shop', 'mine', 'factory', 'forest', 'army', 'farm', 'cottage', 'service'] as const;
export type Trade = (typeof TRADES)[number];
// Czech stems, first hit wins: a teacher who also farmed is a teacher.
const STEMS: Record<Trade, RegExp> = {
  office: /učitel|úředn|kancel|ředitel|právník|advokát|lékárn|poštmistr|písař|notář|starost|lékař|profesor|farář|kantor|účetní|inžen/iu,
  craft: /kovář|mlyn|tesař|truhl|krejč|švadl|švec|obuv|tkad|souken|zedn|řezn|pekař|slév|kolář|bedn|sklář|hrnč|zámeč|kamen|hodin|sazeč|koželuh|sládek|pivovar|sedlář|provazn|barvíř|kožešn|puškař|klempíř|malíř|sklen[aá]ř|pláten|punčoch|knihař|řezbář|soustružn|elektrik|mechanik|uhlíř|vápen[ií]k|pokrývač|kominík|cihlář|ranhojič|(?:^|\s)mistr/iu,
  shop: /obchod|kupec|hostin|hospodsk|šenkýř|krčm|kramář|hokyn|prodava/iu,
  mine: /horn[ií][kc]|havíř/iu,
  factory: /děln|továrn|železn|dráh|strojv|topič/iu,
  forest: /hajn|lesn|myslive/iu,
  army: /voj[ií]n|voják|desátn|četní/iu,
  farm: /lán[ií][kc]|lánn|čtvrtn[ií][kc]|sedlák|selka|rolní|podsed|pasekář|zahradn[ií][kc]|statk|hospodář|zeměděl|vinař|gazda/iu,
  cottage: /domkář|chalup|baráč/iu,
  service: /podruh|náden[ií]|komorn|služ|čeled|pacholek|děveč|kočí|pastýř|ovčák|pradlen|kuchařk/iu,
};

/** "kovář v Holicích, později sedlák" → { trade: 'craft', word: 'kovář' }; null when no word is known. */
export function tradeOf(texts: string[]): { trade: Trade; word: string } | null {
  const parts = texts.flatMap((x) => x.split(/[;,(]|\sa\s|\spozději\s/u).map((part, i) => {
    const text = part.replace(/[„“"]/g, '').trim();
    return { text, trade: text.replace(i ? /(?:^|\s)\p{Lu}\S*/gu : /\s\p{Lu}\S*/gu, '') };   // place names off: "domkář v Kamenici" is no stonemason
  }));
  for (const trade of TRADES) {
    const hit = parts.find((x) => STEMS[trade].test(x.trade))?.text;
    if (hit) return { trade, word: hit.split(/\s(?:v|ve|na|u|z|ze|za|asi|od|do|čp)\.?\s|\s\d|\)/u)[0].trim().toLowerCase().replace(/^později /, '') };
  }
  return null;
}

/* ------------------------------------------------------------------ weddings */
interface Day { y: number; m: number; d: number }
const utc = ({ y, m, d }: Day) => Date.UTC(y, m - 1, d) / 864e5;

/** Easter Sunday of the Gregorian calendar. */
export function easter(y: number): Day {
  const a = y % 19, b = Math.floor(y / 100), c = y % 100;
  const e = (19 * a + b - Math.floor(b / 4) - Math.floor((b - Math.floor((b + 8) / 25) + 1) / 3) + 15) % 30;
  const f = (32 + 2 * (b % 4) + 2 * Math.floor(c / 4) - e - (c % 4)) % 7;
  const n = e + f - 7 * Math.floor((a + 11 * e + 22 * f) / 451) + 114;
  return { y, m: Math.floor(n / 31), d: (n % 31) + 1 };
}

/** Lent (Ash Wednesday to Easter) or Advent (its first Sunday to Christmas), when the Church held no weddings. */
export function closedSeason(day: Day): boolean {
  const x = utc(day), e = utc(easter(day.y)), xmas = utc({ y: day.y, m: 12, d: 25 });
  const sunday = new Date(xmas * 864e5).getUTCDay() || 7;
  return (x >= e - 46 && x <= e) || (x >= xmas - sunday - 21 && x <= xmas);
}

/** The month, or the two months, that clearly lead (8 weddings and half as many again as the next one), else none. */
export function leadingMonths(months: number[]): number[] {
  const count = Array.from({ length: 12 }, (_, i) => ({ m: i + 1, n: months.filter((m) => m === i + 1).length })).sort((a, b) => b.n - a.n);
  const [a, b, c] = count;
  if (a.n >= 8 && a.n >= 1.5 * b.n) return [a.m];
  return a.n + b.n >= 8 && a.n < 1.5 * b.n && b.n >= 1.5 * c.n ? [a.m, b.m].sort((x, y) => x - y) : [];
}

/* ------------------------------------------------------------------ old age */
export type Share = 'half' | 'two' | 'three' | 'most';
/** The decade the middle ancestor reached, and how many reached it, as the sentence can honestly say it. */
export function reached(ages: number[]): { decade: number; count: number; share: Share } {
  const s = [...ages].sort((a, b) => a - b), mid = s.length >> 1;
  const median = s.length % 2 ? s[mid] : (s[mid - 1] + s[mid]) / 2;
  const decade = Math.min(90, Math.max(30, Math.floor(median / 10) * 10));
  const count = ages.filter((a) => a >= decade).length, p = count / ages.length;
  return { decade, count, share: p < 0.6 ? 'half' : p < 0.71 ? 'two' : p < 0.88 ? 'three' : 'most' };
}

/* ------------------------------------------------------------------ house and memory: chains in the family tree */
/** Longest run of parent after parent (Kekulé k → 2k or 2k+1) in one house; one chain per house, youngest first. */
export function houseChains(lived: Map<number, Set<string>>): { house: string; chain: number[] }[] {
  const best = new Map<string, number[]>();
  for (const [k, houses] of lived) for (const h of houses) {
    if (lived.get(k >> 1)?.has(h)) continue;
    const longest = (at: number): number[] => {
      const up = [2 * at, 2 * at + 1].filter((x) => lived.get(x)?.has(h)).map(longest).sort((a, b) => b.length - a.length);
      return [at, ...(up[0] ?? [])];
    };
    const chain = longest(k);
    if (chain.length > (best.get(h)?.length ?? 0)) best.set(h, chain);
  }
  return [...best].map(([house, chain]) => ({ house, chain })).filter((x) => x.chain.length >= MIN.house)
    .sort((a, b) => b.chain.length - a.chain.length);
}

/**
 * The chain of lives, each overlapping the next by over four years, that reaches furthest back; youngest first. It
 * starts with someone who died within a generation of the last of them, or the lives nearest to today would go uncounted.
 */
export function relay(lives: Map<number, { from: number; to: number }>, start: number[], depth = 12): number[] {
  const memo = new Map<number, { y: number; chain: number[] }>();
  const best = (a: { y: number; chain: number[] }, b: typeof a) => (b.y < a.y || (b.y === a.y && b.chain.length < a.chain.length) ? b : a);
  const from = (k: number): { y: number; chain: number[] } => {
    const known = memo.get(k);
    if (known) return known;
    const me = lives.get(k)!;
    let out = { y: me.from, chain: [k] };
    for (const [x, life] of lives) {
      let up = x;
      while (up > k) up >>= 1;
      if (x === k || up !== k || Math.log2(x) > depth || life.to <= me.from + 4 || life.from >= me.from) continue;
      const next = from(x);
      out = best(out, { y: next.y, chain: [k, ...next.chain] });
    }
    memo.set(k, out);
    return out;
  };
  const here = start.filter((k) => lives.has(k)), last = Math.max(...here.map((k) => lives.get(k)!.to));
  const all = here.filter((k) => lives.get(k)!.to >= last - 30).map(from);
  return all.length ? all.reduce(best).chain : [];
}

/* ------------------------------------------------------------------ brides: portraits on layers of paper */
export interface At { lat: number; lon: number }
export function km(a: At, b: At): number {
  const r = Math.PI / 180;
  const h = Math.sin((b.lat - a.lat) * r / 2) ** 2 + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin((b.lon - a.lon) * r / 2) ** 2;
  return 12742 * Math.asin(Math.sqrt(h));
}
export const bearing = (a: At, b: At) => Math.atan2((b.lon - a.lon) * Math.cos(a.lat * Math.PI / 180), b.lat - a.lat);

export interface Bride { km: number; bearing: number }
/** Near: two in three within two hours on foot. Far: every other one over a day away. Otherwise both. */
export function distance(brides: Bride[]): 'near' | 'far' | 'both' {
  const share = (hit: (x: Bride) => boolean) => brides.filter(hit).length / brides.length;
  return share((x) => x.km <= 10) >= 2 / 3 ? 'near' : share((x) => x.km > 25) >= 0.5 ? 'far' : 'both';
}
export interface Frame {
  width: number; cellW: number; cellH: number;
  round: number;               // how flat the middle group is (1 = round)
  sideways: number; upright: number;   // how wide a step is across and up
  label: [number, number];     // half size of a layer's label
}
/** The two scenes: a wide one and one for the phone. Units are pixels of the finished picture, about. */
export const WIDE: Frame = { width: 1000, cellW: 80, cellH: 96, round: 0.5, sideways: 1, upright: 0.88, label: [84, 15] };
export const PHONE: Frame = { width: 460, cellW: 72, cellH: 92, round: 1.75, sideways: 0.62, upright: 1.3, label: [88, 17] };
const NEAR = 10, DAY = 30;     // km: two hours and a day on foot
export const sameVillage = (b: Bride) => b.km < 0.5;

export interface Scene {
  w: number; h: number; portrait: number; names: boolean;
  spots: ([number, number] | null)[];   // the centre of each bride, in the order they came
  layers: { id: 'day' | 'near' | 'same'; path: string; label: [number, number] }[];
  arcs: string[]; far: [number, number];
}

/** The edge of a sheet: an ellipse, slightly uneven like a contour line. */
function sheet(rx: number, ry: number, turn: number): string {
  const pts = Array.from({ length: 72 }, (_, i) => {
    const u = (i / 36) * Math.PI, w = 1 + 0.011 * Math.sin(3 * u + turn) + 0.009 * Math.sin(5 * u + 2 * turn) + 0.007 * Math.sin(9 * u - turn);
    return `${(rx * w * Math.sin(u)).toFixed(1)} ${(-ry * w * Math.cos(u)).toFixed(1)}`;
  });
  return `M${pts.join('L')}z`;
}

/** Brides from the groom's own village stand in the middle, the others in the direction they came from, on the layer
 *  of their distance. Shrinks the portraits until all fit the width; a very large family gets extra room instead. */
export function brideScene(brides: Bride[], f: Frame): Scene {
  const same = brides.map((b, i) => ({ b, i })).filter((x) => sameVillage(x.b));
  const away = brides.map((b, i) => ({ b, i })).filter((x) => !sameVillage(x.b)).sort((a, b) => a.b.km - b.b.km);
  const [lw, lh] = f.label;
  for (let scale = 1, extra = 0; ;) {
    const cw = f.cellW * scale, ch = f.cellH * scale;
    const far = scale > 0.62 ? 0.62 : 0.5;   // names under the portraits push the village's name lower
    let mid: [number, number][] = [];
    for (let x = -15; x <= 15; x++) for (let y = -15; y <= 15; y++) mid.push([x * cw + (Math.abs(y) % 2) * cw / 2, y * ch]);
    mid = mid.sort((a, b) => (a[0] * f.round) ** 2 + a[1] ** 2 - (b[0] * f.round) ** 2 - b[1] ** 2).slice(0, same.length);
    const mx = mid.reduce((s, m) => s + m[0], 0) / (mid.length || 1), my = mid.reduce((s, m) => s + m[1], 0) / (mid.length || 1);
    mid = mid.map(([x, y]): [number, number] => [x - mx, y - my]).sort((a, b) => Math.round(a[1]) - Math.round(b[1]) || a[0] - b[0]);
    const sx = Math.max(cw * 0.6, ...mid.map((m) => Math.abs(m[0]))) + cw * 0.78;
    const sy = Math.max(ch * 0.4, ...mid.map((m) => Math.abs(m[1]))) + Math.max(ch * 0.8, ch * 0.5 + lh * 1.3);

    const rows = (n: number) => Math.max(1, Math.ceil((n * cw * 1.25) / (Math.PI * (sx + sy) * 1.15)));
    const near = cw * (0.36 + extra + rows(away.filter((x) => x.b.km <= NEAR).length));
    const day = cw * (0.2 + extra + rows(away.filter((x) => x.b.km > NEAR && x.b.km <= DAY).length));
    const beyond = (away.at(-1)?.b.km ?? 0) > NEAR;
    const steps: { id: Scene['layers'][number]['id']; r: number }[] = [...(beyond ? [{ id: 'day' as const, r: near + day }] : []), { id: 'near', r: near }, { id: 'same', r: 0 }];
    const labelAt = (r: number): [number, number] => [0, -(sy + r * f.upright)];
    const taken = steps.map((s) => ({ at: labelAt(s.r), w: lw + cw * 0.42, h: lh + ch * 0.42 }));

    const spots: Scene['spots'] = brides.map(() => null);
    same.forEach((x, n) => { spots[x.i] = mid[n]; });
    const put: [number, number][] = [];
    let farAt: [number, number] = [0, 0], fits = true;
    for (const { b, i } of away) {
      const last = i === away.at(-1)!.i;
      const [lo, hi] = b.km <= NEAR ? [cw * 0.56, near - cw * 0.5] : b.km <= DAY ? [near + cw * 0.52, near + day - cw * 0.5] : [near + day + cw * 0.62, near + day + cw * (1.05 + extra)];
      const t = b.km <= NEAR ? b.km / NEAR : b.km <= DAY ? (b.km - NEAR) / (DAY - NEAR) : Math.min(1, (b.km - DAY) / 90);
      const radii = [lo + Math.max(0, hi - lo) * t, ...Array.from({ length: 9 }, (_, n) => lo + n * cw).filter((r) => r <= hi)];
      let spot: [number, number] | null = null;
      for (let n = 0; n < 178 && !spot; n++) {
        const a = b.bearing + Math.ceil(n / 2) * (n % 2 ? 1 : -1) * 0.035;
        for (const r of radii) {
          const x = (sx + r * f.sideways) * Math.sin(a), y = -(sy + r * f.upright) * Math.cos(a);
          const under = y + ch * far + lh / 2;
          if (put.some(([u, v]) => Math.abs(x - u) < cw * 0.97 && Math.abs(y - v) < ch * 0.97)) continue;
          if (taken.some((o) => Math.abs(x - o.at[0]) < o.w && Math.abs(y - o.at[1]) < o.h)) continue;
          if (last && (put.some(([u, v]) => Math.abs(x - u) < lw + cw * 0.36 && v > y && v - ch * 0.45 < under + lh / 2)
            || taken.some((o) => Math.abs(x - o.at[0]) < 2 * lw && Math.abs(under - o.at[1]) < 2 * lh))) continue;
          spot = [x, y];
          break;
        }
      }
      if (!spot) { fits = false; break; }
      put.push(spot);
      spots[i] = spot;
      if (last) farAt = [spot[0], spot[1] + ch * far + lh / 2];
    }

    const edge = near + (beyond ? day : 0);
    const hx = Math.max(sx + edge * f.sideways - cw * 0.4, ...put.map((p) => Math.abs(p[0]))) + cw * 0.72;
    const hy = Math.max(sy + edge * f.upright + lh * 1.6, Math.abs(farAt[1]) + lh * 1.4, ...put.map((p) => Math.abs(p[1]) + ch * 0.72));
    if (!fits && extra <= 9) { extra += 0.35; continue; }
    if (2 * hx > f.width && scale > 0.3) { scale -= 0.04; continue; }

    const w = Math.max(f.width, 2 * hx);
    const limit = w / 2 - lw * 0.9;
    return {
      w, h: 2 * hy, portrait: (cw * 0.6) / w, names: scale > 0.62, spots,
      layers: steps.map((s, n) => ({ id: s.id, path: sheet(sx + s.r * f.sideways, sy + s.r * f.upright, (steps.length - n) * 1.7), label: labelAt(s.r) })),
      arcs: put.map(([x, y]) => {
        const u = Math.atan2(x / sx, -y / sy), ax = sx * 0.96 * Math.sin(u), ay = -sy * 0.96 * Math.cos(u);
        const c = [(x + ax) / 2 + (y - ay) * 0.13, (y + ay) / 2 - (x - ax) * 0.13];
        return `M${ax.toFixed(0)} ${ay.toFixed(0)}Q${c[0].toFixed(0)} ${c[1].toFixed(0)} ${x.toFixed(0)} ${(y - ch * 0.08).toFixed(0)}`;
      }),
      far: [Math.max(-limit, Math.min(limit, farAt[0])), farAt[1]],
    };
  }
}
