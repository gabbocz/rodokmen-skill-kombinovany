// `npm test` after `npm run build`: every removed address opens in the built site (dist/) and lands on something real.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import { MOVED } from '../../integrations/redirects.mjs';

const dist = new URL('../../dist/', import.meta.url);
const built = existsSync(new URL('presmerovani.json', dist));
const page = (path: string) => readFileSync(new URL(`.${path}index.html`, dist), 'utf8');
const langs: string[] = built ? JSON.parse(readFileSync(new URL('presmerovani.json', dist), 'utf8')).langs : [];
const has = (html: string, id: string) => html.includes(`id="${id}"`);

/** Where the forwarding script sends a visitor who came with this query and anchor. */
function follow(stub: string, search: string, hash: string): string {
  let to = '';
  runInNewContext(stub.match(/<script>(.*?)<\/script>/)![1], { location: { search, hash, replace: (u: string) => { to = u; } } });
  return to;
}

test('old addresses forward in every language, keep ?query and #anchor and stay out of search', { skip: !built && 'no dist/' }, () => {
  for (const lang of langs) {
    const pre = lang === 'cs' ? '' : `/${lang}`;
    for (const [from, to, anchor] of MOVED) {
      const stub = page(pre + from);
      assert.match(stub, /name="robots" content="noindex/, pre + from);
      assert.ok(stub.indexOf('http-equiv="refresh"') > 0 && !stub.includes('data-pagefind-body'), pre + from);
      assert.equal(follow(stub, '?a=1', ''), `${pre}${to}?a=1${anchor}`);
      assert.equal(follow(stub, '', '#x'), `${pre}${to}#x`);
      const target = page(pre + to);
      assert.ok(!target.includes('http-equiv="refresh"'), pre + to);
    }
  }
});

test('old anchors land on the right thing', { skip: !built && 'no dist/' }, () => {
  const site = JSON.parse(readFileSync(new URL('../data/site.json', import.meta.url), 'utf8'));
  for (const lang of langs) {
    const pre = lang === 'cs' ? '' : `/${lang}`;
    const stories = page(`${pre}/pribehy/`), ours = page(`${pre}/pribehy/zajimavosti/`);
    for (const n of site.names?.prijmeni ?? []) assert.ok(has(ours, n.id), `${pre} #${n.id}`);
    if (site.names?.prijmeni.length) assert.ok(has(ours, 'prijmeni'));
    for (const r of site.names?.regiony ?? []) assert.ok(has(ours, `kraj-${r.id}`), `${pre} #kraj-${r.id}`);
    for (const m of stories.matchAll(/href="[^"]*\/pribehy\/jak-se-zilo\/([a-z0-9-]+)\/"/g)) assert.ok(has(stories, m[1]), `${pre} #${m[1]}`);
  }
});

test('nothing in the built pages still links to a removed address', { skip: !built && 'no dist/' }, () => {
  const old = new RegExp(`href="(/sk|/en)?(${MOVED.map((m) => m[0]).join('|')})([?#][^"]*)?"`);
  for (const path of ['/', '/pribehy/', '/pribehy/zajimavosti/', '/archiv/zapisy/', '/archiv/fotky/', '/hledat/', '/mista/', '/strom/']) {
    assert.doesNotMatch(page(path), old, path);
  }
});
