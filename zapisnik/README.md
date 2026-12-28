# Zápisník lektora · Vlaštovka 1.1

Česká aplikace pro individuální výuku španělštiny. Nový projekt je ve složce `zapisnik`. Má vlastní databázi, přihlašovací relace, zdroje, migrace a nastavení. Původní aplikace v nadřazené složce zůstává samostatná.

## Spuštění ve Windows

V kořeni projektu otevřete PowerShell. Při první instalaci vytvořte prostředí příkazem `py -3.12 -m venv .venv`.

```powershell
.\.venv\Scripts\python.exe -m pip install -r zapisnik/requirements.txt
.\zapisnik\start.ps1
```

Otevřete [Zápisník](http://127.0.0.1:8011/). Skript aplikuje migrace a založí lokální ukázku, pokud účet ještě neexistuje. Opakované spuštění zachová vaše změny. Přístup najdete v lokálním souboru `zapisnik/demo-access.txt`. Obsahuje náhodné heslo pro tento počítač. Soubor, databáze a místní e-maily jsou vyloučeny z Gitu.

Při prvním spuštění bez ukázky spusťte jen `manage.py migrate` a `manage.py runserver 127.0.0.1:8011` z této složky se stejným Pythonem. Bez konfigurace používá projekt vlastní SQLite `zapisnik.sqlite3`. V režimu vývoje jsou e-maily uložené v adresáři `mail/`. Pro ověření, obnovu hesla nebo zrušení účtu otevřete poslední zprávu. Na e-mailovou adresu nic neodchází.

## Co vyzkoušet

- **Jana Nováková** má dvě samostatné platby po 600 Kč. V Přehledech otevřete Nezaplaceno a vyberte Janu. Rozbalte nezaplacenou lekci, zvolte jednu z nabízených plateb a zkontrolujte rozpis. Nový příjem nevznikne. Odkaz vlevo nahoře vás vrátí do Nezaplaceno.
- **Adam Doležal** má lekce za 500 Kč, neuhrazené storno za 250 Kč a platbu 400 Kč. Nabídne se jen u storna. Po jeho zařazení do rozpisu zbývá z platby přiřadit 150 Kč.
- **Barbora Králová** má platbu 2 400 Kč s jednou přiřazenou lekcí. **Filip Malý** má nepřiřazenou platbu 400 Kč a lekci za 600 Kč. **Lucie Martínková** čeká na první zápis.
- **Zuzana Svobodová** je neaktivní, její dluh je stále v Přehledech.
- Ve Službách zkuste zadat jméno ručně a pak vybrat jméno z nabídky. Jen druhá možnost vytvoří vazbu na studenta.

## Rozpis platby

[Finance na počítači](nahledy/finance-desktop.png) · [Finance na mobilu](nahledy/finance.png) · [Rozpis na mobilu](nahledy/rozpis.png)

Jedna platba může být bez rozpisu nebo pokrýt několik celých položek stejného studenta. Lekce ani služba se nedělí mezi platby. Před změnou ceny zaplacené položky ji nejprve odeberte z rozpisu. U služby bez studenta je třeba odstranit příslušnou samostatnou platbu.

Migrace 0002 nejprve ověřuje, že původní přiřazení pokrývají celé položky. Pokud narazí na dílčí částku, zastaví se. Před přechodem starší databáze si pořiďte zálohu a s vlastníkem evidence vyřešte případné dílčí vazby v původní verzi. Částky ani data příjmů se automaticky nemění.

## Mobil a offline

Do šířky 680 px otevřete Studenty, Služby a Přehledy tlačítkem mezi logem a účtem. Nabídku zavřete opětovným stiskem, klepnutím mimo ni nebo klávesou Escape. Záložky studenta zůstávají přímo pod jménem. [Náhled telefonu](nahledy/mobil.png) Adresa 127.0.0.1 funguje na počítači, na kterém běží server. Pro otevření na samostatném telefonu potřebujete dostupnou testovací adresu s HTTPS. Po instalaci jako PWA aplikace dál vyžaduje připojení k serveru pro práci se záznamy. V otevřených formulářích studenta, lekce a služby se rozpracovaný koncept ukládá do IndexedDB pro konkrétní účet a URL. Po návratu online jej obnovte a uložte výslovně. Odhlášení odstraňuje místní koncepty. Platby se automaticky neodesílají.

## Kontrola

Z této složky použijte Python ve virtuálním prostředí.

```powershell
..\.venv\Scripts\python.exe manage.py check
..\.venv\Scripts\python.exe manage.py test book
..\.venv\Scripts\python.exe manage.py makemigrations --dry-run --check
node qa.cjs
```

Testy Django běží nad dočasnou databází. Pro prohlížečový test potřebujete běžící lokální server na portu 8011, čerstvá demo data s původními ID, Chrome a dostupný balíček Playwright pro Node. Test kontroluje šířky 320, 390, 768 a 1440 px, dostupnost obrázků, filtr studentů, kontextový návrat, rozpis a výběr plateb a offline stránku.

## Kód a provoz

[Zkušební nasazení v1.0.0-rc.1](https://sessions.rb-now.cz/) používá oddělenou databázi PostgreSQL. Před nasazením bylo ověřeno zálohování. Odesílání e-mailů dosud není nastavené. Před předáním ověřte přihlášení platným testovacím účtem, původní demo údaje při poslední kontrole nefungovaly.

- [Modely](book/models.py), [účet](book/accounts.py), [transakce a úhrady](book/ledger.py), [obrazovky](book/views.py), [testy](book/tests.py).
- [Vzhled](static/style.css) vychází z [Vlaštovky 1.1](../Podklady/Vlastovka.html). Kresby jsou z dodaných PNG. Fonty jsou místní, s [licencí OFL](static/fonts/OFL.txt).
- Rozhraní používá Django i18n, překladové značky v šablonách a JavaScriptCatalog. Pro další jazyk přidejte položku do LANGUAGES, připravte katalogy django a djangojs přes makemessages a compilemessages. Přeložte také statickou offline stránku. Záznamy a názvy uživatelských kategorií zůstávají v původním znění.
- V produkci nastavte vlastní prostředí pro tento projekt, DJANGO_DEBUG=0, nový DJANGO_SECRET_KEY, DJANGO_ALLOWED_HOSTS, samostatnou prázdnou PostgreSQL přes ZAPISNIK_DATABASE_URL, HTTPS, DEFAULT_FROM_EMAIL, EMAIL_HOST, EMAIL_PORT, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD a EMAIL_USE_TLS. Nepoužívejte původní databázi ani demo účet. Použijte migrace, collectstatic, check --deploy a WSGI config.wsgi:application s pracovním adresářem zapisnik. Před nasazením ověřte doručování zpráv, souběh na PostgreSQL, oddělené zálohy, obnovu a pravidla uchování dat zrušených účtů. HSTS preload vyžaduje samostatné rozhodnutí správce domény.
- Excel, export, společná tabule, kalendář, skupiny, fakturace a přístup studentů jsou mimo tuto verzi. [Produktová specifikace](../docs/produkt/README.md) obsahuje návaznosti scénářů.
