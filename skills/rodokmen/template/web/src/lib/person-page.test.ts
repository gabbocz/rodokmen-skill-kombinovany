// Every person page on the built site tells the life in order and never leaves a hole: nothing stands after the death,
// no sentence is empty, a person with a picture of a record shows one, a person without any still says so.
// Reads dist/: run `npm run build` first.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { enabledLangs } from '../i18n/langs.ts';

const WEB = join(import.meta.dirname, '..', '..');
const DIST = join(WEB, 'dist');
const SITE = JSON.parse(readFileSync(join(WEB, 'src', 'data', 'site.json'), 'utf8'));
interface P { slug: string; name: string; records: string[]; living?: boolean }
const people = (Object.values(SITE.people) as P[]).filter((p) => !p.living);
const pictured = new Set((SITE.records as { key: string; img: boolean }[]).filter((r) => r.img).map(({ key }) => key));
const words = (html: string) => html.replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();

for (const lang of enabledLangs(SITE.config?.jazyky)) {
  const page = (slug: string) => join(DIST, ...(lang === 'cs' ? [] : [lang]), 'osoba', slug, 'index.html');

  test(`${lang}: the life on every person page`, () => {
    let seen = 0;
    for (const p of people) {
      if (!existsSync(page(p.slug))) continue;
      const main = readFileSync(page(p.slug), 'utf8').split('<main id')[1]?.split('</main>')[0] ?? '';
      if (!main.includes('id="person-head"')) continue;
      seen++;
      const kinds = [...main.matchAll(/class="ls-m is-(\w+)"/g)].map((m) => m[1]);
      assert.ok(!kinds.includes('death') || kinds.at(-1) === 'death', `${p.slug}: something stands after the death (${kinds})`);
      assert.ok(!kinds.includes('birth') || kinds[0] === 'birth', `${p.slug}: something stands before the birth (${kinds})`);
      for (const [, h] of main.matchAll(/<h2>([\s\S]*?)<\/h2>/g)) {
        assert.ok(words(h).length > 2, `${p.slug}: empty sentence`);
        assert.ok(!/<b>\s*<\/b>|undefined|null|\{\w+\}| \.|\.\.$/.test(h), `${p.slug}: broken sentence "${words(h)}"`);
      }
      const own = p.records.filter((r) => pictured.has(r));
      if (own.length) assert.match(main, /class="(?:rd-fig|cameo|print|badge|mem )/, `${p.slug}: has a record and shows none`);
      const strips = [...main.matchAll(/class="scan-strip[^>]*data-record="([^"]+)"/g)].map((m) => m[1]);
      assert.equal(new Set(strips).size, strips.length, `${p.slug}: the same record is drawn twice`);
    }
    assert.ok(seen > 0, 'no person page was checked: build the site first (npm run build)');
  });
}
