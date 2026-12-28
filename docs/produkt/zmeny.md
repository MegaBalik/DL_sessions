# Přehled změn

[Specifikace](README.md) · [Rozhodnutí](rozhodnuti.md) · [Otázky](otazky.md)

## v1.0.0-rc.1 · 18. 12. 2026

### Mobilní navigace

[D31](rozhodnuti.md#d31) přesouvá Studenty, Služby a Přehledy na telefonu do rozbalovací nabídky. Nadpis a záložky studenta tím získaly více místa.

### 18. 12. 2026 · Celé úhrady a orientace v aplikaci

[D30](rozhodnuti.md#d30) zavádí ruční rozpis plateb po celých položkách, rozbalení možností pod lekcí či službou, živé hledání a kontextové odkazy zpět. Tlačítko pro nový záznam má v celé aplikaci název **Vytvořit novou platbu**.

### 18. 12. 2026 · Zápisník lektora ve Vlaštovce 1.1

Podle [D29](rozhodnuti.md#d29) je připravena samostatná [aplikace](../../zapisnik/README.md) pro počítač a mobil. Lektor začíná seznamem studentů, zapisuje lekce na kartě a přiřazuje platby ve Financích. Přehledy oddělují výdělek, příjem a nedoplatky. Účet používá ověřený e-mail. Starší aplikace ani její databáze se nepřeváděly. Verze je nasazená na [testovacím serveru](https://sessions.rb-now.cz/). Odesílání e-mailů zatím není nakonfigurované.

### 18. 12. 2026 · uzavřena Q16

[D28](rozhodnuti.md#d28) stanoví přihlašovací e-mail pouze ke čtení a šest kroků zrušení účtu bez ochranné lhůty.

### 18. 12. 2026 · upřesnění po revizi

[D26](rozhodnuti.md#d26) uzavírá Q13–Q15. [D27](rozhodnuti.md#d27) doplňuje viditelnost hesel, ověření adresy, obnovu hesla a ochranu při zrušení účtu. Následné rozhodnutí je v D28.

### 18. 12. 2026 · konsolidace specifikace

Doplněna [mapa obrazovek](mapa.md), [revize](revize.md) a pravidla pro [převod dat](datovy-model.md#převod-ze-současné-databáze). Následně jsme uzavřeli [Q13–Q16](otazky.md#uzavřené-otázky). Úpravy dokumentace nemění aplikaci ani uložená data.

### 18. 12. 2026 · průběh návrhu od nejnovějších rozhodnutí

Uzavřeny W25 a W27 podle [D25](rozhodnuti.md#d25). Specifikace zahrnuje veřejnou registraci, první spuštění a správu účtu včetně volitelné profilové fotky lektora.

Podle [D24](rozhodnuti.md#d24) se export W24 odkládá. V aktuálním rozsahu je 20 workflow.

Uzavřeny [W20–W23](workflow.md#přehledy). Podle [D23](rozhodnuti.md#d23) mají Přehledy tři záložky, sbalený měsíční rozpis podle studentů a jeden roční graf.

Podle [D22](rozhodnuti.md#d22) bude úvodní stránkou seznam studentů bez financí a KPI. Přehledy pro W20–W23 se navrhují společně.

Uzavřeno [W19](workflow.md#w19). Služby bez studenta mají jednoduchou volbu Zaplaceno / Nezaplaceno podle [D21](rozhodnuti.md#d21).

Podle [D20](rozhodnuti.md#d20) se W18 sloučilo s W17. Zápis ostatních služeb má jeden volitelný popis a jedno pole zákazníka. Zůstává 21 samostatných scénářů.

Uzavřeno [W16](workflow.md#w16). Podle [D19](rozhodnuti.md#d19) lze platbu s přiřazeními upravit nebo po potvrzení trvale smazat.

Uzavřeno [W15](workflow.md#w15). Finance studenta mají dvě stálé sekce a volitelnou sekci služeb podle [D18](rozhodnuti.md#d18).

Uzavřeny W14 a Q12. Částečné úhrady i doplatky patří podle [D17](rozhodnuti.md#d17) výhradně do Financí.

W13 je podle [D16](rozhodnuti.md#d16) variantou W12. Zůstává 22 samostatných scénářů. Při zápisu lekce se kredit nabízí až po volbě Zaplaceno.

Uzavřeno [W12](workflow.md#w12). Lektor vybírá lekce ručně, způsob úhrady je volitelný podle [D15](rozhodnuti.md#d15).

Uzavřeny W11 a Q11 podle [D14](rozhodnuti.md#d14). Karta umožní rychlou úhradu jedné lekce a proklik na platbu. Hromadné přiřazení patří do Financí. Částečné úhrady zůstávají k projednání ve W14 pod Q12.

Zpětný zápis W08 se sloučil s [W07](workflow.md). Zůstává 23 samostatných scénářů s původními čísly.

Uzavřeno [W05](workflow.md#w05). Podle [D13](rozhodnuti.md#d13) se lektor připravuje přímo v historii lekcí. Záložky mají pořadí Karta → Finance → Profil.

Podle [D12](rozhodnuti.md#d12) má karta studenta tři samostatně upravitelné sekce. V profilu zbývají dvě pole. Odkaz na společnou tabuli se řeší v Q10.

Upřesněno založení studenta podle [D11](rozhodnuti.md#d11) a předvolby lektora v datovém modelu. Přidána Q09 o španělské verzi rozhraní.

Přidán [přehled 24 workflow](workflow.md) a popis rychlé úhrady jedné lekce podle [D10](rozhodnuti.md#d10).

Uzavřena Q08 podle [D09](rozhodnuti.md#d09). Specifikace nově obsahuje [cílový datový model](datovy-model.md). Každá lekce představuje odučenou výuku, případný storno poplatek je ostatní službou. Změna se týká pouze dokumentace.

Vznikla společná specifikace F01–F12, zpětný zápis D01–D06 a seznam Q01–Q07. Sjednoceny odkazy na aktuální grafické podklady. Chování aplikace ani data se nezměnily.

## 13. 12. 2026 · vzhled a demo

Aplikace převzala logo, písma, barvy a ilustrace Digitálních lektorů (D05). Na produkci byla obnovena ukázková data. Viz [záznam vydání](../../deploy/releases/2026-12-13.md), revize `aa280a0` a `265010b`.

## 12. 11. 2026 · první nasazení

[Hlavní návod](../../README.md#nasazená-instance) uvádí první veřejné nasazení. Podrobný rozsah tehdejší verze nelze z dostupné historie Gitu určit.

---

Nové položky přidávej nahoru. Uveď datum, stav nasazení, změnu z pohledu lektora, dopad na starší data, dotčená F a D a odkaz na PR nebo vydání. Rozpracované změny drž pod nadpisem „Nevydáno“.
