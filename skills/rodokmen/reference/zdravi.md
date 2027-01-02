# Příčiny úmrtí a zdravotní historie rodiny

**Nikdy nediagnostikuj.** Říkej, co je zapsané, co slovo tehdy znamenalo a co se neví. „Není zjištěná“ neznamená „v rodině nebyla“.
Jeden vzdálený příbuzný není rodinný výskyt. Otázky na vlastní riziko patří lékaři.

## Staré slovo
`python3 -I tools/priciny.py "Abzehrung"` (česky, německy, latinsky, slovensky, maďarsky) → dnešní význam, skupina, jistota a zdroj. U neurčitých slov (Altersschwäche,
Fraisen, Wassersucht…) řekni i to, co za nimi může být. Neznámé slovo nehádej: zapiš ho, jak je, s `(?)`. Do dat patří vždy **původní znění** (`data.md` → `f`);
výklad si nástroje berou ze slovníku.

## Komu příčina chybí
`python3 -I tools/dalsi.py --priciny [--vetev <číslo>]`:
1. Příčiny, které už stojí v přepisu, souhrnu nebo bez označení ve faktu. Ověř, že zápis je o té osobě, a dopiš `příčina: …` do faktu úmrtí.
2. Ostatní od nejbližších příbuzných a kde se ptát: matrika na webu (do 1784 v ní příčina většinou není), matriční úřad (úmrtí zapsaná do 30. 6. 2001),
   od 1. 7. 2001 rodina nebo lékař. Paragrafy jsou v hlavičce `tools/priciny_rodina.py`, kdo smí žádat v `matriky.md` → Lhůty.

`python3 -I tools/dalsi.py --zadost <číslo>` napíše žádost o doslovný výpis; závorky doplní a pošle uživatel. Přišlou příčinu dej do faktu úmrtí, výpis zapiš jako zápis.

## Přehled pro lékaře
`python3 -I tools/zdravi.py` → `zdravi/zdravotni_historie.html`, jedna až dvě strany, PDF přes Tisk v prohlížeči. `--pro <číslo>` = z pohledu jiné osoby (strom vedený
od dítěte: `--pro 2`), `--bez-jmen` = jen vztahy. Nemoci, se kterými příbuzní žili, a věk, kdy začaly, zjisti od rodiny a piš do `zdravi/nemoci.json` (tvar v
`zdravi.py --help`), **nikam jinam**: ani do `udaje_od_rodiny.md`, deníku nebo poznámek osob.
„Co probrat s lékařem“ vzniká jen podle čtyř citovaných doporučení a určitých údajů; nic k tomu nepřidávej.

Složka `zdravi/` zůstává v počítači: nepřidávej ji do gitu, na web, do knihy, GEDCOM ani artifactu a její obsah necituj jinde. Jsou to údaje i o žijících; předá je jen uživatel sám.
