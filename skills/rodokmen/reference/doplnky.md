# Doplňky zkombinované verze

Co je tu navíc proti verzi Po předcích 2.0.7 (stav 2. 1. 2027). Síť i tady jen přes brzdu, nástroje ji mají samy.

## Hroby a padlí
- `hroby_sk.py` – slovenské hřbitovy virtualnycintorin.sk, cemetery.sk a pohrebiska.sk (doplňuje `cintoriny.py` a `pohrebiska.py`).
  U virtualnycintorin.sk vypíše jen počty a odkaz: jména a data portál nástrojům zakazuje, čtou se v prohlížeči.
- `hroby.py` – hřbitovní pasporty českých obcí na GisOnline.cz. `najdi "Obec"`, `stahni <číslo>`, `hledej <příjmení>`.
- `valecne_hroby.py` – pomníky padlých v obci a padlí z 1. světové války podle příjmení (evidencevh.mo.gov.cz).
- Databáze vojáků VÚA jde otevřít i adresou `www.vuapraha.cz/vojensky-historicky-archiv/databaze-vha/?sn=<příjmení>&pl=<místo>&dtb=fallen-first`
  (dál `fallen-second`, `abroad-second`, `legio`), jen v prohlížeči.
- Shoda jména u hrobu nebo vojáka je stopa. Ověř ji matrikou, rokem narození nebo u rodiny.

## Archivy a čtení
- `narp.py "<slovo>"` – fondy obce ve všech českých archivech (Národní archivní portál): podklad pro `archivni_dotazy.md`.
- `zesil_snimek.py <snímek> [x0,y0,x1,y1]` – vybledlé písmo. Čti ze srovnání s originálem, zesílení zvýrazní i skvrny.
- `fronta.py` – předci bez rodičů, seřazení od nejlevnějšího dalšího kroku. Kde hledat dál, řekne nejdřív `dalsi.py` (nejisté
  vazby, okna let, hotové dotazy); `fronta.py` k tomu dá celý seznam do `pracovni/fronta.md`.
- `porovnej_mh.py <export.ged>` – porovná strom z MyHeritage s naším: konflikty, nové osoby, nesmysly. Bez sítě. Německé názvy obcí
  si doplň do `data/aliasy_obci.json` (`{"trautenau": "trutnov"}`).

## Index matrik (`sdileni.py hledej`, `shody`)
- Index vydává zápisy po částech (`data/precteno/<c>.json.gz`), `data/precteno.json` už neexistuje. Základní verze do 1.16.0 proto
  mlčky hlásí, že nic nenašla ([issue 12](https://github.com/lunashirley/rodokmen-matrika/issues/12)); tady je to opravené.
- Místní kopie je v `~/.cache/rodokmen_sdileni/index.db` (SQLite, asi 200 MB). První stažení trvá asi 7 minut, hledání pak
  zlomek sekundy. Obnoví se nejvýš jednou denně, a jen když má web jinou verzi.
- Když se index nestáhne, hledá se v poslední kopii; bez ní nástroj skončí chybou. Chyba není „v indexu nic není“.
- Zásah je stopa: zápis přečti na snímku, do té doby `prob`.

## Brzda
- Web, který odmítne nástroje (403) i po pauze a mezi tím nic nevydal, `slusne.py` zastaví na 1, pak na 3 a 7 dní. První úspěšná
  odpověď počítadlo vynuluje. Neobcházej to, čti tam v prohlížeči.

## Kontroly
- `naslepo.py` a `kontroly.md` jsou naše (gabbocz, [PR 316](https://github.com/sarsonj/rodokmen-skill/pull/316)), Po předcích je má od verze 1.9.0.
  `naslepo.py <složka> --od <commit>` připraví malou kontrolu, `--audit <počet>` velký audit; pomocník čte výřezy bez našeho přepisu.
- Malá kontrola naslepo po každé uzavřené větvi, nejpozději po asi 20 nových zápisech. U velkého auditu nejvýš 2–4 pomocníci
  najednou a výsledky ukládat průběžně (`kontroly.md`).
- `precteno.py` nebere „nepřečteno“, „nečteno“, „zbývá“ ani plán za „Dál:“ v deníku jako přečtený snímek.

## Pravidla proti chybám ve čtení
- **Rozpor nejdřív znovu přečti, pak vysvětluj.** Než napíšeš „písař se spletl“, přečti znovu oba zápisy; do té doby `prob`.
- **Klíčový údaj čti podruhé naslepo:** pomocník dostane jen výřez a „přepiš celý zápis“, ne očekávané jméno, rok ani dům.
- **Mezera zůstává mezerou:** „[…]“ a „(?)“ přenes i do překladu, deníku a příběhu. Závěr na nich postavený je nejvýš `prob`.
- **Shoda dvou čtení není důkaz** (1 a 7 splete i druhý čtenář stejně). Porovnej až po obou čteních a rozhodni na zvětšeném výřezu.
- **Čí *filia / uxor / vidua*:** přečti celý řádek kmotrů; jméno ve 2. pádě obvykle následuje, *ejus / ejusdem* ukazuje na předchozí osobu.
- **Gruntovní knihy:** co se převádí, ber z textu, ne z čísla domu v nadpisu. Částky sečti (1 kopa = 60 grošů), nesedí-li, čti znovu.
- **Po opravě** vyhledej starou hodnotu ve všech souborech `data/`.
- Pole `y` nepiš s rozmezím narození („asi 1779–1782“): web druhý rok ukáže jako úmrtí. Piš „asi 1780“ a rozmezí dej do faktů.

## Web: úkoly a žádosti
Stránka `/archiv/ukoly/` a oddíl u osob ukazují, co se musí vyžádat mimo internet. Zdrojem je `data/archivni_dotazy.md`, každá věc
je oddíl s řádkem pod nadpisem:

```
## Oddací list Novákových
<!-- ukol: osoby=4,5; stav=koncept; kdo=Petr; komu=matriční úřad Holice -->
```

- `stav` = `napad`, `zadano`, `koncept`, `odeslano`, `vyrizeno` (povinný). Nepovinné: `osoby`, `nazev`, `kdo`, `komu`, `odeslano`, `pripomenout`.
- Odrážky `- [ ]` a `- [x]` jsou kroky, text v bloku mezi třemi zpětnými apostrofy je znění žádosti. Oddíl bez řádku se ukáže jako nápad.
- `web.json` → `"ukoly_kdo": {"petr": 2}` přiřadí jméno z `kdo` k osobě, na její stránce pak úkol uvidí.
- Jde to na web: adresy, telefony ani e-maily sem nepiš.

## Web: drobnosti
- `web.json` → `sourozenci.roky` (`{"eva": 2010}`) dá rok do středu vějíře dítěti, které ho jinde na webu nemá.
- Před každým sestavením `scripts/uklid_dist.mjs` smaže ze `dist/` kopie „en 2“, které tam přidává iCloud.

## Po aktualizaci projektu
`python3 -I tools/overit_upravy.py` porovná `tools/` a `web/` s posledním uložením: konflikty, zmizelé funkce a ztracené vlastní úpravy.
Novou verzi hledá `verze.py` v repozitáři `gabbocz/rodokmen-skill-kombinovany`, ne u původních autorů.
