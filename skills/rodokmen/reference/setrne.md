# Šetrně k archivům: prohlížeč, odmítnutí, čtení uživatelem

Čti před první cestou do archivu v sezení. Základní pravidla a brzda `tools/slusne.py`: SKILL.md → Šetrně k archivům.

## V prohlížeči
- **V prohlížeči brzda neplatí, hlídáš se sám:** mezi načtením dvou stránek nebo snímků archivu (i přiblížení, které
  stáhne nové dlaždice) aspoň **10 s**; má-li archiv v `portaly.md` delší tempo, platí to. Čekej **výslovným krokem**,
  ne odhadem: v Claude in Chrome dej do každé dávky `browser_batch` jako první krok `computer` `wait` 10 s (před
  `navigate` nebo kliknutím, které otevře další stránku), v Playwrightu před takovým krokem `browser_wait_for`
  s `time: 10`. Stránka s náhledy (miniatury celé knihy) je tolik požadavků, kolik má miniatur – otevírej ji jen
  výjimečně. Na jednom archivu jen jeden prohlížeč, žádní pomocníci v prohlížeči, žádné souběžné dotazy
  (`Promise.all`) ani smyčky přes celé svazky.
  Postupná smyčka `fetch` jen pro snímky, které opravdu čteš, a jen tam, kde ji `portaly.md` u archivu uvádí.
- **Odmítnutí v prohlížeči:** 403, 429, 503, „Příliš mnoho požadavků“, „Pardon Our Interruption“, odpověď s `incidentId`,
  opakované odhlašování nebo „obrázek“, který je ve skutečnosti HTML (`file <snímek>`; hodně stejně malých souborů, třeba
  po 6 kB, jsou blokační stránky). Když se snímek nenačte, podívej se do síťových požadavků; odmítnutí
  přijde i jen u stylů a ikon, zatímco stránka vypadá v pořádku. Přišlo-li
  hned za ověřením, které uživatel právě prošel, otevři stránku jednou znovu. Jinak, nebo když to nepomůže, ho zapiš brzdě
  (`python3 -I tools/slusne.py zastav <web> "HTTP 403 v prohlížeči"`, zastaví na 30 minut i skripty a pomocníky), řekni
  to uživateli a dělej jinou práci.
- **Jeden klidný pokus navíc, pak konec pro ten den.** Až stopka vyprší, zkus jednu stránku. Po druhém odmítnutí, nebo
  po varování s počítadlem („varování 1 z 5“), zapiš `zastav <web> "…" --den` a ten den na archivu skonči. Uvádí-li archiv nebo `portaly.md` delší pauzu, platí ta.
  CAPTCHU řeší vždy uživatel; jinou síť ani VPN nezkoušej.

## Když čte uživatel
- **Když čte uživatel,** je to stejně dobrá cesta. Dej mu kartu: odkaz na knihu, číslo snímku, co hledat (jméno, rok,
  dům), jak přiblížit a kam obrázek vložit (chat nebo `pracovni/`). Zápis vyfotí nebo uloží snímek obrazovky, ty ho
  přečteš a zapíšeš jako jindy (`vyrez.py`). Na víc cílů mu připrav **seznam ke čtení**: cíle napiš do `pracovni/<kolo>/cile.json`,
  `ke_cteni.py` z nich udělá stránku s odkazy a čísly snímků a `--doslo` ukáže, co už uložil. Nabídni ho sám, když se
  nahromadí stránky v archivu, kam nesmíš nebo tě nepustil.

## Výpadky a mezipaměť
- **Výpadky** (večer a v noci, údržba, prošlý certifikát): nástroj hlásí „neodpovídá“ a brzda po 3 neúspěšných
  spojeních za sebou web zastaví. Přepni na jiný archiv nebo práci.
- **Mezipaměť obrázků:** co se stáhne přes brzdu, uloží se a příště se vezme z disku (`tools/cache.py`, společná pro
  všechny projekty; `cache.py stav` ukáže úsporu). Snímky eBadatelny ukládej z prohlížeče (`portaly.md`).
  Nejvýš 5 GB; jiný limit nebo složku zapiš se souhlasem do `~/.claude/settings.json` (ne do projektu):
  `"env": {"RODOKMEN_SNIMKY_GB": "<GB>", "RODOKMEN_SNIMKY": "<složka>"}`, ostatní obsah zachovej, pak restart.
