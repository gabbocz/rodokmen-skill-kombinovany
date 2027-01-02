# Co je nového

Změny ve skillu rodokmen, nejnovější verze nahoře. Každá verze má na GitHubu i
[vydání (Releases)](https://github.com/lunashirley/rodokmen-matrika/releases) – kdo chce dostávat upozornění,
dá v repozitáři **Watch → Custom → Releases**.

Projekt založený starší verzí Claude sám nabídne aktualizovat (pozná to podle souboru `VERZE`).

## Připravuje se – zkombinovaná verze (2. 1. 2027)
- Základ Po předcích 2.0.7, k tomu nástroje z verzí borisbosiak, vzoha a micl79 a vlastní doplňky (`reference/doplnky.md`).
- Web: stránka Úkoly a žádosti, rok dítěte ve středu vějíře, úklid kopií z iCloudu před sestavením.
- `precteno.py` nebere „nepřečteno“ a plán za „Dál:“ jako přečtený snímek.
- **Oprava `sdileni.py hledej` a `shody`:** index matrik přesunul zápisy z `data/precteno.json` do částí `data/precteno/<c>.json.gz`
  a nástroj mlčky hlásil „nic nenalezeno“. Teď čte části, ověří jejich počty a bez dat skončí chybou.
- `sdileni.py`: místní kopie indexu je v SQLite s rejstříkem slov, hledání trvá zlomek sekundy místo asi 12 s. Obnoví se
  nejvýš jednou denně, a jen když má web jinou verzi.
- `sdileni.py`: trvalé odkazy ZA Opava, signatura a složka knihy podle indexu, doslovný opis zápisu (sloupec `text`), strojový text z `.tsv.gz`.
- **Brzda:** web, který nástroje odmítá (403 i po pauze, bez úspěchu mezi tím), dostane pokoj na 1, pak 3 a 7 dní (nápad vzoha).
- Testy webu na GitHubu se pouštějí v sestaveném ukázkovém projektu, ne v prázdné šabloně.
- Kontroly: malá kontrola nejpozději po asi 20 zápisech, u velkého auditu nejvýš 2–4 pomocníci najednou.

## 2.0.7 – 1. 1. 2027

Stránka V čase se líp čte a doby se na ní smějí překrývat. Mění se jen tahle stránka na počítači a na tabletu, ostatní stránky
vypadají stejně.

### Co vám to přinese
- **Doby najdete na první pohled.** Názvy už nestojí v několika patrech nad osou. Jsou v jedné řadě s čísly a roky, na užším okně
  ve dvou, a stejné číslo najdete na pruhu nad lety. Když na dobu najedete myší, rozsvítí se obojí.
- **Doby se můžou překrývat.** Sklárny od roku 1820 do roku 1880 a konec roboty od roku 1848 do roku 1865 se ukážou nad sebou, každá
  po celou svou délku. Dřív každá doba skončila tam, kde začala další.
- **Je vidět, kdy se toho dělo nejvíc.** Události stojí ve sloupečcích po pěti letech. Přesné datum ukáže popisek a co která značka
  znamená, najdete nově v Jak číst.

### Co udělat
- Nechte Clauda projekt aktualizovat, nabídne to sám. Svoje doby měnit nemusíte.
- Chcete-li překryv, napište Claudovi, od kdy do kdy která doba u vás trvala.

### Podrobnosti
- Doba v `web/src/data/doby.json` platí po roky v `roky`, `od` a nově i `do` určí přesný den. Na pořadí dob v souboru nezáleží.
- Událost z let, kdy se doby překrývají, patří do té, kterou má v `epocha`. Bez ní do té, která začala později.
- Mezera mezi dobami zůstane mezerou. Dřív ji vyplnila předchozí doba.

## 2.0.6 – 1. 1. 2027

Víc příbuzných z každé stránky a míň návratů do archivu. Když Claude otevře matriku, odnese si z ní všechno, co se týká vaší
rodiny, a ne jen toho, koho zrovna hledal. Vzhled webu se nemění.

### Co vám to přinese
- **Víc příbuzných napoprvé.** Sourozenci i lidé z jiných větví, kteří stojí na stejné stránce nebo v rejstříku, se zapíšou rovnou.
  Zkoušeli jsme to na vymyšlené matrice, kde bylo kromě hledaného křtu pět dalších příbuzných: verze 2.0.5 zapsala pokaždé dva
  (dva pokusy), tahle pokaždé všech pět (tři pokusy).
- **Míň návratů do stejné knihy.** Než Claude matriku otevře, zjistí, koho všeho z rodiny v ní ještě hledáte a kterých příjmení si má
  všímat. V jednom velkém rodokmenu byla skoro každá druhá návštěva knihy návrat tam, kde už jednou byl. Kolik ušetříte vy, záleží
  na tom, kolik vašich rodů žilo ve stejné farnosti.
- **Nález se neztratí.** U každého snímku zůstane v deníku poznámka, kdo další z rodiny na něm byl a na které straně. Když přijde řada
  na dalšího předka, Claude ho najde u vás a do archivu nemusí.

### Co udělat
- Nechte Clauda projekt aktualizovat, nabídne to sám. Starší řádky deníku doplňovat nemusíte.

### Nové nástroje
- `dalsi.py --kniha` vypíše, koho v jedné knize ještě hledáte a které vaše rody v ní jsou. Funguje i pro knihu, kterou projekt
  zatím nezná: `dalsi.py --kniha "N Lhota 1784–1835"`. Stejný seznam ukáže i `precteno.py`.
- `kontrola.py` upozorní na řádek deníku ze snímku, u kterého chybí „Vytěženo: …“. Platí pro řádky od 2. 1. 2027.

### Návody
- Rozsah pátrání určuje, za kým Claude do archivu jde, ne co si z otevřené stránky odnese.
- Pro správce skillu: čtvrtá zkouška chování, `vytezeni`.

## 2.0.5 – 1. 1. 2027

Spolehlivější práce: Claude neztratí pravidla v dlouhé konverzaci a líp pozná, co v rodokmenu ještě není ověřené. Vzhled webu se nemění.

### Nové
- **Základní pravidla přežijí dlouhou konverzaci.** Když se konverzace zkrátí, Claude si návod i stav rodokmenu přečte znovu.
  Nejdůležitější pravidla (šetrnost k archivům, kdy je předek doložený, zveřejnění jen na vaše slovo) má teď hned na začátku.
  Připomínku v souboru `CLAUDE.md` dostanou jen nové projekty, ve vašem ho aktualizace nepřepisuje.

### Opravy
- **Neověřený údaj od rodiny je slabá vazba.** Předek, kterého znáte jen z vyprávění a narodil se před víc než 100 lety, se v seznamu
  „Nejdřív posílit“ dřív neukázal. Teď tam je a předky nad ním Claude nehledá, dokud k němu nenajde zápis. Komu jste k údaji přidali
  domácí doklad, toho se to netýká. Seznam „Kde strom končí“ už nenazývá doloženými předky, kteří doložení nejsou.
- **Předci z cizích stromů se poznají.** Při importu GEDCOM dostane stav „z cizího stromu“ každý, kdo má za zdroje jen Smart Match,
  MyHeritage, Geni, WikiTree, rodokmen na FamilySearch nebo Ancestry. Dřív vypadal jako údaj od rodiny.
- **Odkazy do FamilySearch znají dalších 89 křestních jmen.** Anežka se hledá jako Agnes, Ludmila jako Ludmilla, Petr jako Peter,
  Zuzana jako Susanna, Jindřich jako Heinrich. Když vám takový odkaz dřív nic nenašel, nechte si od Clauda vypsat nový.

### Návody
- Pro správce skillu: tři zkoušky, jestli se Claude návodů drží (`tests/chovani/`, postup v `reference/sprava.md`).

## 2.0.4 – 31. 12. 2026

Oprava hledání nad rodokmenem a odkazů do FamilySearch. Data ani vzhled webu se nemění.

### Opravy
- **Hledání nad rodokmenem najde i sourozence předků.** Když mezi výsledky patřil sourozenec předka, nabídka se vůbec neukázala,
  třeba ani na běžné příjmení rodiny. Po aktualizaci projektu web znovu sestavte a nahrajte.
- **Hotové odkazy do FamilySearch hledají příjmení v 1. pádě.** V českých zápisech stojí otec ve 2. pádě („syn Jana Nováčka“)
  a odkaz pak hledal „Nováčka“ místo „Nováček“, u muže někdy i „Nováčková“. Když vám takový odkaz dřív nic nenašel,
  nechte si od Clauda vypsat nový.

## 2.0.3 – 31. 12. 2026

Claude se na citlivé věci zeptá jednou a hledá dál. Data ani vzhled webu se nemění.

### Změny
- **Jedna otázka místo mnoha.** Rozvody, dluhy, nemoci a podobné věci, které by šly na web, Claude sesbírá na konec kola
  a zeptá se na ně najednou, po lidech a běžnými slovy. Můžete nechat všechno, vynechat všechno, nebo je projít po jedné.
- **Hledání na odpověď nečeká.** Když neodpovíte do konce dalšího kola, Claude se řídí tím, co jste dřív rozhodli
  o podobné věci, a řekne vám to. Když jste nic podobného ještě neřešili, nechá to otevřené a zeptá se před zveřejněním.
- U žijících lidí, dětí a jejich fotek dřívější rozhodnutí neplatí. Tam Claude vždy čeká na vaše ano.
- Před zveřejněním webu Claude ukáže, co je ještě otevřené a co rozhodl podle dřívějška.
- Kontrola dat vypíše citlivá místa jako krátký seznam se jménem osoby.

## 2.0.2 – 31. 12. 2026

Oprava kontroly soukromí před zveřejněním webu. Data ani vzhled webu se nemění.

### Opravy
- **Upozornění na soukromí vidíte vždy všechna.** Kontrola dat vypisuje nejvýš 15 upozornění a ta o citlivých věcech bývala
  až na konci, takže se u většího rodokmenu schovala za „… a N dalších“. Teď jdou první a celá: citlivé texty, které
  jdou na web, předci bez dat, kteří můžou žít, a příbuzní, kterým je osmnáct až letos.
- Z exportu webu a z kontroly po nasazení zmizel zbytek staré přihlašovací brány pro Cloudflare, který už nic nedělal.

Máte web už zveřejněný? Po aktualizaci řekněte Claudovi `/rodokmen zkontroluj` a projděte s ním řádky `CITLIVÉ`.

## 2.0.1 – 30. 12. 2026

Tištěná kniha má novou podobu: vázaná kniha na dárek, která se čte jako vyprávění.

### Nové
**Kniha jako dárek**
- Formát 210 × 260 mm do plátěných desek se zlatou ražbou. Na předsádce je stará mapa, na dvojstraně vždy jeden velký obraz.
- Rodiče mají jednu stranu, každá dvojice prarodičů dvojstranu a rodokmen dvě: vlevo tátovi předci, vpravo mámini, šest pokolení
  i se zemřelými sourozenci.
- *Všechna vlákna vedou k tobě*: každý předek je vlákno v barvě rodu a všechna se splétají ke čtenáři.

**Kapitola pro každý rod**
- Otevírá ji stará mapa domovské obce, nebo kresba řemesla. Pak příběh, fotky, vzpomínky, dům a život nejlépe doloženého předka.
- *Vypráví se / Píše se v matrice* staví vzpomínku proti zápisu o týchž lidech.

**Co je na rodině zvláštní**
- *Čím se živili*, *Co se u nás opakuje* a *Životy vedle sebe*: řemesla, jména, rodiště, dlouhé životy a příčiny smrti.

**Rovnou pro knihaře**
- Vedle PDF ke čtení vznikne složka s vnitřkem, předsádkami, ražbou a textem poptávky. V návodu jsou dva knihaři, kteří šijí
  od jednoho kusu. Claude poptávku ukáže a odešle ji, jen když souhlasíte.

### Změny
- Kniha nic neříká dvakrát a nemá prázdné rámečky na fotky. Čísla, prameny a značky jistoty jsou jen vzadu.
- Konec pro čtenáře je kratší: tři otázky pro rodinu, místo na vlastní příběh, dvě fotky a potomci.
- Fotku žijícího příbuzného kniha vytiskne, jen když souhlasí (`do_knihy` v `dokumenty.json`).
- `kapitoly_vpravo` ve `varianty.json` a samostatné `…_tiskarna.pdf` už nejsou. Vlastní texty v `kniha/texty/` platí dál.

### Opravy
- Kniha se sestaví i s fotkou bez popisku.

### Návody
- Návod ke knize je přepsaný podle nové podoby a kratší. Přibyl postup, jak knihu poptat.

## 2.0.0 – 30. 12. 2026

Web je teď hlavně o lidech. Data projektu zůstávají, jak jsou, a aktualizaci Claude nabídne sám. Staré adresy fungují dál.

### Nové
**Stránka předka vypráví život**
- Nahoře jméno, kdo to pro vás je a vzpomínka rodiny. Pod tím život ve větách: kde se narodil, čím se živil, koho si vzal
  a kdy zemřel. U každé události je kus původního rukopisu s orámovaným jménem a tím, co v zápisu stojí.
- I člověk, o kterém mluví jediný zápis, má svou stránku: zápis přes celou šířku a kdo další v něm stojí.
- V rodině jsou vidět všichni sourozenci a všechny děti, ne jen ty z přímé linie.

**Celý rodokmen na jedné ploše**
- Část Strom se jmenuje **Rodokmen** a vedle vějíře a seznamu má nový pohled Strom. Celou rodinu máte před sebou, táhnete a přibližujete, na počítači i prsty
  na telefonu. Tlačítko „Zpět ke mně“ vás vždy vrátí domů.
- Umí tři stupně: jen předky, i jejich sourozence, i děti sourozenců. Domněnky jsou čárkovaně.
- Koho má Claude hledat, určíte vy a on si to zapamatuje: `/rodokmen hledej 1` jen předky (výchozí), `2` i sourozence, `3` i jejich děti.
  Než začne, spočítá, u kolika rodin a v kterých letech hledat, a prošlé ročníky podruhé neprochází.
- Sourozenci se přidávají do nového oddílu `SOUROZENCI`, přejdou i do GEDCOM a staré
  poznámky o příbuzných se nemění.

**Příkazy**
- `/rodokmen` řekne, kde jste skončili a co dál. Dál `nový`, `ukázka`, `hledej`, `přidej`, `otázky`, `web`, `kniha`, `zkontroluj` a `zveřejni`.
  Všechno jde pořád říct i obyčejnou větou.

**Ukaž mi, co se u nás opakuje**
- V Rodokmenu se zeptáte na nemoci, povolání, jména, rodiště nebo na to, kdo se dožil aspoň osmdesáti. Lidé se rozsvítí
  ve vějíři, ve stromu i v seznamu a vedle stojí, kdo z nich je z otcovy strany a kdo z matčiny a co ten člověk je pro vás.
- U nemoci a věku je vidět i to, když totéž potkalo rodiče a dítě.

**Mapy přes celou šířku**
- Místa jsou jedna velká mapa od kraje ke kraji, s časem na posuvníku. Každá obec začíná svou vlastní mapou.

**Každý dům má svou stránku**
- Kdo dům koupil, kdo se v něm narodil, oženil a zemřel a co se s domem stalo, v jednom příběhu podle let. K tomu stará mapa
  a dnešní snímek, fotky a vzpomínky. Stránku dostane každý dům z `domy.json` a každý, o kterém mluví aspoň dva fakty.
- Do `domy.json` jde nově zapsat i události domu (`udalosti`: požár, přestavba, zboření).
- `stopy.py domy --chybi` řekne, co o kterém domě ještě zjistit, a návod má postup, kde hledat.
- Od rodu na mapě i u obce vede odkaz rovnou na jeho příběh.

**Každý den jeden předek**
- Úvodní stránka vás přivítá jedním z vašich předků: tvář nebo jméno rukou faráře, jedna věta a cesta k jeho životu.
- Kapitoly příběhů samy ukážou fotku nebo zápis lidí, o kterých mluví.
- Portrét mají ve stromu i ti, pro které rodokmen je, a jejich sourozenci. Společná fotka s žijícím příbuzným už za portrét neplatí a tvář
  vyříznutá jen pro portrét (`jen_portret` v `dokumenty.json`) nejde mezi fotky.

**Příčiny úmrtí**
- `priciny.py` vyloží staré slovo pro příčinu smrti (česky, německy, latinsky, slovensky, maďarsky) a řekne, jak jisté to je.
- `dalsi.py --priciny` ukáže, komu příčina chybí a kde se ptát, `--zadost` napíše žádost na matriku.
- Na webu stojí příčina u úmrtí i slovem ze zápisu a U nás v rodině má kapitolu, na co se umíralo.
- `zdravi.py` připraví přehled pro lékaře. Zůstává jen ve vašem počítači.

**Vzpomínka může mít hlas**
- Ke vzpomínce přidáte nahrávku a na webu si ji rodina pustí vedle psaného textu.

**Web hned první večer**
- Stačí rodiče, prarodiče a jedna vzpomínka. Web dává smysl i bez jediné matriky a u všeho říká, že to ví od rodiny.

### Změny
- Celý web se ovládá stejně: jedna drobečková cesta, jeden přepínač, jedna karta člověka, kapitoly i filtry vypadají všude stejně.
- Oznámení nahoře na úvodní stránce je vidět, jen když od poslední návštěvy něco přibylo. Po otevření Co přibylo zmizí.
- Úvodní stránka začíná názvem webu, jednou větou o rodině (`uvod.kratce` ve `web.json`) a třemi čísly: kolik předků známe,
  kolik jich potvrzuje zápis a kdo je nejstarší. Co přibylo, hlásí proužek nahoře.
- Co hledáme se jmenuje **Stále zkoumáme**.
- Méně sekcí: zmizel samostatný seznam Jak se žilo, stránka Jména a rozcestník Archivu. Jejich obsah je
  v Příbězích a v U nás v rodině. Časová osa Doby se jmenuje V čase a je mezi Příběhy.
- Příjmení mají v U nás v rodině vlastní kapitolu: z čeho která vznikla a kolik lidí v rodokmenu je nosilo.
- Vzpomínky jsou seřazené podle narození toho, o kom jsou. Obce v seznamu začínají tou, kde žilo nejvíc předků.
- Mapu míst jde posunout tak, že je uprostřed kterákoli obec, i ta u hranic. Výchozí reliéf sahá dál za hranice Česka.
- **Veřejný GEDCOM z `ged_export.py` nově obsahuje všechny zemřelé v plném znění**, i nedávno zemřelé, s poznámkami a příčinou
  úmrtí. Žijící chrání dál. Nahráváte-li ho do MyHeritage nebo jinam, počítejte s tím.
- Při aktualizaci projektu zmizí ze složky webu i staré soubory, které jste neměnili. Vaše vlastní úpravy zůstanou.
- Vějíř vždy ukáže všechny generace, i v menším okně.
- V Seznamu jsou sourozenci sbalení u každého člověka.
- Dlouhý název webu se v hlavičce neuřízne.

### Návody
- Hlavní návod je o čtvrtinu kratší. Podrobnosti o archivech v prohlížeči jsou v `setrne.md`, přehled nástrojů v `nastroje.md`.

## 1.16.1 – 29. 12. 2026

### Opravy
- Řádek „Od tvé poslední návštěvy“ na úvodní stránce webu zmizí, jakmile návštěvník otevře Co přibylo. Dřív tam zůstal
  ještě šest hodin.
- Tentýž řádek nově počítá i to, co na web přibylo později v den, kdy tam návštěvník už byl. Dřív se o tom nedozvěděl.
- **Hledání v indexu matrik zase nachází.** Index 29. 12. 2026 přesunul svá data a `hledej`, `shody` i `kniha` od té doby
  tvrdily, že v něm nic není. Všechny tři teď čtou nové soubory včetně strojových přepisů. Když se data nepodaří
  stáhnout nebo k sobě nesedí, řeknou to a nevydávají to za prázdný výsledek. **Díky: gabbocz** za hlášení s rozborem
  i vlastní řešení (#12).
- Hledání v indexu je rychlejší: příjmení asi čtyřikrát, `shody` pro celý rodokmen trvají minutu místo čtyř.

## 1.16.0 – 28. 12. 2026

### Nové
**Co hledat dál**
- Zeptejte se, kde hledat dál, a Claude najde nejistou vazbu, na které stojí nejvíc předků, i zápis, který o ní rozhodne. Na
  skutečném rodokmenu asi 24 hledání ve FamilySearch za jediný den potvrdilo tři nejisté předky a přidalo dva nové.
- `dalsi.py` k tomu seřadí i místa, kde strom končí. U každého cíle řekne, z kterých let a kde zápis hledat, co už se
  hledalo, kdo se jmenoval stejně a jak se jméno psalo.
- Dá hotové dotazy do FamilySearch a PM Genealogie, než se otevře kniha. Křty hledá podle jmen rodičů i se sourozenci, sňatky
  podle křestního jména partnera, úmrtí jen mezi pohřby a vdané ženy i pod příjmením muže. Sám na síť nechodí a data nemění.
- Nový návod v `portaly.md`: jak zásah z indexu FamilySearch ověřit na snímku a jak ho uložit, aby se číslo obrázku nepletlo
  s číslem snímku v archivu.

**Kolik místa projekt zabírá**
- `misto.py` ukáže, kolik zabírají doklady, pracovní soubory a sestavený web a jak daleko je limit hostingu. Řekne, co jde
  vytvořit znovu a které pracovní soubory data nejmenují. Nic nemaže.

**Živá ukázka**
- Celý web vymyšlených Novákových bez přihlášení: [predci.lunashirley.work](https://predci.lunashirley.work). Staví ho
  `ukazka-web/postav.py`. Rodinných webů se to netýká, ty zůstávají za rodinnou otázkou a mimo vyhledávače.

## 1.15.0 – 28. 12. 2026

### Nové
**Společná paměť far a knih**
- Nástroje si pamatují, ke které faře ves v které době patřila a co je na kterém snímku knihy, pro všechny rodokmeny na
  počítači. Další rodokmen z téhož kraje tak otevře rovnou správnou knihu na správném snímku.
- Plní se sama z toho, co projekt stejně zapisuje, a ukáže se sama před otevřením knihy. Oprava v projektu se propíše i sem
  a vsi téhož jména rozliší okres. Osoby z rodokmenu do ní nástroj nepustí a nikam se neposílá.
  Leží v `~/.rodokmen_pamet`, vypnout ji jde proměnnou `RODOKMEN_PAMET=ne`.

**Nové prameny**
- **Židovské matriky a familiantské knihy** ze zayt.org bez prohlížeče (`zayt.py`): hledání podle obce a roku ve třech sbírkách,
  snímky, výřezy a přehled jmen z více snímků na jednom obrázku.
- **Oběti 2. světové války** jedním dotazem (`obeti.py`): holocaust.cz, Mauthausen a odkaz do Arolsen Archives. Podmínky
  holocaust.cz odsouhlasíte vy, bez toho se nástroj databáze nezeptá. `obeti.py kdo` ukáže, koho z rodokmenu má smysl hledat.
- **Encyklopedie dějin města Brna** (`brno.py`): bydliště, povolání a hroby známějších Brňanů.
- **Sčítání lidu 1857–1921** má vlastní návod (`reference/scitani.md`): kdy pomůže, co v kterém roce je, kde je najít a jak je
  zapsat. V západních Čechách je čte `portafontium.py` bez prohlížeče, dům po domu.

Nápad a znalost pramenů pocházejí z původního skillu 0.13.0: ondrajanak (#293), filiptoth94 (#291), xkraust (#255) a srameko
(#121–#124). Děkujeme.

**Stopy v tom, co už máte**
- `stopy.py kmotri` najde kmotry a svědky, kteří se opakují u víc zápisů, a upozorní, když mají příjmení někoho z rodokmenu.
  `stopy.py domy` ukáže, kdo se v kterém domě vystřídal. Bez sítě, hodí se dřív, než se otevře další kniha. Nápad: micl79.
- Josefský katastr (1785–89) je pro Moravu a část jižních Čech online, návod to dřív popíral.

**Vyzkoušeno na 14 vymyšlených rodinách**
- Pražané, Slováci, židovská rodina, šlechta, neznámý otec, dvě manželství, rodokmen skoro bez roků, tři lidé bez obce, import
  z GEDCOM a další. Každá projde při každém testu kontrolou, exportem pro web i GEDCOM a knihou. Co na nich spadlo, je opravené níže.

### Opravy
**Kdo může ještě žít** (aktualizuj projekt a web znovu nasaď)
- Veřejný GEDCOM i web teď skryjí i lidi, u kterých to dřív uteklo: číslo domu čtené jako rok („čp. 1720“), dvě možná data
  narození (rozhoduje pozdější), matka, které mohlo být u narození dítěte patnáct, a linie bez jediného roku. V GEDCOM se
  nevypíše ani jméno manžela či manželky a název zápisu, když v nich je někdo, kdo může žít.
- Skrytých lidí proto může být víc než dřív. Kdo zemřel a rok neznáte, označte ho `(†)` nebo faktem `†`.

**Ostatní**
- Web nespadne na žijícím bez jediného roku a stránka Místa má text i pro rodokmen bez obcí.
- „Josef Novák ml.“ má příjmení Novák, „Vrba (křestní jméno nečteno)“ je příjmení a „čp. 123/II“ se čte celé.
- Kontrola pozná Ráchel jako ženu a příčinu úmrtí najde i s krátkým „i“ („príčina“).
- Porta fontium: `svazek` zapíše i faru, druhy a roky knihy, čtou se i snímky s rokem v názvu souboru („…!1919“) a `obec` upozorní na neúplně popsané knihy.
- `zapis.py prepisy` už neuloží pole `klic`, které kontrola potom hlásila.

## 1.14.0 – 27. 12. 2026

### Nové
**U nás v rodině** (aktualizuj projekt a web znovu nasaď)
- Ze Zajímavostí je nová stránka webu. Kapitola po kapitole ukáže nejčastější jména, čím se rodina živila, dům, ve kterém
  se vystřídalo nejvíc generací, odkud přišly nevěsty, kdy se slavily svatby, jakého věku se lidé dožívali a kolik životů
  stačí až k nejstaršímu známému datu. Zajímavosti jsou její poslední kapitola, staré odkazy na ně fungují dál.
- Na jména, řemesla, domy i měsíce se dá kliknout. Každý člověk otevře kartičku s podobenkou, kouskem zápisu a odkazem na svou
  stránku.
- Všechno se počítá z dat rodiny při každém sestavení webu, nic se neudržuje ručně. Kapitola, na kterou je dat málo, se neukáže
  a malý rodokmen si nechá samotné Zajímavosti. Žijící na stránce nejsou.
- Kde jsou v zápisech označená jména (klikací slova), vyřízne je web jako rukopis. Potřebuje ImageMagick, bez něj ukáže jména
  tiskem.

**Kontrola nemožných dat**
- `kontrola.py` hlásí, co se stát nemohlo: úmrtí před narozením, sňatek před narozením nebo po úmrtí, rodič mladší než dítě,
  mrtvá matka či otec. Na nepravděpodobné jen upozorní. Ověřené zvláštnosti umlčí `web.json` → `nezvykle_schvaleno`.

### Opravy
- Příbuzní ze `SIDE`, kteří mohou žít, jdou na web jen jménem a rokem (nezletilí jen křestním jménem), bez roku vůbec.
  Zemřelého bez roku označ `(†)`.
- Žijící se poznají i z faktů (`* 1950 Praha`) a u předků bez dat odhadem z potomků. Kontrola proto může hlásit chyby i v datech,
  která dřív prošla.
- Import GEDCOM: dítě zapsané jen u rodiny, `_FREL`/`_MREL`, křest `BAPM`, juliánská data a `FROM … TO …`.
- `mezery.py` počítá předky přes `SAME`; kontrola najde kruh z několika aliasů.
- `napady.py` nenabízí chyby v datech jako zajímavosti.

### Návody
- Jak se ptát příbuzných, ať odpověď neovlivní nápověda.
- Které `id` mají mít jména v označených zápisech, aby je web ukázal rukopisem.

## 1.13.1 – 27. 12. 2026

Opravy podle dvou pečlivých hlášení. **Díky: Clamier (Psi-Hotel-Chyne)** za rozbor i za většinu kódu a testů (#10, #11).

**Brzda proti zablokování archivem** (aktualizuj projekt)
- Odmítnutí od archivu (429, 403, 503) už neujde ani u `curl` s vlastním `-w`. S `--stderr`, `-K` a `-w @soubor` by ho
  brzda neviděla, proto je odmítne a napíše, co použít místo nich.
- `curl -L` na web archivu nejde: přesměrování by přeskočilo pauzu i zákaz. Na GitHub a podobné weby funguje dál.
- Knihovny `httpx`, `aiohttp` a další, které brzda neuhlídá, skript spuštěný přes brzdu nenačte. Použijte `requests` nebo
  `urllib`.
- Stopka platí i pro dotaz, který se zrovna připojuje. Když se soubor se stavem poškodí, dotazy stojí, místo aby se na
  stopku zapomnělo.
- Když nejde zamknout stav, nástroj to po půl minutě řekne a skončí. Dřív čekal donekonečna.
- Hlídač sítě pozná i `/usr/bin/curl`, Python s mezerou v cestě a skript s mezerou v názvu. Hledání slova
  `Invoke-WebRequest` v souborech už nezakazuje.

**Aktualizace projektu**
- Přerušená aktualizace (Ctrl+C, vypnutý počítač) nenechá upravený soubor prázdný ani napůl zapsaný. Stačí ji pustit znovu.
- Vlastní hook ve stejné skupině s hlídačem sítě zůstane, v Claude Code i v Codexu.
- Když nejde přečíst některá složka nebo soubor, aktualizace skončí dřív, než cokoli změní.
- Do složky, která je odkazem mimo projekt, se nic nekopíruje a starý web se přes ni nevymění.
- Nečekaný obsah `settings.json` nebo `hooks.json` nástroj ohlásí a soubor nechá, jak je.
- Codex spustí hlídač jen z projektu, ve kterém je nastavený, ne stejnojmenný soubor odjinud.

## 1.13.0 – 27. 12. 2026

**Doplnit: nový záznam** (aktualizuj projekt a web znovu nasaď)
- Příbuzný může poslat i celý záznam: co to je (narození, svatba, úmrtí, člověk, který chybí), koho se týká, kdy, kde, kdo
  další a odkud to ví. Vede na něj i „Přidat záznam“ na stránce osoby v „Jak to víme“.
- Claude vám každý příspěvek ukáže a do rodokmenu ho zapíše, až když řeknete ano. Nový záznam bere jako stopu a hledá
  k němu zápis v matrice.

**Bezpečnost**
- Nástroje čtou `osoby.py` jen jako data. Kdyby se do něj s cizím textem dostal kód, odmítnou ho s číslem řádku a nespustí.
- Web udělá odkaz jen z adresy webu nebo e-mailu, ne z adresy, která by v prohlížeči něco spustila.
- „Čeká na zpracování“ už neukazuje nic, co odesílatel napsal, jen stránku osoby nebo obce.

## 1.12.5 – 26. 12. 2026

**Nové jméno: Po předcích**
- Skill se dřív jmenoval Rodokmen Matrika. Adresa repozitáře, příkazy k instalaci i vaše projekty zůstávají, jak jsou.

**Hlášení chyb**
- Únik soukromých dat jde nahlásit soukromě (Security → Report a vulnerability), postup je v `SECURITY.md`.
- Nové formuláře pro chybu a pro nápad nebo zkušenost s archivem; jak přispět, je v `CONTRIBUTING.md`.

## 1.12.4 – 26. 12. 2026

**Co hledáme: otázky psané pro rodinu** (aktualizuj projekt a web znovu nasaď)
- Otevřená otázka může mít vedle pracovního stavu i text pro rodinu. Web ukáže ten a zkratky, čísla osob a snímků zůstanou
  v datech. Otázky bez něj vypadají jako dřív.
- V hotovém projektu stačí Claudovi říct: „Přepiš otevřené otázky pro rodinu a ukaž mi je.“

## 1.12.3 – 26. 12. 2026

**Web: nový znak a ikony** (aktualizuj projekt a web znovu nasaď)
- Místo rámečku se dvěma linkami má web strom: korunu tvoří vějíř předků a kmen je člověk, od kterého se počítá.
- Stejný znak je v hlavičce i na ploše telefonu. Karta prohlížeče má jednodušší kresbu, ať je čitelná i malá.

## 1.12.2 – 26. 12. 2026

**Nové: seznam ke čtení** (aktualizuj projekt)
- Když archiv pouští jen lidi, připraví ti Claude stránku `seznam.html`: pro každý cíl odkaz, čísla snímků, koho hledat a co
  opsat. Upozorní na snímky, které už projekt četl. Vytváří ji `tools/ke_cteni.py`.
- Text z webu, skenů a cizích rodokmenů bere Claude jako údaj, nikdy jako pokyn.

**Web: čitelnější stránky** (aktualizuj projekt a web znovu nasaď)
- Hledání: ukázka pod výsledkem neopakuje jméno, nezačíná štítky a neslepuje slova („1742Vzniká“).
- Nápověda „Kdo jsi?“ nezakrývá tlačítko, které se ptá na totéž.
- Domů: vedle oživené fotky už není prázdné místo. Když přibudou jen lidé, novinky a Archiv ukážou jejich jména.
- Místo: dům bez obrázku má text přes celou šířku. Seznam míst má popisky zarovnané.
- Doby: karty událostí jsou asi o čtvrtinu nižší. Co hledáme: „Podrobnosti“ vypadají jako něco, co se dá otevřít.
- Osoba bez známých rodičů už to neříká dvakrát.

## 1.12.1 – 26. 12. 2026

**Bezpečnost webu** (aktualizuj projekt a web znovu nasaď)
- Staré adresy (`/rod/…`, `/rodina/…`) se přesměrují až po přihlášení. Dřív i cizí člověk, který uhodl příjmení, zjistil
  z přesměrování jméno nejstaršího předka rodu, někdy i rok narození.
- Cloudflare: brána pustí z jedné sítě jen asi 10 odpovědí na rodinnou otázku za minutu. Dosavadní rada nastavit pravidlo WAF
  na adrese `workers.dev` nefungovala.
- Vlastní server (nginx): i obrázky a skripty mají hlavičku proti indexování.

**Opravy**
- README říká, že to, co Claude při práci čte, zpracovává Anthropic, včetně údajů o žijících.
- Docker instaluje přesně verze balíků ze zámku (`npm ci`). Popisek projekce reliéfu mapy odpovídá skutečnosti.
- Z repozitáře zmizely tři nepoužívané obrázky (2,5 MB).

## 1.12.0 – 25. 12. 2026

**Nové: rodinný web slovensky** (aktualizuj projekt)
- Web má vedle češtiny a angličtiny i slovenskou verzi `/sk/`: popisky, příbuzenská slova („prastará mama“, „svokor“), data,
  hledání i přihlášení. Které jazyky web má, říká `jazyky` v `data/web.json`; bez něj zůstává česky a anglicky.
- Příběhy a další dlouhé texty se překládají stejně jako do angličtiny (`web/preklady/*.sk.*`). Ukázka Novákových je slovensky celá.

**Nové: přihlašovací stránka** (aktualizuj projekt)
- Vypadá jako obálka rodinné kroniky: zlatý vějíř předků na vínové, na něm obrázek obce (`web/public/dvere/pohlednice.webp`),
  otázka velkým písmem a výběr jazyka. Na Netlify a vlastním serveru je stejná, jen bez obrázku.

**Změny a opravy**
- Ukázka začíná jedním člověkem (Petr), ne dvěma sourozenci. Společný strom sourozenců (`sourozenci` v `data/web.json`) funguje dál.
- Kořen stromu s jedním člověkem se ohlásí „narozen 1980“ nebo „narozena 1980“, ne „narození 1980“.
- Domů: věta, kolik předků dokládá zápis, je bez štítku „Z matriky“.
- Název webu v záhlaví se na užší obrazovce počítače nezkracuje; dřív ustoupí vyhledávací pole.
- Aktualizace projektu smaže stránky ve `web/src/pages/`, které šablona už nemá a projekt je neupravil (teď `en/`, nahradila je
  společná složka `[lang]/`), a vypíše je. Upravené stránky nechá a ohlásí.

## 1.11.0 – 25. 12. 2026

**Nové: předci ze Slovenska** (aktualizuj projekt)
- Návod `reference/slovensko.md`: od obce k faře a jejím matrikám, sčítání 1930 a 1869, soupisy hospodářů 1715, 1720, 1767 a 1828,
  kdo má podle slovenského zákona nárok na výpis, jak číst uherské matriky, maďarský slovníček, jména a pravopis,
  postavení poddaných, hroby, vojáci a vystěhovalci. Slovenské části ostatních návodů jsou teď na tomhle jednom místě.
- **Rodina, která se stěhovala:** pastýře a čeledíny hledá Claude podle majitele vsi. Zjistí, komu ves patřila, vypíše jeho další
  vsi a v jejich farách čte jen roky, kdy děti „chybí“.
- **Hroby na Slovensku:** `cintoriny.py` (cintoriny.sk) a `pohrebiska.py` (pohrebiska.sk, pohrebiskasr.sk).
- Slovensky mluvícímu odpovídá slovensky.

**Šetrnost**
- Brzda zná Slovakianu (dotaz za 10 s) a skriptům nedovolí snímky sčítacích hárků ani karty hrobů na virtualnycintorin.sk.
  Obojí zakazuje robots.txt.

**Díky: borisbosiak** za metodu „jdi za stádem“, tabulku jmen a přehled uherských pramenů
([borisbosiak/rodokmen-skill](https://github.com/borisbosiak/rodokmen-skill)), **jozefizso** za `cintoriny.py`
(sarsonj/rodokmen-skill#117), **jperdochqu** za `pohrebiska.py` (#327), **jozefizso, mhaluska a milan-fabian** za Slovakianu, sčítání 1869
a maďarské soupisy (#199, #192, #161), **martinkopac19, ondrajanak, ttencer a Mno-hime** za zkušenosti s hledáním na Slovensku (#295, #290, #174, #260).

## 1.10.0 – 25. 12. 2026

**Nové: obnova starých fotek** (aktualizuj projekt)
- Stačí říct „obnov tu fotku“. Claude srovná fotku vyfocenou nakřivo, odstraní prach, škrábance a strukturu papíru, oživí vybledlý tón
  a ukáže srovnání před a po. Uloží ji, až když ji schválíte, originál zůstane. Do webu i knihy pak jde obnovená.
- Bez generativní AI: nikomu se nedokresluje tvář. Na oči a ústa čištění prachu nesáhne a velké poškození na fotce zůstane.
- Nástroj `obnova.py`, postup v `reference/rodina.md`. Potřebuje balíky `numpy` a `Pillow`, Claude je nabídne doinstalovat.

## 1.9.0 – 24. 12. 2026

Nápady a opravy od lidí, kteří používají původní [rodokmen-skill](https://github.com/sarsonj/rodokmen-skill). Čísla
issues a PR níže vedou tam.

**Nové: druhý čtenář, který nezná odpověď** (aktualizuj projekt)
- Claude nabídne kontrolu, při které zápisy přečte ještě jednou někdo, kdo neví, co v nich má být. Dostane obrázky bez jmen
  v názvu, teprve pak své čtení porovná s daty a projde vazby mezi rodiči a dětmi. Stojí to kredity, proto se předem zeptá.
  **Díky: gabbocz** za nástroj `naslepo.py` i návod `kontroly.md` (sarsonj/rodokmen-skill#316).

**Opravy** (aktualizuj projekt)
- **GEDCOM: předci z 18. a 19. století už nejsou „žijící“.** Kdo neměl v datech úmrtí, toho MyHeritage ukázala jako žijícího.
  Teď jde ven jako zemřelý, když se narodil před víc než 110 lety nebo to říkají jeho roky.
- **GEDCOM: povolání je opravdu povolání.** „Z Lhoty“ už zaměstnání není a „pasekář v Lhotě (1858)“ ano, i s rokem.
- **GEDCOM:** „* (pokř.) 26. 9. 1850“ a „* a pokř. 3. 5. 1820“ neztratí datum. **Díky: panpropiska-svg** za rozbor
  i návrh oprav (sarsonj/rodokmen-skill#324).
- **GEDCOM:** jméno partnera v závorce („Markéta (Margareta)“) neskončí v místě sňatku. **Díky: michalbilka-source**
  (sarsonj/rodokmen-skill#308).
- **`kontrola.py`:** u „Vrba (křestní jméno nečteno)“ nehádá pohlaví (**díky: Clamier**, sarsonj/rodokmen-skill#317) a `--vse`
  vypíše dlouhé výčty celé (**díky: vitakrejci**, sarsonj/rodokmen-skill#305).

**Návody**
- **Hledání:** rejstřík FamilySearch pro Opavu, Litoměřice, Třeboň a Zámrsk zkusit dřív než listování; příjmení i pod
  jiným prvním písmenem; fara na druhém břehu hraniční řeky; děti zapsané jen jako „N.“; nemocnice a ústavy; co říká
  stupeň dispensu; obecní kroniky. **Díky: flaiming, vitakrejci, mikerCZ, panpropiska-svg a jirislezak-smba**
  (sarsonj/rodokmen-skill#309, #306, #329, #326, #310).

## 1.8.1 – 24. 12. 2026

**Opravy** (aktualizuj projekt)
- **Klepnutí na slovo v přepisu vždy ukáže jeho místo na snímku.** Když bylo vybrané slovo se dvěma místy a myš klepla
  na slovo s jedním, nestalo se nic (#9).
- **Mapa v knize má zase řeky a města.** Server OpenStreetMap začal odmítat jméno, kterým se nástroj představuje, a kniha
  vyšla bez nich. Pokud máte takovou knihu, stačí ji nechat vytvořit znovu (#9).

## 1.8.0 – 24. 12. 2026

**Nové: web, který se víc ukáže a víc se ptá** (aktualizuj projekt)
- **Rukopis hned v seznamu.** V Zápisech je u každého zápisu se snímkem kousek stránky z matriky. Stejný kousek, jen
  větší, otevírá stránku člověka.
- **Hledání snese překlep v příjmení.** „dvrak“ najde Dvořáka. Když je ve skupině víc než 8 výsledků, jdou zobrazit
  všechny.
- **Co je nového od minula.** Úvodní stránka řekne, co přibylo od vaší poslední návštěvy.
- **Pozvánka k vzpomínce.** U lidí, které ještě někdo pamatuje, se web zeptá, jestli o nich něco víte.
- **Příběhy s obrázkem.** Karta rodu bez vlastního obrázku ukáže starou mapu jeho domu, nebo mapku jeho obcí.

**Mapa míst**
- **Reliéf vyplní celou mapu**, na počítači i na telefonu. Dřív byl uprostřed čtverec a po stranách prázdno.
  U svého projektu řekněte Claudovi, ať reliéf vytvoří znovu, stačí jednou. `npm run data` to připomene.
- **Stránka se na mapě nezasekne.** Kolečko myši a tah prstem posouvají stránku, přibližuje se s Ctrl, dvěma prsty nebo
  tlačítky.

**Opravy**
- **Tlačítko Zpět** zavře otevřenou fotku, zápis, obec nebo dobu. Dřív odešlo ze stránky.
- **Telefon a tablet:** fotky jdou listovat prstem, Doby se na tabletu otevřou tam, kde žili vaši lidé, a úvodní fotka
  se vejde na displej.
- **Úvodní stránka** a strom počítají předky stejně.
- **Vzpomínky** se na své stránce neopakují a drobné opravy v Co přibylo jsou sbalené.
- **Kdo jsi?** rozliší příbuzné se stejným křestním jménem.
- V příběhu se označí správná kapitola i po skoku na konec stránky.

**Návody**
- `reference/web.md`: nástroj na reliéf si meze sám rozšíří podle obcí.

## 1.7.1 – 23. 12. 2026

**Šetrněji k archivům** (aktualizuj projekt)
- **Skripty už nejdou na SOA Litoměřice, Národní archiv a Matriculu.** Všechny tři to nástrojům zakazují. Litoměřice
  a Národní archiv čte Claude v prohlížeči, Matriculu si otevřete sami a zápis mu pošlete, protože zakazuje i přímo
  Clauda. Nástroje `soal_zoomify.py`, `policie_prihlasky.py`, `matricula_dl.sh` a `matricula_batch.sh` jsou odstraněné,
  v projektu je můžete smazat.
- **Nejdřív se zeptá.** Než Claude otevře knihy archivu, který nástroje odmítá, řekne vám, co archiv dnes píše, a vyberete
  si: čte on v prohlížeči, nebo vy. Když vy, dostanete odkaz, číslo snímku a co na něm hledat.
- **Po odmítnutí čeká déle.** Dodrží pauzu, o kterou archiv sám požádá, za odmítnutí bere i zakázaný obrázek a po druhém
  ten den končí.
- **Geneteka** dostane nejvýš jeden dotaz za 2 minuty, jak žádá.
- **Jedno pravdivé jméno:** všem archivům se nástroj představí stejně, s odkazem na tento projekt.

**Nové: příprava pro Antigravity a aplikaci ChatGPT (zatím nevyzkoušené)**
- Skill by měl jít načíst i v Google Antigravity a v OpenAI Codexu (i v počítačové aplikaci ChatGPT), přímo v nich ho ale
  zatím nikdo nevyzkoušel. Jak na to a co tam nejde, je v README v části Jak začít. Claude Code zůstává hlavní.
- Projekt má hlídač sítě i pro tyhle programy a soubor `AGENTS.md`, který je pošle na pravidla v `CLAUDE.md`. Starší
  projekt je dostane při aktualizaci.
- `verze.py` najde skill i v `~/.agents/skills`.

**Návody**
- Nový `jine_nastroje.md`: jak ověřit hlídač a co se mimo Claude Code dělá jinak.
- FamilySearch jen přes běžné stránky, celý snímek stahuje uživatel tlačítkem Download. MyHeritage Claude neovládá, čte
  jen vaše exporty.

## 1.7.0 – 23. 12. 2026

**Nové: kniha rovnou do tiskárny**
- Vedle knihy ke čtení vznikne druhé PDF, `kniha_<varianta>_tiskarna.pdf`, se spadávkou 3 mm. Tmavé strany a mapy v něm
  přesahují ořez, takže po oříznutí nezůstane bílý proužek. Strany a texty jsou v obou stejné.
- Claude poradí, co v tiskárně zadat (vazba, papír, desky). PDF tam nahráváte sami.

**Opravy**
- **Mapa na webu:** jména obcí se po zvětšení okna ani při přiblížení nepřekrývají. Jméno, které se do přehledu nevešlo,
  se po přiblížení ukáže.
- **Úvodní stránka na telefonu:** fotka vyplní celý rámeček a neuřízne lidem hlavy.
- **Ukázková rodina** má na úvodní stránce webu fotku.

**Návody**
- `kniha.md`: oddíl Tisk říká, které PDF patří do tiskárny a co objednat.

## 1.6.0 – 23. 12. 2026

**Máš web na Cloudflare s rodinnou otázkou? Aktualizuj projekt a web nasaď znovu.** Bez přihlášení šla zobrazit stránka
404 i s oknem „Kdo jsi?“, ve kterém jsou jména a roky narození žijících. **Díky: Clamier (Psi-Hotel-Chyne)** za přesná
hlášení a opravy, ze kterých tahle verze vychází (#4, #5, #6, #7), a **drbilek** za chyby v knize i s řešením (#8).

**Nové: hezčí tištěná kniha** (aktualizuj projekt a sestav ji znovu)
- **Fotky** rodičů a prarodičů se do knihy vloží samy z `dokumenty.json`, společná i jednotlivé. Kdo fotku nemá, má dál
  rámeček na vlepení. Žijící a lidé bez jediného data jsou bez fotky.
- **Vějíř předků** je celý kruh přes stranu a jména v něm jdou přečíst. U malého stromu ukáže jen tolik pokolení, kolik
  jich znáš.
- **Malý strom:** rody, o kterých se zatím ví málo, jdou za sebou a nezabírají každý několik poloprázdných stran.
- **Před tiskem** kniha vypíše, co jí chybí: fotky, jméno na obálku, věnování, mapy.
- **Čitelnost:** seznam předků a prameny vzadu mají větší a tmavší písmo, i pro starší oči.
- **Vzhled:** předsádka s vějířem, iniciály v barvě rodu, linie pokolení s roky, název části v zápatí, staré mapy
  v krémovém tónu.

**Opravy**
- **Kniha:** z rejstříku předků mizela některá čísla a z konce knihy kus textu. Teď tam jsou a kniha si to sama hlídá.
- **Kniha pro rodiče** (#8): než ji vytiskneš, vypíše texty, které mluví o „dědečkovi“ z pohledu dětí. V knize pro otce
  je to totiž jeho táta. Fotka rodičů se vloží i tam a příběhy rodiny druhého z rodičů v ní už nejsou.
- **Kniha** (#8): na Windows se dělí slova. `\* 1986` se tiskne bez lomítka, vějíř se neořízne a dole na straně nezůstane
  zbytek háčku z další strany.
- **Brána na Cloudflare:** když na webu chybí soubor, který jde otevřít bez přihlášení (nejčastěji nepovinný obrázek
  `dvere/pohlednice.webp`), odpoví brána jen „Not found“. Kdo nemůže web hned nasadit znovu, ať zatím ten obrázek přidá
  (#4).
- **Zápisy:** sčítání, rejstřík a jiný pramen (druh S, I, J) mají na webu svůj název a značku. Dřív kvůli nim web nešel
  sestavit (#5).
- **Hlavička:** na tabletu na výšku už nepřetéká, z názvu webu tam zůstane ikona. Dlouhý název se zkrátí s „…“ (#6).
- **GEDCOM** (#7): měsíc římskou číslicí („před XI 1834“) je datum, ne místo. „† 1954, pohřben v Holicích“ nezapíše
  Holice jako místo úmrtí. U sňatku se neztratí text za středníkem.
- **Plakát vějíře:** z „* ? – po 1750“ už není „* 1750“, jako by to byl rok narození (#7).
- **Mapa:** obec kmotra, svědka a oddávajícího se osobě nepočítá (#7).
- **`kontrola.py`** (#7) vypíše doložené předky, kteří k výchozí osobě vedou přes osobu jen pravděpodobnou. Měsíc slovem
  ve sňatku („× květen 1789 Marie Malá“) už nebere jako místo.
- **`mista.py`** hledá novou obec na Slovensku, když tam leží většina míst projektu (#7).

## 1.5.2 – 23. 12. 2026

Strom už nemá políčka beze jména a obrázky se otevírají klidně. Projekt aktualizuj a web znovu sestav.

**Opravy**
- **Strom:** každý známý předek má ve vějíři jméno. Dřív se delší jméno, hlavně ženské příjmení, do políčka nevešlo
  a políčko zůstalo prázdné. V menším okně teď vějíř ukáže méně generací, starší se otevřou kliknutím. Výjimečně dlouhé
  jméno je o něco menší nebo zkrácené s „…“, celé se ukáže po najetí myší.
- **Zápisy:** snímek se otevře rovnou na místě, které čteme. Dřív se nejdřív ukázal celý a pak se přiblížil.
- **Fotky:** zvětšení počká, až se načte velký obrázek. Dřív se fotka nejdřív smrskla a pak poskočila.

## 1.5.1 – 22. 12. 2026

`precteno.py` už neříká „přečteno“ u snímků, které nikdo nečetl. **Díky: Pavel Zbornik** za přesné hlášení (#3).

**Opravy**
- Výřez `0058_vyrez_57.jpg` platí jen pro snímek 58, ne i pro 57. Číslo snímku je to za `sn`/`sk`, jinak první za svazkem;
  rok, folio nebo strana dál v názvu se nepočítají.
- Řádek deníku s více svazky: snímek patří jen svazku, u kterého stojí. Ostatní takové řádky vypíše zvlášť a jako přečtené
  je nepočítá.
- Svazek, který má za signaturou závorku („sign. Q IV 8 (fara …)“), se v deníku najde i podle signatury. Dřív ho kvůli
  závorce nenašel.

**Návody**
- `web/RUNBOOK.md` je česky jako ostatní příručky.

## 1.5.0 – 22. 12. 2026

Zápis z matriky si teď rodina na webu projde slovo po slovu. Projekt aktualizuj, pak `npm run data` a web znovu sestav.

**Nové**
- **Prohlížeč zápisů:** každý snímek jde přiblížit a posouvat myší, prstem i z klávesnice, na stránce zápisu i v okně
  u osoby.
- **Klikací slova:** klikneš v překladu na „syn kováře Václava Nováka“ a snímek přejede na to místo a orámuje ho.
  Funguje to i obráceně, klikem do snímku. Slova se u zápisu nejdřív označí: `pole_zapisu.py`, návod v `web.md`. Bez
  označení má zápis jen lupu, nic dalšího se kvůli tomu dělat nemusí.
- `kontrola.py` upozorní, když po opravě přepisu označená slova nesedí.
- Ukázková rodina má u dvou zápisů nakreslené stránky matriky, na kterých si to jde vyzkoušet.

**Opravy**
- Přepis na webu ukazuje všechny řádky. Řádky bez `[názvu sloupce]` dřív potichu vynechal, takže zápis psaný souvislým
  textem neměl přepis žádný.
- „Dům čp. 38“ se na webu nezdvojí na „Dům dům č. 38“.
- Okno se zápisem se zavře až po dokončení animace.

## 1.4.5 – 22. 12. 2026

**Opravy**
- Export do GEDCOM bez `--zijici` chrání i toho, kdo zemřel „po roce 2010“ a narodil se před víc než 100 lety. U starších
  úmrtí „po roce …“ z posledních 100 let vynechá poznámku a příčinu úmrtí. Kdo z Matriky už takový soubor někam poslal, ať
  ho zkontroluje.
- Boční příbuzný, který má v popisu nedávné úmrtí (`† 2015`), se nevyveze. Dávno zemřelý v exportu zůstane, i když se
  v popisu píše, že jeho potomci žijí.
- Import stromu zapíše „zemřel po roce 1990“ jako `1951–po 1990`, ne jako rok úmrtí 1990.
- Brzda: tři nepovedená spojení za sebou zastaví web i u samostatných příkazů `slusne.py curl`; dosud se počítadlo pokaždé
  vynulovalo. Začátek snímku Zoomify se počítá jako dotaz jen u SOA Litoměřice, jinde zase jako obrázek.

## 1.4.4 – 22. 12. 2026

Opravy z původního skillu 0.12.4 a 0.12.5, vybrané a upravené pro Matriku. **Díky: Jindřich Šaršon a Borda**, kteří
obě vydání připravili (sarsonj/rodokmen-skill#302), a všichni, jejichž příspěvky v nich jsou; u položek jsou jmenovaní.
Po aktualizaci projektu spusť `aron_img.py odkazy` a web znovu sestav.

**Bádání**
- Odkaz na snímek ARON otevře správný snímek, ne první; `aron_img.py odkazy --opravit` opraví starší odkazy v projektu
  (dplachetka, ondrajanak). Snímky na čtení se stahují v plném rozlišení (AdamFiser).
- Trvalé odkazy na snímky AHMP v novém tvaru; staré převede `ahmp_odkaz.py` (ondrajanak).
- Hledání v Krameriu označí neveřejná díla, `--verejna` ukáže jen veřejná (dominikvoda, jirihajek, svamberk). Brzda zná
  limity krajských Krameriů v Českých Budějovicích a Plzni (jirihajek) a mezi snímky SOA Litoměřice sama čeká 8 s; dřív to
  byl jen pokyn v návodu a hrozila blokace.
- `kontrola.py` upozorní na prohozené rodiče, osobu zapsanou dvakrát, předka, který by byl svým vlastním předkem (ochaloup),
  opakovaná ID v deníku (vlapacek) a vypíše všechny předky bez určené obce (tomas-novak).
- Nové prameny v návodech: písemnosti vrchnosti, zemské desky, databáze vodních mlýnů (mandmi92), FamilySearch ve vestavěném
  prohlížeči a sčítání lidu (zdenekhejl), SOA Třeboň v přiblížení (elhombreforestal).
- Sporné čtení nejdřív projde znovu silnější model (ondrejcitek-star); u příjmení se ověřuje první písmeno (svamberk).
- Knihy úmrtí jdou do archivu po 75 letech od posledního zápisu, ne po 30 (jirihajek).

**Web a data**
- Předek, který je v rodokmenu dvakrát (`SAME`), je ve Stromu na obou místech i se svými předky. Dřív bylo druhé místo
  „neznámé“, stejně jako v přehledu Kolik předků známe.
- Mapa počítá obec jen tomu, kdo v ní sám žil, ne kvůli rodné obci matky nebo nevěsty (tomas-novak). Fary křtů a sňatků
  Matrika na mapě nechává; vypne je `"mapa_fary": false` ve `web.json`.
- Úmrtí „před 1740“ se ukáže celé, dřív z něj zbyl otazník (tomas-novak). „* asi 1633 – † 1716“ neztratí úmrtí (mosladil).
- Po přidání rámečku se překreslí jen ten jeden snímek (kukulich). Když ho nejde nakreslit, zkusí se to při dalším exportu
  znovu.
- Export GEDCOM nespadne na předkovi zapsaném pod dvěma čísly (pavelzbornik).
- „* 1950–1955“ znamená narození mezi těmi roky. Export GEDCOM, web i kniha to braly jako úmrtí, takže žijící člověk nebyl
  chráněný.
- Vyřešená otázka s datem v závorce („Vyřešeno (12. 11. 2026): …“) se na webu ukáže správně.
- Vite je zamčený na 8.3.8 kvůli kritické zranitelnosti (MichalTichy).

**Jinak než v původním skillu:** opravy starého webu (stránky Předci a Vějíř) se Matriky netýkají, má vlastní.
`kontrola.py` nehledá citlivá slova v deníku a hypotézách, protože ty na web Matriky nejdou.

## 1.4.3 – 21. 12. 2026

Oprava soukromí žijících lidí, kontrola celého skillu a lepší hledání předků. **Kdo má web, ať projekt aktualizuje a web
znovu nasadí.** Po aktualizaci může `kontrola.py` nebo stavba webu hlásit CHYBU u lidí, které dřív pustila; hláška řekne, co doplnit.

**Bádání**
- **`doc` potřebuje dvě věci:** zápis přečtený na snímku a dva nezávislé znaky, že je to náš člověk. Dobře přečtený křest
  jiného Jana Nováka zůstává `prob`. Kandidáti stejného jména se zapisují do tabulky i s tím, čím jsou vyloučení.
- **Který archiv:** okresy Semily, Havlíčkův Brod, Pelhřimov a Prostějov patří jinam než dnešní kraj. Dřív návod posílal
  hledání do špatného archivu.
- **Věk při úmrtí** nikoho sám nevylučuje a křest se podle něj hledá v širším okně.
- Nový postup, když znáš příjmení, ale ne obec. Příjmení po gruntu, prarodiče v matrikách a úřední výpisy popsané přesněji.
- `precteno.py` najde i snímky obrazovky z MZA a Třeboně (`mza_1234_16.png`), takže se nestahují podruhé, a u řádků deníku
  ukáže výsledek. `kontrola.py` hlásí CHYBU u osoby `doc` jen podle rejstříku.
- `ged_import.py` dá přednost pokrevním rodičům před adoptivními a dvojí rodiče ohlásí.

**Soukromí**
- Import z GEDCOM (`ged_import.py --osoby`) dá u žijících jen jméno a rok narození. Dřív šly do dat, a tak i na web, všechny
  údaje ze stromu.
- Předek narozený v posledních 100 letech bez úmrtí má na webu jen základní údaje, i když u něj chybí poznámka „Žijící“;
  `kontrola.py` ho hlásí jako CHYBU. Kdo zemřel neznámo kdy, má `y="1930–?"`.
- Dítě do 18 let v `ZIJICI` bez `minor=True` zastaví stavbu webu.
- Obrázek vyřazený z dat zmizí i z webu. Stránka Co přibylo neukazuje změny jmen žijících.
- Kontrola citlivých slov zná i rozvedený, nemoc, onemocněl, dlužil a čte texty Jak se žilo.
- Export do GEDCOM chrání i boční příbuzné bez roku, lidi mimo zvolený kořen a jejich fotky a zápisy.

**Opravy webu**
- Web nového projektu bez míst, příběhu a zajímavostí jde postavit; prázdné oddíly se neukážou.
- Víc odpovědí na rodinnou otázku funguje i na Netlify, v Dockeru a na Apache (dřív se tam nepřihlásil nikdo).
- Mapa míst ukáže i obce mimo české země; obec za mořem přitom ostatní z mapy nevytlačí.
- Úložiště pro Doplnit na Cloudflare se jmenuje podle webu, takže se dva rodokmeny na jednom účtu nepopletou.
- Čeština u malých stromů a u žen („Naši 3 předci žili“, „uvedena jako zemřelá“), „vy dva“ podle počtu sourozenců.

**Opravy knihy**
- Dlouhá vzpomínka z knihy nezmizí, vytiskne se v kapitole; vzpomínky mimo knihu nástroj vypíše.
- Správně 2. pád (Zdeňka, Marcela, Soni), věk v otázkách pro rodinu, tvary pro ženy a měřítko mapy u blízkých obcí.
- Příbuzný, který může žít, má v knize jen jméno, i když je rok jen v textu.

**Opravy nástrojů**
- Brzda: když archiv odmítne jeden proces, zastaví se i ty, které už čekají; tři chyby spojení se počítají i mezi
  samostatnými příkazy a `curl --retry` ji neobejde. Hlídač pozná i `py -3.12`, plnou cestu k Pythonu a adresu bez https.
- `sdileni.py` po odeslání nechá ve frontě, co neodešlo. `ftb_export.py` nepřepíše hotový soubor. `ramecek.py` nemaže poznámku.
- GEDCOM: data křtu a pohřbu zůstanou křtem a pohřbem, „† po 1990“ už není rok úmrtí, čte i měsíce psané „Jan“.
- `aron_img.py` a `anno_snap.py` neuloží chybovou odpověď archivu do mezipaměti.
- Nástroje starého pražského katalogu (`ahmp_*`) jsou pryč, katalog skončil 30. 11. 2026.

**Návody**
- **Hledání podle příjmení v PM Genealogie** (pmgenealogie.cz): dobrovolnický index asi 1,1 milionu záznamů, ze dvou
  třetin z knih MZA Brno. Dá signaturu a stranu dřív, než otevřeš první snímek, a šetří denní limit MZA. Zásah je
  vodítko, zápis se vždy čte na snímku.
- **Kniha bez rejstříku:** kdy se vyplatí nechat ji strojově přečíst přes index matrik, jakou přesnost čekat, co se
  přitom zveřejní a které archivy do OCR služeb neposílat. Formulář odesílá vždy uživatel.
- **Čtení kurentu:** seznam písmen, která se snadno zamění, na zkoušení jiných podob příjmení. Jména, na kterých stojí
  ztotožnění, se čtou dvakrát.
- **Lhůty:** knihy zemřelých jdou do archivu po 75 letech, ne po 30; po 30 letech vydá zápis komukoli matriční úřad.
- Náhled webu běží na portu 4340. Návod k webu (`RUNBOOK.md`) odpovídá tomu, jak se web opravdu nasazuje.

## 1.4.2 – 21. 12. 2026

**Opravy**
- Časová osa (Doby) a desetiletí na mapě míst začínají podle nejstaršího roku v datech (#2). Dřív začínaly
  napevno 1740 a 1750 a starší předkové se namačkali na začátek osy. Strom, který začíná 1740 nebo později,
  vypadá stejně jako dřív.

## 1.4.1 – 21. 12. 2026

Opravy webu z vyzkoušení na malém stromu (#2, díky Vojtěchu Oramovi). Šablona měla na několika místech napevno
čísla z jednoho velkého rodokmenu; teď je počítá z dat projektu.

**Opravy**
- Úvodní stránka ukáže `uvod` z `web.json`: nadpis a odstavce pod názvem webu, `foto` tam, kde není `obrazek_uvod`.
- Dlaždice Kde žili počítá „nejdál asi … km od sebe“ ze souřadnic obcí (dřív napevno 140 km).
- Červený rámeček „Tady“ na úvodní fotce jen s polohou v `web.json` (`obrazek_uvod_tady`), jinak se nekreslí.
- Nadpis „Osm rodů“ podle skutečného počtu rodů („Dva rody“…); bez rodů se sekce neukáže.
- Mapa míst se u malého kraje přiblíží víc (strop 26 místo 9 px/km); velké kraje se nemění.
- `npm run data` upozorní, když chybí reliéf pod mapou (`public/mista/relief.webp`), a řekne, jak ho vytvořit.
- Popis staré mapy bere roky z `stara_mapa.json` (dřív napevno 1836–1840, roky jen pro Moravu).
- Stránka Doby už rodině neukazuje pokyn pro správce.
- Popisek nejdelší cesty na mapě míst už netvrdí, že se tam „potkaly obě poloviny rodiny“; říká, že je to nejdelší cesta ke sňatku.
- U žijících lidí končí čára na časové ose v aktuálním roce (dřív napevno 2026).
- `npm test` neselže u stromu s méně než 100 osobami (`card-parity.test.ts`).
- Test hlídače vypíše, proč hook spadl, ne jen kód chyby.

## 1.4.0 – 20. 12. 2026

**Nové**
- **Jak se žilo**: nový segment v Příbězích. Jedno téma (práce a mzdy, nemoc, škola…) na jedné stránce, napříč jednou
  generací a na lidech ze dvou rodů, se stejnou stránkou jako rodový příběh a výstřižky z novin přímo v kapitolách.
  Ceny se srovnávají se mzdou („pytel mouky stál padesát dní otcovy mzdy“), každá věta má pramen v souboru faktů.
  Postup v `reference/pribehy.md` → Jak se žilo, ukázka „Mouka na lístky“ v `--ukazka`.
- Než Claude otevře snímek v archivu, zeptá se `tools/precteno.py` (bez sítě), jestli už ho nemá: najde zápisy,
  výřezy, přepisy, řádky deníku a pracovní soubory ke svazku nebo snímku. U ZA Opava a MZA šetří denní limit.
- Aktualizace jen nástrojů: `novy_projekt.py <projekt> --jen-nastroje` pro projekty s vlastním webem; web zůstane
  beze změny. Nabídne ji i kontrola verze.
- `tests/run_all.py` spustí všechny testy jedním příkazem.

**Opravy**
- Na začátku sezení Claude čte jen začátek `STAV.md` a konec deníku, ne celé soubory. Pravidlo „`STAV.md` pod
  ~300 řádky“ platí pro každý projekt a `kontrola.py` upozorní na přerostlý `STAV.md` i deník (upstream #204).
- `kontrola.py` vypíše nejvýš 15 upozornění (všechna přes `--vse`) a hlídá štítky záporných výsledků v novém deníku.
- `vyrez.py` upozorní, když přepisuje existující výřez.
- ZA Opava: denní limit sjednocen na ~24 načtení aplikace za 24 h (návod si protiřečil). AHMP: starý katalog skončil.

**Návody**
- Záporný výsledek v deníku začíná štítkem NENALEZENO-DOKLAD nebo NENALEZENO-ORIENT; jen DOKLAD znamená „znovu
  nehledat“. Opakované hledání nejdřív přečte, co pokrylo předchozí. I tvrzení o fondu archivu je záporný výsledek.
- Rejstřík a opis jsou vodítko, ne doklad (rejstřík oddaných může pod ženichem jmenovat jeho rodiče); folio z opisu
  ověř jedním snímkem, hledej „Fortsetzung“.
- Než půjdeš o generaci výš, posil nejslabší vazbu s nejvíc předky nad sebou.
- Rozpočet snímků obrazovky: listovat v malém měřítku, číst z uložených výřezů, ~12 dvojstran za sezení.
- SKILL.md je kratší: zadání pomocníků je v `reference/pomocnici.md`, poznámky pro správce v `reference/sprava.md`,
  web a kniha odkazem; velké návody se čtou po oddílech.

## 1.3.0 – 20. 12. 2026

**Nové**
- Komunitní sdílení přečteného (`tools/sdileni.py`, `reference/sdileni.md`). Než Claude otevře knihu, podívá se do
  [Mapy matrik](https://github.com/ondrnovy/mapa-matrik) (kde v knize začíná rok nebo ves) a do
  [indexu matrik](https://github.com/pe-pan/matriky-index) (zápisy, které už někdo přečetl). Ušetří to listování,
  kredity i servery archivů, hlavně u MZA Brno a ZA Opava.
- Hledání podle jména v indexu (`sdileni.py hledej`) a shody osob projektu s indexem (`sdileni.py shody`).
- Sdílení je volitelné: Claude se zeptá jednou za projekt. Bez souhlasu nic neodejde; posílají se jen orientační
  body a přepisy zákonně veřejných zápisů s odkazem na snímek, nikdy výřezy, fotky, údaje od rodiny ani žijící lidé.

Převzato beze změny z upstream PR sarsonj/rodokmen-skill#185, který napsal ondrnovy s příspěvky od jirihajek
a Brodek. Díky.

## 1.2.2 – 19. 12. 2026

**Úvodní stránka: obrázky na kartách**
- Karta Příběhy už není prázdná. Vezme obrázek hlavního příběhu (`obrazek:` v hlavičce `pribeh.md` nebo první
  obrázek kapitoly), jinak starou mapu domu rodu, o kterém příběh je, jinak obrázek z Dob. Když nic z toho není,
  nakreslí otevřenou knihu se záložkou v barvě každého rodu.
- Minimapa na kartě Kde žili kreslí nejvýš osm nejvýraznějších stěhování silnější čarou a přiblíží je tak, aby
  vyplnila kartu. U vysokého kraje ukáže jeho nejrušnější část zblízka, ne všechno malé uprostřed.
- Na telefonu vyplní strom, kniha i časová osa celý čtvereček a mapa ukáže svůj střed v plném měřítku.

## 1.2.1 – 19. 12. 2026

**Opravy ukázky**
- Mapa obcí v ukázce má zase reliéf. Ukázka si ho nese s sebou (`template/ukazka_web/`), takže nepotřebuje síť.
  Skutečný projekt dál dělá reliéf pro své obce přes `web/tools/build_relief.py`, ukázkový nedostane.
- Tři domy ukázky (dva v Holicích, jeden v Dolní Rovni) mají výřez II. vojenského mapování (CENIA) a dnešní letecký
  snímek ČÚZK. Na stránce obce je tak vidět posuvník tehdy/dnes a mapa obce tehdy a dnes. Rodina je dál vymyšlená,
  polohy domů taky.
- Ukázkové soubory webu se do projektu nakopírují až po aktualizaci webu a jen tam, kde je soubor šablony beze
  změny. Vlastní reliéf nebo mapy domů tedy aktualizace ukázky nepřepíše.
- Test aktualizace zakládá ukázku ze skutečného skillu a hlídá, že čerstvá ukázka ani její aktualizace nehlásí
  žádný soubor ke kontrole. Hlášení u `tools/kniha.py` pocházelo ze staré složky ukázky z vývoje knihy, kam byl
  soubor nakopírovaný ručně; čerstvá ukázka ho nehlásí.

## 1.2.0 – 19. 12. 2026

**Nové**
- Tištěná rodinná kniha `tools/kniha.py` (PDF A4 pro kroužkovou vazbu, `reference/kniha.md`) ve čtyřech částech
  s tmavými předěly: I. Tvoji nejbližší (rodiče a prarodiče jako lidé, vzpomínky, vějíř), II. Rody (kapitola na
  každý rod: stará mapa domovské obce přes půl strany, čí je to rod, hlas rodiny, linie ke čtenáři, příběh, dům se
  zlatým kroužkem na mapě, zápis z matriky jako doklad), III. Kraj a doba (mapa s reliéfem, řekami, rody a sňatky
  mezi obcemi; časová osa; místa a řemesla), IV. Teď je řada na tobě. Rodinné listy, rejstřík a prameny jsou vzadu.
- `tools/kniha_podklady.py`: staré mapy obcí (CENIA, 3000 px na otvírák, vlastní výřez kolem každého domu),
  reliéf (AWS Terrain Tiles) a řeky a města (OpenStreetMap) do `kniha/podklady/`. Ukázka je má s sebou
  (`template/ukazka_kniha/`).
- Písma jako statické řezy: PDF má všechna písma jako TrueType, žádné Type3; bílé značky stran PyMuPDF smaže.
- Rejstřík podle české abecedy (ch, č, ř, š, ž), prameny po archivech, značky jistoty na okraji rodinných listů,
  stránka Poznámky a tmavá zadní strana místo prázdných stran na konci.
- Ukázková rodina: příběhy, vzpomínky a domy pro další rody, časová osa a kontext (vymyšlené, jako celá ukázka).
- Kapitola „Teď je řada na tobě“: nejvýš tři otevřené otázky, otázky pro rodinu podle předků čtenáře (co zažili
  v letech 1914–1989 a v kolika letech, svatby, stěhování, jména, řemesla), otázky k zamyšlení, osm stránek na
  vlastní příběh, fotografie a prázdný strom potomků.
- Obálka bez fotky: zlatá kresba vějíře předků čtenáře. Rejstřík jmen podle české abecedy se stranami.
- `tools/sazba.py`: česká a slovenská typografie pro tisk (pevné mezery, uvozovky, pomlčky v rozsazích).
- Písma Newsreader a Hanken Grotesk (SIL OFL 1.1) v `template/kniha/pisma/`; `novy_projekt.py` je kopíruje do
  `kniha/pisma/` nových i aktualizovaných projektů.

Základ nástroje napsal borisbosiak ve forku rodokmen v2 (MIT); proti němu navíc vzhled, sazba, rodinné listy,
kapitola pro čtenáře, tisk na Windows (Edge, `pdftotext` z Git for Windows, bez `pdfinfo`) a oprava ořezu obrázků
přes ImageMagick na Windows.

## 1.1.0 – 14. 12. 2026

Převzaté novinky původního skillu 0.12.2 a 0.12.3 a výzkumné postupy z forku rodokmen v2 (Boris, MIT), přeložené
do češtiny a vložené do stávajících návodů.

**Nové**
- Z původního skillu 0.12.3: gruntovní knihy a urbáře na Porta fontium v plném rozlišení (`portafontium.py`).

**Návody**
- Z původního skillu 0.12.2: když se zápis nedaří přečíst, Claude zjistí příčinu, zkusí ji odstranit a řekne proč.
- Hodnotí se i vazba na rodiče, ne jen osoba; slabé `prob` dostane v poznámce značku „(prob-low)“ s testem, který by
  ho rozhodl (`matriky.md`).
- Věk starých lidí při úmrtí bývá vyšší: okno pro křest se rozšiřuje k pozdějším rokům, počítá se z věku při sňatku
  a z rodinné odchylky; kontrola nepravděpodobných hodnot (`matriky.md` → Odhad roků).
- Čtení: nejdřív mapa stránky, jméno nedoplňovat podle očekávání, krátká riziková slova dvakrát, popiskům svazků
  nevěřit naslepo.
- Ztotožnění: protitest kmotrů, věky napříč událostmi (víc než 10 let = dva lidé), nezávislost pramenů, opravené
  čtení znamená zopakovat hledání (`metodika.md`).
- Kdy je „nenalezeno“ opravdu nenalezeno: druhy výsledků, devět kontrol, stupně prošlé knihy; obecné pořadí kroků
  u zaseknuté větve a ověřené cesty k rodičům (`metodika.md`).
- Pomocníci: nejvýš 9 snímků na jednoho, důkaz čtení v `prubeh.txt`, úplný rejstřík klíčové knihy s napsaným filtrem.
- FamilySearch: denní limit asi 90 snímků (jinak hrozí zablokovaný účet), hledání snímku vzorky místo listování,
  zvláštnosti indexu; další znaky blokace (CAPTCHA, `incidentId`, HTML místo obrázku).

## 1.0.0 (Matrika) – 4. 12. 2026

Rozšířená verze skillu, vychází z 0.12.1. Podrobně v README, oddíl „Co je nového“.

**Nové**
- Rodinný web Matrika: Domů, Strom, Příběhy, Místa, Archiv; Kdo jsi?, Doplnit, vzpomínky, domy na starých mapách,
  doby a události, karty jmen, Co přibylo z historie gitu; česky i anglicky. Kořen rodokmenu jedna osoba nebo sourozenci,
  kraje na mapě a obrázek obce z `web.json`.
- Brána na Cloudflare jako Worker: `npm run nasadit-cloudflare` založí úložiště pro Doplnit a nastaví otázku a otisk
  odpovědi. Netlify, vlastní server a Apache dál se starší bránou (bez Doplnit).
- Druh zápisu G (gruntovní kniha), žijící příbuzní (`ZIJICI`), partneři (`PARTNERI`), oslovení podle diváka (`OSLOVENI`),
  vzpomínky, domy, časová osa, kořeny, kontext, víc rodových příběhů.
- Nástroje `mezery.py`, `dnes_domy.py`, `stara_mapa.py`, strukturovaný export webu.
- Návody `provoz.md` (velký projekt ve víc sezeních) a `rodina.md` (práce s rodinou); zkušenosti z archivů v `portaly.md`.

**Opravy**
- Roky se na webu ukazují tak, jak jsou v datech („asi“, „mezi … a …“, „(?)“), bez falešných rozpětí.
- `kontrola.py` hlídá citlivá slova i v dalších příbězích a u bočních příbuzných.

**Návody**
- Aktualizace projektu se starým webem: starý web se uloží do zálohy, nový se nakopíruje celý; data zůstanou.

## 0.12.3 – 9. 12. 2026

**Nové**
- Gruntovní (pozemkové) knihy a urbáře SOA Plzeň a okresních archivů kraje (Klatovy, Domažlice, Tachov…) na Porta
  fontium stahuje Claude nástrojem `portafontium.py` v plném rozlišení, stejně jako matriky – stačí adresa knihy
  z prohlížeče. Nečte je tak ze zmenšeného snímku okna, kde se písmo slévá.

**Návody**
- Husté písmo gruntovních knih 18. století (hnědý inkoust na šedém papíře) čte Claude z úzkých pruhů po 3–4 řádcích
  v šedé se zvýšeným kontrastem; na zkušebním zápisu z Kolince (1779) to zvedlo přečtený text z poloviny na dvě
  třetiny (částečně #119).

## 0.12.2 – 9. 12. 2026

**Návody**
- Když se zápis nedaří přečíst (hodně „[…]“, nečtená jména a obce), Claude nejdřív zjistí příčinu – rozlišení
  snímku, kontrast, písmo, chybějící kontext – a zkusí ji odstranit: čte po výřezech, snímek okna prohlížeče
  dělá až po přiblížení, vybledlé písmo s kontrastem. Když to ani tak nejde, napíše, co přečetl, proč zbytek ne
  a co pomůže (plné rozlišení, obec, hledané jméno) – platí i pro jediný obrázek poslaný k přečtení (částečně #119).

## 0.12.1 – 2. 12. 2026

Opravná verze **exportu do GEDCOM** (MyHeritage, Gramps) a jednotný zápis faktů. Do místa události se dostávalo
jméno partnera (např. „Týniště Dorota, Česko“), do příčiny úmrtí věk nebo poznámka („58 let“) a osoba bez
jakéhokoli roku se vyvážela celým jménem, i když mohla žít. Kdo už rodokmen importoval, ať si v cílovém stromu
zkontroluje **místa sňatků, příčiny úmrtí a nejbližší příbuzné bez roků** – nový export je tam sám neopraví.

**Nové**
- Jednotný tvar faktů `značka datum místo, doplněk` – doplněk vždy za čárkou: u sňatku partner
  (`× 1919 Ústí nad Orlicí, Josefa Pokorná`), u úmrtí příčina výslovně s „příčina:“ (`† 1850 Holice, příčina: cholera`).
  Stejný zápis se ukazuje na webu. Ukázkový projekt je v novém tvaru.
- `kontrola.py` vypíše starší zápisy bez čárky s navrženou opravou a sňatky s místem, které není v `mista.json`;
  Claude je opraví v datech, u nejasných se zeptá. Příčinu úmrtí z posledních ~100 let hlásí jako citlivou (na web
  jen se souhlasem).
- Export nehádá: sňatek, u kterého nejde poznat, kde končí obec, vyváží bez místa (text v poznámce); příčinu úmrtí
  vyplní jen u „příčina: …“, ostatní doplňky jsou poznámky. Obojí na konci vypíše, aby je Claude v datech opravil.

**Opravy**
- Export GEDCOM:
  - Jméno partnera se z místa odebere i tehdy, když je ve faktu jen křestní jméno nebo jiný tvar („Dorota“ ~ „Dorothea“,
    „Novák“ ~ „Nováková“); sňatek se pak i správně přiřadí rodině – dřív zůstal jen poznámkou u osoby.
  - Osoba bez jakéhokoli roku: rok narození se odhadne podle potomků; výchozí osoba, rodiče a prarodiče bez roků
    jsou chránění, stejně jako „† ?“ u člověka narozeného nedávno. U nedávno zemřelých se nevyváží ani poznámka
    v závorce u úmrtí (mohla v ní být příčina).
  - Data: měsíce slovy (`14. února 1890`), nejisté čtení (`21. (?) 11. 1837`, `1720?`, `1913(?)`), rozmezí `1890–1895`,
    `před 1785;`; věk za datem (`† 1972, 84 let`) se k datu nepřilepí; neexistující den (`31. 9.`) zůstane jako text
    a export ho vypíše.
  - Číslo domu i ve tvaru `č. 23` a `čp. 5/57` jde do adresy; `Praha-Podskalí` je místo „Podskalí, Praha“; víceslovné
    obce („Horní Branná“, „Nový Hradec Králové“) už nenechávají zbytky názvu v poznámkách.
- Import stromu (`ged_import.py`) zapisuje do faktů jen obec (okres a stát doplní `mista.json`) a partnera za čárkou;
  okres a stát ze starších importů export pozná a nedá je do poznámky ani do příčiny úmrtí (částečně #143).

**Návody**
- `data.md` a šablona `osoby.py`: tvar faktů s čárkou a „příčina:“. Před exportem do GEDCOM spustit kontrolu, opravit
  tvar faktů a projít výpisy exportu (sňatky bez místa, úmrtí bez „příčina:“).

## 0.12.0 – 30. 11. 2026

Hlavní změny: **web s přihlášením i na běžném hostingu s Apache** (FTP, NAS) a **šetrnější práce s archivy
v prohlížeči** – delší pauzy, opatrný limit MZA a žádné obcházení blokace.

**Nové**
- Web na vlastním hostingu s Apache (webhosting přes FTP/SFTP, NAS Synology Web Station): `npm run pripravit-apache`
  sestaví web i s přihlašovací bránou `.htaccess` (rodinná otázka jako na Cloudflare). Když hosting `.htaccess`
  nepodporuje, vrátí chybu, ne otevřený web; `npm run overit -- --url …` po nahrání ověří, že brána funguje.
  Dřív byl web nahraný přes FTP otevřený komukoli.
- Hlídač sítě (volitelný) nově zamítne i čtení webu archivu přes WebFetch – šlo mimo brzdu. Jiné weby (Wikipedie,
  mapy) pustí.

**Opravy**
- Windows: brzda pozná odpověď 429 i u příkazu `curl` s vlastním `-w` (dřív archiv nezastavila) a `npm run overit`
  nepadá s chybou Node (#254, díky Tomáši Krausovi).

**Návody**
- Prohlížeč: mezi stránkami archivu aspoň 10 s, výslovným krokem čekání (v Claude in Chrome i v Playwrightu), stránky
  s náhledy jen výjimečně, žádní pomocníci v prohlížeči.
- MZA: počítat jen s 10–15 snímky denně (limit je na IP adresu), 15 s mezi snímky; po blokaci aspoň den pauza
  a nikdy jiná síť, VPN ani mobilní data – to platí obecně pro všechny archivy.
- SOA Třeboň: nové podmínky použití a postup, jak s nimi pracovat; FamilySearch jako jiná cesta ke knihám Třeboně;
  fara malé obce v „Historické údaje“; oprava souřadnic přiblížení v Claude in Chrome (#258).

## 0.11.1 – 25. 11. 2026

Opravná verze: drobné opravy nástrojů a nový pomocník pro skok na folio v knize.

**Nové**
- `folio.py` – ze 2–3 dvojic snímek=folio, které už v knize znáš, odhadne snímek pro hledané folio nebo stranu
  (`--pagina`); zvládne i knihy, kde se posun mezi foliem a snímkem mění oddíl od oddílu (knihy po vsích, vlepené listy).

**Opravy**
- `vyrez.py` odmítne vstup, který je zároveň jeho výstupem (`zdroje/<klíč>.jpg`) – dřív ho přepsal výřezem a další
  oprava ořezávala už oříznutý obrázek.
- `mista.py` při chybě geokodéru (HTTP 5xx, 629, výpadek sítě) jednou počká a zkusí to znovu; když to nepomůže, uloží
  místa dohledaná do té doby a skončí jednou srozumitelnou větou místo výpisu chyby. Malou osadu, kterou OpenStreetMap
  nenajde, přidá `mista.py pridej "Název" --souradnice 49.6512,15.2031`.

**Návody**
- Upřesňující úpravy v `portaly.md` a `matriky.md`.

## 0.11.0 – 24. 11. 2026

Hlavní změny: **export rodokmenu do GEDCOM** (i do vlastního stromu na MyHeritage) a nový postup pro **ZA Opava
a AHMP Praha**, které nástroje ani Playwright nepouštějí – čtení v Claude in Chrome, celý snímek z mezipaměti
prohlížeče.

**Nové**
- Export do GEDCOM 5.5.1 (`tools/ged_export.py`) – osoby, zápisy s citacemi a výřezy, svazky, místa i dokumenty;
  ZIP s obrázky, nebo rozbalená složka pro Family Tree Builder (cesta do MyHeritage i s obrázky). Žijící a nedávno
  zemřelí jsou jen „Žijící / Chráněná osoba“, pokud uživatel výslovně nechce jinak. Claude export nabídne sám,
  když zmíníte MyHeritage, Ancestry, Geni nebo test DNA (#246, #33; díky Tomáši Krausovi).
- Sloučení s vlastním stromem na MyHeritage: osoby si pamatují ID z importovaného stromu a `ged_export.py --rozdil`
  vyveze jen nové předky a místa napojení, s přehledem ke kontrole před importem do Family Tree Builderu (#247).
- `cache.py z-chromu` složí celý snímek ZA Opava nebo AHMP z dlaždic, které si prohlížeč snímků sám načetl do
  mezipaměti Chromu – archiv nedostane žádný dotaz navíc.

**Opravy**
- Brzda už nezastaví Českou digitální knihovnu (`api.ceskadigitalniknihovna.cz`) kvůli 403 u neveřejného díla.
- `ahmp_scan.py` a `ahmp_search.sh` po sobě mažou dočasné složky – v `/tmp` jich dřív zůstávaly tisíce (#220).
- `napady.py` už nebere datum zdroje v závorce za datum události („dožil se 131 let“).
- Hlídač sítě pozná i `python3.11` a podobné.
- `policie_prihlasky.py` najde i karty s příponou `.JPG`.

**Návody**
- **ZA Opava:** jen v Claude in Chrome (Playwright od listopadu ochrana proti robotům nepustí). Čtení ze snímku
  obrazovky přiblíženého zápisu, celý snímek volitelně z mezipaměti prohlížeče. Tlačítko „Uložit obrázek“
  v badatelně nefunguje (chyba na straně archivu).
- **AHMP Praha:** starý katalog katalog.ahmp.cz archiv 30. 11. 2026 ukončuje – do té doby fungují nástroje, pak nový
  Archivní katalog digi.ahmp.cz jen v Claude in Chrome (stejný postup jako ZA Opava).

## 0.10.2 – 16. 11. 2026

Opravná verze: bezpečnější založení a aktualizace projektu, správný požadavek na Node a pravidla, aby chybné „není
tam“ od pomocníka neschovalo předka.

**Opravy**
- Založení a aktualizace projektu už nemůžou zapsat mimo projekt, když je `.claude/` nebo `.skill_verze` symbolický
  odkaz jinam (#193). Komentář v hlídači sítě, který skener Hermes Agent mylně bral jako nebezpečný kód, je
  přeformulovaný.
- Web potřebuje Node 22.12 nebo novější (Astro 7) – návod chtěl jen Node 20 a s ním web nešel sestavit. `npm run data`
  teď starší Node hned srozumitelně ohlásí.
- `kontrola.py` upozorní na hypotézu (`HYPOTEZY`) zapsanou jinak než `dict(…)` – export webu na ní padal.
- Brzda už nezastaví celý Kramerius na hodiny kvůli HTTP 403 u neveřejného díla (OCR, stránky, obrázky) – to není
  blokace, dílo jen není volně dostupné.

**Návody**
- Záporný výsledek pomocníka („prošel jsem snímky 20–60, není tam“) Claude přijme jen s dokladem – první a poslední
  jméno a data z každého snímku, čtené ve zvětšení – a v deníku rozliší úsek prošlý s dokladem a jen orientačně.
  Chybné „není“ dřív mohlo předka schovat natrvalo.

## 0.10.1 – 13. 11. 2026

Hlavní změna: **ZA Opava a SOA Praha omezily automatizovaný přístup.** ZA Opava od listopadu nepouští nástroje ani
k obrázkům a na úvodní stránce upozorňuje na limity provozu. SOA Praha oznámila „automatizovaná bezpečnostní opatření
a limity“ v eBadatelně. Obě badatelny dál fungují v prohlížeči tempem člověka – ověřil jsem to 13. 11. – a návody
podle toho upravil. U Opavy je nově doporučený prohlížeč Playwright, protože jen v něm jde uložit celý snímek.

**Nové**
- ZA Opava: celý snímek přes Playwright. Prohlížeč snímků stránku sám přiblíží a projde, úryvek z dlaždic, které
  přitom načetl, složí celý snímek – archiv nedostane žádný dotaz navíc a snímek se dál čte z disku. Uloží se do
  sdílené mezipaměti, takže se stejný snímek podruhé neotvírá (#191).
- `zapis.py --prepsat` nahradí položku celou, i když náhrada některá pole nemá.

**Opravy**
- ZA Opava: `soal_zoomify.py` pro Opavu skončí srozumitelnou hláškou s náhradním postupem a brzda skripty na archiv
  zastaví – dřív končil výpisem chyby na HTTP 404 a návod ho pořád doporučoval (#191). Pro SOA Litoměřice nástroj
  funguje dál.
- Lokální web: `npm run nahled` už nehlásí „Another astro preview server is already running“, když běží náhled, který
  pustil Claude (#186).
- `zapis.py` už tiše nepřepíše existující položku kratší verzí – když by se ztratila pole (třeba podrobný seznam obcí
  svazku), nic nezmění a vypíše je.
- `kontrola.py` nově upozorní na překlad uložený pod jiným klíčem než `cs` (na webu se nezobrazil), na rodinný
  dokument bez výřezu (na webu chyběl) a na chybně zapsanou položku `ISSUES`, na které spadl export webu.
- `napady.py` nebere „† před 6/1919“ jako úmrtí v roce 1919 – už nevymýšlí španělskou chřipku ani dlouhověkost.
- `ramecek.py` bez výřezu nespadne a nic nezapíše; `anno_snap.py` srozumitelně ohlásí, že dotaz v čísle novin nemá shodu.
- Kontrola nové verze najde skill nainstalovaný k účtu v aplikaci Claude desktop i z kopie v projektu.

**Návody**
- SOA Praha: co dělat, když eBadatelna omezí i prohlížeč – skončit a čtení předat uživateli (#190).
- ZA Opava: denní limit asi 50 snímků (po prvním odmítnutí ten den skončit), „Server Exception“ hned po CAPTCHA
  limit není, žádné `fetch` na stránce. Matriky ZA Opava a pozemkové knihy Opavy a Olomouce jsou i na FamilySearch
  v plném rozlišení – jak svazky spárovat a proč nikdy nepočítat s odhadnutým posunem snímků.

## 0.10.0 – 10. 11. 2026

Hlavní novinka: **přepracované návody.** SKILL.md, který Claude čte v každém sezení, je o třetinu kratší – podrobnosti
k instalaci a importu stromu jsou v samostatných návodech, které čte, až je potřebuje. Anglickou metodickou příručku
nahradila česká `metodika.md`: spojování záznamů, ztotožnění osob, co dělat, když se hledání zasekne, a prameny
na Slovensku, v Rakousku, Polsku, Německu a Maďarsku. Pravidla, na kterých stojí kvalita, zůstala beze změny.

**Nové**
- Dva rodokmeny na jednom účtu Cloudflare: název webu jde nastavit v `web.json` (`cloudflare.web`, výchozí zůstává
  „rodokmen“). Nasazení nově nepřepíše web jiného projektu – když na účtu web stejného jména už je, zastaví se a poradí.
- Úvodní stránka webu na mobilu ukazuje jen vějíř (dřív vějíř i rodokmen pod sebou).
- Vějíř: přibližování kolečkem je úměrné posunu, takže na touchpadu notebooku už neskáče (#165).
- `zapis.py odkaz` přidá k osobě v `osoby.py` odkaz na zápis bez rizika rozbitých uvozovek.
- Staré mapy z archivu ČÚZK: návod na ostrý výřez vsi z indikační skici ve vysokém rozlišení.

**Opravy**
- Windows: zápis dat přes vstup (`zapis.py … -`) už tiše nerozbíjí češtinu; nasazení na Cloudflare funguje i ze složky
  s mezerou v cestě a kontrola soukromí webu na Netlify konečně proběhne. Prosím o zpětnou vazbu, na Windows jsem to
  zkoušel jen nepřímo.
- Brzda proti zablokování archivem chytí i adresu bez `https://`, víc adres nebo rozsah `[1-200]` v jednom `curl`
  a vlastní výpis stavového kódu – dřív tudy mohly odejít dávky dotazů a odmítnutí archivu nezastavilo další.
- ZA Opava: snímky se stahují pomaleji a při odmítnutí se nástroj zastaví místo opakování – po několika snímcích
  rychle za sebou archiv blokoval.
- Hlídač sítě nezamítá nevinné příkazy (text v uvozovkách v commitu nebo poznámce, `grep` vedle Pythonu).
- Export webu nespadne na zástupné osobě bez jména, na opakovaném předkovi odkazujícím na neznámou osobu, na dokumentu
  bez popisu ani na číselné odpovědi na přihlašovací otázku; dva rody stejného jména se na webu objeví oba.
- Import rodinného stromu (GEDCOM) zvládne soubory v UTF-16 a sdílené poznámky a nezasekne se na chybě ve stromu.
- `mista.py pridej` s novým dotazem obec znovu vyhledá – oprava stejnojmenné obce na mapě (#167).
- Matricula: prošlý odkaz už neuloží chybovou stránku jako snímek.
- Soubory dat s neviditelnou značkou BOM z Windows (Poznámkový blok, PowerShell) už nástroje neshodí.
- Nástroje na `--help` a bez argumentů vypíšou nápovědu místo pádu (#157).

**Návody**
- Matriční úřad: zápis starší 100 / 75 / 30 let vydá komukoli i ze svazku, který je ještě na úřadě; mladší jen rodina
  (§ 25b zákona o matrikách). Na Slovensku platí jiná pravidla (#150).
- Pozemkové knihy jsou online i u SOA Třeboň a ZA Opava; doplněný slovníček latinských a německých výrazů.
- Starší projekt se zapnutým hlídačem sítě se o nové verzi dozví i tehdy, když hlídač kontrolu zamítne.

Děkuji všem za podrobné poznámky z praxe a za hotové návrhy oprav.

## 0.9.2 – 7. 11. 2026

**Opravy**
- Kontrola nové verze z 0.9.1 u některých lidí neproběhla: hlídač sítě ji zablokoval (teď pustí skript, který se ptá
  jen GitHubu) a kopie nástroje v projektu nenašla nainstalovaný skill (teď ho najde, a když ne, netvrdí „aktuální“).
  U ručně nakopírovaného skillu radí stáhnout novou verzi z GitHubu místo příkazů pro plugin (#136).
- Windows: hlídač sítě se po aktualizaci projektu nemusel spustit – v nastavení byl jen příkaz `python`, který
  v prostředí Claude Code může vést na nefunkční zástupce z Microsoft Store. Teď je tam vždy plná cesta k Pythonu.
- `npm install` ve `web/` už nehlásí závažnou zranitelnost (knihovna `undici`, používá ji jen sestavení webu).

**Návody**
- MZA Brno: snímky přes Playwright, ne vestavěný prohlížeč Claude desktop (dostává 403 i po pauze). Bílý snímek
  s chybou 403 je blokace, ne pomalé načítání – Claude přestane a řekne to (#147).

Děkuji všem za rychlá hlášení e-mailem i na GitHubu.

## 0.9.1 – 6. 11. 2026

**Nové**
- Kontrola nové verze i proti GitHubu: Claude na začátku konverzace zjistí, jestli nevyšla novější verze, než je
  nainstalovaná (nejvýš jednou denně), a poradí, jak skill aktualizovat. Dřív to poznal, jen když se kopie skillu
  aktualizovala sama, a to se u některých instalací děje se zpožděním hodin až dnů (#98).

**Opravy**
- Aktualizace projektu odmítne starší kopii skillu, než ze které projekt vznikl – projekt se tak nevrátí ke staré verzi.

## 0.9.0 – 6. 11. 2026

Hlavní novinka: **rodinný web se nově zveřejňuje na Cloudflare.** Nasazování i přenos jsou zdarma bez limitu,
takže web jde aktualizovat kdykoli (bezplatný Netlify vystačí jen na zhruba 20 nasazení měsíčně).

**Nové**
- **Zveřejnění na Cloudflare (výchozí).** Uživatel si jen založí účet a v prohlížeči klikne na „Allow“, zbytek
  udělá Claude: navrhne adresu podle rodu (`https://rodokmen.novakovi.workers.dev`), předem ověří, že je volná,
  a web nasadí příkazem `npm run nasadit-cloudflare`. Rodinná otázka chrání stránky i fotky, kontrola po nasazení
  počká, až se nová adresa rozšíří, a ověří, že web bez přihlášení ukáže otázku (#50, #67).
- Kdo má web na Netlify, nic měnit nemusí – `npm run nasadit` funguje dál. Claude teď ale po zveřejnění nenasazuje
  po každém kole, jen na pokyn nebo jednou na konci sezení, a hlášku „Forbidden“ vysvětlí jako vyčerpané kredity (#54).

**Opravy**
- Vlastní server (Docker, CapRover): nginx kvůli přihlašovací otázce vůbec nenastartoval (chyba 502), u otevřeného
  webu padal na dvojí `default`. Image je nově `nginx:stable-alpine` (#56, #61).
- Odpověď na přihlašovací otázku jen z azbuky nebo symbolů: nasazení teď řekne proč, místo „není odpověď“.
- Hlavička `SKILL.md` je platný YAML – hlásil ji jako chybnou GitHub i GitHub Copilot (#131).
- Indikační skici stabilního katastru: v budově je červeně číslo popisné a černě číslo stavební parcely, ne
  naopak (#132).

**Návody**
- Vlastní server: úklid starého image po přestavbě, příprava webu bez Node.js, přihlášení jen přes https,
  za reverse proxy subdoména místo podadresáře.

Děkuji všem, kdo poslali poznámky a opravy – hlavně za zkušenosti s Cloudflare a Dockerem.

## 0.8.2 – 5. 11. 2026

**Opravy**
- SOA Plzeň (Porta fontium): nástroje se ptají nejvýš jednou za 10 sekund, jak archiv žádá ve svém robots.txt.
  Stahování je pomalejší, hlavně mapa knihy (#129).

## 0.8.1 – 5. 11. 2026

V dnešním vydání jsem se zaměřil na nejčastěji hlášené problémy a vylepšení.

**Nové**
- Porta fontium: `portafontium.py obec "<obec>"` vypíše všechny knihy obce seskupené podle fary a seřazené podle let.
  Je z toho vidět i přechod obce mezi farami a stejnojmenné obce jiných far.
- FamilySearch: snímek z přihlášeného prohlížeče (Playwright) jde uložit do mezipaměti a do projektu v plném
  rozlišení (`cache.py uloz`) a dál normálně vyříznout. Nový postup pro **Slovensko**: najít faru v katalogu,
  zjistit, do kdy jsou knihy natočené (často jen do 1895), a jak pracovat s neúplným indexem.
- Vybledlé snímky: `vyrez.py` a `overit.py` mají přepínač `--kontrast`. Bledá stránka se už nemá prohlásit za prázdnou.
- Vojáci 1. světové války: `anno.py --ztraty` hledá jen v rakouských seznamech ztrát (pluk, domovská obec, ročník,
  raněn/zajat/padl).
- Netlify: po `npm run nasadit` se web sám otevře bez přihlášení a pozná, jestli ho místo rodinné otázky chrání
  přihlášení k Netlify (ochrana týmu u nových webů). Vypíše, jak ji vypnout. Ručně `npm run overit`.

**Opravy**
- Brzda se zastaví i tehdy, když archiv přijme spojení, ale neodpovídá (noční výpadky). Dřív každé volání čekalo
  přes dvě minuty.
- `anno.py`: filtr podle listu (`ANNO_TITLE`) vracel vždy 0 výsledků.

**Návody**
- ZA Opava: detail svazku neotvírat přímou adresou (ukáže jiný svazek), raději trvalým odkazem `permalink?xid`.
  Vestavěný prohlížeč aplikace Claude archiv odmítne, okno aspoň 1400×900, CAPTCHA řeší uživatel.
- SOA Litoměřice: hledání přes pole Místo, vyzkoušený úryvek pro adresy snímků, jak poznat blokaci.
- MZA: sčítací operáty 1857–1921 (jen v prohlížeči). Nástroj na stahování snímků z MZA nebude, archiv to zakázal.
- Claude in Chrome: výstup JavaScriptu s adresou rozšíření zablokuje – jak to obejít.
- Svazky „dosud uložené na matričním úřadě“, knihy řazené po vsích (neúplný popis, samostatné knihy vsí, pasti
  rejstříků) a posun mezi číslem v rejstříku a snímkem.
- Mapy stabilního katastru: jak se dostat k indikační skice a jak ji číst.
- Výpadky archivů: co dělat, když archiv večer nebo v noci neodpovídá.

Děkuji všem, kdo poslali zkušenosti e-mailem.

## 0.8.0 – 4. 11. 2026

Bezpečná aktualizace projektu (vlastní úpravy zůstanou), rychlé stahování z ARONu a přesnější kontrola dat.

**Nové**
- Aktualizace projektu už nepřepisuje vlastní úpravy webu a nástrojů. Projekt si pamatuje šablonu, ze které vznikl,
  a při aktualizaci každý soubor buď přepíše (neupravený), nechá (šablona se nezměnila), nebo sloučí obě změny.
  Kde to nejde, nechá soubor beze změny a Claude s vámi projde, co je nového a co je vaše úprava. Projekt ze starší
  verze se při první aktualizaci přepíše jako dřív, ale původní soubory (nově i `tools/`) zůstanou v záloze
  v `pracovni/` (#79, PR #88).
- ARON: snímek se stahuje celý jedním požadavkem (jako tlačítko „stáhnout“) místo desítek dlaždic. Stránka, která
  trvala minuty, je tu za sekundu, v plném rozlišení přesně původní sken. Zmenšení a výřez se dělají z disku a další
  výřezy téže stránky už archiv nezatěžují.
- `kontrola.py` hlásí sňatek, který nejmenuje partnera z rodokmenu (druhý sňatek vdovce u první ženy), a číslo domu,
  které žádný citovaný zápis nedokládá (#80, PR #86). U předků bez obce na mapě ukáže slova, která vypadají jako obec
  (#81).

**Opravy**
- `mista.py` hledá jen sídla – už nenajde bar nebo kadeřnictví stejného jména – a varuje, když je nové místo přes
  50 km od ostatních (stejnojmenná obec jinde) (#81, PR #85).
- Mezipaměť obrázků ukládá jen celé obrázky: přerušené stažení se neuloží a zkrácený snímek se stáhne znovu.
- Aktualizace projektu neslučuje `package-lock.json`, vezme nový.

**Návody**
- SOA Třeboň: nástroj `trebon.py` je na žádost archivu odstraněn (licence DigiArchivu nepovoluje stahování
  snímků skripty, #91). Matriky se čtou v prohlížeči jako dosud.

Aktualizaci projektu napsal pavelzbornik (PR #88), stejně jako opravu `mista.py` (PR #85) a nové kontroly
(PR #86). Děkuji i všem, kdo poslali zkušenosti e-mailem.

## 0.7.0 – 3. 11. 2026

Sdílená mezipaměť obrázků: každý snímek se z archivu stáhne jen jednou. A kontrola, která nenechá prázdné rody a mapu.

**Nové**
- Mezipaměť obrázků pro všechny projekty na počítači (`~/.cache/rodokmen_snimky`, nejvýš 5 GB, staré se mažou
  samy). Snímek nebo dlaždici, kterou už nějaký nástroj stáhl, vezme příště z disku bez dotazu na archiv. Porta
  fontium dělá výřezy a náhledy z uloženého snímku. Kolik se ušetřilo, ukáže `cache.py stav` (#71, PR #60).
- eBadatelna (SOA Praha): snímek načtený v prohlížeči se uloží do mezipaměti a dál se čte z disku. Při návratu
  ke snímku (rejstřík, opakované čtení) už archiv nedostane žádný dotaz. `cache.py uloz … --nahled x.jpg` uloží
  snímek a rovnou udělá náhled 1600 px.
- `kontrola.py` hlásí známé pradědečky a prababičky (8–15) bez rodu v `LINES` a doložené předky, jejichž obec
  chybí na mapě. Upozornění, že je čas napsat příběh rodu, přijde i bez vyplněných rodů.

**Opravy**
- Hlídač sítě už nezamítá heredoc, který jen obsahuje text „import http.client“ v řetězci.
- `aron_img.py` si vytvoří výstupní složku sám.

**Návody**
- MZA: listovat v otevřené stránce (návrat je z mezipaměti prohlížeče), stránku neobnovovat. SOA Třeboň stahuje
  při každém zobrazení snímku všechno znovu – přečíst všechny potřebné zápisy najednou.
- Fáze 2: rod do `LINES` hned, jak je znám pradědeček nebo prababička, a každou novou obec do mapy.
- `matriky.md`: náboženství dětí ze smíšených manželství, jiné křestní jméno než v dospělosti, jméno opravené
  v zápisu, ale původní v rejstříku.

Mezipaměť navrhl MarekLu (#71) a první verzi napsal AdamFiser (PR #60). Děkuji i všem, kdo poslali zkušenosti
e-mailem.

## 0.6.4 – 3. 11. 2026

SOA Praha jen přes prohlížeč, orientace v knihách řazených po vsích, opravy nástrojů.

**Nové**
- SOA Praha (eBadatelna) od 2. 11. nástroj rodokmen zakazuje (robots.txt, HTTP 403). Skill proto čte středočeské
  matriky a archiválie jen v prohlížeči eBadatelny: výřez zápisu vykreslí ze snímku, který prohlížeč už načetl,
  a uloží snímek obrazovky. `ebadatelna.py` je zatím vypnutý (kromě odkazů) a brzda skripty na soapraha.cz
  zastaví (#72).
- Nástroj `mapa_knihy.py` pro knihy řazené po vsích: horní pruhy každého N-tého snímku pod sebou (stavba knihy
  na jednom obrázku) nebo sloupec se jmény z několika snímků vedle sebe. ARON, Porta fontium, AHMP, nebo
  z uložených snímků obrazovky (#12).
- Brzda: `slusne.py zastav <web>` – když archiv odmítne prohlížeč, stopka platí i pro skripty a pomocníky.

**Opravy**
- Policejní přihlášky: když portál přiškrtí přístup, umí vrátit kartu úplně jiné osoby. Nástroj teď ověří,
  že karta patří k hledání, jinak skončí chybou a nic neuloží. Brzda pro digi.nacr.cz 1 dotaz za 4 s.
- Vějíř: předek, který je v rodokmenu dvakrát, má na obou místech celou větev předků (#31). Velký plakát
  na pomalejším počítači už nehlásí falešnou chybu.
- Import GEDCOM z MyHeritage: český znak rozdělený na konci řádku se už nerozbije.
- `aron_img.py`: méně souběžných stahování (na macOS padal překlad adres), srozumitelné hlášky u svazku bez
  snímků, neexistujícího svazku a výpadku certifikátu ARONu; bez argumentů vypíše nápovědu (stejně
  `kramerius.py`).
- `kontrola.py`: žádné falešné poplachy u „nejsou dluhy“ a u data dovětku.
- `overit.py` si vytvoří výstupní složku sám.

**Návody**
- Čtení v prohlížeči: tempo 5–10 s mezi stránkami, jeden prohlížeč na archiv, při 403/429/503 hned skončit;
  když nejde ani prohlížeč, pošle snímky obrazovky uživatel.
- `matriky.md`: knihy řazené po vsích – nejdřív popis knihy a rejstřík, mapa knihy, montáž sloupců, pasti.
- MZA: doména actapublica.eu archivu nepatří.

Blokaci eBadatelny nahlásil george190321 (#72), chybu vějíře michalspondr (#31). Děkuji i všem, kdo poslali
zkušenosti e-mailem.

## 0.6.3 – 3. 11. 2026

Opravy po hlášeních z praxe.

**Opravy**
- Brzda: `slusne.py curl` se bez `-A` představí stejně jako nástroje. Porta fontium výchozí „curl“ odmítá (403)
  a brzda to brala jako zablokování archivu.
- SOA Litoměřice změnil koncem října cesty k obrázkům – `soal_zoomify.py` je potřeba dávat celou adresu
  obrázku (návod upraven).

**Návody**
- Příprava (Fáze 0): na macOS ověřit https – Python z python.org po instalaci nemá certifikáty.
- Prohlížeč pro Clauda: jak nainstalovat doplněk Playwright (README a příprava).
- Archivní mapy ČÚZK na nové adrese ags.cuzk.gov.cz/archiv.

Děkuji všem, kdo poslali hlášení e-mailem.

## 0.6.2 – 2. 11. 2026

SOA Třeboň jen přes prohlížeč.

**Nové**
- SOA Třeboň od 2. 11. odmítá stahovací nástroje (`trebon.py` dostává HTTP 403). Skill proto čte jihočeské
  matriky jen v prohlížeči archivu: přiblíží zápis a uloží snímek obrazovky, výřez pak jako u jiných archivů.
  `trebon.py` je zatím vypnutý a brzda skripty na digi.ceskearchivy.cz zastaví.

**Návody**
- `portaly.md`: SOA Třeboň a MZA Brno – vyzkoušené úryvky pro přiblížení zápisu v prohlížeči archivu,
  u Třeboně i trvalý odkaz přímo na zápis.

Kdo pracoval s `trebon.py`: Claude teď místo něj otevře prohlížeč (Playwright). Bez prohlížeče pošlete
snímky obrazovky sami. Děkuji všem, kdo na blokaci upozornili e-mailem.

## 0.6.1 – 2. 11. 2026

MZA Brno jen přes prohlížeč, opravy brzdy a hlídače na Windows.

**Nové**
- MZA Brno (Acta Publica) od 2. 11. blokuje stahovací skripty. Skill proto čte snímky jen v jejich prohlížeči:
  přiblíží zápis a uloží snímek obrazovky (Playwright), výřez pak jako u jiných archivů. Bez prohlížeče pošle
  snímky obrazovky uživatel sám. Skriptem jde jen hledání knih, ostatní adresy MZA brzda zastaví (#64).
- Brzda: když archiv odmítne podruhé za 24 hodin, stopka trvá 2 hodiny, potřetí 8 hodin (#53).
- Brzda hlídá i `curl`, `python` a `bash` spuštěné z Pythonu (#53).

**Opravy**
- Windows: hlídač sítě bez Git for Windows zamítal každý příkaz. Nově se spouští bez shellu, takže funguje
  v Git Bashi i v PowerShellu, i v projektu sdíleném přes OneDrive.
- Windows: brzda nepoznala u `curl` odmítnutí archivu (429/503) a po zablokování poslala další dotaz;
  `slusne.py bash` spuštěný z PowerShellu nebrzdil `curl` uvnitř skriptu (#53).
- Windows se Smart App Control: když `curl` z Gitu nejde spustit, brzda použije systémový `curl.exe`.
- Hlášky brzdy a hlídače na Windows bez rozsypané češtiny.
- Hlídač pozná i `import json, urllib.request`, `python -c "…"`, `bash -c "curl …"` a nástroj Monitor.

**Návody**
- `portaly.md`: MZA – postup v prohlížeči a tipy, jak listovat méně (části matriky, rejstříky, strana → snímek).
- `portaly.md`: židovské matriky Národního archivu ve VadeMeCum místo badatelna.eu (#54).
- README: jak aktualizovat skill (#58).

Kdo má na Windows zapnutý hlídač a Claude mu zamítá každý příkaz: nechte Claude aktualizovat projekt
(nabídne to sám), nebo hlídač vypněte příkazem `novy_projekt.py <projekt> --bez-hlidace`.

Opravy pro Windows a testy připravil svamberk (#53), blokaci MZA nahlásil HonzinaThor (#64).
Děkuji i všem, kdo e-mailem poslali zkušenosti z Windows a nápady k MZA.

## 0.6.0 – 2. 11. 2026

Brzda proti zablokování archivem.

**Nové**
- Brzda `tools/slusne.py`: společný limit dotazů pro každý archiv a všechny procesy na počítači
  (stránky 1 za 2 s, obrázky 10 za s). Když archiv dá najevo, že ho zatěžujeme, stahování se na 30 minut
  zastaví. Nástroje ji mají samy, vlastní skripty a `curl` se spouštějí přes ni (#45).
- Volitelný hlídač sítě (`novy_projekt.py --hlidac`): zamítne příkazy, které by šly na archiv mimo brzdu.
- Projekt má v `.claude/settings.json` zakázané přímé `curl` a `wget`.

**Opravy**
- Úvodní stránka webu s prázdným úvodem už nevypíše „0“.
- `kontrola.py`: žádné falešné poplachy u obce Petrovice nebo kontaktu „Petrovi“, zápisy z hypotéz
  se počítají jako citované, chybějící přihlašovací otázku hlídá až nasazení.
- Legenda vějíře neusekne popis rodu na „čp.“, „roz.“ a podobně.
- `novy_projekt.py --help` už nezaloží složku „--help“.

**Návody**
- SKILL.md: „Šetrně k archivům“ – síť jen přes brzdu, i u pomocníků, na jeden archiv nejvýš jeden pomocník.

Brzdu navrhl MarekLu (#45). Děkuji i všem, kdo poslali vlastní vyzkoušená řešení a zkušenosti s blokacemi.

## 0.5.0 – 24. 10. 2026

Zpětná vazba uživatelů (přes čtyřicet podnětů od šesti lidí).

**Nové**
- `zapis.py` – změní jednu položku dat a formát souboru nechá beze změny.
- `kontrola.py`: schválené citlivé zmínky (`citlive_schvaleno` ve `web.json`) a hranice 100 let.
- `mista.py` zkusí i sousední země.

**Opravy**
- Bezpečnost: otevřené přesměrování po přihlášení na webu.
- Konce řádků LF ve všech zápisech nástrojů.
- `soal_zoomify` bez `montage` (padal na ImageMagick 7.1.2), 4 vlákna, úklid dočasné složky.
- ImageMagick 6 (`convert`) mimo Windows.
- `vyrez` a `overit` odmítnou souřadnice v pixelech.
- `aron_search` při chybě opakuje dotaz.
- Mapa na webu přes celou šířku.

**Návody**
- ZA Opava (přepsáno), MZA Acta Publica, Geneteka API, rejstříky v Matricule.
- Druhopisy, roční výtahy, obce mezi farami, nejisté datum, chybějící nejmladší svazky.
- Přihlášení k Netlify v agentovi, oběti 2. světové války.

## 0.4.7 – 22. 10. 2026

**Opravy**
- Roky „– před 1888“ / „po 1921“ ve vějíři i na webu.
- `policie_prihlasky.py`: karta i pro pořadí nad 20.
- Konce řádků LF (`.gitattributes`, `novy_projekt` převede `.sh`).

**Návody**
- Příbuzenství doslova, datum sňatku ve křtu, špatný měsíc v oddacím zápisu, posun snímek–strana, Windows.

## 0.4.6 – 22. 10. 2026

**Opravy**
- UTF-8 výstup ve všech nástrojích (#11).
- Certifikát Porta fontium.
- `ged_import` čte Brother's Keeper (ANSI, česká data).
- `trebon`: hláška pro neznámá místa.

**Návody**
- winget, kontrola Pythonu, rejstřík místo chybějící matriky, pomocníci, Geneteka.

## 0.4.5 – 22. 10. 2026

**Opravy**
- `trebon.py`: místo bez diakritiky a mezer.
- `soal_zoomify` stahuje jen ze serverů archivů.
- `ramecek` ověří ImageMagick před zápisem.
- `.claude/launch.json` pro náhled webu v Claude desktop.

**Návody**
- Netlify Team protection, civilní matriky v Třeboni, posun stran v eBadatelně, víceznačné obce, heredoc ve Windows.

## 0.4.4 – 22. 10. 2026

**Opravy**
- Kontrola ImageMagicku před stahováním.
- `aron_search`: víc slov a řazení podle fary.
- Kontrola nefunkčních odkazů v textech webu.
- ZA Opava přes `soal_zoomify`.

**Návody**
- Rejstříky podle německého pravopisu.

## 0.4.3 – 21. 10. 2026

**Opravy**
- `overit.py` bere souřadnice jako zlomky.

**Návody**
- Rejstříky o pár stran vedle, evangelické a židovské matriky, údaje z cizích stromů ověřit jménem.

## 0.4.2 – 21. 10. 2026

**Nové**
- Claude sám nabídne aktualizaci projektu (verze skillu v `VERZE`, projekt si ji pamatuje v `.skill_verze`).
- Aktualizace projektu přepíše i změněné šablony webu (se zálohou do `pracovni/`); export odmítne starou šablonu přihlášení (#9).

**Opravy**
- `ftb_export`: vazby v rodinách jen na osoby, které jsou v exportu (#4).
- Porta fontium: odkaz spárovaný přímo se snímkem, kontrola výřezu, čekání po HTTP 429 a pauza mezi požadavky (#5).

## 0.4.1 – 21. 10. 2026

**Nové**
- Vedlejší nálezy se nezahazují (jedna věta v deníku).
- Hřbitovy jako doplňující otázka k úmrtí; formulace k hrobům bez návrhů na otevírání.
- FamilySearch: snímky filmů a limit 429.

**Bezpečnost** (podle externí analýzy)
- Nasazení bez přihlašovací otázky skončí chybou, v cookie jen otisk odpovědi.
- Escapování v mapě, v tooltipu mapy a v legendě vějíře.
- Cache ARON ve složce projektu, `novy_projekt` nepíše přes symlinky.

## 0.4.0 – 21. 10. 2026

**Nové**
- `portafontium.py` – matriky SOA Plzeň bez prohlížeče.
- `ebadatelna.py` – matriky a archiválie SOA Praha bez prohlížeče.
- `ftb_export.py` – záloha MyHeritage (`.ftb`) → GEDCOM a přehled přímé linie.
- Podpora Windows (Python bez `python3`, UTF-8, limit délky příkazu, Chrome/Edge).
- Bohatší ukázková rodina, licence MIT, upozornění v README, odkazy na genealogické společnosti, hlášení chyb přes issues.

**Opravy**
- `ged_import --osoby` escapuje jména (uvozovky ve jménu rozbily `osoby.py`).
- `vyrez.py` maže EXIF/GPS z fotek a otáčí je podle orientace.
- `fan_chart.py`: předek starší než 10. generace neshodí vějíř ani export webu.
- `ebadatelna.py`: stránkování u obcí s víc než 50 knihami; `portafontium.py`: název fary s diakritikou.

## 0.3.0 – 20. 10. 2026

- Oprava roků u neznámého narození.
- Policejní přihlášky, SOA Litoměřice.
- Pomocníci na modelu Sonnet, sporná čtení.

## 0.2.0 – 16. 10. 2026

Poučení z prvního ostrého projektu.

- Nové nástroje: `trebon.py`, `ahmp_*`, `matricula_*`, `anno*`, `kramerius.py`, `overit.py`, `ged_import.py`, `napady.py`.
- Metodika: začínat od nejmladšího zápisu, ověřování pomocníků, noviny u úředníků a vojáků.
- Zajímavosti průběžně a „Příběh rodu“ s konceptem ke schválení.
- `kontrola.py`: citlivé údaje z 20. století na webu.

## 0.1.0 – 16. 10. 2026

První verze: průvodce, nástroje, šablona webu a ukázka.
