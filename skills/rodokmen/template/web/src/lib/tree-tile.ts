// One person as a tile of the family tree. Ancestors and the root's own row both come through here and the tile looks
// its picture up itself, so no kind of person can be drawn without the portrait the site has of them.
import { esc } from './plain.ts';

export interface Tile {
  id: number | string;             // what a press opens
  card: number | string;           // whose card in cards; an ancestor met twice has one
  name: string;
  yrs: string;
  rel?: string;                    // who it is to the visitor, over the name
  us?: boolean;                    // the root's own row: smaller, no relation
  cls?: string;                    // states, each with its leading space
  style?: string;
}

export function personTile(cards: Record<string, { pic?: string } | undefined>, t: Tile): string {
  const pic = cards[t.card]?.pic, [w, h] = t.us ? [40, 50] : [46, 58];
  return `<button type="button" class="rk-tile${t.us ? ' is-us' : ''}${t.us && pic ? ' has-pic' : ''}${t.cls ?? ''}" data-id="${esc(String(t.id))}"${t.style ? ` style="${t.style}"` : ''}>${
    pic ? `<img src="${esc(pic)}" alt="" width="${w}" height="${h}">` : ''}<span class="rk-t">${t.rel === undefined ? '' : `<small>${esc(t.rel)}</small>`}<b>${esc(t.name)}</b><span>${esc(t.yrs)}</span></span></button>`;
}
