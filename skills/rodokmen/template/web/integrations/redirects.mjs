// Old addresses of the first site (web/, before the redesign) to their new places (ia_ux.md section 2), written
// after every build as dist/presmerovani.json and applied by the login gate (brana/worker.js) once the visitor
// is logged in, so a bookmark from the old site lands on the right page. A JSON file read by the gate rather than
// Cloudflare's own _redirects, because the gate runs first for every request (run_worker_first) and must work
// the same in the local test (brana/worker.test.mjs).
// exact: old path -> new path. prefix: [old prefix, new prefix], the rest of the path is kept (/dnes/x/ -> /osoba/x/).
//
// Pages that were folded into others keep their address as a tiny forwarding file in dist (MOVED), so it works on every
// host without its configuration.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { enabledLangs } from '../src/i18n/langs.ts';

export function redirectTable(site) {
  const exact = {
    '/dnes/': '/strom/', 
    '/zajimavosti/': '/pribehy/zajimavosti/', '/jmena/': '/pribehy/zajimavosti/', '/osa/': '/pribehy/doby/', '/doby/': '/pribehy/doby/',
    '/domy/': '/mista/', '/rody/': '/strom/', '/mapa/': '/mista/', '/vejir/': '/strom/', '/predci/': '/strom/',
    '/zapisy/': '/archiv/zapisy/', '/fotky/': '/archiv/fotky/', '/hledame/': '/archiv/hledame/', '/prihlaseni.html': '/',
    // Jak to víme was folded into Zápisy (web review 2026-11-15).
    '/archiv/jak-to-vime/': '/archiv/zapisy/', '/en/archiv/jak-to-vime/': '/en/archiv/zapisy/',
    '/sk/archiv/jak-to-vime/': '/sk/archiv/zapisy/',
  };
  // /rod/<line>/ opened the line's page: now the tree centred on the line's first ancestor.
  for (const l of Object.values(site.lines ?? {})) exact[`/rod/${l.slug}/`] = l.root ? `/strom/?osoba=${l.root}` : '/strom/';
  // /rodina/<id>/ was one couple: now the father's page, else the mother's, else the child's.
  const pages = new Set([...Object.keys(site.people ?? {}), ...Object.keys(site.living ?? {})]);
  for (const f of Object.values(site.families ?? {})) {
    const to = [f.father, f.mother, f.child].find((s) => s && pages.has(s));
    exact[`/rodina/${f.id}/`] = to ? `/osoba/${to}/` : '/strom/';
  }
  const prefix = [['/dnes/', '/osoba/'], ['/zdroj/', '/zapis/']];
  return { exact, prefix, langs: enabledLangs(site.config?.jazyky) };
}

/** [removed page, where it lives now, anchor when the old link had none] */
export const MOVED = [
  ['/pribehy/jak-se-zilo/', '/pribehy/', '#jak-se-zilo'],
  ['/pribehy/jmena/', '/pribehy/zajimavosti/', '#prijmeni'],
  ['/archiv/', '/archiv/zapisy/', ''],
];

const CONTINUE = { cs: 'Stránka se přestěhovala, pokračovat', sk: 'Stránka sa presťahovala, pokračovať', en: 'This page has moved, continue' };

/** The forwarding file. The script keeps ?query and #anchor. */
export function forward(lang, to, anchor) {
  const pre = lang === 'cs' ? '' : `/${lang}`;
  return `<!doctype html><html lang="${lang}"><head><meta charset="utf-8"><meta name="robots" content="noindex, nofollow">`
    + `<meta name="viewport" content="width=device-width, initial-scale=1"><title>${CONTINUE[lang]}</title><style>html{background:#F6F2E9}</style>`
    + `<script>var t='${pre}${to}',h=location.hash;location.replace(t+location.search+(h||(t==='${pre}${to}'?'${anchor}':'')))</script>`
    + `<noscript><meta http-equiv="refresh" content="0;url=${pre}${to}${anchor}"></noscript></head>`
    + `<body><noscript><a href="${pre}${to}${anchor}">${CONTINUE[lang]}</a></noscript></body></html>\n`;
}

export default function redirects() {
  return {
    name: 'rodokmen-redirects',
    hooks: {
      'astro:build:done': ({ dir, logger }) => {
        const site = JSON.parse(readFileSync(new URL('../src/data/site.json', import.meta.url), 'utf8'));
        const table = redirectTable(site);
        writeFileSync(fileURLToPath(new URL('presmerovani.json', dir)), JSON.stringify(table));
        for (const lang of table.langs) for (const [from, to, anchor] of MOVED) {
          const at = new URL(`.${lang === 'cs' ? '' : `/${lang}`}${from}`, dir);
          if (existsSync(new URL('index.html', at))) { logger.warn(`${from} is a page of this project, not forwarded to ${to}`); continue; }
          mkdirSync(at, { recursive: true });
          writeFileSync(new URL('index.html', at), forward(lang, to, anchor));
        }
        logger.info(`${Object.keys(table.exact).length + table.prefix.length} old addresses redirected (dist/presmerovani.json)`);
      },
    },
  };
}
