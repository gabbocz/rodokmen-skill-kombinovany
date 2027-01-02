// `npm test`: "U nás v rodině". The arithmetic on small invented families, the ink cut on a drawn word, and the built page
// against the export it was built from: nobody living on it, and its figures the ones the data give today.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { MIN, PHONE, WIDE, ageSaid, bornAfter, brideScene, closedSeason, distance, easter, houseChains, leaders, leadingCause, leadingMonths, linesOf, nameKey, reached, relay, tradeOf, type Bride } from './unas-core.ts';
import { causeAlone, inkOf, inkPng, nameAlone, ownersOf, resize } from '../../scripts/pismo.mjs';

test('spellings of one name count together, different names do not', () => {
  assert.equal(nameKey('Marianna'), nameKey('Mariana'));
  assert.equal(nameKey('Jozef'), nameKey('Josef'));
  assert.notEqual(nameKey('Marina'), nameKey('Mariana'));
  assert.notEqual(nameKey('Jan'), nameKey('Jana'));
});

test('a trade is read from what the register says', () => {
  assert.deepEqual(tradeOf(['kovář v Holicích']), { trade: 'craft', word: 'kovář' });
  assert.deepEqual(tradeOf(['rychtář a sedlák v Dolní Rovni čp. 7']), { trade: 'farm', word: 'sedlák' });
  assert.deepEqual(tradeOf(['podruh v Lhotě', 'později domkář']), { trade: 'cottage', word: 'domkář' });
  assert.deepEqual(tradeOf(['horník']), { trade: 'mine', word: 'horník' });
  assert.deepEqual(tradeOf(['zahradnice']), { trade: 'farm', word: 'zahradnice' });
  for (const [text, trade] of [['domkář v Kamenici', 'cottage'], ['sedlák v Lesné', 'farm'], ['chalupník v Železnici', 'cottage'], ['rolník ve Starostíně', 'farm'], ['sedlák v Kamenné Lhotě', 'farm'], ['sedlák (Lesná čp. 5)', 'farm'], ['domkář, Kamenice čp. 5', 'cottage'], ['pracovala v továrně', 'factory']])
    assert.equal(tradeOf([text])?.trade, trade, text);
  assert.equal(tradeOf(['plánoval cestu do Ameriky']), null);
  assert.equal(tradeOf([]), null);
});

test('Easter, Lent and Advent', () => {
  assert.deepEqual([easter(1818), easter(1943), easter(2024)], [{ y: 1818, m: 3, d: 22 }, { y: 1943, m: 4, d: 25 }, { y: 2024, m: 3, d: 31 }]);
  for (const [y, m, d, closed] of [[2024, 2, 13, false], [2024, 2, 14, true], [2024, 3, 31, true], [2024, 4, 1, false], [2024, 11, 30, false], [2024, 12, 1, true], [2024, 12, 26, false],
    [2023, 12, 2, false], [2023, 12, 3, true], [2022, 11, 26, false], [2022, 11, 27, true]] as const) assert.equal(closedSeason({ y, m, d }), closed, `${y}-${m}-${d}`);
});

test('nothing is called the most common unless it is', () => {
  assert.deepEqual(leaders([['Jan', 5], ['Josef', 3]]), ['Jan']);
  assert.deepEqual(leaders([['Jan', 5], ['Josef', 5], ['Petr', 1]]), ['Jan', 'Josef']);
  assert.equal(leaders([['Jan', 2], ['Josef', 1]]), null);
  assert.equal(leaders([['Jan', 3], ['Josef', 3], ['Petr', 3]]), null);
  const far = (...kms: number[]) => distance(kms.map((x) => ({ km: x, bearing: 0 })));
  assert.deepEqual([far(1, 2, 40), far(1, 2, 30, 40), far(1, 30, 40)], ['near', 'far', 'far']);
  assert.equal(far(1, 2, 12, 15), 'both');
});

test('a month leads only when it clearly does', () => {
  const months = (n: number[]) => n.flatMap((c, i) => Array(c).fill(i + 1));
  assert.deepEqual(leadingMonths(months([3, 9, 6])), [2]);
  assert.deepEqual(leadingMonths(months([3, 9, 7])), [2, 3]);
  assert.deepEqual(leadingMonths(months([5, 6, 5])), []);
  assert.deepEqual(leadingMonths(months([1, 7, 2, 1, 1])), [], 'two weddings in March lead nothing');
});

test('the age sentence says no more than the ages do', () => {
  assert.deepEqual(reached([30, 50, 71, 72, 73, 74, 75, 76]), { decade: 70, count: 6, share: 'three' });
  assert.deepEqual(reached([40, 41, 42, 70, 71, 72]), { decade: 50, count: 3, share: 'half' });
  assert.equal(reached([60, 61, 62, 63]).share, 'most');
  assert.equal(reached([95, 96, 97, 98]).decade, 90);
});

test('a cause of death leads only when it clearly does', () => {
  const groups = (n: Record<string, number>) => Object.entries(n).flatMap(([g, c]) => Array(c).fill(g) as string[]);
  const named = ['plice', 'nakaza', 'stari'];
  assert.equal(leadingCause(groups({ plice: 4, nakaza: 2, stari: 2, srdce: 1 }), named), 'plice');
  assert.equal(leadingCause(groups({ plice: 3, nakaza: 3 }), named), null, 'two that tie');
  assert.equal(leadingCause(groups({ plice: 2, nakaza: 1 }), named), null, 'two deaths lead nothing');
  assert.equal(leadingCause(groups({ jine: 5, plice: 3 }), named), null, 'the mixed group has no sentence');
  assert.equal(leadingCause(groups({ plice: 3, a: 2, b: 2, c: 2, d: 2 }), named), null, 'three in eleven');
});

test('a child born after its father died', () => {
  const day = (y: number, m: number, d: number) => ({ y, m, d });
  assert.equal(bornAfter(day(1867, 1, 10), day(1867, 4, 12)), 3);
  assert.equal(bornAfter(day(1867, 1, 10), day(1866, 4, 12)), null);
  assert.equal(bornAfter(day(1867, 1, 10), day(1868, 1, 10)), null, 'a year later the dates are wrong');
});

test('a word on two lines is told from its shape', () => {
  assert.deepEqual([linesOf('Lungensucht', 2.4), linesOf('zánět plic', 3.2), linesOf('Keuchhusten', 1.3), linesOf('Zkornatění srdečních cév', 1.26)], [1, 1, 2, 2]);
  const alone = (word: string, height: number, boxes = [[0, 0, 1, 1]]) => causeAlone({ orig: [word], boxes }, height);
  assert.deepEqual([alone('Keuchhusten', 48), alone('Keuchhusten', 20), alone('Zkornatění srdečních cév. Ochrnutí srdce.', 90)], [1, 0, 0]);
  assert.equal(alone('Innere Fraisen', 60, [[0, 0, 1, 1], [0, 1, 1, 2]]), 0, 'two boxes would lose the second line');
});

test('an age at death is read only where the text gives one', () => {
  assert.deepEqual(['domkář, 50 let', '83 let', 'na souchotiny, 49 let', 've věku 70 let'].map(ageSaid), [50, 83, 49, 70]);
  assert.deepEqual(['po 10 let trvající nemoci', 'po 30 letém manželství', '10 let nemocen', '', undefined].map(ageSaid), Array(5).fill(undefined));
});

test('house chains follow parent to parent in one house', () => {
  const at = (h: Record<number, string>) => new Map(Object.entries(h).map(([k, v]) => [Number(k), new Set([v])]));
  assert.deepEqual(houseChains(at({ 4: 'a/1', 9: 'a/1', 18: 'a/1', 36: 'b/2', 5: 'a/1' })), [{ house: 'a/1', chain: [4, 9, 18] }]);
  assert.deepEqual(houseChains(at({ 4: 'a/1', 9: 'a/1', 36: 'a/1' })), [], 'a missing generation breaks the chain');
});

test('the relay reaches back through overlapping lives only', () => {
  const lives = new Map([[2, { from: 1930, to: 2000 }], [4, { from: 1900, to: 1970 }], [8, { from: 1860, to: 1935 }], [16, { from: 1820, to: 1862 }], [17, { from: 1825, to: 1890 }], [35, { from: 1790, to: 1840 }]]);
  assert.deepEqual(relay(lives, [2, 3]), [2, 8, 17, 35], '16 died two years into the life of 8, too soon to be known');
  assert.deepEqual(relay(new Map(), [2]), []);
  const recent = new Map([[2, { from: 1930, to: 2010 }], [4, { from: 1900, to: 1970 }], [8, { from: 1850, to: 1925 }], [16, { from: 1800, to: 1860 }]]);
  assert.deepEqual(relay(recent, [2, 4, 8]), [2, 4, 8, 16], 'the lives nearest to today count too');
});

test('no bride covers another or a label, in families of any size', () => {
  for (const n of [8, 32, 90, 160]) for (const [name, frame] of [['wide', WIDE], ['phone', PHONE]] as const) for (const kind of ['mixed', 'same', 'near', 'far'] as const) {
    const brides: Bride[] = Array.from({ length: n }, (_, i) => ({ km: kind === 'same' ? 0 : kind === 'near' ? 1 + (i % 9) : kind === 'far' ? 40 + i : i % 3 ? (i * 7) % 45 : 0, bearing: ((i * 2.4) % 6.28) - 3.14 }));
    const s = brideScene(brides, frame), at = s.spots.map((p) => { assert.ok(p, `${name} ${kind} ${n}: someone has no place`); return p; });
    const cw = (s.portrait * s.w) / 0.6, r = [cw * 0.3, cw * 0.375], what = `${name} ${kind} ${n}`;
    at.forEach(([x, y], i) => {
      assert.ok(Math.abs(x) + r[0] <= s.w / 2 + 1 && Math.abs(y) + r[1] <= s.h / 2 + 1, `${what}: outside the picture`);
      for (const [u, v] of at.slice(i + 1)) assert.ok(Math.abs(x - u) >= r[0] * 1.9 || Math.abs(y - v) >= r[1] * 1.9, `${what}: two portraits overlap`);
      for (const l of s.layers) assert.ok(Math.abs(x - l.label[0]) >= r[0] * 0.9 + frame.label[0] * 0.8 || Math.abs(y - l.label[1]) >= r[1] * 0.9 + frame.label[1] * 0.6, `${what}: a label covers a portrait`);
    });
  }
});

test('ink: a word is lifted off grey paper without the ruling, a faint or cut one is refused', () => {
  const w = 400, h = 220, paper = () => Float32Array.from({ length: w * h }, (_, i) => 200 - (i % w) / 20);
  const word = (rows: [number, number]) => { const a = paper(); for (let x = 60; x < 340; x++) for (let y = rows[0]; y < rows[1]; y++) if (Math.abs(y - (rows[0] + rows[1]) / 2 - 40 * Math.sin(x / 14)) < 7) a[y * w + x] = 40; return a; };
  const data = word([50, 170]);
  for (let y = 0; y < h; y++) for (let x = 4; x < 8; x++) data[y * w + x] = 40;
  const ink = inkOf({ data, w, h });
  assert.ok(ink && ink.w < 310 && ink.w > 270 && ink.h < 120, 'the word alone, not the line at the edge');
  assert.ok(inkPng(ink).subarray(1, 4).equals(Buffer.from('PNG')));
  assert.equal(inkOf({ data: paper(), w, h }), null);
  const loose = paper();
  for (let i = 0; i < 12; i++) for (let y = 90; y < 130; y++) for (let x = 0; x < 8; x++) loose[y * w + 40 + i * 28 + x] = 40;
  assert.equal(inkOf({ data: loose, w, h }, 4), null, 'twelve loose strokes are not a word of four letters');
  assert.deepEqual([nameAlone(['Johann'], 4, 60), nameAlone(['Johann Novák, kovář'], 9, 60), nameAlone(['Johann'], 4, 20)], [1, 0, 0]);
  const up = resize(Float32Array.from([0, 100, 0, 100]), 2, [0, 0, 2, 2], 4);
  assert.deepEqual([up.w, up.h, up.data.length], [4, 4, 16]);
});

test('a living name is never cut out of a register', () => {
  const p = (slug: string, more: object) => ({ slug, living: false, gen: 1, events: [], ...more });
  const family = (living: boolean) => ({ a: p('a', { living, birth: { record: 'n1' }, father: 'b', mother: 'c' }), b: p('b', { sex: 'M', events: [{ type: 'marriage', record: 's1' }] }), c: p('c', { sex: 'F', living: true, events: [{ type: 'marriage', record: 's1' }] }) });
  const names = (living: boolean, id: string) => Object.entries(ownersOf(family(living), id)).filter(([, x]) => x).map(([field]) => field);
  assert.deepEqual([names(false, 'n1'), names(true, 'n1'), names(false, 's1')], [['dite', 'otec'], [], ['zenich']]);
});

/* ------------------------------------------------------------------ the built page */
const web = join(import.meta.dirname, '..', '..'), dist = join(web, 'dist');
const pages = ['', 'sk', 'en'].map((l) => join(dist, l, 'pribehy', 'zajimavosti', 'index.html')).filter((f) => existsSync(f));
interface P { slug: string; living: boolean; gen: number; sex: string; given: string; events: { type: string; text: string }[] }

test('a cause of death is cut out only for someone the export gives one', () => {
  const person = (more: object) => ({ a: { slug: 'a', living: false, gen: 2, sex: 'M', events: [{ type: 'death', record: 'u1' }], ...more } });
  assert.equal(ownersOf(person({ cause: { record: 'u1' } }), 'u1').pricina?.slug, 'a');
  assert.equal(ownersOf(person({ cause: { record: 'u2' } }), 'u1').pricina, undefined, 'read from another register');
  assert.equal(ownersOf(person({ cause: { record: null } }), 'u1').pricina, undefined, 'not read from a register');
  assert.equal(ownersOf(person({}), 'u1').pricina, undefined);
  assert.equal(ownersOf(person({ cause: { record: 'u1' }, living: true }), 'u1').pricina, undefined);
});

test('the built page is about people who have died and gives the figures of the current data', () => {
  assert.ok(pages.length, 'build the site first (npm run build)');
  const site = JSON.parse(readFileSync(join(web, 'src/data/site.json'), 'utf8')) as { people: Record<string, P> };
  const people = Object.values(site.people).filter((p) => !p.living && p.gen >= 1);
  const named = people.map((p) => ({ sex: p.sex, name: p.given.split(/\s+/)[0].replace(/[(),?„“]/g, '') })).filter((p) => p.name);
  const working = people.filter((p) => tradeOf(p.events.filter((e) => e.type === 'occupation').map((e) => e.text))).length;
  for (const file of pages) {
    const html = readFileSync(file, 'utf8');
    if (!html.includes('class="un-page"')) continue;   // too little is known: the plain Zajímavosti
    const markup = html.replace(/<script\b[^>]*>.*?<\/script>/gs, '');
    assert.deepEqual(markup.replace(/<style\b.*?<\/style>/gs, '').replace(/<[^>]*>/g, ' ').match(/\{\w+\}/g), null, 'a sentence is missing its value');
    for (const [, slug] of markup.matchAll(/data-who="([^"]+)"/g)) assert.ok(site.people[slug] && !site.people[slug].living, `${slug} is alive or unknown`);
    const cards = JSON.parse(html.match(/id="un-people"[^>]*>(.*?)<\/script>/s)![1]) as Record<string, unknown>;
    for (const slug of Object.keys(cards)) assert.ok(!site.people[slug].living, `${slug} is alive`);
    const sum = (part: string, css: RegExp) => [...(html.match(new RegExp(`id="${part}".*?</section>`, 's'))?.[0] ?? '').matchAll(css)].reduce((n, m) => n + Number(m[1]), 0);
    if (html.includes('id="u-jmeno"')) assert.equal(sum('u-jmeno', /class="un-word"[^>]*>[^<]*<small[^>]*>(\d+)</g), named.length, 'names: run npm run data and build again');
    if (working >= MIN.jobs) assert.equal(sum('u-prace', /<\/span><b class="num">(\d+)</g), working, 'work: run npm run data and build again');
    for (const [src] of html.matchAll(/\/img\/p\/[^"\\]+\.(?:png|webp)/g)) assert.ok(existsSync(join(dist, src)), `${src} is missing: run npm run data`);
  }
});

test('causes of death are shown only where the export gives them, and never for the living', () => {
  const data = JSON.parse(readFileSync(join(web, 'src/data/site.json'), 'utf8')) as { people: Record<string, P & { cause?: object }> };
  const people = Object.values(data.people), given = people.filter((p) => p.cause);
  for (const p of given) assert.ok(!p.living, `${p.slug}: a cause of death that must not be here`);
  const cut = existsSync(join(dist, 'img', 'p')) ? readdirSync(join(dist, 'img', 'p')).filter((f) => f.includes('-pricina.')) : [];
  assert.ok(cut.length <= given.length, 'a cause is still cut out for someone who has none: run npm run data and build again');
  for (const l of ['', 'sk', 'en']) for (const p of people) {
    const file = join(dist, l, 'osoba', p.slug, 'index.html');
    if (existsSync(file)) assert.equal(/(?:ev|ls)-cause/.test(readFileSync(file, 'utf8')), !!p.cause && p.events.some((e) => e.type === 'death' || e.type === 'burial'), `${l}/${p.slug}`);
  }
  if (given.length < MIN.causes) for (const file of pages) assert.ok(!readFileSync(file, 'utf8').includes('id="u-smrt"'));
});

test('no handwriting is left over from a record that is gone', () => {
  const dir = join(dist, 'img', 'p');
  if (!existsSync(dir)) return;
  const site = JSON.parse(readFileSync(join(web, 'src/data/site.json'), 'utf8')) as { records: { key: string }[] };
  const known = new Set(site.records.map(({ key }) => key));
  for (const f of readdirSync(dir)) assert.ok(known.has(f.replace(/-[a-z]+\.(?:png|webp)$/, '')), f);
});
