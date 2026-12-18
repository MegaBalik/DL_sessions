# Jak lektor používá zápisník

[Specifikace](README.md) · [Rozhodnutí](rozhodnuti.md#d10) · [Otevřené otázky](otazky.md)

Z 20 situací je 19 popsaných. W26 čeká na podklady k importu. [Mapa obrazovek](mapa.md) ukazuje vstupy a návaznosti. Uzavřené workflow označuje dohodnutý základ scénáře. [Otevřené otázky](otazky.md) jsou uvedené zvlášť. [W24 · Export dat](otazky.md#k-pozdějšímu-řešení) je odložený. Počet kroků měříme od konkrétního výchozího místa, aby šlo návrh později ověřit.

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
| [W14](#w14) | Částečnou úhradu řeším ve Financích. Uzavřeno podle [D17](rozhodnuti.md#d17). |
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

**Úhrada jedné lekce · uzavřeno podle [D14](rozhodnuti.md#d14).**

| Bod | Běžný případ |
| --- | --- |
| Situace | Lektor zapisuje lekci (W07) nebo na Kartě vidí uloženou neuhrazenou lekci. |
| Cíl | Uhradit jednu lekci z nové platby nebo z kreditu. |
| Minimální počet kroků | Při zápisu zapnout **Zaplaceno** a uložit. U uložené lekce bez volného kreditu stačí jeden až dva kliky. Při volném kreditu navíc vybrat zdroj úhrady. |
| Potřebné informace | Student, datum a cena lekce. Při volném kreditu nabídnout platby s dostatečným zůstatkem včetně data a dostupné částky i možnost **Nová platba**. Pro použití nižšího zůstatku přejít do Financí podle [W14](#w14). |
| Výsledek | Při novém příjmu vznikne platba a její přiřazení. U dnešní lekce se použije dnešní datum. U staršího zápisu lze předvyplněné dnešní datum příjmu změnit. U existující platby vznikne pouze přiřazení. Opakované odeslání nevytvoří duplicitu. |

Kliknutím na stav **Zaplaceno** lektor přejde na konkrétní platbu ve Financích. Pokud lekci pokrývá více plateb, uvidí všechny platby k dané lekci. Výběr více lekcí patří výhradně do Financí (W12).

**Kontrolní příklad.** Při zápisu dnešní lekce za 600 Kč se zapnutým přepínačem vzrostou hodnota výuky i přijaté peníze o 600 Kč. Při pozdějším zaplacení uložené lekce vzrostou jen přijaté peníze. Čerpání zálohy nezakládá novou přijatou platbu. Dílčí úhradu řeší W14.

## W12

**Jedna platba za více lekcí nebo platba předem · uzavřeno podle [D15](rozhodnuti.md#d15) a [D16](rozhodnuti.md#d16).**

| Bod | Běžný případ |
| --- | --- |
| Situace | Ve Financích studenta lektor zapisuje novou platbu nebo otevírá platbu s volným zůstatkem. |
| Cíl | Jednou platbou pokrýt vybrané lekce. |
| Minimální počet kroků | Zvolit **Přidat platbu**, zadat částku, vybrat lekce a uložit. U existující platby stačí otevřít platbu, vybrat lekce a potvrdit. |
| Potřebné informace | Datum přijetí (výchozí dnes), částka, nepovinná poznámka a nepovinný rozbalovací seznam **Způsob úhrady**. U každé lekce datum a zbývající částka. |
| Výsledek | Každá vybraná lekce má přiřazení ke stejné platbě. Nevyužitý zůstatek zůstává jako kredit. Přiřazení již uložené platby nezvýší příjmy. |

Ve výběru lze vedle lekcí pokrýt stejnou platbou i služby tohoto studenta (W19). Lekce se zbývajícím dluhem se zobrazí od nejstarší. Žádná není předem vybraná. Lektor může použít **Vybrat vše**. Průběžně vidí součet výběru a dostupný zůstatek. Nelze potvrdit přiřazení vyšší než dostupná částka. Dílčí úhrady řeší W14.

**Kontrolní příklad.** U platby 2 000 Kč lektor vybere tři lekce po 600 Kč. Přiřadí se 1 800 Kč a zbude kredit 200 Kč.

### Varianta W12 · Platba předem (dříve W13)

Ve Financích studenta lektor zvolí **Přidat platbu**, zadá částku a uloží ji bez výběru lekcí. Celá částka se započítá do přijatých peněz a je dostupná jako kredit. Při zápisu nové lekce (W07) se vedle přepínače **Zaplaceno** nezobrazuje výše kreditu. Teprve po zapnutí přepínače se nabídnou platby s volným zůstatkem podle W11.

**Kontrolní příklad.** Po přijetí zálohy 2 000 Kč je k dispozici 2 000 Kč. Po použití 600 Kč na lekci zbývá kredit 1 400 Kč. Přijaté peníze zůstávají 2 000 Kč.

## W14

**Částečná úhrada · uzavřeno podle [D17](rozhodnuti.md#d17).**

| Bod | Běžný případ |
| --- | --- |
| Situace | Platba nebo zbývající kredit pokryje jen část ceny lekce. |
| Cíl | Zaznamenat skutečně uhrazenou část a zachovat přehled o nedoplatku. |
| Minimální počet kroků | Ve Financích vybrat platbu a lekci, zkontrolovat částku a potvrdit. Při přechodu z Karty je uložená lekce již vybraná. U rozepsané lekce zvolit **Uložit lekci a přejít do Financí**. Po zrušení volby zůstává formulář rozepsaný. |
| Potřebné informace | Dostupná částka platby, zbývající cena lekce a nedoplatek po přiřazení. |
| Výsledek | K lekci se přiřadí jen potvrzená částka. Zbytek lze později doplatit ve Financích. |

**Kontrolní příklad.** U lekce za 600 Kč s kreditem 400 Kč se po přechodu z Karty do Financí částky nezmění. Po potvrzení úhrady 400 Kč zbývá doplatit 200 Kč. Nový příjem nevznikne a lekce se jako zaplacená označí až po doplacení.

## W15

**Kontrola financí studenta · uzavřeno podle [D18](rozhodnuti.md#d18).**

| Bod | Běžný případ |
| --- | --- |
| Situace | Lektor má otevřenou Kartu nebo Profil studenta. |
| Cíl | Zjistit, které lekce zbývá uhradit a které platby lze ještě využít. |
| Minimální počet kroků | Jedním kliknutím otevřít **Finance**. Pro detail přiřazení kliknout na konkrétní platbu. |
| Potřebné informace | Nezaplacené lekce a Historie plateb. Jen u studentů se službami se mezi ně vloží sekce Ostatní služby. Částky se zobrazují u konkrétních záznamů bez souhrnných panelů. |
| Výsledek | Lektor vidí nedoplatky u lekcí a nepřiřazené částky u plateb. Prohlížení nic nemění. |

**Kontrolní příklad.** Student má uhrazené všechny lekce a dluží za překlad. „Vše zaplaceno“ platí jen v sekci Nezaplacené lekce. Pod ní je vidět překlad s nedoplatkem. U plně přiřazené platby je ve sloupci Nepřiřazeno pomlčka. Po kliknutí se zobrazí jednotlivá přiřazení.

## W16

**Oprava nebo smazání platby · uzavřeno podle [D19](rozhodnuti.md#d19).**

| Bod | Běžný případ |
| --- | --- |
| Situace | Lektor v historii plateb objeví chybný údaj, nesprávné přiřazení nebo omylem zadanou platbu. |
| Cíl | Opravit údaje a přiřazení v jednom kroku nebo platbu úplně odstranit. |
| Minimální počet kroků | Ve Financích u platby zvolit **⋯ → Upravit**, opravit a uložit. Pro odstranění zvolit **⋯ → Smazat** a potvrdit. |
| Potřebné informace | Datum, částka, způsob úhrady, poznámka a jednotlivá přiřazení včetně částek. Před smazáním zobrazit dopad na úhrady. |
| Výsledek | Po úpravě se přepočítají dotčená období, kredit a nedoplatky. Po smazání zmizí platba i její přiřazení. Lekce, služby a úhrady z jiných plateb zůstanou zachované. |

Částku i přiřazení lze změnit ve stejném formuláři. Při uložení nesmí součet výsledných přiřazení překročit opravenou částku. Pouhé odebrání přiřazení uvolní kredit a zachová přijatou platbu.

**Kontrolní příklad.** Lekci za 600 Kč pokrývají dvě platby po 400 a 200 Kč. Po potvrzeném smazání první platby zůstane uhrazeno 200 Kč a zbývá doplatit 400 Kč. Zrušení potvrzovacího dialogu nic nezmění.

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

**Úhrada ostatní služby · uzavřeno podle [D21](rozhodnuti.md#d21).**

| Bod | Běžný případ |
| --- | --- |
| Situace | Lektor při zápisu služby nebo později zaznamenává její úhradu. |
| Cíl | Propojit službu s přijatou platbou. |
| Minimální počet kroků | U služby bez studenta stačí zvolit **Zaplaceno**. U studenta se při dostupném kreditu navíc vybere zdroj úhrady. |
| Potřebné informace | Cena služby, vazba na studenta a případný dostupný kredit tohoto studenta. |
| Výsledek | Služba je uhrazená. Příjem vzroste jen při vytvoření nové platby. |

**Služba studenta.** Stejně jako u lekce lze použít kredit nebo novou platbu. Ve Financích studenta lze jednou platbou pokrýt služby i lekce a řešit dílčí úhrady.

**Služba bez studenta.** Detail je dostupný ze Služeb a z přehledu Nezaplaceno. Údaje platby lze opravit nebo celou úhradu po potvrzení smazat bez vzniku kreditu. Lektor vidí pouze **Zaplaceno / Nezaplaceno**. Volba Zaplaceno vytvoří platbu v celé výši ceny a přiřadí ji této službě. Popis platby převezme jméno zákazníka. Pokud chybí, použije se kategorie a datum služby. Rozhraní nenabízí kredit, zálohy, částečné ani hromadné úhrady.

**Kontrolní příklad.** U překladu za 900 Kč bez uvedeného zákazníka z 18. 12. 2026 vznikne po označení Zaplaceno jedna platba 900 Kč s popisem „Překlad – 18. 12. 2026“. Opakované odeslání tutéž platbu nezdvojí.

## Přehledy

**W20–W23 · uzavřeno podle [D23](rozhodnuti.md#d23).** Všechny čtyři situace pokrývá jedna [obrazovka Přehledy](README.md#přehledy). Prohlížení nemění data.

| Situace | Cíl | Nejkratší cesta z úvodní stránky | Potřebné informace | Výsledek |
| --- | --- | --- | --- | --- |
| W20 · Hodnotím měsíc | Zjistit rozsah a hodnotu práce | Přehledy | Počet lekcí, čas, výdělek z výuky a služeb | Vidím měsíční součet. Podle potřeby rozbalím rozpis podle studentů. |
| W21 · Kontroluji příjmy | Zjistit skutečně přijaté peníze | Přehledy | Platby podle data přijetí včetně záloh | Vidím příjmy odděleně od výdělku za stejný měsíc. |
| W22 · Kontroluji nedoplatky | Dohledat neuhrazené položky | Přehledy → Nezaplaceno | Zůstatky lekcí a služeb ze všech období, upozornění na volný kredit | Mohu přejít do Financí konkrétního studenta. |
| W23 · Porovnávám měsíce | Posoudit průběh roku | Přehledy → Rok | Tabulka za 12 měsíců a graf měsíčních výdělků | Vyberu měsíc a otevřu jeho detail. |

**Kontrolní příklad.** Prosincová záloha 1 000 Kč na lednovou výuku patří do prosincových příjmů. Dvě lednové lekce po 600 Kč přidají 1 200 Kč do lednového výdělku i grafu. Po přiřazení celé zálohy zůstane v Nezaplaceno 200 Kč bez ohledu na zvolený rok.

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
