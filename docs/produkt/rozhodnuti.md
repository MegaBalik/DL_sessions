# Historie rozhodnutí

[Specifikace](README.md) · [Otázky](otazky.md) · [Změny](zmeny.md)

Aktuální pravidla shrnuje [specifikace](README.md). Starší záznamy vysvětlují vývoj návrhu. [Revize](revize.md) ukazuje, která pravidla se změnila.

D01–D06 jsou zpětný zápis z 18. 12. 2026. První dostupná revize `aa280a0` z 13. 12. už tato pravidla obsahuje. Původní datum schválení ani autora z ní nelze určit. Uvádíme doložené chování a jeho praktické důsledky.

| ID a stav | Rozhodnutí | Důvod a důsledek | Doklad |
| --- | --- | --- | --- |
| D01 · platí | Každý lektor má samostatnou evidenci. Registrace nevytváří studenty podle počtu listů šablony. | Prázdná šablona neobsahuje skutečné studenty. Nový účet začíná bez ukázkových záznamů. F01–F02 | [Podklady](../source/README.md), [test registrace](../../studio/tests.py) |
| D02 · částečně nahrazeno [D08](#d08) | Oddělit hodnotu práce, příjem peněz a fakturaci. Udržet cenu na konkrétní lekci. | Záloha může přijít v jiném roce než výuka. Nový ceník nesmí přepsat starší výsledky. F03, F08–F09 | [Pravidla evidence](../../README.md#pravidla-evidence), [model](../../studio/models.py) |
| D03 · částečně nahrazeno [D19](#d19) | Platby propojovat s položkami přes jednotlivá přiřazení. Chybnou platbu stornovat. | Umožňuje zálohy i dílčí úhrady. Chybné rozdělení lze opravit bez zrušení příjmu. F06–F07 | [Operace s platbami](../../studio/services.py) |
| D04 · platí | Offline uchovat místní koncept a vyžádat ruční odeslání. | Rozepsaný text lze obnovit bez automatického přepsání novějšího záznamu. Soukromé stránky nejsou dostupné z cache. F11–F12 | [Pravidla evidence](../../README.md#pravidla-evidence) |
| D05 · platí | Pro vzhled používat podklady ze současného webu Digitálních lektorů. | Původní grafické zadání je zastaralé. Excel zůstává funkčním podkladem. Velikosti ovládacích prvků se přizpůsobují aplikaci. | [Manuál](../brand/README.md), [vydání](../../deploy/releases/2026-12-13.md) |
| D06 · platí | Pro souběžný provoz používat PostgreSQL. | Při přiřazování úhrad jsou potřeba řádkové zámky. Lokální běh na SQLite souběh spolehlivě neověří. F07 | [Provoz](../../README.md#produkční-provoz), [transakce](../../studio/services.py) |

## D07 · Pořadí lekcí a volitelný čas

Schváleno Radimem 18. 12. 2026 v diskusi o datovém modelu (komentář `6e1539cc-9294-4dda-bbe2-532362e61c3b`). Týká se F03–F04. Zatím neimplementováno.

Pořadové číslo odvodíme z chronologického pořadí odučených lekcí daného studenta podle data a volitelného času začátku. Dosavadní číslování podle pořadí zápisu při zpětném doplnění lekce neodpovídá průběhu výuky. U starších záznamů může čas zůstat prázdný. Q03 se nadále týká plánování v kalendáři.

Ověření proběhne doplněním lekce mezi dvě dříve zapsané hodiny. Pořadí se přepočítá, identifikátory a vazby na úhrady zůstanou stejné.

## D08

**Rozsah zápisníku.** Radim rozhodl 18. 12. 2026 v komentářích k [přehledu otázek](otazky.md).

- Q04 a Q06 jsou uzavřené. Studentská verze ani portál nebudou. Fakturaci včetně evidence dokladů, specializovaného exportu a integrací vynecháme. Lektor zapisuje přijaté platby ručně. Původní rozhodnutí ponechat obecný export dat nahrazuje [D24](#d24).
- V cílové verzi toto rozhodnutí nahrazuje část D02 o fakturaci. Oddělení hodnoty práce a přijatých peněz i cena na konkrétní lekci zůstávají. F08 popisuje dosavadní chování. Tímto rozhodnutím se stávající data nemění.
- Q03 a Q05 se vrátí na pořad při návrhu integrace kalendáře. U Q07 je schváleno zálohování na jiný server, ověření obnovy zbývá před nasazením.

## D09

**Každá zapsaná lekce je odučená.** Radim schválil 18. 12. 2026 při uzavření [Q08](otazky.md#uzavřené-otázky). Čeká na implementaci. Týká se F03–F05, F07 a F09.

Zápisník eviduje uskutečněnou výuku. Plánování patří do kalendáře. Rušíme stav lekce v datech i rozhraní včetně filtrování podle stavu. Při zrušení bez poplatku se nic nezapisuje. Případný poplatek určí lektor a zapíše jako ostatní službu. Úhradu přiřadí běžným způsobem. Tím se výuka i výdělek dají vykázat bez zvláštních pravidel pro procenta storna.

Před odstraněním pole stavu při migraci oddělit plánované a zrušené záznamy a zachovat je pro kontrolu. Nesmějí se automaticky změnit na výuku, službu ani dluh. Porovnat počty, minuty výuky, částky a vazby úhrad před převodem a po něm. Viz [kontrolní příklad](README.md#storno-lekce).

## D10

**Zápis lekce a rychlá úhrada.** Radim schválil 18. 12. 2026 v diskusi o [workflow](workflow.md) společnou pětibodovou osnovu, vypuštění samostatného W06 a přepínač **Zaplaceno** při zápisu lekce. Týká se F03, F06 a F07. Jde o cílové chování.

Lektor při běžné platbě za jednu lekci nemusí ručně přiřazovat částku. Při nové platbě musí zápis lekce, platby a přiřazení uspět společně. U existujícího kreditu vzniká k lekci pouze přiřazení podle [D14](#d14). Při opakovaném odeslání nesmí vzniknout duplicita. Stav úhrady vychází z přiřazení. Stávající data se nemění.

## D11

**Založení studenta.** Radim schválil 18. 12. 2026 při projednání [W01](workflow.md) jednoduchý formulář. Lektor musí zadat pouze jméno. E-mail a telefon jsou volitelné. Výchozí cenu a délku lekce přebírá karta z nastavení lektora. Úprava na kartě nemění předvolby lektora ani dříve uložené lekce. Ověření popisuje příklad u W01.

Zápisník je určen pro výuku španělštiny. Z cílového modelu odpadá volba i samostatné pole jazyka studenta. Před případným odstraněním pole ověřit obsah stávajících dat. Španělská verze rozhraní zůstává [otevřenou otázkou Q09](otazky.md). Změny čekají na implementaci.

## D12

**Úpravy po sekcích.** Radim schválil 18. 12. 2026 při projednání [W02](workflow.md) samostatné úpravy osobních údajů, nastavení výuky a pedagogického profilu na kartě studenta. Lektor tak při změně jednoho údaje pracuje jen s příslušnou částí karty.

Pedagogický profil zjednodušíme na dvě volitelná textová pole **Cíle a očekávání** a **Poznámky**. Sekci Materiály včetně obou odkazů zatím vypouštíme. Samostatný odkaz na společnou tabuli zůstává [otevřenou otázkou Q10](otazky.md). Návaznost u jednotlivých lekcí se nemění.

Rozhodnutí čeká na implementaci. Při budoucím převodu zachovat obsah dosavadních textů a odkazů. Uložení jedné sekce nesmí přepsat ostatní sekce ani změnit uložené lekce a úhrady.

## D13

**Karta → Finance → Profil.** Radim schválil 18. 12. 2026 názvy a pořadí záložek při uzavření [W05](workflow.md#w05). Karta studenta je historie lekcí od nejnovějších v samostatných zápisech pod sebou. Slouží také k přípravě na výuku. Finance jsou jedním kliknutím dostupné z Karty i Profilu.

V D11 a D12 se výraz karta používal pro celou evidenci studenta. Nově se údaje z W02 upravují v Profilu. Tato změna navigace nevyžaduje převod dat. Čeká na implementaci.

## D14

**Úhrady na Kartě a ve Financích.** Radim schválil 18. 12. 2026 při uzavření [W11](workflow.md#w11) a Q11. Karta nabízí rychlou úhradu jedné lekce a proklik ze stavu Zaplaceno na související platbu nebo přehled více plateb. Hromadný výběr lekcí, samostatné platby a opravy patří do Financí, dostupných jedním kliknutím. Historie výuky tak zůstane přehledná.

Upřesnění D10 pro kredit platí i při zápisu nové lekce. Pokud už lektor přijal a zapsal 1 200 Kč a na lekci použije 600 Kč z této platby, příjem zůstane 1 200 Kč. Zbývá kredit 600 Kč. Proklik otevře původní platbu 1 200 Kč. Rozhodnutí čeká na implementaci.

## D15

**Ruční výběr lekcí a volitelný způsob úhrady.** Radim schválil 18. 12. 2026 při projednání [W12](workflow.md#w12) řazení od nejstarší neuhrazené lekce bez automatického výběru a akci **Vybrat vše**. O rozdělení platby rozhoduje lektor.

Rozbalovací seznam nabízí bankovní převod, hotovost, kartu a jiný způsob. Pokud lektor nic nezvolí, způsob zůstane neuvedený. To platí i při rychlé úhradě z Karty. Současný model používá jako výchozí bankovní převod. Změna čeká na implementaci, historické platby ponecháme beze změny.

## D16

**Platba předem jako varianta W12.** Radim schválil 18. 12. 2026 sloučení W13 s [W12](workflow.md#w12). Pro zálohu stačí běžná platba bez přiřazení. Kredit tvoří volné zůstatky platných plateb. Při zápisu lekce se výše kreditu vedle přepínače nezobrazuje. Nabídka zdrojů úhrady se otevře až po volbě **Zaplaceno** podle W11. Samostatný typ platby ani změna datového modelu nejsou potřeba.

## D17

**Částečné úhrady pouze ve Financích.** Radim rozhodl 18. 12. 2026 při uzavření [W14](workflow.md#w14) a Q12. Částečné úhrady očekává výjimečně. Karta proto zachová rychlou plnou úhradu jedné lekce podle D14. Pro čerpání nedostatečného kreditu i doplatek povede do Financí stejného studenta. Návrh nevyžaduje změnu datového modelu.

## D18

**Finance studenta bez souhrnných ukazatelů.** Radim schválil 18. 12. 2026 při uzavření [W15](workflow.md#w15) dvě stálé sekce Nezaplacené lekce a Historie plateb. Služby jsou méně časté, proto se pouze u studentů se službami vloží pod lekce samostatná sekce Ostatní služby. Změna se týká zobrazení u studenta. Výpočty a přehledy za celý účet zůstávají beze změny.

## D19

**Oprava a smazání platby.** Radim schválil 18. 12. 2026 při uzavření [W16](workflow.md#w16) přímou editaci údajů i přiřazení a trvalé smazání po potvrzení. Toto rozhodnutí nahrazuje část [D03](#historie-rozhodnutí) o stornu chybné platby. Evidence přiřazení zůstává. Historie plateb tak neobsahuje zrušené záznamy. Storno poplatek za zrušenou výuku podle D09 zůstává ostatní službou. Změna čeká na implementaci.

## D20

**Jeden formulář pro ostatní služby včetně storna.** Radim schválil 18. 12. 2026 při uzavření [W17](workflow.md#w17) sloučení W18 s W17. Storno je jednou z kategorií podle [D09](#d09). Lektor může přidat vlastní kategorie. Jediné pole Zákazník umožní vybrat studenta nebo zadat libovolný text. Popis je volitelný a nahrazuje i dosavadní poznámku.

Při budoucí migraci zachovat obsah popisů i poznámek, existující kategorie a vazby na studenty. Pokud starší záznam obsahuje studenta i odlišný text zákazníka, zachovat také tento text. Změny čekají na implementaci.

## D21

**Úhrady ostatních služeb.** Radim schválil 18. 12. 2026 při uzavření [W19](workflow.md#w19) pro služby bez studenta pouze volbu Zaplaceno / Nezaplaceno. Externím zákazníkům v základní verzi nevedeme kredit a nenabízíme zálohy, dílčí ani hromadné úhrady. U studentů využijeme běžné přiřazování plateb. Rozhoduje vazba na studenta z W17. Cílové chování čeká na implementaci.

## D22

**Úvodní stránka a Přehledy.** Radim schválil 18. 12. 2026 jako úvodní stránku pouze seznam studentů bez financí a KPI. Lektor se tak dostane přímo ke studentovi, se kterým chce pracovat. W20–W23 navrhujeme společně pro samostatnou obrazovku Přehledy. Jednotlivé scénáře si ponechávají vlastní čísla. Podobu Přehledů následně upřesnilo [D23](#d23). Změny čekají na implementaci.

## D23

**Přehledy pro W20–W23.** Radim schválil 18. 12. 2026 společnou obrazovku se záložkami Měsíc, Rok a Nezaplaceno. Měsíční rozpis podle studentů se otevře až na vyžádání. Jeden graf v ročním přehledu ukáže výdělky za jednotlivé měsíce. Navazuje na [D22](#d22). Rozložení popisuje [specifikace](README.md#přehledy), kontrolní příklad je ve [workflow](workflow.md#přehledy). Změna čeká na implementaci.

## D24

**Odložení exportu.** Radim 18. 12. 2026 přesunul celý export dat (W24, F10) mezi [témata k pozdějšímu řešení](otazky.md#k-pozdějšímu-řešení). Tím se mění část [D08](#d08) o obecném exportu. Dosavadní exporty CSV a ZIP v běžící aplikaci zůstávají touto změnou dokumentace nedotčené.

## D25

**Veřejná registrace a účet lektora.** Radim schválil 18. 12. 2026 při uzavření [W25](workflow.md#w25) a [W27](workflow.md#w27) veřejnou registraci e-mailem a heslem. První spuštění vede přímo k přidání studenta. Jméno a profilová fotka jsou volitelné. Výchozí předvolby 600 Kč a 60 minut lze později změnit. PWA je předběžná volba pro cílovou verzi. [W26 a Q02](otazky.md) zůstávají otevřené.

Změny čekají na implementaci. Před přechodem na přihlašování e-mailem ověřit účty s chybějícími či shodnými adresami a zachovat přístup ke stávajícím datům.

## D26

**Služby a platby.** Radim 18. 12. 2026 schválil návrhy z revize [Q13–Q15](otazky.md#uzavřené-otázky). Služby mají vlastní místo v hlavní navigaci včetně oprav externích úhrad. Při nedostatečném kreditu lze novou lekci nejprve uložit a pokračovat ve Financích bez automatického čerpání. U zpětného zápisu lze upravit předvyplněné dnešní datum nové platby. Použití kreditu nemění datum původního příjmu. Ověření popisují [kontrolní scénáře](revize.md#kontrolní-scénáře-pro-prototyp-a-implementaci).

## D27

**Ochrana účtu a heslová pole.** Radim 18. 12. 2026 potvrdil ověřování adresy, obnovu hesla a důkladně zabezpečené zrušení účtu. Každé heslové pole dostane vlastní přepínač viditelnosti. Upřesňuje [D25](#d25). Změnu přihlašovací adresy a postup odstranění dat upřesňuje [D28](#d28).

## D28

**Uzavření Q16.** Radim 18. 12. 2026 schválil přihlašovací e-mail pouze ke čtení a [šest kroků pro zrušení účtu](README.md#zrušení-účtu). Opětovné zadání hesla, jednorázový kód z ověřené schránky a výslovné potvrzení mají zabránit omylu i zneužití otevřené relace. Sedmidenní ochrannou lhůtu nezavádíme. Ověření adresy a obnova hesla zůstávají podle [D27](#d27). Týká se W25, W27 a F01. Čeká na implementaci.

## D29

**18. 12. 2026 · Schváleno Radimem v zadání implementace.** Pracovní název je Zápisník lektora. Pro celou aplikaci včetně mobilu platí [Vlaštovka 1.1](../../Podklady/Vlastovka.html) s písmem Nunito Sans a střídmým použitím dodaných kreseb. Nová verze začíná s čistou databází a novými smyšlenými daty. Původní aplikace a její data zůstávají oddělené, převod staré evidence se neprovádí. Prvním jazykem je čeština s přípravou na další překlady. Import z Excelu (Q02, W26) a odkaz na tabuli (Q10) se odkládají. Potřeba konkrétních překladů zůstává k ověření (Q09). [Návod a ověření](../../zapisnik/README.md).

## D30

**18. 12. 2026 · Schváleno Radimem po místním testování a zapracováno do Vlaštovky 1.1.** Lektor zapisuje přijaté platby a ručně určuje, které celé lekce a služby platba pokrývá. Jedna položka může být v rozpisu jediné platby. Platby se neslučují a nevzniká společný kredit. W14 odpadá. Toto rozhodnutí nahrazuje starší pravidla pro dělení úhrad, práci s kreditem a přechod z rozepsané lekce do Financí v D10, D14–D19, D21, D23 a D26. Zpětný zápis a datum příjmu zůstávají zachované.

Ve Financích se akce rozbalují pod konkrétní položkou. Historie používá označení Rozpis platby. Stejná pravidla platí na mobilu. Navigace uchovává místo vstupu, seznam studentů filtruje při psaní bez ohledu na velikost písmen a diakritiku. Dopad na F02–F07, F09 a F11 ověřují [testy aplikace](../../zapisnik/book/tests.py) a [prohlížečové scénáře](../../zapisnik/qa.cjs). Dopad na původní evidenci popisuje [návod k migraci](../../zapisnik/README.md#rozpis-platby).

## D31

**18. 12. 2026 · Schváleno Radimem po ověření na telefonu.** Do šířky 680 px se hlavní navigace otevře tlačítkem mezi logem a účtem. V nabídce je zvýrazněná aktuální sekce. Jméno studenta a záložky Karta, Finance a Profil zůstávají viditelné pod hlavičkou. Širší obrazovky mají hlavní navigaci v řádku. Změna nezasahuje do dat. [Kontrola navigace](../../zapisnik/qa.cjs)

## Další záznam

Použij další číslo D a krátký název. Uveď datum, stav (navrženo / schváleno / platí / nahrazeno / zamítnuto), kdo rozhodl a odkaz na zdroj. Doplň související Q a F, zvažované možnosti, důvod volby, dopady na stávající data a způsob ověření. Neznámé údaje označ jako nedoložené.

Při změně směru zachovej původní zápis, označ ho jako nahrazený a propoj oba záznamy oběma směry.
