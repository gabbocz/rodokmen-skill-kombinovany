# Sčítání lidu v českých zemích (1857–1921)

Sčítací arch zachycuje **domácnost k jednomu dni**: jména, vztah k hlavě domácnosti, narození, náboženství, povolání,
domovskou obec. Slovensko: `slovensko.md` → Sčítání a soupisy.

## Kdy pomůže
- **Narození je na matriku v archivu moc mladé** (`matriky.md` → Lhůty): sčítání 1921 uvádí den, měsíc, rok a rodiště.
  S přesným datem se pak píše na matriční úřad.
- **Celá domácnost:** sourozenci narození jinde, výměnkáři, podruzi, čeledíni.
- **Odkud kdo přišel:** rodiště (od 1869) a domovská obec vedou k matrikám jinde; 1921 i „od kdy bydlí v obci“.

## Ročníky
| rok | rozhodný den | poznámka |
|---|---|---|
| 1857 | 31. 10. | jen rok narození |
| 1869, 1880, 1890, 1900, 1910 | 31. 12. | od 1869 rodiště, od 1880 i čtení a psaní |
| 1921 | 15. 2. | 20 sloupců, i povolání k 16. 7. 1914 |
| 1930 | 1. 12. | jen Národní archiv, viz níže |

U obce často přežily jen některé roky.

## Jak najít dům
**Sada = obec × rok** (osada mívá vlastní). Hledej podle **soudního** okresu, ne politického. Uvnitř se jde po číslech
popisných: nejdřív soupis nebo rozpis čísel (bývá na začátku sady), z něj odhadni snímek domu. Celou obec neprocházej.
U domu bývá **sběrný arch domovní** (majitel, byty) a za ním **sčítací arch** pro každý byt.

## Kde číst
Pravidla, tempo a ukládání snímků určuje `portaly.md` u daného archivu; **skriptem jde číst jen Porta fontium**.

| území, archiv | kde | jak |
|---|---|---|
| západní Čechy (SOA Plzeň, SOkA) | Porta fontium | `tools/portafontium.py` |
| Morava (MZA Brno) | `mza.cz/scitacioperaty/digisada/search` | jen prohlížeč |
| jižní Čechy (SOA Třeboň) | `digi.ceskearchivy.cz` | jen prohlížeč |
| východní Čechy (SOA Zámrsk) | katalog ARON (`aron_search.py`), FamilySearch | bez snímků online dotaz na SOkA |
| střední a severní Čechy, Praha, Opavsko | badatelna SOA Praha, Litoměřice, AHMP, ZA Opava | jen prohlížeč |
| území ZA Opava | FamilySearch, katalog „<Obec>, census, 1857–1946“ | prohlížeč |

### Porta fontium
1. `portafontium.py scitani "<obec>" [okres]`: roky, počet domů a id sady, i osada vedená pod jinou obcí a německý název.
   Bez soudního okresu prochází všechny (několik minut, spusť na pozadí).
2. `portafontium.py domy <id sady>`: čísla popisná s id domu („1a“ a „8_0001_1“ jsou samostatné položky) a tentýž
   dům v jiných letech.
3. Dům se čte jako kniha: `info`, `snimek`, `link`, `svazek <id domu>`. Na začátku je sběrný arch, pak sčítací archy.

### MZA Brno
Hledej v poli „Město/obec nebo část obce/osada“, sadu vyber podle roku a rozsahu čísel. Detail `…/digisada/detail/<id>`
má stejný prohlížeč jako matriky, platí pro něj stejná pravidla i limit (žádné stahování ani skládání dlaždic).
Snímek 1 je soupis s rozpisem čísel a poznámkami („čp. 134 má 2 archy“).

### FamilySearch (území ZA Opava)
Sady po obcích 1857–1921, neindexované, volně ke čtení. Číslo domu je na obálce domu nebo vpravo nahoře na seznamu
osob; udělej si mapu „snímek → čp.“ a čti jen potřebné domy.

## Sčítání 1930
Je v Národním archivu. O kopii archu se žádá formulářem na `na.gov.cz`: nutná přesná adresa včetně čísla popisného
a plná moc, doklad příbuzenství nebo úmrtí hledané osoby; platí se podle ceníku. Zdarma lze nahlížet přes Národní
digitální badatelnu (`na.gov.cz/verejnost/ndb`). Žádost podává uživatel.

## Pasti
- Údaje jsou z paměti a mohou být vedle. **Matrika má přednost**, rozdíl zapiš do poznámky osoby.
- Domy se přečíslovávaly; tentýž rod hledej i pod jiným číslem a osadu i pod jinou obcí.
- V domě bývá víc bytů, rodina může být na dalším archu.
- Data narození bývají psaná svisle (výřez otoč o 90°). Červená čísla jsou statistické kódy, nepřepisuj je.
- Chybějící rok nebo dům zapiš do deníku jako negativní výsledek s rozsahem.

## Zápis do dat
- **Jeden zápis na sčítací arch**, `druh` `S`, klíč `obec_scitani_hlava_rok`, `datum` = rozhodný den, rámeček kolem
  všech řádků osob. Jinak jako u matriky (`data.md`).
- Klíč zápisu přidej **každé osobě z rodokmenu, která na archu je** (`zapis.py odkaz`).
- Samo sčítání nikdy nedává `doc`: nanejvýš `prob`, dokud narození nepotvrdí matrika.
- Přepis: jedna osoba na řádek, sloupce v pořadí archu oddělené „|“.
- **Živí lidé:** děti na archu 1921 nebo 1930 mohou žít. Platí `soukromi.md`; výřez celého archu s nimi dej na web
  jen se souhlasem rodiny.
