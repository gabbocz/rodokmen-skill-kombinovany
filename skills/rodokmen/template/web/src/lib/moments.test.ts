// What the person page says must be what the record says. Reads dist/: run `npm run build` first.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const WEB = join(import.meta.dirname, '..', '..');
const SITE = JSON.parse(readFileSync(join(WEB, 'src', 'data', 'site.json'), 'utf8'));
interface E { type: string; text?: string; place?: string | null; record?: string }
interface P { slug: string; living?: boolean; events: E[] }
const pageOf = (slug: string) => join(WEB, 'dist', 'osoba', slug, 'index.html');
const part = (html: string, kind: string) => html.split(`class="ls-m is-${kind}"`)[1]?.split('class="ls-m')[0] ?? '';

test('a burial or a baptism place is never told as the place of death or birth', () => {
  for (const p of Object.values(SITE.people) as P[]) {
    if (p.living || !existsSync(pageOf(p.slug))) continue;
    const html = readFileSync(pageOf(p.slug), 'utf8');
    for (const kind of ['birth', 'death']) {
      const e = p.events.find((x) => x.type === kind);
      if (!e || e.place) continue;
      const head = part(html, kind).match(/<h2>([\s\S]*?)<\/h2>/)?.[1] ?? '';
      assert.ok(!/^\s*(?:Zemřel|Narodil)a?(?: se)? <b>v obci/.test(head), `${p.slug}: ${head}`);
    }
  }
});

test('"the records call him" stands only over a trade with a record', () => {
  for (const p of Object.values(SITE.people) as P[]) {
    if (p.living || !existsSync(pageOf(p.slug))) continue;
    const work = part(readFileSync(pageOf(p.slug), 'utf8'), 'work');
    if (/V zápisech stojí jako/.test(work)) assert.match(work, /data-record="/, p.slug);
  }
});
