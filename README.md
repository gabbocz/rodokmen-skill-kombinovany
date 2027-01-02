# Rodokmen – zkombinovaný skill

Skill pro Claude Code, který spojuje několik verzí skillu Rodokmen do jedné. Základem je **Po předcích 2.0.7** od Luny Shirley.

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
Vy znáte rodinu, Claude čte matriky. Skill pro Claude Code.</p>

<h3 align="center"><a href="https://predci.lunashirley.work">Prohlédněte si živou ukázku: rodinný web Novákových</a></h3>

<p align="center">
  <a href="https://github.com/lunashirley/rodokmen-matrika/releases/latest"><img src="docs/odznaky/verze.svg" alt="Nejnovější verze"></a>
  <a href="LICENSE"><img src="docs/odznaky/licence.svg" alt="Licence MIT"></a>
  <img src="docs/odznaky/skill.svg" alt="Skill pro Claude Code">
  <a href="#jak-začít"><img src="docs/odznaky/agenti.svg" alt="Antigravity a Codex: zatím nevyzkoušeno"></a>
</p>

<p align="center">
  <a href="#jak-začít"><b>Jak začít</b></a> ·
  <a href="#nové-ve-verzi-20">Verze 2.0</a> ·
  <a href="#web-pro-rodinu">Web</a> ·
  <a href="#každý-údaj-vede-k-zápisu-v-matrice">Důkazy</a> ·
  <a href="#kniha-k-tisku">Kniha</a> ·
  <a href="#předci-z-čech-moravy-a-slezska">Česko</a> ·
  <a href="#předci-ze-slovenska">Slovensko</a> ·
  <a href="#soukromí">Soukromí</a> ·
  <a href="CHANGELOG.md">Změny</a> ·
  <a href="#in-english">In English</a>
</p>

<p align="center">
  <a href="https://predci.lunashirley.work"><img src="docs/matrika/banner.jpg" width="880" alt="Vějíř předků na rodinném webu, stránka osoby na telefonu a otevřená tištěná kniha na kapitole rodu Novákových"></a>
</p>

Vyprávíte Claudovi, co o rodině víte. On prochází digitalizované archivy, čte kurent, latinu i maďarské zápisy ze
Slovenska a ke každému předkovi uloží výřez původního zápisu s přepisem a překladem. Z toho pak postaví web, kterým si
rodina může procházet, a knihu, kterou vytisknete třeba babičce. Genealogii ani programování umět nemusíte.

*Na snímcích a videích je vymyšlená rodina Novákových. [Jejich web](https://predci.lunashirley.work) si můžete projít bez
přihlášení a bez instalace.*

Děkuji Jindřichu Šaršonovi za jeho skill [Rodokmen](https://github.com/sarsonj/rodokmen-skill), na kterém jsem začala stavět
toto repo. Od té doby tu vznikl celý nový web a víc než polovina nástrojů. Se Slovenskem pomohl
[Boris](https://github.com/borisbosiak/rodokmen-skill). [Kdo co vytvořil](#původ)

## Jak z jedné věty vznikne rodokmen
Petr ví o pradědečkovi jedinou věc: byl to kovář v Holicích. Film ukazuje, jak se od ní Claude zápis po zápisu dostane
až k Jakubovi, narozenému kolem roku 1665. Trvá minutu a půl a jde pustit i bez zvuku.

https://github.com/user-attachments/assets/aaebf605-2590-426d-904b-10a19cc0f214

<sub>Mluví AI klon mého hlasu, hudba a zvuky jsou z ElevenLabs. Zápisy i rodina jsou vymyšlené.</sub>

## Nové ve verzi 2.0

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/matrika/still-strom.webp">
    <source type="image/avif" srcset="docs/matrika/film-strom.avif">
    <img src="docs/matrika/film-strom.webp" width="880" alt="Video: rodokmen na jedné ploše se táhne od Petra k pradědečkům Novákovým a dál do minulosti, potom se v něm na otázku, kdo byl kovář, rozsvítí devět lidí a pohled se vrátí k Petrovi">
  </picture>
</p>

Web je teď hlavně o lidech a vedle vějíře a seznamu je tu nově celý strom.

- **Celý rodokmen na jedné ploše.** Táhnete, přibližujete a předci k vám přicházejí generaci po generaci. Koho má
  Claude hledat, [určíte vy](#koho-má-claude-hledat): jen předky, i jejich sourozence, nebo i děti sourozenců.
- **Ukaž mi.** Kdo byl kovář, na co se u vás umíralo, kdo se dožil osmdesáti? Ti lidé se rozsvítí a vedle stojí, kdo z nich je
  z otcovy strany a kdo z matčiny.
- **[Stránka předka](#život-v-několika-větách)** vypráví život ve větách a k nim ukáže zápisy z matriky, ze kterých to víme.
- **[Domy](#mapa-a-domy)**, o kterých něco víte, mají vlastní příběh: kdo je koupil, kdo se v nich narodil a co se s nimi stalo.
- **Příčiny úmrtí.** Claude vyloží staré slovo z matriky, řekne, jak jisté to je, a na přání připraví přehled pro lékaře,
  který zůstane jen ve vašem počítači.
- **Všechno drží pohromadě.** Celý web vypadá a ovládá se všude stejně a stránky na sebe navazují: od člověka se dostanete
  k jeho zápisu, domu, příběhu i místu ve stromu.
- **[Příkazy](#příkazy).** Nemusíte vymýšlet, co Claudovi napsat: `/rodokmen hledej`, `/rodokmen přidej` nebo `/rodokmen kniha`.
- **Hned první večer.** Stačí rodiče, prarodiče a jedna vzpomínka a web dává smysl i bez jediné matriky.

Skill už máte? Claude vám aktualizaci sám nabídne. Vaše data, úpravy i staré odkazy zůstanou. [Všechny změny](CHANGELOG.md)

## Web pro rodinu

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/matrika/still-web.webp">
    <source type="image/avif" srcset="docs/matrika/film-web.avif">
    <img src="docs/matrika/film-web.webp" width="880" alt="Video: návštěvník si vybere, že je Petr, ve vějíři předků si nechá ukázat kováře, otevře stránku pradědečka Jana Nováka s kouskem křestního zápisu a nakonec najde Dvořákovy, i když do hledání napíše dvrak">
  </picture>
</p>

Každý si nejdřív vybere, kdo je, a web mu pak píše „tvůj pradědeček“. Úvodní stránka ho každý den seznámí s jedním z jeho
předků, a když se vrátí za týden, řekne mu, co přibylo. Všechno je česky, slovensky a anglicky.

U lidí, které ještě někdo pamatuje, se web sám zeptá na vzpomínku. Tlačítkem **Doplnit** ji příbuzní pošlou, stejně jako
opravu, nový záznam nebo fotku. Claude vám každý návrh ukáže a zapracuje ho, až když řeknete ano.

### Život v několika větách

<p align="center">
  <a href="https://predci.lunashirley.work/osoba/jan-novak-1890/"><img src="docs/matrika/predek.webp" width="880" alt="Celá stránka předka ve dvou sloupcích: Jan Novák s portrétem a vzpomínkami rodiny, výuční list, lístek z fronty a účet z kovárny, narození, vojna, svatba, sčítání lidu a úmrtí s kusem zápisu a příčinou smrti, rodina, co ještě nevíme a kde se o něm píše"></a>
</p>

Kde se narodil, koho si vzal a čím se živil. Když k události máte zápis, stojí hned pod větou a jméno je v něm orámované.
Stránku má i prababička, po které zůstal jediný zápis.

### U nás v rodině

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/matrika/still-unas.webp">
    <source type="image/avif" srcset="docs/matrika/film-unas.avif">
    <img src="docs/matrika/film-unas.webp" width="880" alt="Video: stránka U nás v rodině postupně ukazuje, jak se dětem říkalo, odkud jsou příjmení, čím se rodina živila a z jaké dálky přišly nevěsty">
  </picture>
</p>

Jak se dětem říkalo, odkud jsou vaše příjmení, čím se rodina živila a jak daleko se chodilo pro nevěstu. Web to spočítá
z vašich vlastních zápisů a s každým novým předkem to přepočítá sám. Kliknete na kohokoli a uvidíte, kdo to byl.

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
    <img src="docs/matrika/film-dum.webp" width="880" alt="Video: stránka domu č. 112 v Holicích vypráví rok po roce, kdo se v něm narodil a co se s ním stalo, a posuvník přejíždí mezi mapou z 19. století a dnešním leteckým snímkem">
  </picture>
</p>

Z obce se dostanete do domu a rok po roce uvidíte, co se v něm dělo. Čáru posunete mezi mapou z 19. století a dnešním leteckým
snímkem. Když o domě něco chybí, Claude ví, kde se ptát dál: v pozemkové knize, ve sčítání lidu nebo v kronice.

### Příběhy

<table>
  <tr><th>Příběhy rodů</th><th>V čase</th></tr>
  <tr>
    <td width="50%" valign="top"><a href="https://predci.lunashirley.work/pribehy/"><img src="docs/matrika/pribehy.webp" alt="Celá stránka Příběhy: osm příběhů rodů se starými mapami a Jak se žilo"></a></td>
    <td width="50%" valign="top"><a href="https://predci.lunashirley.work/pribehy/doby/"><img src="docs/matrika/vcase.webp" alt="Celá stránka V čase: životy předků pod sebou a nad nimi doby, kterými prošli"></a></td>
  </tr>
</table>

Ze zápisů a z vyprávění rodiny Claude napíše příběhy rodů a vy je schválíte. U kapitol se samy objeví fotky a zápisy lidí,
o kterých se v nich píše, a vzpomínku si rodina může pustit i jako nahrávku. V čase vidíte, kdo žil ve stejnou dobu a co se zrovna dělo.

### Na telefonu

<p align="center">
  <img src="docs/matrika/mobil.webp" width="32%" alt="Stránka pradědečka Jana Nováka na telefonu, nahoře jeho portrét">
  <img src="docs/matrika/mobil-strom.webp" width="32%" alt="Rodokmen na telefonu: vějíř předků a pod ním rodiče a prarodiče">
  <img src="docs/matrika/mobil-mapa.webp" width="32%" alt="Mapa obcí na telefonu">
</p>

Odkaz od vás příbuzní nejspíš otevřou na telefonu. Zápisy, rodokmen i mapa se proto přizpůsobí malé obrazovce a hlavní části
webu jsou v liště dole, na dosah palce.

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

### Koho má Claude hledat
| Příkaz | Koho hledá |
|---|---|
| `/rodokmen hledej 1` | jen předky, tak se začíná |
| `/rodokmen hledej 2` | i jejich sourozence |
| `/rodokmen hledej 3` | i děti sourozenců, tedy bratrance a sestřenice vašich předků |

Každý další stupeň je mnohem víc práce. Claude proto předem řekne, kolika rodin a ročníků se to týká, a můžete začít třeba
jen babiččinou stranou. Rozsah si zapamatuje a bez vás ho nezmění.

Co najde index, je jen stopa, dokud si Claude zápis sám nepřečte. Indexy také nejsou úplné: někde pomůžou hodně, jinde vůbec,
a pak přijdou na řadu knihy.

## Kniha k tisku

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/matrika/still-kniha.webp">
    <source type="image/avif" srcset="docs/matrika/film-kniha.avif">
    <img src="docs/matrika/film-kniha.webp" width="880" alt="Video: listování vázanou knihou Odkud pocházíme: plátěné desky se zlatou ražbou, předsádka se starou mapou, rodiče, prarodiče, rodokmen, kapitola rodu a životy předků vedle sebe">
  </picture>
</p>

Dárek, který v rodině zůstane: šitá kniha v plátěných deskách se zlatou ražbou. Začíná rodiči, prarodiči a rodokmenem. Každý
rod má svou kapitolu, kterou otevírá stará mapa jeho obce, a v ní příběh, vzpomínky rodiny a proti nim zápis z matriky. Dál se dozvíte,
čím se vaši předkové živili, co se u vás opakuje a jak dlouho kdo žil. Konec patří čtenáři: místo na jeho vlastní příběh,
fotky a tři otázky pro rodinu. Skládají se z dat, takže sedí na konkrétní lidi:

> *V srpnu 1968 přijela vojska Varšavské smlouvy. Babička Anna Šimková tehdy měla 38 let. Kde byla 21. srpna
> a co si z toho dne pamatovala?*

Pro každého čtenáře může být kniha jiná, třeba pro vás a pro vašeho otce. Před tiskem Claude vypíše, co v ní chybí, například
které fotky. Sestaví se u vás v počítači a nikam se nenahrává. Vznikne PDF ke čtení a složka pro knihaře: vnitřek se spadávkou,
předsádky, ražba na desky a text poptávky. Šitou knihu od jednoho kusu dělá třeba [Medium Rare](https://www.mediumrare.cz)
v Olomouci nebo [Svět tisku](https://www.svet-tisku.cz/knihy) v Praze, levnou kroužkovou vazbu
[Expresta](https://www.expresta.cz/krouzkova-vazba-kovova). Poptávku s vámi Claude projde a bez vašeho souhlasu nic neodešle.

## Staré fotky

| Před | Po |
|---|---|
| ![Matka se synem na poškrábané ferotypii z 19. století](docs/matrika/foto-pred.webp) | ![Stejná fotografie po obnově: většina škrábanců zmizela, pihy, knoflíky i vzor šálu zůstaly](docs/matrika/foto-po.webp) |

Řeknete „obnov tu fotku“ a Claude ji srovná, zbaví prachu a škrábanců a oživí vybledlý tón. Bez generativní AI, takže
nikomu nepřikreslí tvář, kterou neměl. Škrábanec pozná podle toho, že nemá hnědý nádech staré fotky, a doplní ho
z nejbližšího okolí. Očí a úst se čištění nedotkne, proto škrábanec u matčina oka zůstal. Výsledek nejdřív uvidíte vedle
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

S Claudem můžete mluvit slovensky a slovensky umí i web pro rodinu a tištěná kniha.

## Jak začít
Potřebujete počítač s Windows nebo macOS, Claude Code a placené předplatné Claude ([podrobnosti](#co-budete-potřebovat)).

1. V Claude Code zadejte postupně tyto dva příkazy, pak ho zavřete a znovu spusťte:
   ```
   /plugin marketplace add gabbocz/rodokmen-skill-kombinovany
   /plugin install rodokmen@rodokmen-kombinovany
   ```
2. Napište `/rodokmen ukázka`. Claude založí rodinu Novákových a pustí její web, takže za pár minut uvidíte, kam to
   vede.
3. Se svou rodinou začnete příkazem `/rodokmen nový`.

### Příkazy
| Napište | Co se stane |
|---|---|
| `/rodokmen` | Claude řekne, kde jste skončili a co navrhuje dál |
| `/rodokmen nový` | založí rodokmen a začne se vás ptát na rodinu |
| `/rodokmen hledej` | hledá dál tam, kde to nejvíc pomůže. Přidat můžete [rozsah](#koho-má-claude-hledat) nebo koho: `hledej 2`, `hledej Novákovi` |
| `/rodokmen přidej` | zařadí fotky, vzpomínky a dokumenty, které přiložíte |
| `/rodokmen otázky` | připraví otázky pro babičku nebo jiného příbuzného |
| `/rodokmen web` | obnoví rodinný web a ukáže ho u vás v počítači |
| `/rodokmen kniha` | sestaví [knihu k tisku](#kniha-k-tisku) |
| `/rodokmen zkontroluj` | projde, co je v rodokmenu nejisté nebo si odporuje |
| `/rodokmen zveřejni` | nasadí web za rodinnou otázku |

Všechno jde říct i obyčejnou větou, třeba „mám od mámy nové fotky“.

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

**Aktuální verze: 2.0.7 (1. 1. 2027).** Opravy z původního skillu jsou převzaté po verzi 0.12.5 včetně. Změny
po verzích jsou v [CHANGELOG.md](CHANGELOG.md).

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

## Co budete potřebovat
- **Claude Code** (aplikace pro Mac a Windows nebo příkazová řádka) a placené předplatné Claude. Práce na rodokmenu
  spotřebuje velkou část limitu: tarif Pro nejspíš stačí jen na vyzkoušení, na celý rodokmen počítejte aspoň s nejnižším tarifem Max.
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
[index matrik](https://github.com/pe-pan/matriky-index) (zápisy, které už někdo přečetl). Ušetří to hledání, váš limit
i servery archivů. Po prvním kole se vás **jednou** zeptá, jestli může na oplátku sdílet, co sám přečetl:
orientační body a přepisy zápisů starších 100 let (narození) a 75 let (sňatky, úmrtí), s odkazem na snímek. Výřezy,
fotky, údaje od rodiny ani závěry rodokmenu se nesdílí. Účet nepotřebujete (posílá se přes sběrnou schránku Mapy
matrik, máte-li GitHub, tak i pod vaším účtem); když řeknete ne, už se neptá. Podrobnosti: [skills/rodokmen/reference/sdileni.md](skills/rodokmen/reference/sdileni.md).

## Původ
Po předcích je dnes samostatný projekt. Web je napsaný znovu kolem lidí, příběhů a míst a s ním tu vznikl celý strom, stránky
domů, U nás v rodině, příčiny úmrtí, Co hledat dál, obnova fotek a přísnější pravidla pro to, kdy je předek doložený.

Stojí na práci dalších lidí a bez nich by nevznikl:
- **[Jindřich Šaršon](https://github.com/sarsonj)** napsal původní skill [Rodokmen](https://github.com/sarsonj/rodokmen-skill). Od něj je postup od rozhovoru po
  web, první nástroje pro archivy a jejich brzda a formát dat.
- **[Boris](https://github.com/borisbosiak)** a jeho [rodokmen v2](https://github.com/borisbosiak/rodokmen-skill): metoda pro
  stěhující se slovenské rodiny, slovenská jména a prameny, výzkumné postupy a základ tištěné knihy.
- **Další přispěvatele** a převzaté části vyjmenovává [NOTICE](NOTICE).

Všechno je pod licencí MIT. Podrobné srovnání s původním skillem a to, co jde převzít samostatně, je
v [docs/co-je-jinak.md](docs/co-je-jinak.md).

<details>
<summary><b>Co je v repozitáři</b></summary>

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

</details>

## Zpětná vazba
Tohle je hobby projekt a rozvíjím ho ve volném čase. Na issues a PR odpovídám, když se k nim dostanu, někdy i za pár
týdnů. Kdo chce cokoli převzít do svého forku, klidně (MIT), jen prosím s uvedením zdroje.

Chyby a nápady k této verzi: [issues tohoto repozitáře](https://github.com/lunashirley/rodokmen-matrika/issues).
Issues jsou veřejné, nepište do nich údaje o žijících lidech. Únik soukromých dat hlaste
soukromě podle [SECURITY.md](SECURITY.md), jak přispět, je v [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence
[MIT](LICENSE): smíte skill volně používat, upravovat a šířit dál, jen zachovejte uvedení autorů.

## In English
[Live demo](https://predci.lunashirley.work/en/). A Claude Code skill that builds a family tree from Czech and Slovak parish registers and turns it into a private
family website and a printed family book. Ask where to look next and it finds the one uncertain link that carries the most ancestors,
then the record that would settle it. It speaks Czech (and Slovak in conversation) and knows the archives of both countries,
including Hungarian-language records from before 1918. Setup for Google Antigravity
and OpenAI Codex is included but not yet tested in either app. It began with
[Jindřich Šaršon's Rodokmen](https://github.com/sarsonj/rodokmen-skill) and has since grown its own website, most of its tools and,
with help from [Boris](https://github.com/borisbosiak/rodokmen-skill), Slovak research (MIT).
