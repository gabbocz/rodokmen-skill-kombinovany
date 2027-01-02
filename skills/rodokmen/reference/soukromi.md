# Soukromí, etika a cizí služby

## Žijící lidé
- Na webu jen jméno a rok narození (`note="Žijící – údaje jen základní."`; `ged_import.py --osoby` ji doplní sám,
  `kontrola.py` hlásí CHYBU u předka narozeného v posledních 100 letech bez úmrtí a bez poznámky; kdo zemřel neznámo kdy, má `y="1930–?"`, příbuzný ze `SIDE` `(†)` u jména).
  Kdo ze `SIDE` může žít, jde na web jen jménem a rokem (nezletilý jen křestním), bez roku narození vůbec. Žádné adresy, telefony, rodná čísla,
  zdravotní údaje, rozvody, nemanželské děti u žijících či nedávno zemřelých bez souhlasu rodiny.
- Matriční údaje starší než lhůty jsou veřejné, ale ohleduplnost platí i pro ně (zbytečně nezesměšňovat).

## Citlivé věci: jedna otázka a hledání běží dál
`python3 -I tools/kontrola.py` hlásí `CITLIVÉ` u textů z posledních ~100 let (sebevražda, nemoc, rozvod, dluhy, nemanželské
dítě…), které jdou na web – v poznámkách osob, ve „Stále zkoumáme“ (`ISSUES`), u bočních příbuzných, v zajímavostech a v příběhu.
Údaje z rodinného stromu (GEDCOM) a od rodiny bývají právě takové.
- **Zeptej se jednou na konci kola**, po lidech a běžnými slovy, ne řádky z nástroje: „Na webu by bylo i tohle: rozvod
  prababičky Marie (1952) a dluhy pradědečka Karla. Mám nechat všechno, vynechat všechno, nebo to projdeme po jednom?“ Vypiš nejvýš
  pět lidí, u ostatních řekni počet. Otevřené zapiš do `STAV.md` → Čeká na rozhodnutí a pokračuj v hledání.
- **Neodpoví-li do konce dalšího kola**, neptej se znovu a rozhodni podle toho, co dřív sám řekl o podobné věci (stejný druh,
  podobně vzdálený zemřelý; `"priciny_umrti": true` platí pro všechny příčiny úmrtí). Řekni to jednou větou: „Rozvod
  prababičky Marie nechávám, stejně jako jsi 3. 12. rozhodl u strýce Josefa. Kdyby ne, řekni.“ Rozhodnutí odvozené tebou není vzor
  pro další.
- **Nic podobného ještě nerozhodl:** nech to otevřené a nic potichu nevynechávej. Zeptáš se před zveřejněním.
- **Žijících, nezletilých a jejich fotek se dřívější rozhodnutí netýká.** Tam čekej na výslovné ano a do té doby platí základ
  výše. Hledání běží dál i tak.
- **Rozhodnuté zapiš:** druh věci a datum do Pravidel ve `STAV.md` (u odvozeného „podle rozhodnutí z …“). Nechat = úryvek do
  `web.json` → `citlive_schvaleno` (`web.md`). Vynechat = přesuň text do `udaje_od_rodiny.md`.

## Před zveřejněním webu projdi s uživatelem
1. Seznam žijících osob na webu a co o nich web říká.
2. Rodinné fotky a dokumenty – souhlasí ti, kdo jsou na nich (nebo jejich rodina)?
3. Přihlašovací otázka a odpověď (`web.json`) – nastavená a dost těžká?
4. Kontakt na webu – chce tam uživatel svůj e-mail?
5. Citlivé věci: co je otevřené a co jsi rozhodl podle dřívějška.

Pošli to jako jednu zprávu, u dalších nasazení jen bod 5 a to, co přibylo. Teprve po jeho odpovědi zveřejni (`npm run nasadit-cloudflare`, kdo má web na Netlify `npm run nasadit` – viz `web.md`).

## Placené a cizí služby (MyHeritage, Ancestry, Geni, FamilySearch)
- Přihlášení, platby a předplatné řeší **jen uživatel**. Zkušební verze se po skončení automaticky platí – připomeň,
  kdy končí a kde ji zrušit.
- **MyHeritage ovládá jen uživatel:** web nástroje AI zakazuje, Claude čte jen jeho exporty a snímky obrazovky.
- **Žádné hromadné procházení ani stahování.** Skutečná zkušenost: automatické stažení ~180 záznamů z MyHeritage vedlo
  k zablokování účtu „kvůli možnému zneužití“ – uprostřed placené zkušební doby. Čti jen jednotlivé záznamy,
  které jsou potřeba, tempem člověka; raději požádej uživatele o export (GEDCOM) nebo o konkrétní stránky.
- Údaje odtud jsou stav `mh` a vždy se ověřují v matrikách.

## Archivní portály
Jsou zdarma a veřejné, ale servery mají omezené síly: stahuj jen snímky, které opravdu čteš, žádné celé svazky naráz,
jeden dotaz po druhém a přes brzdu (SKILL.md, Šetrně k archivům). Citace vždy až na úroveň snímku (aby to šlo zkontrolovat).

## Data v gitu a sdílení
Projekt obsahuje osobní údaje rodiny. Když ho uživatel chce mít na GitHubu, pak **jen jako soukromé (private) repo**.

## Rozhodnutí, která velký projekt musel udělat (zeptej se na ně uživatele včas)
Každé zapiš do Pravidel ve `STAV.md` s datem.
- **Kdo uvidí web.** Za rodinným přihlášením mohou zůstat i fotky dětí a stránky mladých příbuzných; když se okruh čtenářů
  rozšíří, rozhodnutí zopakuj.
- **Nezletilí** (do 18 let) mají v `ZIJICI` `minor=True`, jen křestní jméno a žádný rok; bez toho web nejde sestavit.
- **Žijící dospělí:** jméno a rok narození; děti, vnoučata a dřívější manželství zůstanou v `udaje_od_rodiny.md` (a v knize).
  Osoba s neznámým rokem narození na web nejde, dokud se nezjistí. `ZIJICI` má povolená pole daná tvarem (`data.md`).
- **Fotky žijících** jen do knihy nebo se souhlasem; fotky hrobů od cizích lidí ne; náhrobek oříznout na vlastní kámen.
- **Nemanželský původ** neutrálně („otec dopsán na okraji“), slovo „nemanželský“ na webu jen se souhlasem; početí
  krátce před svatbou jako zajímavost jen po dotazu.
- **Výzkumný deník** na web nepatří (jmenuje i cizí lidi); `export_web.py` ho nevyváží.
- **Kniha** pro rodinu je soukromý dárek pro jmenované, na web nepatří; v tiráži „nešířit mimo rodinu“.
- **Dopisy archivům, kontakt s cizími badateli, cokoli placeného** rozhoduje uživatel; nic sám neodesílej.
- **Oživené fotky (AI)** jen na přání; v klipu nikdy text, použití AI uveď v popisku (`rodina.md`).
