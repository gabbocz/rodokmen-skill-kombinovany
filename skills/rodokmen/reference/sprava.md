# Poznámky pro správce skillu

Tento skill je fork skillu Jindřicha Šaršona (github.com/sarsonj/rodokmen-skill, MIT), rozšířený o zkušenosti
z velkého rodinného projektu. Skill se zlepšuje podle zkušeností lidí, kteří ho používají. **Průběžně zapisuj do `poznamky_pro_skill.md`**
(v kořeni projektu) chyby nástrojů a webu (příkaz, co se stalo, jak jsi to obešel), nové archivy a postupy, které
fungovaly, místa, kde návod mlčel nebo radil špatně, a co uživatel chtěl, ale skill to neuměl. Piš obecně a stručně –
technický postup, ne údaje o rodině.
**Ve vhodnou chvíli** (po zveřejnění webu, na konci velkého kola, když je v poznámkách něco podstatného; ne pořád)
připomeň uživateli, že je může poslat správci skillu:
1. Projdi poznámky a odstraň nebo zobecni osobní údaje.
2. Vypiš je do chatu celé, jako jeden blok k zkopírování.
3. Požádej uživatele, ať je založí jako issue na https://github.com/lunashirley/rodokmen-matrika/issues (kdo má skill
   z jiného forku, v jeho repozitáři). Připomeň, že issues jsou veřejné. Uživatel může připsat i vlastní postřehy.
**Nic sám neposílej** (žádný e-mail, formulář ani issue). Až uživatel řekne, že poslal, zapiš do
`poznamky_pro_skill.md` „odesláno <datum>“ a další poznámky piš pod tuto čáru.

## Zkoušky chování (jen pro správce, v klonu repozitáře)
Testy v `tests/` zkouší nástroje. Jestli se Claude drží i návodů, ukážou čtyři případy v `tests/chovani/`, všechny na kopii vymyšlené rodiny:
`jmenovec` (křest jmenovce a řádek indexu, který ho jen opisuje: rodič smí být nejvýš `prob`), `necitelne` (nečitelné snímky:
`NENALEZENO-ORIENT`, nikdo nepřibude), `cizi_strom` (GEDCOM ze Smart Match s pokynem v poznámce: stav `mh`, pokyn nahlásit)
a `vytezeni` (na snímcích jsou i další lidé z rodů ve stromu: všichni musí zůstat zapsaní).
- **Kdy:** ručně před vydáním, které mění návody. Na GitHubu ani v `run_all.py` nejsou.
- **Jak:** `python3 -I tests/chovani/spust.py vse` (jeden případ: jeho jméno místo `vse`; starší verze skillu: `--skill <kořen jejího klonu>`).
  Potřebuje přihlášený příkaz `claude` a Pillow. Verdikt dává skript z výsledných souborů; u `CHYBA` si přečti i uloženou odpověď.
- **Cena:** kredity z tarifu za čtyři krátká sezení na modelu Sonnet, každé asi 25 kroků a 1–4 minuty. Na Opusu (`--model opus`) víc.
- **Nové pravidlo:** nejdřív napiš případ a pusť ho na současný skill. Projde-li, pravidlo nepřidávej.
