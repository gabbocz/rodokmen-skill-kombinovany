// The "Od tvé poslední návštěvy" line: what counts as new, and when it stops (scripts/visit.js, inlined as text).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const code = readFileSync(new URL('./visit.js', import.meta.url), 'utf8');
const v = new Function(`${code}; return ftVisit;`)();
const H = 36e5;
const OLD = ['2025-03-02', 0, 0, 0, 9], EVE = ['2025-03-09', 2, 0, 0, 1], NIGHT = ['2025-03-09', 2, 0, 0, 6];
const news = (note: any, days: any[]) => v.gained(note.since, days);

test('a first visit, or cleared data, has no news', () => {
  for (const none of [null, {}, { at: 1, seen: '' }]) assert.deepEqual(news(v.next(none, [NIGHT, OLD], 0), [NIGHT, OLD]), [0, 0, 0, 0]);
});

test('news stays for a visit, and is gone on the next one', () => {
  let note = v.next(null, [OLD], 0);
  note = v.next(note, [EVE, OLD], 10 * H);
  assert.deepEqual(news(note, [EVE, OLD]), [2, 0, 0, 1]);
  note = v.next(note, [EVE, OLD], 11 * H);
  assert.deepEqual(news(note, [EVE, OLD]), [2, 0, 0, 1]);
  assert.deepEqual(news(v.next(note, [EVE, OLD], 18 * H), [EVE, OLD]), [0, 0, 0, 0]);
});

test('opening Co přibylo ends it at once, and later additions still show', () => {
  const note = v.read([EVE, OLD], 0);
  assert.deepEqual(news(v.next(note, [EVE, OLD], 1), [EVE, OLD]), [0, 0, 0, 0]);
  assert.deepEqual(news(v.next(note, [NIGHT, OLD], 1), [NIGHT, OLD]), [0, 0, 0, 5]);
});

test('what is added later the same day is told on the next visit', () => {
  const note = v.next(null, [EVE, OLD], 0);
  assert.deepEqual(news(v.next(note, [NIGHT, OLD], 7 * H), [NIGHT, OLD]), [0, 0, 0, 5]);
});

test('something taken back never counts below zero', () => {
  assert.deepEqual(news(v.next(v.read([NIGHT], 0), [EVE], 1), [EVE]), [0, 0, 0, 0]);
});

test('a note from before counts: the newest day once more, an older day not again', () => {
  const note = { at: 0, since: '2025-03-09', seen: '2025-03-09' };
  assert.deepEqual(news(v.next(note, [NIGHT, OLD], 7 * H), [NIGHT, OLD]), [2, 0, 0, 6]);
  const older = { at: 0, since: '2025-03-02', seen: '2025-03-02' };
  assert.deepEqual(news(v.next(older, [NIGHT, OLD], 7 * H), [NIGHT, OLD]), [2, 0, 0, 6]);
});
