# Historie rozhodnutí

[Specifikace](README.md) · [Otázky](otazky.md) · [Změny](zmeny.md)

D01–D06 jsou zpětný zápis z 18. 12. 2026. První dostupná revize `aa280a0` z 13. 12. už tato pravidla obsahuje. Původní datum schválení ani autora z ní nelze určit. Uvádíme doložené chování a jeho praktické důsledky.

| ID a stav | Rozhodnutí | Důvod a důsledek | Doklad |
| --- | --- | --- | --- |
| D01 · platí | Každý lektor má samostatnou evidenci. Registrace nevytváří studenty podle počtu listů šablony. | Prázdná šablona neobsahuje skutečné studenty. Nový účet začíná bez ukázkových záznamů. F01–F02 | [Podklady](../source/README.md), [test registrace](../../studio/tests.py) |
| D02 · platí | Oddělit hodnotu práce, příjem peněz a fakturaci. Udržet cenu na konkrétní lekci. | Záloha může přijít v jiném roce než výuka. Nový ceník nesmí přepsat starší výsledky. F03, F08–F09 | [Pravidla evidence](../../README.md#pravidla-evidence), [model](../../studio/models.py) |
| D03 · platí | Platby propojovat s položkami přes jednotlivá přiřazení. Chybnou platbu stornovat. | Umožňuje zálohy i dílčí úhrady. Chybné rozdělení lze opravit bez zrušení příjmu. F06–F07 | [Operace s platbami](../../studio/services.py) |
| D04 · platí | Offline uchovat místní koncept a vyžádat ruční odeslání. | Rozepsaný text lze obnovit bez automatického přepsání novějšího záznamu. Soukromé stránky nejsou dostupné z cache. F11–F12 | [Pravidla evidence](../../README.md#pravidla-evidence) |
| D05 · platí | Pro vzhled používat podklady ze současného webu Digitálních lektorů. | Původní grafické zadání je zastaralé. Excel zůstává funkčním podkladem. Velikosti ovládacích prvků se přizpůsobují aplikaci. | [Manuál](../brand/README.md), [vydání](../../deploy/releases/2026-12-13.md) |
| D06 · platí | Pro souběžný provoz používat PostgreSQL. | Při přiřazování úhrad jsou potřeba řádkové zámky. Lokální běh na SQLite souběh spolehlivě neověří. F07 | [Provoz](../../README.md#produkční-provoz), [transakce](../../studio/services.py) |

## D07 · Pořadí lekcí a volitelný čas

Schváleno Radimem 18. 12. 2026 v diskusi o datovém modelu (komentář `6e1539cc-9294-4dda-bbe2-532362e61c3b`). Týká se F03–F04. Zatím neimplementováno.

Pořadové číslo odvodíme z chronologického pořadí odučených lekcí daného studenta podle data a volitelného času začátku. Dosavadní číslování podle pořadí zápisu při zpětném doplnění lekce neodpovídá průběhu výuky. U starších záznamů může čas zůstat prázdný. Q03 se nadále týká plánování v kalendáři.

Ověření proběhne doplněním lekce mezi dvě dříve zapsané hodiny. Pořadí se přepočítá, identifikátory a vazby na úhrady zůstanou stejné.

## D08

**Rozsah zápisníku.** Radim rozhodl 18. 12. 2026 v komentářích k [přehledu otázek](otazky.md).

- Q04 a Q06 jsou uzavřené. Studentská verze ani portál nebudou. Fakturaci včetně evidence dokladů, specializovaného exportu a integrací vynecháme. Lektor zapisuje přijaté platby ručně. Obecný export dat zůstává.
- V cílové verzi toto rozhodnutí nahrazuje část D02 o fakturaci. Oddělení hodnoty práce a přijatých peněz i cena na konkrétní lekci zůstávají. F08 popisuje dosavadní chování. Tímto rozhodnutím se stávající data nemění.
- Q03 a Q05 se vrátí na pořad při návrhu integrace kalendáře. U Q07 je schváleno zálohování na jiný server, ověření obnovy zbývá před nasazením.

## D09

**Každá zapsaná lekce je odučená.** Radim schválil 18. 12. 2026 při uzavření [Q08](otazky.md#uzavřené-otázky). Čeká na implementaci. Týká se F03–F05, F07 a F09.

Zápisník eviduje uskutečněnou výuku. Plánování patří do kalendáře. Rušíme stav lekce v datech i rozhraní včetně filtrování podle stavu. Při zrušení bez poplatku se nic nezapisuje. Případný poplatek určí lektor a zapíše jako ostatní službu. Úhradu přiřadí běžným způsobem. Tím se výuka i výdělek dají vykázat bez zvláštních pravidel pro procenta storna.

Před odstraněním pole stavu při migraci oddělit plánované a zrušené záznamy a zachovat je pro kontrolu. Nesmějí se automaticky změnit na výuku, službu ani dluh. Porovnat počty, minuty výuky, částky a vazby úhrad před převodem a po něm. Viz [kontrolní příklad](README.md#storno-lekce).

## Další záznam

Použij další číslo D a krátký název. Uveď datum, stav (navrženo / schváleno / platí / nahrazeno / zamítnuto), kdo rozhodl a odkaz na zdroj. Doplň související Q a F, zvažované možnosti, důvod volby, dopady na stávající data a způsob ověření. Neznámé údaje označ jako nedoložené.

Při změně směru zachovej původní zápis, označ ho jako nahrazený a propoj oba záznamy oběma směry.
