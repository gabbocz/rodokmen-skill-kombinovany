// /mista/ counts villages twice: the list (every village) and the caption of the time slider (villages with a dated
// record). They disagreed once (22 vs 21) because a place pattern in data/mista.json matched a land-book office
// note and missed the real burial there. Reads dist/: run `npm run build` first.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const PAGE = join(import.meta.dirname, '..', '..', 'dist', 'mista', 'index.html');

test('the places hub timeline and list count the same villages', { skip: !existsSync(PAGE) && 'no dist' }, () => {
  const html = readFileSync(PAGE, 'utf8');
  if (/class="[^"]*\bm-empty\b/.test(html)) {
    assert.doesNotMatch(html, /class="m-(map|vlist|cap)\b/, 'the empty state must not render a map');
    return;
  }
  const timeline = Number(html.match(/class="m-cap"[^>]*>[^<]*?(\d+)\s+obc/)?.[1]);
  const list = html.slice(html.indexOf('class="m-vlist"'));
  const cards = list.slice(0, list.indexOf('</ul>')).match(/<li>/g)?.length ?? 0;
  assert.ok(timeline > 0, 'caption count not found');
  assert.equal(timeline, cards, 'timeline caption vs list: a village has no dated record (check its "re" in data/mista.json)');
});
