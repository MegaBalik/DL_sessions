# Mapa obrazovek a navigace

[Specifikace](README.md) · [Workflow](workflow.md) · [Kontrola návrhu](revize.md) · [Otázky](otazky.md)

Výchozím místem je seznam studentů. **Finance** patří vždy jednomu studentovi. **Přehledy** pokrývají celý účet. Označení v diagramu popisují obsah, ne počet samostatných stránek.

```mermaid
flowchart TD
    Start["Přihlášení či registrace"] --> S["Studenti · domů"]
    Start --> Verify["Ověření e-mailu při registraci"] --> S
    Start --> Reset["Obnova hesla"]
    S --> New["Nový student"]
    New --> K["Karta"]
    S --> K
    K <--> F["Finance studenta"]
    F <--> P["Profil studenta"]
    P <--> K
    K --> L["Zapsat nebo opravit lekci"]
    K -->|Zaplaceno| Pay["Platba a její přiřazení"]
    F --> Pay
    S --> O["Ostatní služby"]
    O --> Detail["Služba a její úhrada"]
    F --> Detail
    S --> R["Přehledy"]
    R --> M["Měsíc"]
    R --> Y["Rok"]
    Y -->|Vybraný měsíc| M
    R --> N["Nezaplaceno"]
    N -->|Student| F
    N --> Detail
    S --> U["Můj účet"]
    U --> Settings["Profil lektora, heslo, předvolby a kategorie"]
    U -->|Odhlášení| Start
    U --> Close["Zrušit účet · důsledky, heslo, kód a potvrzení"]
    Close -->|Zrušit akci| U
    Close -->|Po smazání| Start
```

## Kam vede každá akce

Hlavní navigace je dostupná po přihlášení. **Studenti** vrací na seznam, **Přehledy** otevírají aktuální měsíc a fotografie nebo ikona vpravo nahoře vede na **Můj účet**. Mezi Studenty a Přehledy jsou **Služby**.

| Místo | Co tu lze udělat a kam lektor pokračuje | Workflow | Požadavky |
| --- | --- | --- | --- |
| Přihlášení a registrace | E-mail a heslo. Po registraci prázdný seznam s akcí Přidat prvního studenta. | W25 | F01 |
| Studenti | Vyhledat studenta, zobrazit neaktivní, otevřít Kartu nebo založit studenta. Po uložení se otevře jeho Karta. | W01, W02, W05 | F02 |
| Karta | Číst poslední zápis, posouvat historii. Zapsat lekci i zpětně, upravit nebo po potvrzení smazat. Po uložení se zápis zařadí podle data. | W05, W07, W09, W10 | F03, F04, F11, F12 |
| Úhrada na Kartě | Jedna celá lekce. Zaplacená vede na příslušnou platbu. | W11 | F06, F07 |
| Finance studenta | Nezaplacené lekce, případně služby, historie plateb. Vytvořit novou platbu, vybrat celé položky nebo ponechat platbu bez rozpisu. Při opravě nebo smazání zůstat u stejného studenta. | W12, W15, W16, W19 | F05–F07, F11 |
| Profil studenta | Upravit sekci, přepnout aktivitu. I neaktivní student si zachová Kartu a Finance. | W02 | F02, F11 |
| Ostatní služby | Přidat službu včetně storna, vybrat či napsat zákazníka, zaznamenat úhradu. V detailu externí služby opravit nebo po potvrzení smazat úhradu. | W17, W19 | F05–F07, F11 |
| Přehledy · Měsíc | Šipky mění měsíc. Rozbalit rozpis podle studentů. Přijaté peníze jsou zvlášť. | W20, W21 | F09 |
| Přehledy · Rok | Šipky mění rok. Zvolit řádek měsíce pro jeho detail včetně příslušného roku. | W23 | F09 |
| Přehledy · Nezaplaceno | Všechna období. Jméno otevírá Finance konkrétního studenta. Kliknutí na službu otevře její detail. | W22 | F09 |
| Můj účet | Upravit profil a fotku lektora, změnit heslo, předvolby a kategorie, odhlásit se, projít [zrušením účtu](README.md#zrušení-účtu). E-mail je pouze ke čtení. | W27 | F01, F02, F05 |
| Výpadek připojení | V otevřeném podporovaném formuláři zachovat koncept. Při nové navigaci ukázat informaci o nedostupnosti. Po návratu online obnovit koncept a vyžádat uložení. | Napříč formuláři | F12 |

Při vstupu z Nezaplaceno vede návrat na Nezaplaceno. Při vstupu z Měsíce se obnoví zvolený měsíc a rozbalený seznam. Seznam studentů si zachovává hledaný text i aktivní filtr. Kontext zůstává při změně záložek a úpravách.

## Hranice návrhu

- V záhlaví studenta se vždy přepíná **Karta → Finance → Profil**. Změna záložky zachová stejného studenta. Přepnutí z Profilu do Financí nevyžaduje návrat na Kartu.
- Veškeré úpravy lekce mohou proběhnout na Kartě. Příprava a historie nepotřebují vlastní stránku. Výběr zdroje úhrady je součástí konkrétní akce.
- Rozlišit prázdný účet, prázdnou historii nového studenta a seznam bez výsledků. Má-li lektor jen neaktivní studenty, musí na ně stále dosáhnout přes filtr.
- W26 čeká na [Q02](otazky.md#produkt). Import zatím nemá obrazovku. W24 je odložený, F08 vyřazené. Kalendář, notifikace, skupiny a účty studentů do této mapy nevstupují. Správa serveru a Django admin jsou mimo prostředí lektora.
