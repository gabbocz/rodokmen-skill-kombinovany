// "U nás v rodině": the words that depend on which trade, month, decade or number the family's data gives. The
// sentences themselves are in the catalogues (unas.*); the stars mark the words printed bold.
import type { Lang } from './langs';
import type { Trade } from '../lib/unas-core';

/** What the most common way of life was, finishing "U nás v rodině …", and the label under its sign. */
export const TRADE: Record<Lang, Record<Trade, [says: string, label: string]>> = {
  cs: {
    office: ['se *sedělo v kanceláři* nebo za katedrou.', 'Úřad a škola'], craft: ['se žilo *řemeslem*.', 'Řemeslo'],
    shop: ['se *obchodovalo*.', 'Obchod'], mine: ['se *fáralo*.', 'Důl'], factory: ['se pracovalo *ve fabrice nebo na dráze*.', 'Fabrika a dráha'],
    forest: ['se chodilo *do lesa*.', 'Les'], army: ['se sloužilo *v armádě*.', 'Vojsko'], farm: ['se *hospodařilo*.', 'Hospodářství'],
    cottage: ['se žilo *ve vlastním domku*, skoro bez polí.', 'Domek bez polí'], service: ['se pracovalo *u cizích*.', 'U cizích'],
  },
  sk: {
    office: ['sa *sedelo v kancelárii* alebo za katedrou.', 'Úrad a škola'], craft: ['sa žilo *remeslom*.', 'Remeslo'],
    shop: ['sa *obchodovalo*.', 'Obchod'], mine: ['sa *fáralo*.', 'Baňa'], factory: ['sa pracovalo *vo fabrike alebo na železnici*.', 'Fabrika a železnica'],
    forest: ['sa chodilo *do lesa*.', 'Les'], army: ['sa slúžilo *v armáde*.', 'Vojsko'], farm: ['sa *gazdovalo*.', 'Hospodárstvo'],
    cottage: ['sa žilo *vo vlastnom domčeku*, takmer bez polí.', 'Dom bez polí'], service: ['sa pracovalo *u cudzích*.', 'U cudzích'],
  },
  en: {
    office: ['people worked *in offices and schools*.', 'Office and school'], craft: ['people lived *by a craft*.', 'Crafts'],
    shop: ['people *kept shops and inns*.', 'Trade'], mine: ['people worked *down the mine*.', 'Mine'], factory: ['people worked *in factories and on the railway*.', 'Factory and railway'],
    forest: ['people worked *in the forest*.', 'Forest'], army: ['people *served in the army*.', 'Army'], farm: ['people *farmed*.', 'Farming'],
    cottage: ['people had *a cottage of their own* and hardly any land.', 'Cottage, no land'], service: ['people worked *for others*.', 'In service'],
  },
};

const NUMBERS: Record<Lang, string[]> = {
  cs: ['', '', 'dvě', 'tři', 'čtyři', 'pět', 'šest', 'sedm', 'osm', 'devět', 'deset'],
  sk: ['', '', 'dve', 'tri', 'štyri', 'päť', 'šesť', 'sedem', 'osem', 'deväť', 'desať'],
  en: ['', '', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'],
};
export const numberWord = (n: number, lang: Lang) => NUMBERS[lang][n] || String(n);

/** "v únoru", "vo februári", "in February". */
export function inMonth(m: number, lang: Lang): string {
  const cs = ['lednu', 'únoru', 'březnu', 'dubnu', 'květnu', 'červnu', 'červenci', 'srpnu', 'září', 'říjnu', 'listopadu', 'prosinci'];
  const sk = ['januári', 'februári', 'marci', 'apríli', 'máji', 'júni', 'júli', 'auguste', 'septembri', 'októbri', 'novembri', 'decembri'];
  if (lang === 'cs') return `v\u00a0${cs[m - 1]}`;
  if (lang === 'sk') return `${m === 2 ? 'vo' : 'v'}\u00a0${sk[m - 1]}`;
  return `in ${monthName(m, 'en')}`;
}
export const monthName = (m: number, lang: Lang) => new Intl.DateTimeFormat(lang, { month: 'long', timeZone: 'UTC' }).format(Date.UTC(2000, m - 1, 1));

/** "sedmdesátky" (dožil se sedmdesátky), "seventy". */
export function decadeWord(d: number, lang: Lang): string {
  const words: Record<Lang, string[]> = {
    cs: ['třicítky', 'čtyřicítky', 'padesátky', 'šedesátky', 'sedmdesátky', 'osmdesátky', 'devadesátky'],
    sk: ['tridsiatky', 'štyridsiatky', 'päťdesiatky', 'šesťdesiatky', 'sedemdesiatky', 'osemdesiatky', 'deväťdesiatky'],
    en: ['thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety'],
  };
  return words[lang][d / 10 - 3];
}
