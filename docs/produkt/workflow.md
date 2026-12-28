# Jak lektor používá zápisník

[Specifikace](README.md) · [Rozhodnutí](rozhodnuti.md#d10) · [Otevřené otázky](otazky.md)

Po [D30](rozhodnuti.md#d30) je 18 aktivních scénářů popsaných. W26 čeká na podklady k importu. [Mapa obrazovek](mapa.md) ukazuje vstupy a návaznosti. Uzavřené workflow označuje dohodnutý základ scénáře. [Otevřené otázky](otazky.md) jsou uvedené zvlášť. [W24 · Export dat](otazky.md#k-pozdějšímu-řešení) je odložený. Počet kroků měříme od konkrétního výchozího místa, aby šlo návrh později ověřit.

## Společná osnova

| Bod | Co si ujasníme |
| --- | --- |
| Situace | Kdy lektor začíná a kde v aplikaci právě je? |
| Cíl | Čeho chce dosáhnout? |
| Minimální počet kroků | Jaká je nejkratší cesta pro běžný případ? |
| Potřebné informace | Co musí lektor vidět a co musí sám zadat? |
| Výsledek | Co se zobrazí, uloží nebo změní a jak to ověříme? |

## Přehled

| ID | Situace |
| --- | --- |
| [W01](#w01) | Přichází nový student. |
| [W02](#w02) | Upravuji údaje studenta nebo přepínám mezi aktivním a neaktivním studentem. Historie a finance zůstávají zachované. |
| [W05](#w05) | Připravuji se na lekci na Kartě studenta. Uzavřeno podle [D13](rozhodnuti.md#d13). |
| [W07](#w07) | Zapisuji odučenou lekci hned po hodině nebo zpětně (původní W08). |
| [W09](#w09) | Opravuji chybně zadanou lekci. |
| [W10](#w10) | Procházím historii na Kartě studenta. Uzavřeno. |
| [W11](#w11) | Student zaplatil konkrétní lekci. Uzavřeno podle [D14](rozhodnuti.md#d14). |
| [W12](#w12) | Ve Financích zapisuji platbu za více lekcí nebo platbu předem (původní W13). Uzavřeno podle [D15](rozhodnuti.md#d15) a [D16](rozhodnuti.md#d16). |
| [W14](#w14) | Vyřazeno podle [D30](rozhodnuti.md#d30). |
| [W15](#w15) | Kontroluji nezaplacené lekce a historii plateb studenta. Uzavřeno podle [D18](rozhodnuti.md#d18). |
| [W16](#w16) | Opravuji nebo mažu chybnou platbu. Uzavřeno podle [D19](rozhodnuti.md#d19). |
| [W17](#w17) | Zapisuji ostatní službu včetně storno poplatku (původní W18). Uzavřeno podle [D20](rozhodnuti.md#d20). |
| [W19](#w19) | Přijímám platbu za ostatní službu. Uzavřeno podle [D21](rozhodnuti.md#d21). |
| [W20](#přehledy) | Zjišťuji rozsah a hodnotu měsíční výuky a hodnotu dalších služeb. |
| [W21](#přehledy) | Zjišťuji, kolik peněz mi skutečně přišlo. |
| [W22](#přehledy) | Hledám všechny neuhrazené položky. |
| [W23](#přehledy) | Porovnávám období. |
| [W25](#w25) | Registruji se a poprvé otevírám zápisník. Uzavřeno podle [D25](rozhodnuti.md#d25). |
| [W26](#w26) | Přecházím z Excelu. Možnost importu zůstává otevřená v Q02. |
| [W27](#w27) | Spravuji svůj účet. Uzavřeno podle [D25](rozhodnuti.md#d25). |

Původní čísla zachováváme. W03 a W04 spadají pod W02. W06 odpadá. Případné poznámky během hodiny lze psát přímo do rozepsaného záznamu W07.

## W01

**Přichází nový student · uzavřeno.**

| Bod | Běžný případ |
| --- | --- |
| Situace | Lektor se s novým studentem domluvil na spolupráci. |
| Cíl | Založit kartu i v případě, že lektor zná jen jméno. |
| Minimální počet kroků | Zvolit **Nový student**, zadat jméno a uložit. |
| Potřebné informace | Pouze jméno je povinné. E-mail a telefon jsou volitelné. Cena a délka lekce se předvyplní z nastavení lektora (W27). Obě hodnoty lze změnit pro tohoto studenta. Jazyk se nevybírá. |
| Výsledek | Otevře se Karta aktivního studenta s prázdnou historií. Další údaje lze doplnit později v Profilu (W02). |

**Kontrolní příklad.** Lektor má nastaveno 600 Kč za 60 minut. Po zadání samotného jména se do Profilu převezmou obě hodnoty. U druhého studenta může nastavit 500 Kč za 45 minut. Při zakládání třetího studenta se znovu nabídne 600 Kč za 60 minut.

## W02

**Úprava profilu studenta · uzavřeno.**

| Bod | Běžný případ |
| --- | --- |
| Situace | Lektor má otevřený Profil studenta a chce změnit některý údaj. |
| Cíl | Upravit přímo v Profilu jen příslušnou sekci. |
| Minimální počet kroků | Zvolit **Upravit** u sekce, změnit údaj a uložit. |
| Potřebné informace | Aktuální hodnoty ve zvolené sekci. Povinné zůstává pouze jméno. |
| Výsledek | V Profilu se aktualizuje upravená sekce. Ostatní údaje, historie lekcí i finance zůstanou beze změny. |

| Sekce | Údaje |
| --- | --- |
| Osobní údaje | Jméno, e-mail, telefon, přepínač Aktivní / Neaktivní |
| Nastavení výuky | Úroveň, obvyklá cena a délka lekce |
| Pedagogický profil | Cíle a očekávání, Poznámky |

**Kontrolní příklad.** Lektor změní obvyklou cenu z 600 na 700 Kč. Při zápisu nové lekce se nabídne 700 Kč. Dříve uložená lekce za 600 Kč i její úhrada zůstanou beze změny. Po přepnutí studenta na neaktivního a zpět je historie stále dostupná.

## W05

**Příprava na lekci · uzavřeno 18. 12. 2026 podle [D13](rozhodnuti.md#d13).**

| Bod | Běžný případ |
| --- | --- |
| Situace | Před lekcí má lektor studenta na očích v seznamu. |
| Cíl | Připomenout si poslední hodinu a na co dnes navázat. |
| Minimální počet kroků | Jedním kliknutím na studenta otevřít Kartu. Starší zápisy stačí posouvat. |
| Potřebné informace | Jméno, úroveň, datum lekce, probíraný obsah, domácí úkol a poznámka na příště. |
| Výsledek | Lektor má podklady k výuce. Čtení historie nic nemění ani neukládá. |

**Kontrolní příklad.** Lekce ze 17. prosince je nad lekcí z 10. prosince i po zpětném doplnění staršího zápisu. Obsah obou lze přečíst bez otevírání detailů. Z Karty i Profilu se lektor dostane jedním kliknutím na Finance stejného studenta.

## W07

**Zápis odučené lekce · uzavřeno.**

| Bod | Běžný případ |
| --- | --- |
| Situace | Lektor má po hodině otevřenou Kartu studenta. |
| Cíl | Zapsat lekci i bez poznámek. |
| Minimální počet kroků | Při použití předvyplněných hodnot stačí **Zapsat lekci** a **Uložit**. |
| Potřebné informace | Dnešní datum, cena a délka z Profilu. Vše lze upravit. Čas začátku je volitelný. Tři samostatná volitelná pole jsou **Probírali jsme**, **Domácí úkol** a **Příště**. |
| Výsledek | Lekce se zařadí do historie podle data a času. Aktualizuje se hodnota výuky. Volbu **Zaplaceno** řeší [W11](#w11). |

**Kontrolní příklad.** Při prázdných textových polích a vypnutém přepínači Zaplaceno se uloží lekce za 600 Kč. Hodnota výuky vzroste o 600 Kč, přijaté peníze zůstanou beze změny.

### Varianta W07 · Zpětný zápis (dříve W08)

Na Kartě studenta lektor zvolí **Zapsat lekci**, změní datum a uloží. Ve stejném formuláři může doplnit čas a upravit cenu i délku podle tehdejší domluvy. Předvolby studenta zůstanou beze změny.

Lekce se zařadí chronologicky a přepočítá se pořadí lekcí studenta. Počet lekcí, minuty a hodnota výuky se promítnou do období podle data lekce. Pro přijaté peníze zůstává rozhodující datum přijetí platby.

## W09

**Oprava lekce · uzavřeno.**

| Bod | Běžný případ |
| --- | --- |
| Situace | Lektor na Kartě najde chybu v uložené lekci nebo chce doplnit zápis. |
| Cíl | Opravit lekci přímo v historii studenta. |
| Minimální počet kroků | U lekce otevřít **⋯ → Upravit**, změnit údaje a uložit. |
| Potřebné informace | Formulář z W07 předvyplněný údaji lekce. Upravovat lze datum, čas, délku, tři textová pole a u neuhrazené lekce také cenu. |
| Výsledek | Karta zobrazí opravený zápis na odpovídajícím místě v historii. Při opravě data se aktualizují přehledy dotčených období. Přiřazené platby zůstanou zachované. |

Pokud lektor zapsal lekci jinému studentovi, chybný záznam smaže a založí správný. Volba **⋯ → Smazat** vyžaduje potvrzení. Před smazáním je nutné odebrat případná přiřazení úhrad. Přijaté platby zůstanou v evidenci.

## W10

**Procházení historie · uzavřeno.**

| Bod | Běžný případ |
| --- | --- |
| Situace | Lektor si potřebuje připomenout starší učivo nebo úkol. |
| Cíl | Dohledat zápis v historii konkrétního studenta. |
| Minimální počet kroků | Otevřít Kartu a posunout se ke starším lekcím. |
| Potřebné informace | Zápisy od nejnovějšího po nejstarší, čitelné bez rozkliknutí stejně jako u W05. |
| Výsledek | Lektor si přečte zápis. Data se nemění. |

Použije se stávající návrh Karty bez vyhledávacího pole a filtrů.

## W11

**Vytvořit novou platbu za lekci.** Volba Zaplaceno při zápisu lekce nabídne novou platbu nebo některou z plateb téhož studenta, z níž lze přiřadit celou cenu. Bez vhodné platby vznikne při potvrzení nová. U dřívější lekce lze upravit datum přijetí. Výběr existující platby zachová její datum a výši. Ve Financích se nabídka otevře přímo pod řádkem. Po rozbalení jiné položky se předchozí sbalí.

## W12

**Rozpis platby.** Horní tlačítko Vytvořit novou platbu otevře prázdný formulář. U konkrétní položky se její cena a výběr předvyplní. Lektor může zaškrtnout více lekcí a služeb téhož studenta, případně Vybrat vše. Jednotlivé ceny jsou pevné. Překročení částky blokuje uložení. Platba může zůstat bez rozpisu nebo mít část dosud nepřiřazenou.

## W14

Vyřazeno podle [D30](rozhodnuti.md#d30). Dvě platby po 400 a 200 Kč se nespojí na lekci za 600 Kč.

## W15

**Finance studenta.** Nezaplacené lekce, případně Ostatní služby a Historie plateb. Každá položka má cenu jen jednou. U platby bez rozpisu se ukáže Nepřiřazeno, u neúplného rozpisu Zbývá přiřadit. Plně využitá platba nemá vpravo žádný popisek. Neuvedený způsob úhrady se vynechá.

## W16

**Oprava platby.** Lektor může změnit částku, datum, způsob úhrady, poznámku i výběr položek. Odškrtnutí položky zachová příjem. Před trvalým smazáním platby uvidí, které položky budou opět nezaplacené.

## W17

**Zápis ostatní služby · uzavřeno podle [D20](rozhodnuti.md#d20).**

| Bod | Běžný případ |
| --- | --- |
| Situace | Lektor dokončil překlad, korekturu či jinou službu nebo účtuje storno poplatek. |
| Cíl | Zapsat službu a její cenu, případně rovnou zaznamenat úhradu. |
| Minimální počet kroků | V hlavní navigaci otevřít **Služby**, zvolit **Přidat službu**, vybrat kategorii, zadat cenu a uložit. |
| Potřebné informace | Datum (výchozí dnes), povinná kategorie a cena, volitelný zákazník a popis, přepínač **Zaplaceno** jako u lekce. |
| Výsledek | Služba vstoupí do přehledu podle data služby. Po výběru studenta se zobrazí také v jeho Financích. Počet lekcí a odučené minuty se nezmění. |

Rozbalovací seznam nabízí kategorie **Překlad, Korektura, Tlumočení, Školení, Storno a Ostatní**. Lektor si může přidat vlastní kategorie.

Jediné pole **Zákazník** při psaní nabízí studenty daného lektora. Vazba vznikne jen výběrem z nabídky. Ručně zadané jméno zůstane textem i při shodě se jménem studenta. Pole lze ponechat prázdné. Pro doplňující informace stačí **Popis**.

**Varianta W17 · Storno (dříve W18).** Při zrušení lekce s poplatkem 300 Kč lektor vybere Storno, zadá 300 Kč a případně vybere studenta. Záznam lekce nevznikne. Bez poplatku není potřeba nic zapisovat.

## W19

**Platba za službu.** U studenta platí stejná pravidla jako ve W11 a W12. Služba bez studenta má jednu samostatnou platbu na celou cenu. Pokud chybí zákazník, popis vychází z kategorie a data. Údaje platby lze opravit a platbu lze po potvrzení smazat.

## Přehledy

**W20–W23 · uzavřeno podle [D23](rozhodnuti.md#d23).** Všechny čtyři situace pokrývá jedna [obrazovka Přehledy](README.md#přehledy). Prohlížení nemění data.

| Situace | Cíl | Nejkratší cesta z úvodní stránky | Potřebné informace | Výsledek |
| --- | --- | --- | --- | --- |
| W20 · Hodnotím měsíc | Zjistit rozsah a hodnotu práce | Přehledy | Počet lekcí, čas, výdělek z výuky a služeb | Vidím měsíční součet. Podle potřeby rozbalím rozpis podle studentů. |
| W21 · Kontroluji příjmy | Zjistit skutečně přijaté peníze | Přehledy | Platby podle data přijetí včetně záloh | Vidím příjmy odděleně od výdělku za stejný měsíc. |
| W22 · Kontroluji nedoplatky | Dohledat neuhrazené položky | Přehledy → Nezaplaceno | Nezaplacené položky ze všech období a samostatný seznam plateb k přiřazení | Mohu přejít do Financí konkrétního studenta. |
| W23 · Porovnávám měsíce | Posoudit průběh roku | Přehledy → Rok | Tabulka za 12 měsíců a graf měsíčních výdělků | Vyberu měsíc a otevřu jeho detail. |

**Kontrolní příklad.** Platba 1 000 Kč přijatá v prosinci pokryje jednu ze dvou lednových lekcí po 600 Kč. V prosinci je příjem 1 000 Kč, v lednu výdělek 1 200 Kč. Nezaplacená je druhá lekce za 600 Kč. Z prosincové platby lze ještě přiřadit 400 Kč.

## W25

**Registrace a první spuštění · uzavřeno podle [D25](rozhodnuti.md#d25).**

| Bod | Běžný případ |
| --- | --- |
| Situace | Nový lektor otevírá veřejně dostupný zápisník. |
| Cíl | Začít s prvním studentem bez povinného nastavování účtu. |
| Minimální počet kroků | Vyplnit a odeslat registraci, ověřit e-mail a zvolit **Přidat prvního studenta** (W01). |
| Potřebné informace | E-mail, heslo a zopakování hesla. |
| Výsledek | Lektor má vlastní prázdný účet. Přivítání s ilustrací po založení prvního studenta zmizí. |

## W26

**Přechod z Excelu · otevřeno.** Nejdříve ověřit s Íčkem, jak lektoři používají původní sešit ([Q02](otazky.md#produkt)). Import a jeho rozhraní zatím nejsou schválené. Ze samotného příznaku Zaplaceno nelze odvodit skutečné datum příjmu. Před případným importem je potřeba vyřešit souběh příznaku a ručního seznamu plateb, aby se příjem nezdvojil.

## W27

**Správa účtu lektora · uzavřeno podle [D25](rozhodnuti.md#d25).**

| Bod | Běžný případ |
| --- | --- |
| Situace | Lektor chce změnit svůj profil nebo předvolby výuky. |
| Cíl | Upravit vybraný údaj v nabídce Můj účet. |
| Minimální počet kroků | Kliknout na fotku nebo ikonu účtu vpravo nahoře, upravit údaj a uložit. |
| Potřebné informace | E-mail, nepovinné jméno a příjmení, nepovinná fotka, cena a délka lekce, vlastní kategorie služeb. |
| Výsledek | Údaje se uloží. Fotku lze nahrát, vyměnit nebo odebrat. Změna předvoleb se týká nových studentů. |

U přihlášení je volba **Zapomenuté heslo**. Všechna heslová pole mají samostatné očičko podle [D27](rozhodnuti.md#d27). Lektor může změnit heslo, odhlásit se nebo po novém ověření totožnosti a výslovném potvrzení zrušit účet. Přihlašovací e-mail se zobrazuje pouze ke čtení. [Šest kroků zrušení účtu](README.md#zrušení-účtu) vyžaduje aktuální heslo, kód z ověřeného e-mailu a konečné potvrzení. Po něm není ochranná lhůta.

**Kontrolní příklad.** Lektor se zaregistruje bez jména i fotky. V záhlaví vidí ikonu účtu. Po nahrání fotky ji nahradí jeho snímek. Po odebrání fotky se opět zobrazí ikona.
