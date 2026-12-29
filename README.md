# Rodokmen – zkombinovaný skill

Skill pro Claude Code, který spojuje několik verzí skillu Rodokmen do jedné. Základem je **Po předcích 1.16.0** od Luny Shirley.

| Odkud | Co je tu od nich |
|---|---|
| [lunashirley/rodokmen-matrika](https://github.com/lunashirley/rodokmen-matrika) | celý základ: návody, web, kniha, brzda, většina nástrojů |
| [sarsonj/rodokmen-skill](https://github.com/sarsonj/rodokmen-skill) | původní skill, ze kterého všechny ostatní vycházejí |
| [borisbosiak/rodokmen-skill](https://github.com/borisbosiak/rodokmen-skill) | slovenské hroby `hroby_sk.py` |
| [vzoha/dejiny-domu-skill](https://github.com/vzoha/dejiny-domu-skill) | `hroby.py`, `valecne_hroby.py`, `narp.py`, `nazvy.py`, `zesil_snimek.py`, pravidla proti chybám ve čtení |
| [micl79/rodokmen-skill](https://github.com/micl79/rodokmen-skill) | fronta hledání `fronta.py` |
| vlastní | nezávislá kontrola: čtení naslepo `naslepo.py`, malé kontroly a velké audity ([kontroly.md](skills/rodokmen/reference/kontroly.md)), v základu od verze 1.9.0; oprava a zrychlení hledání v indexu matrik (`sdileni.py`), stránka Úkoly a žádosti, `porovnej_mh.py`, `overit_upravy.py`, drobné opravy webu a nástrojů |

Co je navíc a jak se to používá: [reference/doplnky.md](skills/rodokmen/reference/doplnky.md). Autoři a licence: [NOTICE](NOTICE), [LICENSE](LICENSE) (MIT).
Repozitář neobsahuje údaje žádné skutečné rodiny, ukázky jsou vymyšlené.

Následuje README verze Po předcích. Živá ukázka, film a issues v něm patří jí.

---

<h1 align="center">Po předcích</h1>

<p align="center"><b>Rodokmen z českých a slovenských matrik, rodinný web a tištěná kniha.</b><br>
Vy znáte rodinu, Claude čte matriky. Skill pro Claude Code, připravený i pro Antigravity a Codex.</p>

<h3 align="center"><a href="https://predci.lunashirley.work">Prohlédněte si živou ukázku: rodinný web Novákových</a></h3>

<p align="center">
  <a href="https://github.com/lunashirley/rodokmen-matrika/releases/latest"><img src="docs/odznaky/verze.svg" alt="Nejnovější verze"></a>
  <a href="LICENSE"><img src="docs/odznaky/licence.svg" alt="Licence MIT"></a>
  <img src="docs/odznaky/skill.svg" alt="Skill pro Claude Code">
  <a href="#jak-začít"><img src="docs/odznaky/agenti.svg" alt="Antigravity a Codex: zatím nevyzkoušeno"></a>
</p>

<p align="center">
  <a href="#jak-začít"><b>Jak začít</b></a> ·
  <a href="#jak-z-jedné-věty-vznikne-rodokmen">Film</a> ·
  <a href="#každý-údaj-vede-k-zápisu-v-matrice">Zápisy</a> ·
  <a href="#co-hledat-dál">Co hledat dál</a> ·
  <a href="#web-pro-rodinu">Web</a> ·
  <a href="#kniha-k-tisku">Kniha</a> ·
  <a href="#staré-fotky">Fotky</a> ·
  <a href="#předci-z-čech-moravy-a-slezska">Česko</a> ·
  <a href="#předci-ze-slovenska">Slovensko</a> ·
  <a href="#co-budete-potřebovat">Co potřebujete</a> ·
  <a href="#soukromí">Soukromí</a> ·
  <a href="docs/co-je-jinak.md">Co je jinak</a> ·
  <a href="CHANGELOG.md">Změny</a>
</p>

<p align="center">
  <a href="https://predci.lunashirley.work"><img src="docs/matrika/banner.jpg" width="880" alt="Vějíř předků na rodinném webu, stránka osoby na telefonu a otevřená tištěná kniha na kapitole rodu Novákových"></a>
</p>

Vyprávíte Claudovi, co o rodině víte. On prochází digitalizované archivy, čte kurent, latinu i maďarské zápisy ze Slovenska a ke každému předkovi
uloží výřez původního zápisu s přepisem a překladem. Když nevíte, kudy dál, [najde nejisté místo, na kterém stojí
nejvíc předků](#co-hledat-dál), a zápis, který o něm rozhodne. Z toho všeho pak postaví web, kterým si rodina může procházet, a knihu,
kterou vytisknete třeba babičce. Genealogii ani programování umět nemusíte.

Vychází ze skillu [**Rodokmen** Jindřicha Šaršona](https://github.com/sarsonj/rodokmen-skill), [víc o původu](#původ).

*Na snímcích a videích je vymyšlená rodina Novákových. [Jejich web](https://predci.lunashirley.work) si můžete projít bez přihlášení a bez instalace.*

*In English ([live demo](https://predci.lunashirley.work/en/)): a Claude Code skill that builds a family tree from Czech and Slovak parish registers and turns it into a private
family website and a printed family book. Ask where to look next and it finds the one uncertain link that carries the most ancestors,
then the record that would settle it. It speaks Czech (and Slovak in conversation) and knows the archives of both countries,
including Hungarian-language records from before 1918. Setup for Google Antigravity
and OpenAI Codex is included but not yet tested in either app. Builds on
[sarsonj/rodokmen-skill](https://github.com/sarsonj/rodokmen-skill) (MIT).*

## Jak z jedné věty vznikne rodokmen
Petr ví o pradědečkovi jedinou věc: byl to kovář v Holicích. Film ukazuje, jak se od ní Claude zápis po zápisu dostane
až k Jakubovi, narozenému kolem roku 1665. Trvá minutu a půl a jde pustit i bez zvuku.

https://github.com/user-attachments/assets/aaebf605-2590-426d-904b-10a19cc0f214

<sub>Mluví AI klon mého hlasu, hudba a zvuky jsou z ElevenLabs. Zápisy i rodina jsou vymyšlené.</sub>

## Každý údaj vede k zápisu v matrice

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/matrika/still-zapis.webp">
    <source type="image/avif" srcset="docs/matrika/film-zapis.avif">
    <img src="docs/matrika/film-zapis.webp" width="880" alt="Video: klik na otce, dědečka, číslo domu a kmotry v překladu křestního zápisu ukáže stejné místo na snímku matriky">
  </picture>
</p>

Kliknete na slovo v překladu a web ukáže, kde přesně stojí v matrice. Kousek rukopisu vidíte i v seznamu zápisů, ještě
než zápis otevřete.

U každého předka je vidět, co je doložené, co pravděpodobné a co se v rodině jen vypráví. Za doloženého platí, až když Claude
zápis sám přečte a najde dva nezávislé znaky, že je to opravdu váš člověk (rodiče, dům, manželka, přesné datum). Co se stát
nemohlo, třeba svatbu po smrti nebo matku mladší než dítě, ohlásí kontrola dat jako chybu.

## Co hledat dál

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/matrika/still-dalsi.webp">
    <source type="image/avif" srcset="docs/matrika/film-dalsi.avif">
    <img src="docs/matrika/film-dalsi.webp" width="880" alt="Video: na otázku, kde hledat dál, se ve vějíři předků rozsvítí 40 nejistých vazeb, z nich vystoupí Josef Šimek, na kterém stojí 14 předků, a vedle se ukáže, že o něm rozhodne křest syna Josefa v Chrudimi 1901">
  </picture>
</p>

Ve větším rodokmenu jsou desítky nejistých míst a v archivech tisíce stran. Zeptejte se Clauda, kde hledat dál. Spočítá, kolik
předků na kterém místě stojí, a řekne vám, který zápis o celé větvi rozhodne. Večery tak strávíte nad knihou, na které záleží.

- **Ví, co hledat.** Ke každému cíli přidá obec a léta, upozorní na jmenovce a navrhne, jak se jméno mohlo psát: Šimek třeba
  jako Schimek. Co už jste prošli, má v deníku.
- **Nejdřív jména, pak knihy.** Než začne listovat matrikou, prohledá jmenné indexy FamilySearch a PM Genealogie. Křest hledá
  podle jmen rodičů, takže s ním najde i sourozence, a vdanou ženu hledá mezi pohřby i pod příjmením muže.
- **Vyzkoušeno na skutečném rodokmenu.** Asi 24 hledání ve FamilySearch za jediný den potvrdilo tři nejisté předky a přidalo
  dva nové. Všechno Claude nakonec přečetl přímo na snímcích matrik.

Co najde index, je jen stopa, dokud si Claude zápis sám nepřečte. Indexy také nejsou úplné: někde pomůžou hodně, jinde vůbec,
a pak přijdou na řadu knihy.

## Web pro rodinu

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/matrika/still-web.webp">
    <source type="image/avif" srcset="docs/matrika/film-web.avif">
    <img src="docs/matrika/film-web.webp" width="880" alt="Video: návštěvník si vybere, že je Petr, ve vějíři předků klikne na pradědečka Jana Nováka, uvidí kousek jeho křestního zápisu a nakonec najde Dvořákovy, i když do hledání napíše dvrak">
  </picture>
</p>

Každý si nejdřív vybere, kdo je, a web mu pak píše „tvůj pradědeček“. Najde tu vějíř předků, příběhy rodů, vzpomínky
a stránku každého člověka i obce, česky, slovensky a anglicky. Příjmení najde i s překlepem, a když se vrátí za týden, web
mu řekne, co od té doby přibylo.

U lidí, které ještě někdo pamatuje, se web sám zeptá na vzpomínku. Tlačítkem **Doplnit** ji příbuzní pošlou, stejně jako
opravu, nový záznam nebo fotku. Claude vám každý návrh ukáže a zapracuje ho, až když řeknete ano.

### Mapa a domy

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/matrika/still-mapa.webp">
    <source type="image/avif" srcset="docs/matrika/film-mapa.avif">
    <img src="docs/matrika/film-mapa.webp" width="880" alt="Video: mapa obcí se přehrává od roku 1650 do roku 2000 a ukazuje, kde předkové v které době žili, a pak se přiblíží k obloukům mezi obcemi, kam se ženili a vdávali">
  </picture>
</p>

Mapa přehraje 350 let rodiny: kdo kde žil, odkud přišla nevěsta a kdy se rod přestěhoval.

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/matrika/still-dum.webp">
    <source type="image/avif" srcset="docs/matrika/film-dum.avif">
    <img src="docs/matrika/film-dum.webp" width="880" alt="Video: posuvník přejíždí mezi mapou z 19. století a dnešním leteckým snímkem místa, kde stála kovárna Nováků">
  </picture>
</p>

U domů posunete čáru mezi mapou z 19. století a dnešním leteckým snímkem.

### Příběhy a doby

Ze zápisů a z vyprávění rodiny Claude napíše příběhy rodů a vy je schválíte. Na časové ose pak vidíte, kdo z předků žil
ve stejnou dobu a co se kolem nich zrovna dělo.

| Příběhy rodů | Doby a události |
|---|---|
| ![Příběhy rodů s výřezy starých map](docs/matrika/pribehy.webp) | ![Doby, kterými rodina prošla](docs/matrika/doby.webp) |

### U nás v rodině

<p align="center">
  <img src="docs/matrika/unas-nevesta.webp" width="880" alt="Stránka U nás v rodině: podobenky nevěst na vrstvách papíru podle toho, z jaké dálky přišly, nad nimi věta „…se pro nevěstu nechodilo daleko“">
</p>

Jak se u vás dětem říkalo, čím se rodina živila, jak daleko se chodilo pro nevěstu a kolik životů stačí, abyste byli v 17. století.
Web to spočítá z vašich vlastních zápisů a s každým novým předkem to přepočítá sám. Kliknete na kohokoli na obrázku a uvidíte,
kdo to byl. Jména, která máte v matrikách označená, ukáže rukopisem tehdejšího faráře.

| Čím se živili | Kdo v domě žil |
|---|---|
| ![Vývěsní štíty řemesel, pod nimi povolání a lidé](docs/matrika/unas-remesla.webp) | ![Stará mapa s domem a sedm generací, které v něm žily](docs/matrika/unas-dum.webp) |

### Na telefonu

<p align="center">
  <img src="docs/matrika/mobil.webp" width="32%" alt="Stránka pradědečka Jana Nováka na telefonu, nahoře kousek jeho křestního zápisu">
  <img src="docs/matrika/mobil-strom.webp" width="32%" alt="Strom předků na telefonu jako žebřík">
  <img src="docs/matrika/mobil-mapa.webp" width="32%" alt="Mapa obcí na telefonu">
</p>

Odkaz od vás příbuzní nejspíš otevřou na telefonu. Zápisy, strom i mapa se proto přizpůsobí malé obrazovce a hlavní části
webu jsou v liště dole, na dosah palce.

## Kniha k tisku

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/matrika/still-kniha.webp">
    <source type="image/avif" srcset="docs/matrika/film-kniha.avif">
    <img src="docs/matrika/film-kniha.webp" width="880" alt="Video: listování knihou Odkud pocházíme od obálky přes prarodiče, vějíř předků a kapitoly rodů po mapu kraje a otázky pro rodinu">
  </picture>
</p>

Pro příbuzné, kteří web neotevřou, a jako dárek. Vypráví o rodičích a prarodičích, kapitolu rodu otevírá stará mapa
jeho obce a poslední část patří čtenáři: otázky pro rodinu a stránky na jeho vlastní příběh. Otázky Claude skládá
z dat, takže sedí na konkrétní lidi:

> *V srpnu 1968 přijela vojska Varšavské smlouvy. Babička Anna Šimková tehdy měla 38 let. Kde byla 21. srpna
> a co si z toho dne pamatovala?*

Pro každého čtenáře může být kniha jiná, třeba pro vás a pro vašeho otce. Před tiskem vypíše, co jí chybí, například
které fotky. Sestaví se u vás v počítači a nikam se nenahrává. Vzniknou dvě PDF: jedno ke čtení a na domácí tiskárnu,
druhé se spadávkou, které můžete rovnou poslat do tiskárny (třeba [Expresta](https://www.expresta.cz/krouzkova-vazba-kovova)
tiskne a váže už od jednoho kusu). Co tam zadat, vám Claude řekne.

## Staré fotky

| Před | Po |
|---|---|
| ![Matka se synem na poškrábané ferotypii z 19. století](docs/matrika/foto-pred.webp) | ![Stejná fotografie po obnově: většina škrábanců zmizela, pihy, knoflíky i vzor šálu zůstaly](docs/matrika/foto-po.webp) |

Řeknete „obnov tu fotku“ a Claude ji srovná, zbaví prachu a škrábanců a oživí vybledlý tón. Bez generativní AI, takže
nikomu nepřikreslí tvář, kterou neměl. Škrábanec pozná podle toho, že nemá hnědý nádech staré fotky, a doplní ho
z nejbližšího okolí. Očí a úst se čištění nedotkne, proto matce čárka u oka zůstala. Výsledek nejdřív uvidíte vedle
originálu a uloží se, až když ho schválíte.

*Skutečná fotka, skutečný výsledek nástroje: [Matka a dítě](https://commons.wikimedia.org/wiki/File:Mother_and_child,_ca._1856-1900._%284732550440%29.jpg),
Fylkesarkivet i Sogn og Fjordane, bez známých autorských omezení. Obě strany mají stejný výřez.*

## Předci z Čech, Moravy a Slezska

Matriky jsou zdarma online u osmi archivů a každý má jiný portál i jiná pravidla. Claude je zná všechny:

- **Od obce k archivu.** Podle obce najde faru, archiv a správnou knihu. Narození bývají online starší než 100 let, sňatky
  a úmrtí než 75 let.
- **Šetrně ke každému archivu.** Východní a západní Čechy čte rovnou svými nástroji. Praha, střední, jižní a severní Čechy, Morava
  a Slezsko chtějí prohlížeč, a tam se vás nejdřív zeptá.
- **Kurent, latina a němčina.** Každý zápis přepíše a přeloží. Nejisté čtení označí otazníkem, místo aby si ho domyslel.
- **Nejen farní matriky.** Sčítání lidu z let 1857 až 1921 ukáže celou domácnost. Claude umí i židovské matriky a databáze
  obětí 2. světové války.
- **Kde matriky končí.** Gruntovní knihy, soupis poddaných z roku 1651 a berní rula z roku 1654. U selských rodů se tak dá dojít
  zhruba k roku 1650.
- **Když předek zmizí.** Vídeň, vojna, vystěhování do Ameriky nebo nemanželské dítě: na každou z těch situací má postup, kde
  hledat dál.
- **Mladší zápisy.** Řekne, na který matriční úřad napsat a kdo má na výpis nárok.

## Předci ze Slovenska

Do roku 1918 to byly Uhry: zápisy jsou latinsky a maďarsky, platí jiný zákon a archivy snímky matrik na web nedávají.
Claude proto postupuje jinak než v Česku:

- **Od obce k faře.** Zjistí, která fara vaši ves zapisovala, jak se ves jmenovala maďarsky a které roky se dochovaly. Matriky
  zhruba do roku 1895 pak čte na FamilySearch (účet je zdarma, přihlásíte se sami).
- **Mezera mezi matrikami a pamětí rodiny.** Sčítání lidu 1930 ukáže celou domácnost s daty narození, hroby na slovenských
  hřbitovech doplní zbytek.
- **Kde matriky končí.** Soupisy hospodářů z let 1715, 1720, 1767 a 1828, zdarma online.
- **Rodina, která se stěhovala.** Pastýř nebo čeledín měnil vsi podle svého pána. Claude zjistí, komu ves patřila, najde
  jeho další vsi a projde jejich fary.
- **Žádost na úřad.** Řekne, kdo má ze zákona na výpis nárok, a připraví ji slovensky.

Mluvte na něj klidně slovensky. Slovensky umí i web pro rodinu a tištěná kniha.

## Jak začít

1. Nainstalujte skill v Claude Code a restartujte ho:
   ```
   /plugin marketplace add gabbocz/rodokmen-skill-kombinovany
   /plugin install rodokmen@rodokmen-kombinovany
   ```
2. Napište „chci začít rodokmen“, nebo `/rodokmen`.
3. Řekněte si nejdřív o ukázku. Claude založí rodinu Novákových a pustí její web, takže za pár minut uvidíte, kam to
   vede. Pak začnete se svou rodinou.

Máte už strom v MyHeritage nebo v jiném programu? Claude ho načte ze zálohy MyHeritage nebo ze souboru GEDCOM a údaje z něj
pak ověřuje v matrikách. Hotový rodokmen umí do GEDCOM zase uložit.

<details>
<summary><b>Ruční instalace a aktualizace</b></summary>

**Ručně:** stáhněte repozitář (**Code → Download ZIP**) a složku `skills/rodokmen` zkopírujte do `~/.claude/skills/`
(Windows `C:\Users\<jméno>\.claude\skills\`). Máte-li nainstalovaný i původní skill, jeden z nich vypněte.

**Aktualizace:** u pluginu `claude plugin marketplace update rodokmen-kombinovany` a
`claude plugin update rodokmen@rodokmen-kombinovany`, ručně stáhněte novou verzi a složku nahraďte. Pak Claude Code
restartujte. Claude na začátku práce sám řekne, když vyjde nová verze, a rozpracovaný projekt nabídne aktualizovat;
data i vlastní úpravy zůstanou.

</details>

<details>
<summary><b>Antigravity a aplikace ChatGPT (zatím nevyzkoušené)</b></summary>

Skill je psaný pro Claude Code a tam funguje nejlépe. Podle dokumentace ho umí načíst i Google Antigravity a OpenAI
Codex, který je také v počítačové aplikaci ChatGPT. **Přímo v těchto programech ho ale zatím nikdo nevyzkoušel.**
Zkusíte-li to, napište prosím do [issues](https://github.com/lunashirley/rodokmen-matrika/issues), jak to dopadlo.

1. Stáhněte repozitář (**Code → Download ZIP**) a složku `skills/rodokmen` zkopírujte do `~/.agents/skills/`
   (Windows `C:\Users\<jméno>\.agents\skills\`). Pak program restartujte. Nenajde-li skill starší
   verze Antigravity, aktualizujte ji, nebo složku dejte do `~/.gemini/config/skills/`.
2. Napište „chci začít rodokmen“. Až projekt vznikne, otevřete v programu jeho složku a potvrďte, že jí věříte.
   V Codexu navíc schvalte hlídač sítě: příkaz `/hooks`, v aplikaci Settings → Hooks.

Bez druhého kroku hlídač neběží a archiv by vás mohl kvůli rychlým dotazům zablokovat. Skill si to proto na začátku
každé konverzace ověří a s vypnutým hlídačem na archivy nejde.

Co čekat:
- Hlídač sítě je otestovaný jen podle dokumentace obou programů, ne v nich samotných.
- Matriky ZA Opava a Prahy (AHMP) čte Claude přes Claude in Chrome. Jinde musíte snímky obrazovky posílat vy.
- Jak ostatní modely čtou staré písmo, nikdo nezměřil. První zápisy pečlivě zkontrolujte.
- Gemini CLI podporované není, Google v něm v červnu 2026 zrušil přihlášení osobním účtem. Nestačí ani obyčejný chat
  v prohlížeči: skill potřebuje soubory a programy ve vašem počítači.

</details>

**Aktuální verze: 1.16.0 (28. 12. 2026).** Opravy z původního skillu jsou převzaté po verzi 0.12.5 včetně. Změny
po verzích jsou v [CHANGELOG.md](CHANGELOG.md).

## Co budete potřebovat
- **Claude Code** (aplikace pro Mac a Windows nebo příkazová řádka) a placené předplatné Claude. Rodokmen spotřebuje
  dost kreditů: tarif Pro nejspíš stačí jen na vyzkoušení, na celý rodokmen počítejte aspoň s nejnižším tarifem Max.
  Po dokončení můžete předplatné snížit, web i data vám zůstanou.
- **macOS nebo Windows** (Windows 11 s Pythonem z python.org a Git Bashem). Linux by měl fungovat, vyzkoušený není.
- **Python 3, Node.js 22.12 nebo novější, ImageMagick a git.** Nemusíte je instalovat předem: Claude zkontroluje,
  co chybí, a pomůže (na Macu přes [Homebrew](https://brew.sh), na Windows přes winget).
- **Prohlížeč pro Clauda** pro archivy, které stahovací nástroje nepouštějí: doplněk Playwright pro SOA Praha,
  SOA Třeboň, SOA Litoměřice, Národní archiv a MZA Brno, [Claude in Chrome](https://claude.com/chrome) pro ZA Opava
  a Prahu (AHMP). Instalace Playwrightu: `/plugin install playwright@claude-plugins-official`, pak restart.
- **Pro knihu:** Chrome nebo Edge a `pdftotext` (na Windows je součástí Git for Windows). Na mapy v knize
  a reliéf pod mapou webu Python balíky `numpy` a `Pillow`; Claude je nainstaluje, až je budete chtít.
- **Účet na [FamilySearch](https://www.familysearch.org)** (zdarma, přihlásíte se sami). Na Slovensku se v něm čtou matriky,
  v Česku pomáhá hledat podle jmen a obejdete se i bez něj.
- Volitelně účet na [Cloudflare](https://www.cloudflare.com) (zdarma), pokud chcete web zveřejnit.
- **Model:** staré písmo čte nejlépe **Claude Opus 5.6**, na pomocníky stačí **Sonnet 5.6**. Pomocníci hledají a čtou
  jako první, hlavní model každý jejich nález ověří na snímku. Se slabším modelem počítejte s víc chybami ve čtení.

Nastavovat nic nemusíte. Co změnit jde (třeba velikost mezipaměti snímků), je v [docs/nastaveni.md](docs/nastaveni.md);
stačí o to říct Claudovi.

## Jak to probíhá
| Fáze | Co děláte vy | Co dělá Claude |
|---|---|---|
| 0. Příprava | potvrdíte instalaci programů | založí projekt |
| 1. Rozhovor | vyprávíte, dodáte dokumenty a fotky, zeptáte se příbuzných | zapisuje, čte dokumenty, chystá arch otázek pro příbuzné |
| 2. Matriky | rozhodujete sporná místa | hledá od nejmladších k nejstarším, čte zápisy, dělá výřezy, přepisy a překlady, radí, co hledat dál |
| 3. Příběhy a souvislosti | doplníte historky, schválíte texty | píše příběhy rodů, hledá domy, kontext obcí a řemesel |
| 4. Web | díváte se a říkáte, co upravit | staví web a ukazuje náhled u vás v počítači |
| 5. Zveřejnění | založíte účet (Cloudflare zdarma), schválíte obsah | nasadí web za rodinnou otázkou |
| 6. Kniha (volitelně) | řeknete, pro koho je | sestaví PDF k tisku u vás v počítači |

Počítejte s několika večery a s placeným tarifem Claude (oddíl [Co budete potřebovat](#co-budete-potřebovat)).
Mladší matriky online nejsou, údaje se žádají na matričním úřadě; Claude řekne, kdy je to potřeba.
Výřezů a snímků časem přibývá. Zeptejte se, kolik místa projekt zabírá: Claude ukáže, co se dá smazat a vytvořit znovu,
a bez vás nesmaže nic.

## Soukromí
- **Kde data jsou.** Projekt je na vašem počítači. Claude ho ale při práci čte a to, co čte, se posílá ke zpracování
  společnosti Anthropic, i údaje o žijících příbuzných. V jiném programu (Codex, Antigravity) je dostane jeho provozovatel.
- **Žijící příbuzní.** Kdo může ještě žít, je na webu jen jménem a rokem narození, nezletilí jen křestním jménem. Příbuzný
  mimo přímou linii, u kterého neznáte rok narození a nemáte zapsané, že zemřel, se na webu neukáže. Hlídá to kontrola dat i samotná stavba webu.
- **Kdo web uvidí.** Web je za rodinnou otázkou a vyhledávače ho neindexují; bez nastavené otázky ho nástroj nenasadí. Je to
  ochrana proti náhodným návštěvníkům, ne trezor: kdo zná odpověď, vidí všechno, co na web dáte.
- **Kniha a záloha.** Kniha je soukromý dárek a na web nepatří. Zálohujete-li projekt na GitHub, použijte **soukromý**
  repozitář.

## Bezpečnost
Skill je text (návod pro Clauda) a skripty v Pythonu a JavaScriptu. Všechno si můžete před instalací prohlédnout tady.
- **Žádný automaticky spouštěný kód.** Plugin nemá hooky ani MCP servery. Skripty spouští Claude, když je potřebuje,
  a Claude Code se vás na ně zeptá. Výjimkou je volitelný **hlídač sítě** (`tools/hlidac_site.py`, hook
  v `.claude/settings.json` projektu): Claude se na něj zeptá při zakládání projektu. Zamítne příkaz nebo čtení
  stránky, které by šly na web archivu mimo brzdu; sám nic nestahuje ani neposílá. Pro Antigravity a Codex se do projektu
  zapíše vždy (`.agents/hooks.json`, `.codex/hooks.json`), spustí ho až váš souhlas v programu.
- **Brzda proti zablokování archivem.** Nástroje mají společný limit pro každý web (`tools/slusne.py`) a po varování
  archivu se zastaví. Projekt má zakázané přímé `curl` a `wget`, stahuje se jen přes brzdu.
- **Kam skripty sahají:** do složky projektu. Mimo ni jen dočasné soubory systému (i mezipaměť dlaždic reliéfu),
  stav brzdy, zapsané souhlasy s podmínkami databází a mezipaměť stažených snímků v `~/.cache` (na Windows v `%LOCALAPPDATA%`),
  společná paměť far a knih v `~/.rodokmen_pamet` (bez jmen lidí, jen ve vašem počítači), npm při instalaci webu
  a přihlášení nástroje pro nasazení. Mimo projekt nic nemažou ani nepřepisují, kromě nejstarších snímků ve vlastní
  mezipaměti nad limitem.
- **Doporučení:** nechte v Claude Code zapnuté schvalování příkazů, aspoň dokud si nezvyknete, co Claude dělá.
  Skilly a pluginy instalujte jen od lidí, kterým věříte.

<details>
<summary><b>Na které servery skripty chodí</b></summary>

- archivní portály, které to nezakazují (ARON, Porta fontium, v MZA jen hledání knih), židovské matriky (`zayt.org`), indexy (Geneteka, PM Genealogie),
  noviny (ANNO, Kramerius), slovenské hřbitovy (cintoriny.sk, pohrebiska.sk, pohrebiskasr.sk), Encyklopedie dějin města Brna a OpenStreetMap (Nominatim, souřadnice obcí);
- databáze obětí 2. světové války: `holocaust.cz` (až když odsouhlasíte její podmínky) a `raumdernamen.mauthausen-memorial.org`;
- mapové služby: CENIA `gis.cenia.cz` (staré mapy), ČÚZK `ags.cuzk.gov.cz` (letecké snímky), AWS
  `s3.amazonaws.com` (reliéf), Overpass `overpass-api.de` a `overpass.kumi.systems` (řeky a města do knihy);
- komunitní Mapa matrik a index matrik (`ondrnovy.github.io`, `pe-pan.github.io`), odtud se jen čte. Přečtené zápisy odejdou
  přes sběrnou schránku (`mapa-matrik-schranka.schranka.workers.dev`) nebo váš GitHub, jen když jste
  [sdílení](#komunitní-sdílení-volitelné) povolili;
- `api.github.com` (je nová verze skillu?), při instalaci webu registr npm;
- Cloudflare (a `cloudflare-dns.com` pro kontrolu adresy) nebo Netlify, jen když web sami zveřejníte. Příspěvky
  z Doplnit leží v úložišti vašeho účtu na Cloudflare.

Při hledání tam jde jen to, co se hledá: jméno, obec nebo rok. Jinam skripty nic neposílají, ani vaše data, ani poznámky.

</details>

## Omezení
- **Je to pomůcka, ne genealog.** AI se plete: špatně přečte jméno nebo splete dva Jany ze stejné vsi. Proto je
  u každého údaje zdroj a sporná místa rozhodujete vy. Kdo potřebuje rodokmen, na který se dá spolehnout, ať se obrátí
  na [Českou](https://www.genealogie.cz) nebo [Moravskou](https://www.mghs.cz) genealogickou a heraldickou společnost.
- Schránka Doplnit a odkaz pro rodinu fungují jen na Cloudflare. Netlify, běžný hosting a vlastní server zvládnou web
  s rodinnou otázkou.
- Staré mapy jsou jen pro Česko (CENIA); u obcí mimo Česko kniha otevře rod bez mapy.
- Na macOS Chrome v sandboxu Claude Code nenastartuje; krok s PDF knihy se pak spouští mimo sandbox
  (`reference/kniha.md`).

## Komunitní sdílení (volitelné)
Spousta lidí čte tytéž matriky. Claude se proto před otevřením knihy podívá do dvou otevřených projektů:
[Mapa matrik](https://github.com/ondrnovy/mapa-matrik) (kde v knize začíná který rok nebo ves, bez jmen) a
[index matrik](https://github.com/pe-pan/matriky-index) (zápisy, které už někdo přečetl). Ušetří to hledání, kredity
i servery archivů. Po prvním kole se vás **jednou** zeptá, jestli může na oplátku sdílet, co sám přečetl:
orientační body a přepisy zápisů starších 100 let (narození) a 75 let (sňatky, úmrtí), s odkazem na snímek. Výřezy,
fotky, údaje od rodiny ani závěry rodokmenu se nesdílí. Účet nepotřebujete (posílá se přes sběrnou schránku Mapy
matrik, máte-li GitHub, tak i pod vaším účtem); když řeknete ne, už se neptá. Podrobnosti: [skills/rodokmen/reference/sdileni.md](skills/rodokmen/reference/sdileni.md).

## Původ
Po předcích vychází ze skillu [**Rodokmen** od Jindřicha Šaršona](https://github.com/sarsonj/rodokmen-skill) (licence MIT). On
vymyslel postup, nástroje pro archivy a první verzi webu; bez jeho práce by tahle verze nevznikla. Výzkumné postupy
a základ tištěné knihy pocházejí z forku [rodokmen v2](https://github.com/borisbosiak/rodokmen-skill) (borisbosiak, MIT).
Kdo co napsal, je v [NOTICE](NOTICE).

Tahle verze vyrostla na jednom velkém rodokmenu (230 předků, 92 sezení). Přidala web postavený kolem lidí, příběhů a míst,
knihu, přísnější pravidla pro doložení předka, větší šetrnost k archivům a další prameny. Srovnání obou skillů, přehled
pramenů, dat a nástrojů a to, co jde převzít samostatně, je v [docs/co-je-jinak.md](docs/co-je-jinak.md).

## Co je v repozitáři
| Cesta | Co tam je |
|---|---|
| `skills/rodokmen/SKILL.md` | hlavní návod pro Clauda: fáze práce, pravidla kvality, šetrnost k archivům |
| `skills/rodokmen/reference/` | podrobné návody: čtení matrik, archivy, metodika, data, rodina, velký projekt, příběhy, web, kniha, soukromí |
| `skills/rodokmen/tools/` | nástroje v Pythonu: archivy přes brzdu, výřezy, zápis a kontrola dat, mapa mezer a co hledat dál, export webu, GEDCOM, kniha |
| `skills/rodokmen/template/web/` | rodinný web (Astro), brána, nasazení; `RUNBOOK.md` pro Clauda |
| `skills/rodokmen/template/ukazka/` | vymyšlená rodina Novákových, na které jde všechno hned vyzkoušet |
| `ukazka-web/` | skript a [postup](ukazka-web/README.md), kterými vznikla [živá ukázka](https://predci.lunashirley.work) |
| `docs/` | [co je jinak](docs/co-je-jinak.md) než v původním skillu, [nastavení](docs/nastaveni.md), obrázky |
| `tests/` | testy nástrojů, exportu, webu a knihy |

Váš rodokmen žije ve vlastní složce projektu (`data/`, `vyrezy/`, `web/`, `kniha/`), ne v tomto repozitáři.

## Zpětná vazba
Tohle je hobby projekt a rozvíjím ho ve volném čase. Na issues a PR odpovídám, když se k nim dostanu, někdy i za pár
týdnů. Kdo chce cokoli převzít do svého forku, klidně (MIT), jen prosím s uvedením zdroje.

Chyby a nápady k této verzi: [issues tohoto repozitáře](https://github.com/lunashirley/rodokmen-matrika/issues).
Issues jsou veřejné, nepište do nich údaje o žijících lidech. Únik soukromých dat hlaste
soukromě podle [SECURITY.md](SECURITY.md), jak přispět, je v [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence
[MIT](LICENSE): smíte skill volně používat, upravovat a šířit dál, jen zachovejte uvedení autorů.
