# Historická revize produktu před D30 · 18. 12. 2026

Původní příklady dělených úhrad a kreditu byly nahrazeny podle [D30](rozhodnuti.md#d30). Aktuální kontrolní postupy jsou v [návodu aplikace](../../zapisnik/README.md#co-vyzkoušet).

[Specifikace](README.md) · [Mapa obrazovek](mapa.md) · [Datový model](datovy-model.md) · [Otázky](otazky.md)

**Z 27 původních čísel zbývá 20 scénářů.** Devatenáct má popsaný průběh. W26 čeká na podklady k importu. W03 a W04 převzalo W02, W08 patří do W07, W13 do W12 a W18 do W17. W06 odpadlo, W24 je odložené. Přehledy mají jednu obrazovku pro čtyři samostatné scénáře.

## Co se sjednotilo

| Původní nejasnost | Pravidlo pro návrh | Podklad |
| --- | --- | --- |
| Slovo karta označovalo i osobní údaje. | Karta obsahuje historii. Finance obsahují úhrady. Údaje se mění v Profilu. | W01, W02, W05, W10, D13 |
| Později zadaná lekce může změnit číslování. | Pořadí je odvozené. Odkazy a úhrady používají stálé ID. Změna data lekce neposouvá přijatou platbu. | W07, W09, D07 |
| Zaplaceno mohlo u předplatného vytvořit další příjem. | Nová platba a použití kreditu jsou dvě odlišné operace. Čerpání jen přidá přiřazení. Jedna platba pokryje více položek pouze u stejného studenta. | W11, W12, W14, D14–D17 |
| Odstranění přiřazení, smazání platby a storno výuky se směšovaly. | Odebrání přiřazení vrátí kredit. Smazání platby po potvrzení odstraní příjem i jeho přiřazení. Poplatek za zrušenou výuku je služba. | W15–W17, W19, D09, D19–D21 |
| Nulová cena je povolená, platba musí být kladná. | Bezplatná položka nevytváří dluh ani platbu. Umožňuje evidovat např. bezplatnou odučenou hodinu. | F03–F07, odvozeno z pravidel částek |
| Způsob úhrady byl automaticky převod. | Vynechaný způsob zůstane neuvedený. Hodnotu Jinak musí lektor výslovně vybrat. | D15 |
| Výdělky, příjmy a dluhy používají jiná období. | Měsíc a Rok rozlišují výkon a skutečný příjem. Nezaplaceno ukazuje zbývající částky ze všech období včetně neaktivních studentů. | W20–W23, D23 |
| Starší dokumentace uváděla fakturaci a export jako součást cílové verze. | Fakturace je vyřazena. Export je odložen. Předvolby a fotka patří do účtu lektora. | D08, D24, W25, W27 |

## Výsledek konsolidace

[D26](rozhodnuti.md#d26) uzavírá Q13–Q15. [D27](rozhodnuti.md#d27) a [D28](rozhodnuti.md#d28) uzavírají Q16. Přihlašovací e-mail je pouze ke čtení.

## Kontrolní scénáře pro prototyp a implementaci

Jde o očekávané výsledky budoucího ověření. Kontrola dokumentace sama funkčnost aplikace neprokazuje.

| Zkouška | Očekávaný výsledek |
| --- | --- |
| Zrušit přechod do Financí a potom jej potvrdit u nové lekce | Po zrušení zůstane koncept. Po potvrzení vznikne jedna lekce bez platby a otevřou se její Finance. |
| Zapsat prosincovou službu v lednu a zadat prosincové datum platby | Platba se započítá do prosince. Po smazání úhrady v detailu externí služby se obnoví nedoplatek bez kreditu. |
| Přepínat viditelnost dvou hesel na jednom formuláři | Obě začínají skrytá. Každé očičko ovládá jen své pole. Přepnutí klávesnicí neodešle formulář. |
| Ve zkušebním účtu projít zrušení až po zadání kódu a vrátit se | Účet i data zůstávají. Chybný, vypršelý či opakovaně použitý kód nesmí umožnit smazání. |
| Dokončit šest kroků na zkušebním účtu s lekcemi a platbami | Ověřit odstranění dat účtu, ukončení relací a zachování dat druhého lektora. Starou relací nelze účet obnovit. |
| Založit účet, studenta jen jménem a první lekci bez textů | Přivítání zmizí, otevře se Karta. Lekce převezme 600 Kč a 60 minut. Bez úhrady nevznikne příjem. |
| Změnit předvolby lektora, potom cenu jednoho studenta | Dřívější lekce zachová cenu. Nová lekce použije cenu studenta. Nový student převezme předvolby lektora. |
| Zneaktivnit posledního studenta s dluhem | Historie je dosažitelná přes filtr neaktivních. Přehled Nezaplaceno ho dál zahrnuje. |
| Zapsat službu s pouhým textem shodným se jménem studenta | Žádná vazba nevznikne. Teprve výběr studenta zpřístupní službu v jeho Financích. |
| Zapsat 1 800 Kč předem a zatím nepřiřadit dvě lekce po 600 Kč | V přehledu zbývá 1 200 Kč k úhradě s upozorněním na kredit. Po přiřazení obě lekce zmizí z nedoplatků. Kredit je 600 Kč a příjem dál 1 800 Kč. |
| Jednou platbou 900 Kč pokrýt lekci za 600 Kč a službu stejného studenta za 300 Kč | Historie ukáže jednu platbu a dvě přiřazení. V přehledu je jedna lekce a jedna služba. |
| K lekci za 600 Kč přiřadit 400 Kč a 200 Kč a smazat první platbu | Zůstane uhrazeno 200 Kč. Lektor doplatí zbývajících 400 Kč ve Financích. |
| Dvakrát odeslat tentýž zápis nebo současně použít kredit ze dvou oken | Nevznikne duplicitní platba ani záporný kredit. Odmítnutá operace po sobě nezanechá neúplný zápis. |
| Přijmout zálohu v prosinci a učit v lednu | Ověřit [číselný příklad](README.md#kontrolní-příklad-přes-hranici-roku) i při odebrání přiřazení a smazání platby. |
| Při rozepsaném formuláři ztratit připojení a přepnout účet | Obnovení konceptu vyžaduje původní účet. Po odhlášení se koncept odstraní. Peníze se nikdy neodešlou automaticky. |

## Rozdíly proti původní aplikaci

Toto srovnání se týká původní implementace ve složce studio. [Vlaštovka 1.1](../../zapisnik/README.md) vzniká samostatně podle [D29](rozhodnuti.md#d29).

- [Navigace a obsluha stránek](../../studio/urls.py) dnes zahrnuje dashboard, samostatné seznamy lekcí a financí, export a fakturaci. Cílové cesty jsou v [mapě](mapa.md).
- [Dnešní modely](../../studio/models.py) obsahují stav a číslo lekce, příznaky fakturace, storno platby i další pole profilu. Před úpravou databáze použít [kontroly převodu](datovy-model.md#převod-ze-současné-databáze).
- [Současná rychlá úhrada](../../studio/services.py) vytváří novou platbu s dnešním datem. Výběr již evidovaného kreditu vyžaduje změnu aplikace. Dnešní storno platby není cílové smazání.
- Přechod na přihlašování e-mailem, soukromá fotka a předvolby vyžadují práci s účty. Před nasazením zbývá i [ověření obnovy dat](otazky.md#před-nasazením).
