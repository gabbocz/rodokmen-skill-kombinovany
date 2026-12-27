# Veřejná ukázka webu
Běží na <https://predci.lunashirley.work>.

Rodinný web vymyšlených Novákových, bez přihlášení a otevřený vyhledávačům. Na každé stránce má nahoře pruh, že jde o ukázku,
a odkaz na tenhle repozitář. Rodinných webů se to netýká, ty zůstávají za přihlášením a mimo vyhledávače.

## Postavit
```
python -I -X utf8 ukazka-web/postav.py <prázdná složka> https://<adresa>
```
Potřebuje Python a Node jako skill sám. Hotový web je v `<složka>/web/dist` a otevře ho jakýkoli server na soubory
(`python -m http.server -d <složka>/web/dist`). Do složky, kde už něco je, skript nesáhne.

## Nasadit
Stačí hosting na soubory. Na Cloudflare (zdarma, do 20 000 souborů, ukázka jich má necelé čtyři tisíce):
```
npx wrangler deploy --config ukazka-web/wrangler.jsonc --assets <složka>/web/dist --domain <adresa>
```
Doména musí být ve stejném účtu Cloudflare. Po prvním nasazení přidejte `https://<adresa>/sitemap.xml` do Google Search Console.

## Kdy znovu
Po vydání skillu, které mění web nebo ukázkovou rodinu: postavit do nové složky a nasadit stejným příkazem.

## Co ukázka nemá
- Formulář Doplnit je vidět, ale nic neodesílá.
- Anglické stránky fungují, do vyhledávačů ale nejdou: příběhy ukázky jsou jen česky a slovensky.
