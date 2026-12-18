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

## Další záznam

Použij další číslo D a krátký název. Uveď datum, stav (navrženo / schváleno / platí / nahrazeno / zamítnuto), kdo rozhodl a odkaz na zdroj. Doplň související Q a F, zvažované možnosti, důvod volby, dopady na stávající data a způsob ověření. Neznámé údaje označ jako nedoložené.

Při změně směru zachovej původní zápis, označ ho jako nahrazený a propoj oba záznamy oběma směry.
