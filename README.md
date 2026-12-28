# Zápisník lektora · v1.0.0-rc.1

[Vlaštovka 1.1 na testovacím serveru](https://sessions.rb-now.cz/) · [Instalace a testování](zapisnik/README.md) · [Vizuální podklady](Podklady/README.md)

Aktuální aplikace je ve složce [zapisnik](zapisnik/). Ve Windows ji po instalaci závislostí spustíte přes `.\zapisnik\start.ps1`. Otevřete [localhost na portu 8011](http://127.0.0.1:8011/). Používá vlastní databázi, migrace a ukázkový účet.

[Produktová specifikace](docs/produkt/README.md) · [Rozhodnutí](docs/produkt/rozhodnuti.md) · [Otevřené otázky](docs/produkt/otazky.md) · [Změny](docs/produkt/zmeny.md)

## Archiv původní aplikace

Následující postupy, kořenový manage.py, Docker a konfigurace v deploy/ patří k původní aplikaci. Při nasazení nové verze použijte [návod Zápisníku](zapisnik/README.md#kód-a-provoz).

Česká PWA pro samostatné lektory. Vychází z evidence v `docs/source` a používá současné webové logo, paletu, Nunito Sans a Open Sans. Každý účet má vlastní studenty, lekce, služby, platby a historii změn.

Aktuální grafické podklady a pracovní manuál podle současného webu Digitálních lektorů jsou v [`docs/brand/`](docs/brand/README.md), viz [vizuální manuál](docs/brand/manual.html). Vzhled aplikace byl podle nich sjednocen 13. 12. 2026: slovní logo, písma, paleta, tlačítka a ilustrace. Ikona PWA používá originální sekundární značku z patičky webu na bílém čtvercovém podkladu. Velikosti textu a ovládacích prvků jsou přizpůsobené aplikaci. Funkční workflow zůstává stejné; verze cache statických souborů byla zvýšena kvůli novým podkladům.

## Nasazená instance

Aktuální vydání a aktualizace produkčních demo dat: [záznam nasazení 13. 12. 2026](deploy/releases/2026-12-13.md). Níže jsou také historické informace o prvním nasazení.

Veřejná adresa: **https://sessions.rb-now.cz**, nasazeno 12. 11. 2026. Nový účet lze vytvořit přes registraci a začíná s prázdnou evidencí. Produkce používá vlastní databázi; místní účty ani SQLite se nepřenášejí. Následně byl na přání uživatele vytvořen samostatný ukázkový účet `demo` popsaný níže.

Na existujícím serveru `81.2.242.104` aplikace běží pod samostatným systémovým účtem `sessions`: Python 3.12, Gunicorn, PostgreSQL 16 a Nginx. Přesné instalované balíčky jsou v `deploy/requirements-linux.lock`. Pro tuto instanci se používá systemd, nikoli Docker; konfigurace jsou v `deploy/`.

- Vydání: `/srv/sessions/releases/20261112-01`, aktivní symlink `/srv/sessions/current`.
- Služba: `sessions.service`, Unix socket `/run/sessions/gunicorn.sock` přístupný Nginxu.
- Nastavení: `/etc/sessions/sessions.env`, čitelné pouze rootem; systemd je načítá při spuštění služby. Klíč vznikl přímo na serveru.
- Databáze a role: `sessions`, lokální Unix socket s autentizací podle systémového uživatele. Role nemá oprávnění superuživatele ani vytváření databází.
- HTTPS: samostatný certifikát Let's Encrypt, automatická obnova přes existující `certbot.timer` a reload Nginxu přes hook `sessions-reload`. Zkušební obnova certifikátu byla ověřena.
- Zálohy: `sessions-backup.timer` denně ve 03:20 Europe/Prague s náhodným odkladem do 10 minut. Soubory jsou v `/var/backups/sessions`, přístupné pouze rootovi, uchovávají se 30 dní. Obnova do oddělené databáze byla ověřena porovnáním celého schématu i dat. Tyto denní zálohy jsou na stejném serveru; pravidelné kopírování mimo server zatím není nastavené.

Při nasazení prošlo 34 testů s PostgreSQL, veřejný prohlížečový průchod registrací, studentem, lekcí, platbou, exportem a offline konceptem, kontrola 7 obrazovek ve 4 šířkách a kontrola instalovatelnosti PWA v Chromu. Dočasný účet vytvořený ověřením byl následně odstraněn.

Provozní příkazy na serveru (root):

```sh
systemctl status sessions --no-pager
journalctl -u sessions -n 100 --no-pager
systemctl start sessions-backup.service
systemctl list-timers sessions-backup.timer certbot.timer
```

Před aktualizací vytvořte zálohu a nové vydání v samostatné složce, nainstalujte závislosti, načtěte prostředí z `/etc/sessions/sessions.env` a spusťte migrace, `collectstatic` a kontroly pod uživatelem `sessions`. Teprve poté přepněte symlink `current` a restartujte službu. Návrat symlinku vrací kód; při nekompatibilní změně schématu vyžaduje návrat také odpovídající obnovu databáze. Nikdy nenahrávejte lokální SQLite nebo `.env` do produkce.

## Lokální spuštění ve Windows

### Ukázkový účet na veřejné instanci

Účet `demo` obsahuje výhradně smyšlená data připravená k 12. 11. 2026: 9 studentů (8 aktivních a 1 archivovaný), 112 odučených, 16 plánovaných a 3 zrušené lekce, 52 plateb a 8 dalších služeb. Historie pokrývá šest měsíců; zahrnuje souhrnné platby, více plateb za jednu lekci, částečnou úhradu, nedoplatky, dvě zálohy a stornovanou platbu. Kontakty používají doménu example.com a karty výslovně označují data za smyšlená. Přihlašovací heslo bylo předáno v chatu a není součástí zdrojového kódu.

Data vytvořil `scripts/seed_demo_online.py` přes běžnou registraci a formuláře aplikace s ověřením CSRF. Skript vytváří nový oddělený účet; nepřidává data do existujících účtů a nepotřebuje SSH. Průběh a náhodné heslo ukládá do ignorovaného `tmp/demo-online/state.json`. Opakované spuštění se stejným stavem přeskočí hotové operace. Pokud byl přerušen zápis s nejasným výsledkem, skript vyžaduje kontrolu konkrétní operace před pokračováním. Stavový soubor nemažte během plnění a nezveřejňujte ho.

### Vývojové prostředí

Vyžaduje Python 3.12 nebo novější. Příkazy spouštějte v kořeni projektu.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py create_demo
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Otevřete http://127.0.0.1:8000. Lokální demo: **demo / HolaDemo2026!**. Demo obsahuje výhradně smyšlené údaje, má viditelné označení a lze je založit jen při `DJANGO_DEBUG=1`. Opětovné spuštění příkazu nemění existující účet ani heslo. Vlastní čistý účet vytvoříte přes registraci; demo nejdříve odhlaste.

Na tomto počítači je prostředí již připravené v `.venv`. Alternativně spusťte `start.ps1`. Vývojový server poslouchá pouze na loopbacku. SQLite je určena pro lokální vyzkoušení; pro souběžný provoz více uživatelů použijte PostgreSQL.

## Co první verze umí

- Registrace, přihlášení s omezením neúspěšných pokusů, změna hesla a vlastní profil.
- Karty studentů: cíle, motivace, požadavky, zaměření, odkazy, poznámky, nápady, sazba a délka lekce. Archivace zachovává historii.
- Odučené, plánované a zrušené lekce, obsah výuky, domácí úkol, navázání příště, datum, délka a pevná historická cena.
- Platby v CZK, částečné úhrady, jedna platba pro více položek, zálohy, zrušení přiřazení a storno platby. Zrušené platby zůstávají v historii, ale nevstupují do příjmů.
- Další služby s vlastními kategoriemi. Úhrady lze přiřadit i ke službám bez studenta.
- Měsíční i roční přehledy, posledních šest měsíců v grafu, roční export CSV, dluhy za všechna období, vyhledávání a filtrování, hromadné označení fakturace.
- Export celého účtu do ZIP s pěti CSV soubory v UTF-8 s BOM, se středníkovým oddělovačem. ID umožňují propojit studenty, lekce, platby a přiřazení.
- Responzivní rozhraní, manifest PWA, service worker, lokální font a HTMX. Koncepty formulářů se ukládají do IndexedDB odděleně podle účtu a URL. Obnovení vyžaduje kliknutí; odeslání na server je vždy výslovné.

## Pravidla evidence

Hodnota výuky se počítá podle data **odučené** lekce, hodnota dalších služeb podle data služby. Přijaté platby se počítají podle data úhrady, včetně dosud nevyčerpaných záloh. Fakturace je samostatný stav a reference externího dokladu. Aplikace není účetní ani fakturační systém.

Platbu lze přiřadit jen položce stejného účtu a stejného studenta. U služby bez studenta použijte platbu bez studenta a vyplňte plátce. Nelze přiřadit více, než zbývá na platbě nebo položce, ani platit plánovanou či zrušenou lekci. Cena již uhrazené položky nesmí klesnout pod úhrady. Operace používají databázové transakce a zámky; tyto zámky vyžadují PostgreSQL pro souběžný provoz. Opravu částky či data platby provedete stornem a novým záznamem.

Offline lze pokračovat v již otevřeném formuláři. Při pokusu otevřít novou stránku se zobrazí offline informace. Soukromé stránky, exporty a platby se v service workeru necachují. Po připojení obnovte případný koncept ve stejném formuláři a odešlete jej tlačítkem Uložit. Úpravy staré verze záznamu server odmítne, aby nepřepsaly novější data. Při odhlášení se po potvrzení odstraní místní koncepty daného účtu. Režim soukromého prohlížení nebo omezené úložiště může lokální ukládání vypnout; UI oznámí chybu.

## Ověření

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test studio
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
```

Testy zahrnují výpočty a časové zařazení plateb, částečné a vícenásobné úhrady, zálohy, storno, idempotenci založení plateb, izolaci účtů na čtení i zápis, CSRF, konflikt verzí, export a vykreslení obrazovek. Testy lze spustit proti PostgreSQL nastavením `DATABASE_URL`; testovací databáze vyžaduje oprávnění CREATE DATABASE.

Prohlížečové testy používají Playwright. Pro spuštění ve vlastní instalaci použijte `npm install`, `npx playwright install chromium` a s běžícím lokálním serverem a demo účtem `npm run test:ui`. Test vytvoří izolovaný účet se jménem `ui_test_<timestamp>` a smyšlené záznamy; jméno zapíše do `tmp/qa/result.json`. `TEST_INCLUDE_DEMO=0` vynechá úvodní kontrolu místního dema. `node scripts/check-preview.cjs` kontroluje existující účet, manifest PWA a rozložení při šířkách 320, 390, 768 a 1440 px; účet lze určit pomocí `TEST_USERNAME` a `TEST_PASSWORD`, výchozí je místní demo. Volitelné `TEST_BROWSER_PATH` určuje vlastní Chromium/Chrome a `TEST_BASE_URL` mění adresu serveru. Veřejné testy spouštějte pouze s oprávněním pro danou instanci a jejich přesně identifikovaný účet po ověření odstraňte. Snímky a výsledky jsou v ignorované složce `tmp/qa`.

## Produkční provoz

Konfigurace čte proměnné prostředí a volitelně místní `.env`; skutečné proměnné mají přednost. Viz `.env.example`. Nastavte `DJANGO_DEBUG=0`, náhodný `DJANGO_SECRET_KEY` alespoň 50 znaků, `DJANGO_ALLOWED_HOSTS`, HTTPS origin v `DJANGO_CSRF_TRUSTED_ORIGINS` a `DATABASE_URL` pro PostgreSQL. Bez bezpečného klíče se produkce nespustí.

`compose.yaml` připravuje Django s Gunicornem a PostgreSQL 17 s trvalým svazkem. Nastavte navíc `POSTGRES_PASSWORD` (pro tento jednoduchý URL formát používejte dlouhé náhodné alfanumerické heslo). Port webu je dostupný jen na `127.0.0.1:8000`; před něj patří HTTPS reverzní proxy, která přepisuje `X-Forwarded-Proto`. `DJANGO_TRUST_PROXY=1` používejte pouze za takovou proxy. Pro vzdálenou databázi doplňte požadované TLS parametry připojení podle hostingu.

```sh
docker compose up --build -d
docker compose exec web python manage.py check --deploy
docker compose exec web python manage.py createsuperuser
```

Pro další instance nastavte a ověřte denní zálohy PostgreSQL (např. plánovaný `pg_dump` mimo databázový svazek), obnovu zálohy a sběr chybových logů. Samotná Docker konfigurace nezřizuje doménu, HTTPS proxy ani zálohy. Stav nasazené instance je popsán výše; chybové logy zachytává systemd journal a Nginx, externí monitoring zatím není zapojený.

Admin umožňuje servisní prohlížení evidence, změny probíhají přes validační workflow aplikace. Samoobslužná obnova zapomenutého hesla e-mailem zatím není zapojená; lokálně lze použít `manage.py changepassword username`. Pro veřejný provoz doplňte e-mailové ověření/obnovu a monitoring registrací. Přihlášení má omezení 8 chybných pokusů na kombinaci IP a jména za 15 minut.

## Další etapa

Možné směry dalšího vývoje a jejich stav sledujeme v [otevřených otázkách](docs/produkt/otazky.md). Dodaný Excel je prázdná šablona; v první verzi se z něj nevytváří 30 prázdných studentů.

## Závislosti a podklady

Backend: Django 5.2 LTS, PostgreSQL/SQLite, WhiteNoise, Gunicorn (Linux), Waitress (Windows). Frontend: Django šablony, HTMX 2.0.8 a vlastní CSS/JavaScript. Přesné ověřené Python balíčky jsou v `requirements-lock.txt`. Aktuální logo, ikonu, písma a licence popisují [grafické podklady](docs/brand/README.md). HTMX používá licenci Zero-Clause BSD, viz `static/vendor/LICENSE.htmx.txt`.
