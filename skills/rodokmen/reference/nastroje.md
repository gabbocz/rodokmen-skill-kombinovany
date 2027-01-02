# Přehled nástrojů

Spouštěj z kořene projektu `python3 -I tools/<nástroj>`, přepínače vypíše `--help`.

| Nástroj | K čemu |
|---|---|
| `aron_search.py`, `aron_img.py` | ARON (SOA Zámrsk): hledání svazků; snímek, trvalý odkaz, zápis svazku; `aron_img.py odkazy [--opravit]` opraví staré odkazy, které otevřou jiný snímek |
| `portafontium.py` | SOA Plzeň (Porta fontium) bez prohlížeče – matriky, gruntovní knihy i sčítání lidu |
| `zayt.py` | židovské matriky a familiantské knihy bez prohlížeče (`portaly.md`) |
| `obeti.py` | oběti a vězni 2. světové války; `kdo` = koho z rodokmenu hledat (`portaly.md`) |
| `brno.py` | Encyklopedie dějin města Brna: bydliště, povolání, hrob známějších Brňanů |
| `pamet.py` | společná paměť všech rodokmenů na počítači: kam ves v které době patřila, co je na kterém snímku knihy (`sdileni.md`) |
| `sdileni.py` | Mapa matrik a index matrik: kde v knize hledat, co už je přečtené; sdílení bodů a zápisů (`reference/sdileni.md`) |
| `ebadatelna.py` | SOA Praha: trvalý odkaz, náhled a výřez ze snímku uloženého z prohlížeče (stahovat nesmí) |
| `ahmp_odkaz.py` | převod starých odkazů AHMP (`permalink?xid=…&scan=…`) na nový tvar `permalink/<kniha>/<uuid snímku>` podle mapy |
| `cintoriny.py`, `pohrebiska.py` | hroby na slovenských hřbitovech (`slovensko.md` → Hroby) |
| `anno.py`, `anno_snap.py`, `kramerius.py` | noviny: ANNO (rakouské, `--ztraty` = seznamy ztrát 1914–1919), Kramerius (české) |
| `ke_cteni.py` | seznam ke čtení pro uživatele z `cile.json` (HTML, i anglicky a slovensky); `--doslo` = které obrázky už uložil |
| `mapa_knihy.py` | mapa knihy po vsích a montáž sloupce jmen (`matriky.md`) |
| `folio.py` | folio nebo strana → číslo snímku z několika známých dvojic, i z paměti (`matriky.md`) |
| `precteno.py` | bez sítě: co už je ze svazku či snímku přečtené (zápisy, výřezy, přepisy, deník, `pracovni/`) a koho v něm ještě hledáme; kód 1 = nic |
| `stopy.py` | bez sítě: kmotři a svědci, kteří se opakují, a kdo se vystřídal v domě (`metodika.md` → Když se větev zasekne) |
| `cache.py` | sdílená mezipaměť snímků; uložení snímku z prohlížeče |
| `ged_import.py`, `ftb_export.py` | rodinný strom (GEDCOM, záloha MyHeritage); `--ged-id` vazba osob na strom (`ged`, `uid`) – `data.md` |
| `ged_export.py` | export rodokmenu do GEDCOM (ZIP s obrázky, `--slozka` rozbalený; do MyHeritage s obrázky jen přes Family Tree Builder) – `data.md` |
| `vyrez.py`, `ramecek.py`, `overit.py` | výřez zápisu (zlomky stránky), rámeček (zlomky výřezu, `--pozn` poznámka), ověření čtení na dvou polovinách |
| `pole_zapisu.py` | klikací slova zápisu na webu: mřížka k odečtení míst, kontrola a uložení (`web.md`) |
| `obnova.py` | obnova staré fotky bez generativní AI: narovnání, prach, škrábance, struktura papíru, tón, srovnání před/po (`rodina.md`) |
| `naslepo.py` | zápisy bez jmen souborů pro nezávislou kontrolu (`kontroly.md`) |
| `hroby_sk.py`, `hroby.py`, `valecne_hroby.py`, `narp.py`, `zesil_snimek.py`, `fronta.py`, `porovnej_mh.py`, `overit_upravy.py` | další hroby a padlí, fondy archivů, vybledlé písmo, co hledat dál, porovnání s MyHeritage, kontrola po aktualizaci (`doplnky.md`) |
| `zapis.py` | zápis do `data/*.json` a odkazů `r` v `osoby.py` beze změny formátu |
| `mista.py` | místa pro mapu (OpenStreetMap) |
| `napady.py` | náměty na zajímavosti z dat |
| `kontrola.py` | kontrola dat; hlásí i citlivé údaje na webu, přerostlý `STAV.md`, záporné výsledky bez štítku a kdy psát příběh (`--vse` vypíše všechna upozornění) |
| `slusne.py` | brzda proti zablokování archivem (`stav`, `zastav`, `odblokuj`) |
| `dalsi.py` | co hledat dál: nejisté vazby podle počtu předků nad nimi, konce větví; karta cíle s léty, jmenovci, tvary jména a dotazy do indexů |
| `dalsi.py --sourozenci`, `--deti-sourozencu` | rozsah pátrání 2 a 3: u kterých párů a sourozenců hledat dál, v kterých letech, co už je prošlé |
| `dalsi.py --kniha` | koho v jedné knize ještě hledáme a které naše rody v ní jsou (svazek projektu, nebo „N Obec 1784–1835“) |
| `priciny.py`, `dalsi.py --priciny`, `zdravi.py` | co znamenala příčina smrti ze starého zápisu; komu chybí a kde se ptát; přehled nemocí rodiny pro lékaře (`reference/zdravi.md`, přečti dřív) |
| `mezery.py` | mapa mezer: kolik předků známe v každé generaci po čtvrtinách stromu, hranice a díry (`provoz.md`) |
| `misto.py` | kolik místa projekt zabírá, co jde vytvořit znovu, které pracovní soubory data nejmenují, limit hostingu; nic nemaže (`provoz.md`) |
| `stopy.py domy [--chybi]` | kdo se vystřídal v domě; co ještě zjistit o domech rodiny |
| `dnes_domy.py`, `stara_mapa.py` | k domům z `domy.json` dnešní ortofoto ve stejném výřezu; stará mapa (II. vojenské mapování) pod obcí |
| `export_struktura.py`, `export_pridano.py` | části exportu webu (strukturovaná data, „Co přibylo“ z gitu) – volá je `export_web.py` |
| `export_web.py`, `fan_chart.py` | data → web (volá ho `npm run data`); vějíř jako plakát k tisku |
| `kniha.py`, `kapitola.py`, `prehledy.py`, `opakuje.py`, `vlakna.py`, `zivot.py`, `knihar.py`, `sazba.py`, `kniha_podklady.py` | tištěná rodinná kniha (spouští se jen `kniha.py`) a soubory pro knihaře; česká typografie pro tisk; staré mapy obcí, reliéf a řeky pro knihu (`kniha.md`) |
