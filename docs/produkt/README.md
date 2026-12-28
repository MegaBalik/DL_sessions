# Zápisník lektora · produktová specifikace

> [Vydání v1.0.0-rc.1 a návod](../../zapisnik/README.md) · [D29](rozhodnuti.md#d29). Následující odkazy na studio/ a popisy původní databáze dokumentují výchozí stav. Pro Vlaštovku 1.1 platí [nové modely](../../zapisnik/book/models.py), [pravidla plateb](../../zapisnik/book/ledger.py) a [testy](../../zapisnik/book/tests.py).

**Stav k 18. 12. 2026** · 18 aktivních popsaných workflow, jeden otevřený import (W26). Export W24 je odložený. Specifikace popisuje cílovou verzi. Běžící aplikaci dokumentuje [hlavní návod](../../README.md). [Revize návrhu](revize.md) shrnuje rozdíly, kontrolní příklady a dosud nerozhodnuté detaily.

[Mapa obrazovek](mapa.md) · [Datový model](datovy-model.md) · [Workflow lektora](workflow.md) · [Historie rozhodnutí](rozhodnuti.md) · [Otevřené otázky](otazky.md) · [Přehled změn](zmeny.md)

## Komu a k čemu aplikace slouží

Samostatný lektor si před hodinou připomene cíle a poslední úkol studenta. Po hodině zapíše průběh, cenu a další kroky. Při kontrole financí zjistí, kolik práce odvedl, kolik peněz přijal a co zbývá uhradit. Rozhraní je české, částky jsou v Kč.

Lektor spravuje vlastní účet. Student je evidovaná osoba bez vlastního přístupu. Podle [D08](rozhodnuti.md#d08) studentská verze nevznikne a fakturace včetně F08 z cílové verze odpadá. Kalendář a notifikace se budou řešit v samostatném modulu.

## Registrace a účet lektora

Registrace je veřejná. Pro cílovou verzi se předběžně počítá s PWA. Podle [W25](workflow.md#w25) stačí e-mail, heslo a zopakování hesla. E-mail slouží k přihlášení. Po registraci se bez průvodce otevře prázdný seznam studentů s přivítáním, ilustrací a tlačítkem **Přidat prvního studenta**. Po založení prvního studenta přivítání zmizí.

Vpravo nahoře otevře lektor přes ikonu účtu nebo vlastní fotku nabídku [Můj účet](workflow.md#w27). Může upravit nepovinné jméno a příjmení, nahrát, vyměnit nebo odebrat profilovou fotku a samostatně změnit heslo. Bez fotky se zobrazí výchozí ikona. Fotka je součástí soukromého účtu lektora.

Výchozí cena lekce je 600 Kč a délka 60 minut. Změny předvoleb se promítnou do formuláře pro nové studenty. Nastavení stávajících studentů a uložené lekce zůstanou beze změny. V nabídce účtu lze také přidávat a přejmenovávat vlastní kategorie služeb, odhlásit se a po potvrzení zrušit účet.

### Přístup a ochrana účtu

- Registrace zahrnuje ověření e-mailové adresy. Přihlášení nabízí **Zapomenuté heslo** s obnovou přes e-mail.
- Každé heslové pole má vlastní tlačítko s ikonou oka, včetně opakování hesla, změny, obnovy a opětovného ověření. Výchozí stav je skrytý. Tlačítko **Zobrazit heslo** / **Skrýt heslo** ovládané i klávesnicí mění jen viditelnost daného pole a neodesílá formulář.
- Přihlašovací e-mail je v první verzi pouze ke čtení. Obnova zapomenutého hesla používá ověřenou adresu.

### Zrušení účtu

Podle [D28](rozhodnuti.md#d28) má zrušení účtu šest kroků.

1. Lektor dole v nabídce **Můj účet** zvolí **Zrušit účet**.
2. Aplikace zobrazí důsledky včetně počtu studentů, lekcí a plateb. Upozorní na odstranění služeb, přiřazení, nastavení, fotografie a dalších dat účtu.
3. Lektor znovu zadá své aktuální heslo. Pole má vlastní přepínač viditelnosti.
4. Po ověření hesla aplikace odešle jednorázový kód na ověřenou adresu lektora.
5. Lektor zadá kód. Aplikace ověří jeho platnost pro tento účet a tento požadavek.
6. Lektor výslovně potvrdí **Nenávratně smazat účet a všechna data**.

Až do posledního potvrzení lze postup ukončit beze změny dat. Chybný, vypršelý ani použitý kód neopravňuje ke smazání. Po dokončení se zruší přístup a aktivní relace, odstraní se účet i související živá data bez sedmidenní ochranné lhůty. Provozní pravidla pro zálohy řeší [Q07](otazky.md#před-nasazením).

## Úvodní stránka

Po přihlášení se otevře seznam studentů. Výchozí seznam obsahuje aktivní studenty. Lektor může vyhledat jméno a zobrazit neaktivní studenty. Výběrem jména přejde lektor přímo na Kartu studenta. Úvodní stránka nezobrazuje finanční údaje, statistiky ani KPI. Hlavní navigace má pořadí **Studenti → Služby → Přehledy**. Služby zobrazují chronologický seznam včetně zaplacených služeb a akci **Přidat službu**. Z přehledu Nezaplaceno lze otevřít detail služby přímo.

## Přehledy

Jedna obrazovka pro [W20–W23](workflow.md#přehledy) má tři záložky v pořadí **Měsíc → Rok → Nezaplaceno**.

1. **Měsíc** se otevře na aktuálním měsíci. Šipkami lze přecházet mezi měsíci. Společný souhrn ukáže počet lekcí, odučený čas, výdělek za lekce a ostatní služby, celkový výdělek a zvlášť skutečně přijaté platby. Rozpis podle studentů je při otevření sbalený. Po rozbalení ukáže jméno, počet lekcí a výdělek za výuku. Ostatní služby se člení podle kategorií.
2. **Rok** zobrazí roční počet lekcí a odučený čas. Tabulka pro všech 12 měsíců uvádí počet lekcí, celkový výdělek a přijaté platby včetně součtů za rok. Jediný sloupcový graf ukazuje výdělky po měsících. Kliknutím na měsíc se otevře jeho měsíční přehled. Šipky mění rok.
3. **Nezaplaceno** zahrnuje všechna období bez ohledu na měsíc nebo rok v ostatních záložkách. U každého studenta ukáže počet neuhrazených lekcí a zbývající částku. Upozorní na nepřiřazené platby bez automatického započtení. Jméno otevírá Finance studenta. Nedoplatky za ostatní služby jsou zvlášť s názvem služby, zákazníkem a zbývající částkou.

## Tři pohledy na studenta

Společné záhlaví obsahuje jméno, úroveň a záložky v pořadí **Karta → Finance → Profil**. Výběr studenta ze seznamu otevře Kartu. Z každého pohledu lze jedním kliknutím přejít na kterýkoli další u stejného studenta. Z přehledu dlužníků vede odkaz přímo na Finance daného studenta.

| Záložka | Obsah |
| --- | --- |
| Karta | Historie lekcí od nejnovější, jednotlivé zápisy pod sebou. Obsah, domácí úkol a návaznost jsou čitelné bez rozkliknutí. U lekce je cena, stav úhrady a možnost rychlé úhrady. Nahoře je akce **Zapsat lekci**. |
| Finance | Nezaplacené lekce, případně Ostatní služby, nakonec Historie plateb. Zde lektor zapisuje samostatné platby, přiřazuje je lekcím či službám, ruší přiřazení a opravuje platby. |
| Profil | Samostatně upravitelné sekce Osobní údaje, Nastavení výuky a Pedagogický profil. |

Příprava probíhá přímo na Kartě podle [W05](workflow.md#w05). Navigaci popisuje [D13](rozhodnuti.md#d13).

### Finance studenta

Podle [D30](rozhodnuti.md#d30) vede horní **Vytvořit novou platbu** na prázdný formulář. U konkrétní lekce nebo služby se stejnou akcí předvybere položka a její cena.

1. **Nezaplacené lekce** zobrazují datum a cenu. Rozbalením řádku se pod ním zobrazí tlačítko **Vytvořit novou platbu** nebo ručně vybrat vhodnou existující platbu.
2. **Ostatní služby** se zobrazí jen u studenta, který je využil. Platí stejná pravidla.
3. **Historie plateb** uvádí datum, částku a zadané doplňující údaje. Vpravo se podle stavu ukáže Nepřiřazeno, Zbývá přiřadit nebo nic. Rozpis platby ukazuje jednotlivé celé položky.

## Datový model

**Každá zapsaná lekce je odučená.** Student má vlastní historii výuky. Ostatní služby včetně storno poplatků se evidují zvlášť. Přijatou platbu lze rozdělit mezi více položek pomocí přiřazení úhrad.

[Cílový datový model](datovy-model.md) je součástí specifikace. Obsahuje diagram vztahů, pole a pravidla integrity. [Dnešní implementace](../../studio/models.py) zatím ukládá i stav lekce, pořadové číslo a údaje o fakturaci.

## Funkční požadavky

### Rychlá úhrada jedné lekce

Volba Zaplaceno při zápisu lekce pokryje celou cenu. Vhodné existující platby se nabízejí jednotlivě. Použití takové platby zachová její datum a nezvýší příjmy. Bez vhodné platby vznikne po potvrzení nová. U zpětného zápisu se datum nové platby dá upravit. Bezplatná lekce nezakládá příjem ani dluh. [W11](workflow.md#w11)

### Přehled požadavků

Čísla požadavků zůstávají stejná i při přesunu kapitol. U každého požadavku poslední sloupec popisuje ověřitelný výsledek.

| ID | Co lektor potřebuje | Jak poznáme správné chování |
| --- | --- | --- |
| F01 | Registrovat se, přihlásit a spravovat účet | Veřejná registrace podle [D25](rozhodnuti.md#d25) vytvoří prázdný účet. Jméno a fotka jsou volitelné. Přihlášení používá e-mail a heslo. Opakované neúspěšné přihlášení narazí na omezení. Cizí záznam ani fotka nejsou přístupné ani při znalosti ID či odkazu. |
| F02 | Založit, najít a upravit studenta | Podle [D11](rozhodnuti.md#d11) stačí zadat jméno. Cenu a délku lekce předvyplní nastavení lektora. Výuka se týká výhradně španělštiny. Studenty lze hledat během psaní bez ohledu na velikost písmen a diakritiku. Údaje se upravují po sekcích v Profilu podle [D12](rozhodnuti.md#d12). Pedagogický profil obsahuje jen Cíle a očekávání a Poznámky. Přepnutí aktivity zachová historii. |
| F03 | Zapsat lekci konkrétního studenta | Lekce má datum, volitelný čas začátku, délku 5–480 minut a cenu. Tři samostatná textová pole **Probírali jsme**, **Domácí úkol** a **Příště** mohou zůstat všechna prázdná. Zpětný zápis používá stejný formulář W07. Zadané datum určuje období výuky a spolu s časem pořadí lekce u studenta. Změna obvyklé ceny nepřepíše cenu uložené lekce. |
| F04 | Procházet historii výuky studenta | Na Kartě se lekce zobrazují od nejnovější, bez vyhledávání a filtrů. Každá lekce se počítá do výuky. Datum nesmí být v budoucnosti. Stav se neukládá. Při zrušení se lekce nezakládá. Případný poplatek řeší F05. |
| F05 | Evidovat ostatní službu včetně storna | Podle [W17](workflow.md#w17) lektor vybere kategorii a zadá cenu. Datum se předvyplní dneškem. Popis a zákazník jsou volitelné. Pole Zákazník přijme text nebo výběr studenta s vazbou na jeho Finance. Lektor může přidat vlastní kategorii a rovnou označit službu jako zaplacenou. |
| F06 | Zapsat přijatou platbu nebo zálohu | Částka je alespoň 0,01 Kč. Datum je předvyplněné dnešním dnem a nesmí být v budoucnosti. Poznámka i rozbalovací seznam způsobu úhrady jsou volitelné. Bez výběru zůstane způsob neuvedený i při rychlé úhradě. Opakované odeslání nevytvoří druhou platbu. |
| F07 | Rozdělit platbu a opravit omyl | U jednoho studenta může platba pokrýt více položek a každá z těchto položek patří do jediného rozpisu. Pro externí služby platí W19. Opakování téhož požadavku na přiřazení částku nezdvojí. Odebrání položky z rozpisu zachová výši příjmu. Podle [W16](workflow.md#w16) lze platbu přímo upravit nebo po potvrzení trvale smazat včetně jejích přiřazení. |
| F08 | Vyřazeno podle [D08](rozhodnuti.md#d08) | Dosavadní evidence fakturace odpadá. |
| F09 | Vyhodnotit období a nedoplatky | [Přehledy](#přehledy) oddělují hodnotu práce od plateb. Rozpis podle studentů je v měsíci zpočátku sbalený. Jediný graf zobrazuje výdělky za 12 měsíců vybraného roku. Nedoplatky zahrnují i starší období. Přiřazení platby nemění cenu práce. |
| F10 | Export dat odložen podle [D24](rozhodnuti.md#d24) | W24 je mimo aktuální rozsah. Viz [témata k pozdějšímu řešení](otazky.md#k-pozdějšímu-řešení). |
| F11 | Bezpečně opravovat záznamy | Starší verzi upravovaného záznamu server odmítne. Lekci či službu lze po potvrzení trvale smazat až po odstranění přiřazení plateb. |
| F12 | Pokračovat při výpadku připojení | V otevřeném formuláři s podporou konceptů lze dál psát. Nová stránka zobrazí offline informaci. Po návratu online lektor koncept výslovně obnoví a uloží. |

Ve [W12](workflow.md#w12) lektor vybírá celé položky. Výběr je zpočátku prázdný kromě přímého vstupu z rozbalené položky. K dispozici je **Vybrat vše** a průběžný součet. Součet výběru nemůže překročit výši platby. Platbu předem lze uložit bez výběru. U služeb bez vazby na studenta se zaznamená jedna platba přesně na cenu služby podle [W19](workflow.md#w19).

## Jak se počítají peníze

- **Hodnota práce v období** je součet cen odučených lekcí podle data lekce a cen služeb podle data služby. Ceny jsou nezáporné.
- **Přijaté peníze v období** jsou součtem evidovaných plateb podle data přijetí včetně záloh.
- **Nezaplaceno** zahrnuje položky s kladnou cenou bez vazby na platbu. Bez výslovného přiřazení se žádný dluh nesníží.
- Každá vazba zahrnuje celou cenu položky. U položky v rozpisu nelze měnit cenu ani studenta. Celkovou částku platby a její rozpis lze upravit současně.

### Storno lekce

Podle [D09](rozhodnuti.md#d09) zrušení bez poplatku nevyžaduje zápis. Při poplatku 300 Kč lektor ručně přidá ostatní službu „Storno“ za 300 Kč. Počet lekcí a odučené minuty se nezmění. Hodnota služeb vzroste o 300 Kč a do úhrady zbývá zaplatit 300 Kč. Po přijetí a přiřazení platby 300 Kč je nedoplatek nulový.

### Kontrolní příklad přes hranici roku

Lektor v prosinci přijme 1 000 Kč. V lednu odučí dvě lekce po 600 Kč a přiřadí platbu první lekci. Žádné jiné záznamy nemá.

| Stav | Prosincové příjmy | Lednová práce | Lednové příjmy | Celkový dluh | Zbývá přiřadit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Po přiřazení | 1 000 | 1 200 | 0 | 600 | 400 |
| Po odebrání lekce z rozpisu | 1 000 | 1 200 | 0 | 1 200 | 1 000 |
| Po následném smazání celé platby | 0 | 1 200 | 0 | 1 200 | 0 |

## Soukromí, zařízení a ověření

Soukromé stránky a platby se v service workeru neukládají. Koncepty v IndexedDB jsou oddělené podle účtu a URL. Po potvrzeném odhlášení se koncepty účtu odstraní. Nedostupnost úložiště musí rozhraní oznámit. Zápisy chrání CSRF, souběžné finanční operace používají transakce a zámky PostgreSQL.

| Oblast | Kde ověřit |
| --- | --- |
| F01–F05, F11 | [Datový model](../../studio/models.py), [formuláře](../../zapisnik/book/forms.py), [obsluha stránek](../../zapisnik/book/views.py) a [testy](../../zapisnik/book/tests.py) |
| F06, F07, F09 | [Pravidla plateb](../../zapisnik/book/ledger.py), [přehledy](../../zapisnik/book/views.py), [testy](../../zapisnik/book/tests.py) a příklad výše |
| F12 a vzhled | Podle [návodu k ověření](../../README.md#ověření) zkontrolovat šířky 320, 390, 768 a 1440 px. Ručně ověřit výpadek sítě, obnovu textu, odhlášení a přepnutí účtu. Viz [vizuální manuál](../brand/manual.html). |

## Jak dokumentaci měnit

1. Nejasnost zapiš pod novým číslem Q do [otázek](otazky.md). Uveď dopad a co je nutné zjistit. Drobné opravy bez volby řešení tento krok nepotřebují.
2. U významné volby zapiš do [rozhodnutí](rozhodnuti.md) důvod, důsledky a zdroj. Otázku uzavři odkazem na rozhodnutí. Schválený záměr může čekat na realizaci.
3. S implementací uprav příslušné F, příklad a testy. Do [změn](zmeny.md) přidej dopad na uživatele a odkaz na rozhodnutí nebo PR. Nasazení eviduj zvlášť v [záznamech vydání](../../deploy/releases/).
4. Při revizi porovnej specifikaci s implementací. Schválené změny čekající na implementaci sleduj v revizi. Nevyřešenou volbu zapiš jako otázku. Čísla vyřazených položek znovu nepoužívej.
