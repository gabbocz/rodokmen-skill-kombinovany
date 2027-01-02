// The words of a house page. Apart from houses.ts so houses.test.ts can run them in plain Node.
/** One house may carry several numbers over time: "94, 176, 89". */
export const numbersOf = (cp: string | number) => String(cp).split(/[,;]/).map((x) => x.trim()).filter((x) => /[\p{L}\d]/u.test(x));
const numberRe = (cp: string) => `čp\\.\\s*(?:${numbersOf(cp).map((x) => x.replace(/[^\p{L}\d]/gu, '\\$&')).join('|')})(?![\\p{L}\\d/])`;
const HOUSE_WORD = '(?:grunt|chalup|chaloup|dům|dom|stat[ek]|usedlost|hosp|mlýn|kovárn|krčm|dvor|dvůr|podsed|pasek|stavení)\\p{L}*';

/** On the page of house 57 "v čp. 57 se mu rodily děti" says "tady se mu rodily děti", and "grunt čp. 57" only "grunt".
    Any other sentence keeps the number: "do čp. 57 se přiženil". */
export const hereWords = (text: string, cp: string) => (!numbersOf(cp).length ? text : text
  .replace(new RegExp(`(?<!\\p{L})([Vv])e?\\s+(?:domě\\s+)?${numberRe(cp)}`, 'gu'), (_, v: string) => (v === 'V' ? 'Tady' : 'tady'))
  .replace(new RegExp(`(?<!\\p{L})(${HOUSE_WORD})\\s+${numberRe(cp)}`, 'giu'), '$1'));

/** "řezník a hostinský v Horní Lhotě čp. 70" on the page of that house: "řezník a hostinský". */
export function hereText(text: string, cp: string, lived: string): string {
  if (!numbersOf(cp).length) return text;
  const n = numberRe(cp), word = '(?!(?:v|ve|z|ze|na)\\s)\\p{L}+';
  const parts = text.split(/,\s+(?=\p{Ll})/u), here = parts.filter((x) => new RegExp(n, 'u').test(x));
  const cut = (here.length ? here : parts).map((x) => x
    .replace(new RegExp(`(?:^|\\s+)(?:v|ve|z|ze)\\s+(?:domě\\s+)?${n}`, 'u'), '')
    .replace(new RegExp(`(?:^|\\s+)(?:v|ve|na|z|ze)\\s+\\p{Lu}\\p{L}*(?:\\s+${word})*\\s+${n}`, 'u'), '')
    .replace(new RegExp(`^\\p{Lu}\\p{L}*(?:\\s+(?!(?:po|v|ve|z|ze|na)\\s)\\p{L}+)*\\s+${n}$`, 'u'), '').trim()).filter(Boolean);
  const said = [...new Set(cut)].join(', ');
  return !said || /^bydlela?$/.test(said) ? lived : said;
}
