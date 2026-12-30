# Tištěná rodinná kniha (`tools/kniha.py`)

Kniha k tisku z dat rodokmenu: 210 × 260 mm na výšku, šitá vazba v plátně, jeden kus stačí. Je to dárek, který má v rodině
zůstat. PDF tiskne Chrome, Chromium nebo Edge.

## Co v knize je

Kniha vypráví jednu rodinu po druhé, data jsou až vzadu. Pravidla pro každou stranu, i když do knihy zasahuješ:
- Na dvojstraně je jeden velký obraz a jedna myšlenka. Každá věc je v knize jednou.
- Co v datech není, to se vynechá. Žádný prázdný rámeček: bez fotky nese stranu jméno, rukopis, mapa nebo kresba.
- Kniha sama sebe nevysvětluje. Čísla, značky jistoty a kódy archivů patří jen do rejstříku a pramenů.
- Dvojstrany začínají vlevo. Kde to nevyjde, vloží běh sám stranu s kresbou větve, bílá strana v knize není.

1. **Desky, předsádka** (stará mapa domova prvního rodu zlatou linkou), titul, strana s věnováním (bez něj tři linky:
   Tuhle knihu má, od koho, kdy) a obsah.
2. **I. Tvoji nejbližší**: rodiče na jedné straně (jména, fotka, kolikrát v knize vyprávějí), každá dvojice prarodičů na dvojstraně:
   vlevo fotka, zápis o svatbě nebo vzpomínka, vpravo jejich životy. Rodokmen má vlevo tátovu stranu, vpravo máminu: šest pokolení
   se jmény, zemřelí sourozenci ze `SOUROZENCI`, nedoložené spojení čárkovaně. Pak *Všechna vlákna vedou k tobě* (`tools/vlakna.py`),
   od šesti známých vláken.
3. **II. Rody** (`tools/kapitola.py`): kapitola na každý rod z `LINES` (bez `LINES` prarodiče), 4 až 10 stran podle toho, co o něm je:
   - stará mapa domovské obce přes dvojstranu s kroužkem u domu, jméno rodu, čí je to rod a řada předků až ke čtenáři; bez mapy
     jedna strana s kresbou řemesla;
   - příběh a proti němu fotka nebo vzpomínka;
   - *Vypráví se / Píše se v matrice*: vzpomínka proti zápisu, jen když oba mluví o týchž lidech, a nikdy proti úmrtí;
   - listina nebo dům z `data/domy.json` jako lupa nad mapou (potřebuje `lat`/`lon` a `kontext`) a proti nim nejlépe doložený člověk
     s životopisem, jinak dvojice rodu ve větách (`tools/zivot.py`) s proužkem rukopisu.
   Rod, o kterém není nic než jméno prarodiče, kapitolu nemá.
4. Za rody *Čím se živili* (`tools/prehledy.py`): řemeslo, které se drželo nejdéle, a ostatní s kresbou a lidmi; pak příběhy
   a vzpomínky, které nepatří žádnému rodu, *Co se u nás opakuje* (jména a rodiště) a *Životy vedle sebe* (čára za každý
   život, vysoký věk a příčiny smrti). Počítá je `tools/opakuje.py` stejně jako web, téma s málem údajů vypadne. Příčiny smrti
   se tisknou všechny bez ohledu na `priciny_umrti` ve `web.json`.
5. **III. Kraj a doba**: mapa obcí a časová osa z `data/casova_osa.json` (kolem 12 krátkých událostí).
6. **Rejstřík předků** podle české abecedy (strana stojí u těch, o kterých kniha vypráví), prameny a zdroje obrázků.
7. **IV. Teď je řada na tobě**, poslední a schválně krátká: tři otázky pro rodinu (první otevřená z `ISSUES`, pak událost, kterou
   někdo zažil, a svatba), dvojstrana na vlastní příběh, místo na dvě fotky, potomci a linkované poznámky do počtu stran dělitelného
   čtyřmi. Otevřené otázky v `ISSUES` piš lidsky („Kdo byl tatínek Rozálie Křížové? V matrice je jen jméno její maminky.“).

Nejvíc knize pomůžou, v tomto pořadí: vzpomínky v `data/vzpominky.json` s `osoby`, příběh každého rodu, fotky a dopisy
v `dokumenty.json` a životopis jednoho člověka z každého rodu. Než knihu sestavíš poprvé, projdi s uživatelem, co z toho chybí.

Tvary jmen: 2. pád křestních jmen a vztahů („tvého pradědečka Jana“) skládá kniha sama; místa v 6. pádě jen
z `data/mista.json` (klíč `"v": "v Holicích"`), bez něj se věta obejde bez místa. Texty s `{číslo}` v `domy.json`
a `casova_osa.json` dostanou jméno v 1. pádě: kde věta potřebuje jiný pád, napiš jméno do textu rovnou. Zní-li věta z faktu
divně, uprav fakt.

## Mapové podklady: `tools/kniha_podklady.py`

```
python3 -I tools/slusne.py tools/kniha_podklady.py [<varianta>]
```

Stáhne do `kniha/podklady/` (mimo git; stažené se znovu nestahuje, nové stažení = smazat soubor):
- `stara/<obec>.jpg` + `stara.json`: výřez II. vojenského mapování (CENIA, 1836–1852) kolem domovské obce každého
  rodu (nejčastější obec narození v mužské linii), ~3000 × 1950 px při 1,13 m/px. Druhý rod z téže obce dostane
  výřez se středem na svém domě. Služba sama končí asi na 4 m/px: větší rozlišení zjemní tisk, nepřidá kresbu.
- `domy/<dům>.jpg`: výřez 1600 × 900 px při 0,5 m/px kolem každého domu z `domy.json`, který má `lat`/`lon`.
- `relief.jpg` + `relief.json`: stínovaný reliéf (Mapzen/AWS Terrain Tiles) ve tvaru mapové strany.
- `osm.json`: řeky a města (© přispěvatelé OpenStreetMap, ODbL), zjednodušené. Overpass bývá přetížený: nástroj
  zkusí dva servery a bez dat pokračuje.
Bez podkladů kniha vyjde taky: rody otevírá kresba řemesla, mapa je bez reliéfu. Ukázkový projekt (`--ukazka`) má
podklady s sebou (`template/ukazka_kniha/`), síť nepotřebuje.

Žijící lidé (poznámka „Žijící…“, rok narození v posledních 100 letech bez úmrtí, nebo otevřené „1960–“) mají v knize
jen jméno (fotku jen se souhlasem, viz Fotky); v otázkách pro rodinu jen jméno a věk při události, ne svatba ani místa. Sourozence ze `SIDE`, kteří mohou
žít, kniha vynechá. Zemřelí jsou v knize celí, i nedávní.
Odkaz `[[128]]` v ručně psaném textu se vysází jako „jméno (s. 57)“ se skutečnou stranou.

## Spuštění

```
python3 -I tools/kniha.py init            # kniha/varianty.json, kniha/texty/{rody,pribehy}/, kniha/obrazky/
python3 -I tools/kniha.py <varianta>      # → kniha/vystup/kniha_<varianta>.pdf a tiskarna_<varianta>/ (viz Tisk)
python3 -I tools/kniha.py vse             # všechny varianty
python3 -I tools/kniha.py <varianta> --bez-pdf    # jen HTML, kniha/vystup/<varianta>/kniha.html
```

Potřeba: Chrome, Chromium nebo Edge; `pdftotext` (poppler; na Windows je součástí Git for Windows) na měření stran;
ImageMagick (`magick`) na zmenšení a ořez obrázků, bez něj jdou obrázky do PDF celé. Písma Newsreader a Hanken
Grotesk (SIL OFL 1.1) jsou v `kniha/pisma/` jako statické řezy (Newsreader 300/400/500/600, kurzíva 300/400, Hanken
400/500/600, vyrobené z variabilních písem nástrojem fontTools `varLib.instancer`): variabilní písma Chrome vloží do PDF
jako Type3, se kterými tiskárny zlobí. Kontrola: `pymupdf` `page.get_fonts()` nesmí hlásit `Type3` (proto i značka ✓
a popisky mapy nejsou obtažený text). Nový projekt i aktualizace písma nakopíruje (`novy_projekt.py`). S PyMuPDF
kniha nakonec smaže bílé značky stran `QQ…QQ` z textové vrstvy PDF (bez něj zůstanou, nevadí).

**Claude Code na macOS: Chrome v sandboxu nenastartuje.** Zkontroluj knihu přes `--bez-pdf`, krok s PDF spusť mimo
sandbox. Kniha se tiskne ve 2–6 průchodech, aby seděla čísla stran v obsahu, rejstříku a odkazech.

`kniha/vystup/` je mimo git (`init` ho přidá do `kniha/.gitignore`): kniha obsahuje žijící příbuzné. **PDF nikdy
nenahrávej ani nezveřejňuj**, předej ho uživateli.

## Nastavení: `kniha/varianty.json`

```json
{
 "jazyk": "cs", "jazyk_dat": "cs", "informatori": ["Jana"],
 "varianty": {
  "petr": {"ego": 1, "jmeno": "Petr Novák", "genitiv": "Petra", "rod": "m", "nazev": "Odkud pocházíme",
           "podnazev": "Novákovi a Kučerovi", "autor": "", "venovani": "Petrovi k Vánocům 2026", "obalka": "",
           "kraj": "všichni na Pardubicku a Chrudimsku"}
 }
}
```

- `ego`: Kekulého číslo osoby, pro kterou je kniha; kniha má všechny její předky. Sourozencům stačí jedna varianta;
  kniha pro otce má `ego` 2 (bez matčiny strany). Popisy z `LINES`, příběhy a otázky z `ISSUES` se tisknou beze změny:
  piš v nich jména a roky, ne „dědeček Jan“, pro otce je to táta. Běh taková místa vypíše.
- `rod`: `m` nebo `z` pro tvary v závěrečné kapitole („chtěl“ / „chtěla“); bez něj podle `sex` osoby `ego`,
  jinak „chtěl(a)“.
- `jmeno`, `genitiv`: prázdné doplní kniha z dat (2. pád odhadne) a řekne o tom; tvar zkontroluj.
- `kraj`: dovětek věty na předělu Rody („…a hrnčíři, všichni na Pardubicku a Chrudimsku.“);
  `rody_uvod` ji nahradí celou.
- `obalka`: obrázek bez přípony (`kniha/obrazky/`, `dokumenty/`, `zdroje/`); prázdné = kresba vějíře.
- `informatori`: křestní jména příbuzných, jejichž údaje jsou ve faktech v závorce; v knize z nich je „(podle rodiny)“.
- `jazyk` knihy `cs` nebo `sk`. Když se liší od `jazyk_dat`, fakty se překládají z `kniha/preklady_<jazyk>.json`;
  chybějící překlady vypíše běh do `kniha/vystup/chybejici_preklady_<jazyk>.json` (přelož, doplň, spusť znovu).

## Fotky

Na strany rodičů a prarodičů jde snímek z `data/dokumenty.json` (`data.md`), jehož název začíná `foto` nebo obsahuje
`portret` a `osoby` jsou právě ti dva (společná fotka), jinak právě ten jeden. Víc možností: portrét má přednost, pak
pořadí v souboru. Snímky hrobů, domů a dokladů (podle názvu a popisku) kniha přeskočí. Fotku toho, kdo žije nebo nemá v datech jediný rok (mohl by žít), kniha vytiskne jen
s `"do_knihy": true` u snímku; dopiš ho, až když uživatel potvrdí, že s tím dotyčný souhlasí. Které fotky, údaje a mapy chybí, vypíše běh hned
na začátku: projdi to s uživatelem před tiskem.

## Vlastní texty: `kniha/texty/`

- `uvod.md`: úvod před rodiči, jinak kniha začíná rovnou jimi. `{genitiv}`, `{pocet}`, `{jmeno}` se dosadí.
- `rody/<klíč LINES>.md`: text o rodu, nahradí příběh z `data/`. Na jednu stranu se vejde asi 3300 znaků, delší pokračuje na další.
- `pribehy/*.md`: další příběhy. Hlavička `title:`, `lead:`, `osoby: 8, 17` (příběh jen ve variantách, kde je
  někdo z nich), `rod: 13` (příběh patří k rodu).
- `zivotopisy*.json`: `{"<Kekulé>": "text"}`. Koho má kapitola rodu vyprávět naplno, tomu ho napiš: stačí jeden z rodu, do 1100 znaků.

Markdown: `## mezititulek`, `> citace`, `- seznam`, `![popisek](obrázek)`, `::: Nadpis` … `:::` rámeček.
Typografie se dělá sama (`tools/sazba.py`): pevné mezery za jednopísmennými předložkami, v datech, zkratkách
(čp., fol.), jednotkách a tisících, české uvozovky, pomlčka v rozsazích let.

## Životopisy (pomocníci)

Životopis je místo, kde kniha nejsnáz přestřelí. Pomocníkům dej záznamy z `osoby.py`, ne web, a tato pravidla:

- Jen fakta z `f`, `note`, propojených zápisů (`r`) a `SIDE`. Žádná data, řemesla, příčiny smrti ani místa, která
  v datech nejsou. Obecné dějiny jen jako kontext („V té době…“).
- **Jistota patří do věty**: `doc` prostě; `prob` „Pravděpodobně…“; `prob-low` „Jen málo jisté…“ a alternativa,
  pokud ji poznámka uvádí; `fam` „Podle rodiny…“.
- Věk: zapsaný i spočítaný, když se liší; matriku tiše neopravovat.
- Bez výzkumného žargonu: žádná čísla snímků, deníku, pomocníků ani Kekulého čísla. Odkaz na předka `[[n]]`.
- Žijící bez životopisu. 60–120 slov pro rodiče až praprarodiče, 25–50 pro ostatní, minulý čas.
- Výstup `kniha/texty/zivotopisy_<část>.json`. Před sestavením přečti vzorek proti `osoby.py`: vymyšlené datum
  v tištěné knize už nikdo neopraví.

## Výzkumný žargon

Generátor z faktů a shrnutí zápisů odstraní závorky se slovy deník, snímek, pomocník, index, FS, ověřeno, teorie,
„čteno ze snímku N“, „(viz č. N)“ a odkazy na FamilySearch; jména informátorů nahradí „(podle rodiny)“. Po `--bez-pdf`
prohledej HTML na zbytky (`deník`, `snímek`, `FS`, `č. `). Projekt s vlastními zkratkami ať je opraví v datech.

## Jak se počítají strany (když něco nesedí)

Každá kapitola, rod, příběh a osoba má neviditelnou značku `QQ<klíč>QQ` (bílá, 1 px). Po každém tisku
`pdftotext` zjistí stranu každé značky, HTML se sestaví s těmi čísly znovu a opakuje se, dokud se nic nehne.

- **Značky musí zůstat i ve finálním PDF**, jinak se sazba posune o stranu.
- Značka uvnitř `overflow: hidden` je pro `pdftotext` neviditelná.
- Značka nesmí ležet na textu: smazala by ho s sebou (běh pak hlásí „se značkami stran zmizel i kus textu“).
- „POZOR: čísla stran ve finálním PDF nesedí“: spusť znovu.
- Těsné řádkování nadpisů s velkými písmeny s diakritikou (Č, Š) umí na konci strany nechat háček na předchozí
  straně. Řádkování nadpisů proto nesnižuj pod ~1,2.

## Vzhled

Styl je v `kniha.py` (`CSS`), kapitola rodu a přehledy mají svůj v `kapitola.py` a `prehledy.py`; úpravy pro jeden projekt patří do
`kniha/styl.css` (připojí se za ně). Tmavě modrá `#16233F`, zlatá `#B0893C` jako jemný akcent, krémová `#F4ECDA` pod
vyprávěním a kresbami, bílý papír; každý rod má svou barvu ve jménu, iniciále, rodokmenu i na mapě. Písma Newsreader (text a velké nadpisy
v řezu 300) a Hanken Grotesk (popisky). Vyprávění je velkou kurzívou, listiny leží na modré. Text 11 až 14 pt, okraje 24 nahoře, 28 dole,
26 k hřbetu, 22 vně. Žádný řádek nesmí být širší než strana: Chrome by zmenšil celé PDF.

## Tisk

- `kniha_<varianta>.pdf`: celá kniha ke čtení a na domácí tiskárnu.
- `tiskarna_<varianta>/` pro knihaře: `blok.pdf` (vnitřek, spadávka 3 mm, počet stran dělitelný čtyřmi), `predsadky.pdf` (dvoustrana),
  `razba.pdf` (kresba a název na desku, název na hřbet, čistou černou) a `poptavka.txt`. Potřebuje PyMuPDF. Barvy jsou RGB.

Knihaři, kteří šijí od jednoho kusu a berou poptávku e-mailem (weby ověřené 30. 12. 2026, ceny neuvádějí):
1. **Medium Rare**, Olomouc, ahoj@mediumrare.cz: šitá V8, plátno, ražba, potištěné předsádky, stužka, asi 3 týdny.
2. **Svět tisku**, Praha, info@printprodukce.cz: od jednoho kusu, plátno nebo kůže, ražba.
Kdo chce levnou variantu, tomu Expresta (expresta.cz) udělá kroužkovou vazbu z `blok.pdf`; šitou pevnou nemá.

Postup:
1. Uživatel prolistuje celé PDF. Prázdná nebo z větší části volná strana znamená upravit text nebo doplnit fotku.
2. Ukaž mu `poptavka.txt` a příjemce, zeptej se na počet kusů a podpis. Po souhlasu ulož koncept e-mailu nebo ho odešli, máš-li ho
   připojený; jinak dej text ke zkopírování. Poptávka je bez PDF a bez jmen z rodokmenu.
3. PDF posílá uživatel sám až s objednávkou: jsou v něm žijící příbuzní. Ať si řekne o nátisk jedné dvojstrany a o smazání
   podkladů po dokončení.

## Kontrola před předáním

1. `python3 -I tools/kontrola.py` bez chyb a `CITLIVÉ` vyřešené (`reference/soukromi.md`).
2. HTML z `--bez-pdf` prohledané na žargon; životopisy porovnané s `osoby.py`.
3. PDF prolistované po dvojstranách: obsah a rejstřík mají čísla stran (ne `000`), text nepřetekl na skoro prázdnou stranu, žijící jen jménem.
4. Otázky pro rodinu dávají smysl (věky, jména); co nesedí, oprav v datech, ne v PDF.

Výchozí verzi nástroje napsal borisbosiak ve forku [rodokmen v2](https://github.com/borisbosiak/rodokmen-skill)
(MIT); vzhled, sazba, rodinné listy a kapitola pro čtenáře jsou ze skillu Po předcích.
