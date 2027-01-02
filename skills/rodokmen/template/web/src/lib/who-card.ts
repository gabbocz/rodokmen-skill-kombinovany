// The quick look at a person: one card for the fan, the family tree and "U nás v rodině". Pure markup, so the browser
// builds it from the data lib/who-data.ts prepared; scripts/who-card.ts opens and places it.
import { esc } from './plain.ts';

export interface WhoCard {
  n: string;                       // name
  y: string;                       // years
  r?: string;                      // who it is to a visitor who has not said who they are
  h?: string;                      // their page; relatives beside the direct line have none
  pic?: string;
  s?: string[];                    // sentences, HTML
  z?: [src: string, what: string, href: string, record: string];   // their name as a register wrote it
}
export interface CardWords { close: string; open: string }

/** rel is plain text (with slug, ftApplyViewer rewrites it for whoever is visiting); acts and foot are ready HTML from the page that shows the card. */
export function whoCardHtml(c: WhoCard, w: CardWords, o: { rel?: string; slug?: string; acts?: string; foot?: string } = {}): string {
  const rel = o.rel ?? c.r ?? '';
  return `<button type="button" class="wc-x" aria-label="${esc(w.close)}">×</button>
    <div class="wc-h">${c.pic ? `<img src="${esc(c.pic)}" alt="" width="72" height="90" data-vt="person-photo">` : ''}<div>
      <h2>${c.h ? `<a href="${esc(c.h)}" data-dir="past" data-vt="person-name">${esc(c.n)}</a>` : esc(c.n)}</h2>
      <p class="wc-meta">${o.slug ? `<b data-rel="${esc(o.slug)}"${rel ? '' : ' hidden'}>${esc(rel)}</b> ` : rel ? `<b>${esc(rel)}</b> ` : ''}<span class="num">${esc(c.y)}</span></p></div></div>
    ${c.z ? `<a class="wc-strip" href="${esc(c.z[2])}" data-record="${esc(c.z[3])}"><img src="${esc(c.z[0])}" alt=""><small>${esc(c.z[1])}</small></a>` : ''}
    ${c.s?.length ? `<ul class="wc-says">${c.s.map((x) => `<li>${x}</li>`).join('')}</ul>` : ''}
    ${c.h || o.acts ? `<p class="wc-acts">${c.h ? `<a class="btn" href="${esc(c.h)}" data-dir="past">${esc(w.open)} <span class="arrow" aria-hidden="true"></span></a>` : ''}${o.acts ?? ''}</p>` : ''}
    ${o.foot ?? ''}`;
}
