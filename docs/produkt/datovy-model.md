# Datový model zápisníku

[Specifikace](README.md) · [Rozhodnutí](rozhodnuti.md) · [Otevřené otázky](otazky.md)

Tento dokument popisuje cílový model základního zápisníku k 18. 12. 2026. Aktuální databázi popisují [modely Django](../../studio/models.py) a [migrace](../../studio/migrations/). Při změně návrhu uprav přímo text diagramu Mermaid a související pravidla v tomto souboru.

## Vztahy

Značka `||` znamená právě jeden záznam, `|o` žádný nebo jeden a `o{` žádný až libovolně mnoho.

```mermaid
erDiagram
    LEKTOR ||--o{ STUDENT : eviduje
    LEKTOR ||--o{ LEKCE : zapisuje
    LEKTOR ||--o{ KATEGORIE : spravuje
    LEKTOR ||--o{ SLUZBA : poskytuje
    LEKTOR ||--o{ PLATBA : prijima
    STUDENT |o--o{ SLUZBA : objednava
    STUDENT |o--o{ PLATBA : souvisi
    STUDENT ||--o{ LEKCE : absolvuje
    KATEGORIE ||--o{ SLUZBA : zarazuje
    PLATBA ||--o{ PRIRAZENI : pokryva
    LEKCE |o--o{ PRIRAZENI : ma
    SLUZBA |o--o{ PRIRAZENI : ma
```

**Každé přiřazení má právě jeden cíl.** Vyplněná je buď lekce, nebo služba. Kombinace obou i chybějící cíl jsou zakázané.

## Co se ukládá

Každý záznam má stálé ID. Student, lekce, kategorie, služba a platba mají vlastníka, čas vytvoření a změny a verzi pro kontrolu souběžných úprav. Přiřazení přebírá vlastníka z platby. Všechny propojené záznamy musí patřit témuž lektorovi.

| Záznam | Ukládané údaje | Pravidla |
| --- | --- | --- |
| Lektor | Uživatelský účet a profil | Jeden účet spravuje svou evidenci. Student nemá přihlašovací účet. |
| Student | Jméno, e-mail, telefon, jazyk, úroveň, obvyklá cena a délka lekce, cíl, požadavky, motivace, zaměření, poznámky, nápady, odkazy na materiály a tabuli, archivace | Jedna osoba, jeden jazyk. Archivace zachová historii. |
| Lekce | Student, datum, volitelný čas začátku, délka v minutách, cena, obsah, domácí úkol, návaznost | Proběhlá výuka, datum nejpozději dnes, délka 5–480 minut. Cena a délka patří konkrétní lekci. Úkol je text. |
| Kategorie | Název | Jedinečný v rámci účtu. |
| Ostatní služba | Kategorie, popis, datum, cena, volitelně zákazník, student a poznámky | Sem patří i případný storno poplatek. Bez poplatku se nic nezapisuje. |
| Platba | Datum přijetí, částka, způsob, student nebo popis plátce, poznámka, identifikátor požadavku, případný čas storna platby | Datum nejpozději dnes. Plátce může být odlišný od studenta. Opakování požadavku stejného lektora nevytvoří druhou platbu. |
| Přiřazení úhrady | Platba, cílová lekce nebo služba, částka, identifikátor požadavku, čas vytvoření | Opakování stejného požadavku u jedné platby nevytvoří další přiřazení. Zrušením se vazba odstraní. |

## Co se odvozuje

- **Pořadí lekce** se počítá pro studenta podle data a volitelného času. Zpětný zápis může změnit pořadí, ale zachová ID a úhrady. Pro shodný nebo chybějící čas doporučujeme při implementaci stabilní řazení podle ID v rámci stejného dne a času.
- **Počet lekcí a odučené minuty** vycházejí výhradně z lekcí. Žádná služba do nich nevstupuje. Stav lekce ani údaje o fakturaci se v cílovém modelu neukládají.
- **Uhrazeno** je součet přiřazení k položce. **Nedoplatek** je cena položky po odečtení úhrad. **Volný kredit** je částka platné platby po odečtení všech jejích přiřazení.

## Kontroly při zápisu

1. Částky se evidují v Kč s přesností na haléře. Cena může být nulová. Platba i přiřazení musí být kladné.
2. V základním zápisníku se student platby shoduje se studentem položky. Službu bez studenta lze spojit s platbou bez studenta. Lektor rozhoduje ručně, jména plátce a zákazníka se neporovnávají.
3. Z platby lze rozdělit nejvýše její celkovou částku. U každé položky smí součet úhrad dosáhnout nejvýše její ceny. Kontroly a zápis musí proběhnout v jedné transakci i při souběhu.
4. Před smazáním uhrazené položky je nutné zrušit její přiřazení. Storno chybně zadané platby zruší její přiřazení a ponechá platbu v historii s nulovým kreditem. Viz [příklady ve specifikaci](README.md#jak-se-počítají-peníze).

## Hranice modelu

Budoucí skupinová výuka bude spojovat jednotlivé studenty. Jedna platba za více studentů bude vyžadovat rozdělení částek mezi studenty včetně pravidel pro nevyužitý kredit. Tyto vazby zatím základní verze nepoužívá. Kalendář a notifikace patří do samostatného modulu.

Při přechodu z dnešního modelu zachovat ID odučených lekcí a jejich úhrady. Záznamy s jiným stavem před odstraněním pole oddělit podle [D09](rozhodnuti.md#d09). Technické záznamy aktivit a omezení pokusů o přihlášení jsou mimo tento produktový diagram.
