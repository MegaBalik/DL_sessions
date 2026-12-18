# Lektorský zápisník · produktová specifikace

Výchozí stav k 18. 12. 2026 podle revize `265010b`. Dokument popisuje chování aplikace pro lektora. Provozní postupy jsou v [hlavním návodu](../../README.md).

[Historie rozhodnutí](rozhodnuti.md) · [Otevřené otázky](otazky.md) · [Přehled změn](zmeny.md)

## Komu a k čemu aplikace slouží

Samostatný lektor si před hodinou připomene cíle a poslední úkol studenta. Po hodině zapíše průběh, cenu a další kroky. Při kontrole financí zjistí, kolik práce odvedl, kolik peněz přijal a co zbývá uhradit. Rozhraní je české, částky jsou v Kč.

Lektor spravuje vlastní účet. Student je evidovaná osoba bez vlastního přístupu. Faktury vznikají mimo aplikaci. Import Excelu, opakování lekcí, kalendář, studentský portál, připomínky a integrace fakturace jsou [náměty k rozhodnutí](otazky.md).

## Funkční požadavky

Čísla požadavků zůstávají stejná i při přesunu kapitol. U každého požadavku poslední sloupec popisuje ověřitelný výsledek.

| ID | Co lektor potřebuje | Jak poznáme správné chování |
| --- | --- | --- |
| F01 | Registrovat se, přihlásit, upravit profil a změnit heslo | Nový účet začíná bez studentů a lekcí. Opakované neúspěšné přihlášení narazí na omezení. Cizí záznam nelze zobrazit, upravit ani exportovat ani při znalosti jeho ID. |
| F02 | Najít studenta a připravit výuku | Karta obsahuje jméno, kontakty, jazyk, úroveň, cíle, požadavky, motivaci, zaměření, poznámky, nápady a odkazy na materiály a tabuli. Studenty lze vyhledat. Archivace zachová historii. |
| F03 | Zapsat lekci konkrétního studenta | Lekce má číslo v rámci studenta, datum, délku 5–480 minut, stav, cenu, obsah, úkol a návaznost. Změna obvyklé ceny na kartě studenta nepřepíše cenu uložené lekce. |
| F04 | Rozlišit plánovanou, odučenou a zrušenou výuku | Pouze odučená lekce se započítá do hodnoty výuky a lze k ní přiřadit úhradu. Lekce lze vyhledávat a filtrovat. |
| F05 | Evidovat další službu | Lektor zvolí vlastní kategorii, popis, datum a cenu. Může doplnit zákazníka, studenta a poznámku. Službu bez studenta lze uhradit platbou bez studenta s uvedeným plátcem. |
| F06 | Zapsat přijatou platbu nebo zálohu | Částka je alespoň 0,01 Kč, datum nejpozději dnes. Lze zvolit převod, hotovost, kartu či jiný způsob. Opakované odeslání stejného požadavku na platbu ani rychlou úhradu nevytvoří druhou platbu. |
| F07 | Rozdělit platbu a opravit omyl | Jedna platba může pokrýt více položek a naopak. Opakování téhož požadavku na přiřazení částku nezdvojí. Zrušení přiřazení uvolní kredit. Storno vyřadí platbu z příjmů a zachová ji v historii. |
| F08 | Zaznamenat externí fakturaci | Lekce i služba mají příznak fakturace a referenci dokladu. Hromadné označení vlastních lekcí nemění úhrady. |
| F09 | Vyhodnotit období a nedoplatky | Měsíční a roční přehledy oddělují hodnotu práce od plateb. Graf pokrývá šest měsíců. Dluhy zahrnují i starší období. Více úhrad nezvyšuje cenu práce. |
| F10 | Odnést si data | Roční přehled lze stáhnout v CSV. Export účtu je ZIP s pěti CSV v UTF-8 s BOM a oddělovačem středník. ID propojují záznamy. Text připomínající vzorec se při exportu ošetří. |
| F11 | Bezpečně opravovat záznamy | Starší verzi upravovaného záznamu server odmítne. Lekci či službu lze po potvrzení trvale smazat až po odstranění přiřazení plateb. |
| F12 | Pokračovat při výpadku připojení | V otevřeném formuláři s podporou konceptů lze dál psát. Nová stránka zobrazí offline informaci. Po návratu online lektor koncept výslovně obnoví a uloží. |

## Jak se počítají peníze

- **Hodnota práce v období** je součet cen odučených lekcí podle data lekce a cen služeb podle data služby. Ceny jsou nezáporné.
- **Přijaté peníze v období** jsou součtem nestornovaných plateb podle data přijetí včetně záloh.
- **Zbývá uhradit** je cena konkrétní splatné položky po odečtení přiřazených úhrad. **Volný kredit** je nepřiřazená část platné platby. Samotné přijetí zálohy dluh konkrétní lekce nesníží.
- Každé přiřazení spojuje jednu platbu s právě jednou lekcí nebo službou stejného účtu a stejného studenta, případně obě strany bez studenta. Částka musí být kladná, s nejvýše dvěma desetinnými místy, do výše kreditu i nedoplatku.
- U položky s úhradou nelze snížit cenu pod uhrazenou částku ani změnit studenta. Chybnou částku nebo datum platby lektor opraví stornem a novým záznamem.

### Kontrolní příklad přes hranici roku

Lektor v prosinci přijme 1 000 Kč. V lednu odučí dvě lekce po 600 Kč a přiřadí jim 600 a 400 Kč. Žádné jiné záznamy nemá.

| Stav | Prosincové příjmy | Lednová práce | Lednové příjmy | Celkový dluh | Volný kredit |
| --- | ---: | ---: | ---: | ---: | ---: |
| Po přiřazení | 1 000 | 1 200 | 0 | 200 | 0 |
| Po odebrání přiřazení 400 Kč | 1 000 | 1 200 | 0 | 600 | 400 |
| Po následném stornu celé platby | 0 | 1 200 | 0 | 1 200 | 0 |

## Soukromí, zařízení a ověření

Soukromé stránky, platby a exporty se v service workeru neukládají. Koncepty v IndexedDB jsou oddělené podle účtu a URL. Po potvrzeném odhlášení se koncepty účtu odstraní. Nedostupnost úložiště musí rozhraní oznámit. Zápisy chrání CSRF, souběžné finanční operace používají transakce a zámky PostgreSQL.

| Oblast | Kde ověřit |
| --- | --- |
| F01–F05, F11 | [Datový model](../../studio/models.py), [formuláře](../../studio/forms.py), [obsluha stránek](../../studio/views.py) a [testy](../../studio/tests.py) |
| F06–F10 | [Pravidla plateb](../../studio/services.py), [přehledy a exporty](../../studio/views.py), [testy](../../studio/tests.py) a příklad výše |
| F12 a vzhled | Podle [návodu k ověření](../../README.md#ověření) zkontrolovat šířky 320, 390, 768 a 1440 px. Ručně ověřit výpadek sítě, obnovu textu, odhlášení a přepnutí účtu. Viz [vizuální manuál](../brand/manual.html). |

## Jak dokumentaci měnit

1. Nejasnost zapiš pod novým číslem Q do [otázek](otazky.md). Uveď dopad a co je nutné zjistit. Drobné opravy bez volby řešení tento krok nepotřebují.
2. U významné volby zapiš do [rozhodnutí](rozhodnuti.md) důvod, důsledky a zdroj. Otázku uzavři odkazem na rozhodnutí. Schválený záměr může čekat na realizaci.
3. S implementací uprav příslušné F, příklad a testy. Do [změn](zmeny.md) přidej dopad na uživatele a odkaz na rozhodnutí nebo PR. Nasazení eviduj zvlášť v [záznamech vydání](../../deploy/releases/).
4. Při revizi porovnej specifikaci s implementací. Rozpor zapiš jako otázku, dokud není jasné, zda opravit aplikaci, nebo dokumentaci. Čísla vyřazených položek znovu nepoužívej.
