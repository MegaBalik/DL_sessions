# Datový model zápisníku

[Specifikace](README.md) · [Rozhodnutí](rozhodnuti.md) · [Otevřené otázky](otazky.md)

Tento dokument popisuje cílový model základního zápisníku k 18. 12. 2026. Aktuální databázi popisují [modely Django](../../studio/models.py) a [migrace](../../studio/migrations/). Při změně návrhu uprav přímo text diagramu Mermaid a související pravidla v tomto souboru.

## Vztahy

Jde o logické vazby cílového modelu. Lektor je vlastníkem dat. Student je vždy jedna osoba. Kategorie patří právě jednomu lektorovi. Služba, platba i lekce mají své vlastní datum.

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
| Lektor | Jedinečný přihlašovací e-mail, údaj o ověření adresy, heslo uložené jako hash, nepovinné jméno a příjmení, volitelný odkaz na soukromou profilovou fotku, výchozí cena a délka lekce | Nový účet začíná s 600 Kč a 60 minutami. Předvolby se použijí při založení studenta. Student nemá přihlašovací účet. |
| Student | Jméno, e-mail, telefon, příznak aktivity, úroveň, obvyklá cena a délka lekce, Cíle a očekávání, Poznámky | Lektor musí zadat jen jméno. Cena a délka se kopírují z předvoleb a lze je upravit individuálně. Všichni studenti se učí španělsky. Přepnutí na neaktivního zachová historii. |
| Lekce | Student, datum, volitelný čas začátku, délka v minutách, cena, tři samostatné volitelné texty (Probírali jsme, Domácí úkol, Příště) | Proběhlá výuka, datum nejpozději dnes, délka 5–480 minut. Cena a délka patří konkrétní lekci. |
| Kategorie | Název | Jedinečný v rámci účtu. Výchozí seznam z [W17](workflow.md#w17) může lektor doplnit. |
| Ostatní služba | Kategorie, datum, cena, volitelný popis a zákazník | Zákazník je buď odkaz na vybraného studenta, volný text, nebo prázdný údaj. Storno poplatek je služba v kategorii Storno. Úhrada se odvozuje z přiřazení. |
| Platba | Datum přijetí, částka, student nebo popis plátce, volitelný způsob úhrady a poznámka, identifikátor požadavku | Datum nejpozději dnes. Neuvedený způsob se liší od volby Jinak. Plátce může být odlišný od studenta. Opakování požadavku stejného lektora nevytvoří druhou platbu. |
| Přiřazení úhrady | Platba, cílová lekce nebo služba, částka, identifikátor požadavku, čas vytvoření | Opakování stejného požadavku u jedné platby nevytvoří další přiřazení. Zrušením se vazba odstraní. |

## Co se odvozuje

- **Pořadí lekce** se počítá pro studenta podle data a volitelného času. Zpětný zápis může změnit pořadí, ale zachová ID a úhrady. Pro shodný nebo chybějící čas doporučujeme při implementaci stabilní řazení podle ID v rámci stejného dne a času.
- **Počet lekcí a odučené minuty** vycházejí výhradně z lekcí. Žádná služba do nich nevstupuje. Stav lekce ani údaje o fakturaci se v cílovém modelu neukládají.
- **Uhrazeno** je součet přiřazení k položce. **Nedoplatek** je cena položky po odečtení úhrad. **Volný kredit studenta** je součet nevyužitých zůstatků jeho plateb. Zůstatek jedné platby je její částka po odečtení přiřazení. Kredit a dluh mohou existovat současně. Bez potvrzeného přiřazení se vzájemně nezapočtou.
- **Stav úhrady** je odvozený. U kladné ceny je položka bez úhrady nezaplacená, při úhradě části ceny zbývá doplatek a při plném pokrytí je zaplacená. Nulová cena znamená nulový dluh bez vytvoření platby. Přepínač Zaplaceno spouští operaci, samostatný příznak se neukládá.
- **Předvolby** se kopírují ve dvou krocích. Při založení studenta se převezme cena a délka od lektora. Pro novou lekci se nabídnou hodnoty z Profilu studenta. Každý zápis má vlastní hodnoty i při pozdější změně předvoleb.

## Kontroly při zápisu

1. Částky se evidují v Kč s přesností na haléře. Cena může být nulová. Platba i přiřazení musí být kladné.
2. Student platby se shoduje se studentem položky. U služby bez studenta vytvoří volba Zaplaceno jednu platbu bez studenta a přiřadí ji v plné výši této službě ([W19](workflow.md#w19)). Stav úhrady se odvozuje z přiřazení. Jména plátce a zákazníka se neporovnávají.
3. Z platby lze rozdělit nejvýše její celkovou částku. U každé položky smí součet úhrad dosáhnout nejvýše její ceny. Kontroly a zápis musí proběhnout v jedné transakci i při souběhu.
4. Před smazáním uhrazené lekce nebo služby je nutné zrušit její přiřazení. Při potvrzeném smazání platby se v jedné transakci odstraní její přiřazení i platba. Ostatní platby a cílové položky zůstanou zachované. Viz [W16](workflow.md#w16).
5. Změnu částky a jejích přiřazení uložit společně a ověřit výsledné součty. Při hromadném výběru více položek použít pro každé přiřazení vlastní identifikátor. Opakování téhož potvrzení nesmí vytvořit duplicity. Při chybě se celý zápis vrátí zpět.
6. Lekce po založení nemění studenta. Oprava omylu probíhá podle W09. Student se zneaktivní bez ztráty historie. U služby s úhradou nelze změnit vazbu na studenta. Pro externí službu platí výjimka z obecné možnosti rozdělit platbu. Jedna plná úhrada patří právě jedné službě. Oprava údajů zachová plné pokrytí služby. Smazání celé úhrady nezanechá volný kredit ([D26](rozhodnuti.md#d26)).

## Zrušení účtu

[Zrušení účtu](README.md#zrušení-účtu) se týká výhradně ověřeného vlastníka. V rámci účtu se odstraní přiřazení, platby, lekce, služby, kategorie, studenti, profil, historie aktivit a účet. Zahrnout související soubory včetně fotografie, odstranit místní koncepty na aktuálním zařízení a zneplatnit přístupy. Pouhé otevření formuláře ani ověření kódu data nemaže.

## Převod ze současné databáze

Následující kontroly patří k budoucí implementaci. Nejde o import z Excelu (W26).

| Oblast | Co zachovat a před změnou ověřit |
| --- | --- |
| Účet | Najít prázdné a duplicitní e-maily. Neslučovat účty podle shody jména nebo adresy. Ověřit přístup každého lektora a izolaci dat. |
| Studenti | Zachovat cenu, délku, kontakty a historii. Aktivita je opačná k dnešnímu příznaku archivace. Před sloučením textů zachovat jejich původní obsah včetně odkazů a prověřit jiné jazyky. |
| Lekce | Zachovat původní ID, ceny, délky, úhrady a data odučených lekcí. Neznámý čas nechat prázdný. Plánované a zrušené oddělit podle [D09](rozhodnuti.md#d09). Před odstraněním fakturačních údajů zachovat původní záznamy pro kontrolu. |
| Služby | Zachovat uživatelské kategorie, původní popis, poznámku i případný odlišný text zákazníka. Nová výchozí sada kategorií nesmí přepsat starší názvy. |
| Platby | Oddělit dříve stornované platby před odstraněním pole storna. Nesmějí se vrátit do příjmů ani kreditu. Zachovat historické způsoby úhrady. Prověřit existující dílčí, sdílené nebo volné platby bez studenta před uplatněním W19. |
| Kontrola výsledku | Po účtech a měsících porovnat počty, minuty výuky, cenu práce a přijaté peníze. Po studentech a položkách porovnat kredit, nedoplatky a jednotlivá přiřazení. Rozdíly vysvětlit před přepnutím na nový model. |

## Hranice modelu

Budoucí skupinová výuka bude spojovat jednotlivé studenty. Jedna platba za více studentů bude vyžadovat rozdělení částek mezi studenty včetně pravidel pro nevyužitý kredit. Tyto vazby zatím základní verze nepoužívá. Kalendář a notifikace patří do samostatného modulu.

Technické záznamy aktivit a omezení pokusů o přihlášení jsou mimo tento produktový diagram.
