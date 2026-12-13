# Grafické podklady Digitální lektoři

Závaznou vizuální referencí pro další úpravy aplikace je současný web https://digitalnilektori.cz/. Tento pracovní manuál zachycuje jeho stav ověřený 13. 12. 2026 na stránkách Úvod, Kurzy a Kontakt. Není původním oficiálním brand manuálem značky.

**Vizuální manuál otevřete v [manual.html](manual.html).** Funguje lokálně, bez připojení. Podklady zatím nejsou připojené k aplikaci.

## Platné podklady

| Soubor / složka | Obsah |
| --- | --- |
| `logo/digitalni-lektori.svg` | Původní slovní logo z hlavičky webu, vektorové křivky |
| `logo/website-footer-mark.svg` | Sekundární vertikální značka d_l doložená v patičce současného webu |
| `fonts/` | Soubory Nunito Sans 600 a Open Sans 400 používané webem, licence SIL OFL |
| `illustrations/` | Pět původních webových ilustrací: hvězda, šipka, kočka, taška, knihy |
| `tokens.json` | Paleta, typografie a naměřené vlastnosti komponent |
| `reference.css` | Referenční CSS proměnné a lokální deklarace písem; aplikace je neimportuje |
| `sources/` | Snímky webu, zdrojová CSS pravidla, naměřené styly a seznam stažených souborů s URL a SHA-256 |

## Barvy

| Název | Hodnota | Použití pozorované na webu |
| --- | --- | --- |
| Růžovofialová | `#AC1480` | Podtržítko v logu, nadpisy, tlačítka, velké barevné plochy |
| Tyrkysová | `#0092B3` | Tlačítka, barevné plochy a akcenty |
| Žlutá | `#FFE200` | Dekorativní akcenty a linky |
| Tmavá | `#1D1D1B` | Logo a základní text |
| Šedá | `#95979A` | Doplňková paleta definovaná webem |
| Světle šedá | `#DDDDDD` | Doplňková paleta a ohraničení |
| Černá / bílá | `#000000` / `#FFFFFF` | Základní paleta |

Jde o vlastní paletu webu z `--bricks-color-*` a vlastních WordPress presetů. Obecné výchozí WordPress barvy nejsou součástí tohoto výběru. Web místy používá lokální odchylky; základ tvoří deklarovaná vlastní paleta a barvy originálního SVG.

## Logo

Používat originální SVG v jeho poměru stran `251.67 : 32.6` (přibližně 7,72 : 1), tmavé písmo a růžovofialové podtržítko na bílém podkladu. Na webu není mezi ověřenými podklady samostatná čtvercová varianta loga pro ikonu aplikace.

Pracovní pravidla pro příští úpravu: hlavní logo nepřepisovat běžným textem, neroztahovat, neořezávat ani nenahrazovat značkou `d_l`. Současný web ale stále používá sekundární vertikální značku `d_l` v patičce; její původní SVG je také součástí tohoto balíčku. Nelze proto rodinu `d_l` označit za plošně zrušenou. Číselná ochranná zóna a minimální velikost nejsou webem doloženy; tento manuál je nevydává za pravidla značky. Ikona PWA bude samostatná adaptační úloha.

## Typografie

- Nadpisy: **Nunito Sans 600**, řádkování přibližně 1,3. Jde o jiné písmo než původní Nunito aplikace.
- Běžný text: **Open Sans 400**, desktopový základ 19 px / 30,4 px (řádkování 1,6).
- Tlačítka: Open Sans, požadovaná CSS váha 900, 16 px / 25,6 px, verzálky, prostrkání 2 px. Web přitom deklaruje pouze soubor Open Sans 400; požadavek na 900 není doložen samostatným staženým řezem. Ukázky záměrně zachovávají chování webu.
- Na úvodu při šířce 1440 px: H1 39,3 px, hlavní H2 43,3 px, H3 23,3 px. Při šířce 390 px: H1 přibližně 28,10 px, hlavní H2 22,77 px. Velikosti jsou kontextové a responzivní, nikoli pevná univerzální hierarchie. Například H2 na Kontaktu má jinou velikost.

Pro čitelnou aplikaci bude potřeba navrhnout vlastní měřítko tabulek, formulářů a mobilního rozhraní se zachováním těchto rodin písem. V této etapě se měřítko aplikace nemění.

## Tlačítka a vizuální styl

Pozorovaná běžná tlačítka mají rámeček 2 px, zaoblení 3 px a odsazení 8 px svisle / 16 px vodorovně. Používají růžovofialovou nebo tyrkysovou výplň a bílý text, případně růžovofialový obrys s bílým podkladem. U obrysového tlačítka Členská sekce se při hoveru podklad mění na růžovofialový a text na bílý; při focusu je viditelný obrys prohlížeče.

Web kombinuje bílý prostor, barevné bloky, fotografie a ručně kreslené linkové ilustrace. Zaoblení a kompozice se liší podle typu prvku; zaoblení tlačítka se proto nemá automaticky přenášet na všechny karty a panely aplikace. Texturu, stíny, rozestupy a formulářové stavy pro aplikaci tento balíček nově nevymýšlí.

Hvězda a šipka mají černou linku ve zdrojovém WebP, ale na úvodní stránce se zobrazují růžovofialově díky CSS filtru. Jeho přesná naměřená hodnota je v `tokens.json`, `reference.css` a zdrojových datech. Manuál ukazuje stejný filtr bez přebarvení původních souborů. Kočka, taška a knihy se na úvodu zobrazují bez filtru.

## Starší podklady a pořadí autority

1. Současný živý web je zdroj pravdy.
2. Tento balíček je lokální záznam webu s datem kontroly a původem souborů.
3. `docs/source/1.png` až `8.png`, `docs/source/digitalni lektori.docx` a dosavadní `static/brand/` jsou předchozí podklady používané původní aplikací. Nejsou zadáním pro nové hlavní logo. Existence sekundární značky d_l v patičce současného webu je popsána výše; při jejím případném použití vycházet z aktuálního SVG, nikoli odhadovat shodu starých PNG. Původní soubory zůstávají zachované kvůli dohledatelnosti a běhu aplikace.
4. Excel zůstává funkčním a obsahovým podkladem, nikoli autoritou pro novou typografii či logo. Některé jeho barvy se s dnešním webem shodují.

## Původ a obnova

Přesné zdroje, velikosti a SHA-256 stažených originálů obsahuje `sources/asset-manifest.json`. Fontové licence jsou převzaté z oficiálního repozitáře Google Fonts; jejich URL jsou ve stejném seznamu. Ilustrace a logo jsou originální soubory z webu Digitálních lektorů, nikoli nově vytvořená díla.

`collect.cjs` umí znovu načíst referenční balíček pomocí Playwrightu. Spouští se po instalaci existujících vývojových závislostí z kořene projektu: `node docs/brand/collect.cjs`. Po obnově je nutné znovu vizuálně zkontrolovat změny a odpovídajícím způsobem aktualizovat manuál i tokeny. Snímky a automaticky zjištěná data samy nepřepisují schválené interpretační texty.
