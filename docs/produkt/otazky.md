# Otevřené otázky

[Specifikace](README.md) · [Rozhodnutí](rozhodnuti.md) · [Změny](zmeny.md)

## Produkt

Podle [D29](rozhodnuti.md#d29) jsou Q02 a Q10 odloženy. K Q09 je rozhodnuta čeština a příprava na překlady. Zbývá zjistit poptávku po konkrétním překladu.

| ID | Otázka | Další krok |
| --- | --- | --- |
| Q01 | Jak ověříme, že se zápisník používá snáz? | Cílem je zjednodušit práci z karty studenta. Při zkoušce prototypu ověřit W05 jedním kliknutím ze seznamu, W07 dvěma kliknutími z Karty a W11 bez kreditu nejvýše dvěma kliknutími. Porovnat i chyby a potřebu nápovědy. |
| Q02 | Potřebují lektoři import z Excelu? | Radim zjistí od Íčka, jak lektoři sešit používají. Pokud bude import užitečný, vyřešíme rozpoznání stejných studentů a lekcí při opakovaném importu. |
| Q09 | Potřebují lektoři, jejichž mateřštinou je španělština, také španělskou verzi rozhraní? | Zjistit u Íčka, kolik takových lektorů bude zápisník používat a zda jim vyhovuje čeština. Předmětem výuky je vždy španělština bez ohledu na jazyk rozhraní. |
| Q10 | Potřebuje lektor na kartě studenta samostatný odkaz na společnou tabuli? | Při přípravě na lekci (W05) ověřit, zda se studentem používá stálou tabuli a odkud ji otevírá. Zatím odkaz na kartě nebude. |

## Před nasazením

**Q07 · Obnova při ztrátě serveru.** Záloha bude na jiném serveru. Zbývá nastavit zálohování, určit přípustnou ztrátu dat a dobu obnovy a vyzkoušet obnovu ze zálohy. Stanovit dobu uchování záloh a ověřit, že obnovení zálohy nevrátí zrušený účet do provozu.

## K pozdějšímu řešení

- **W24 · Export dat (F10)** – Podle [D24](rozhodnuti.md#d24) je celý export odložený. Při návratu k tématu rozhodnout, jaké údaje potřebuje lektor odnést a v jakém formátu. Import z Excelu zůstává samostatnou otázkou Q02.

## Odloženo do návrhu modulu kalendáře

- **Q03** – Jak pracovat s časy, opakováním a změnami událostí v externím kalendáři? Volitelný čas u odučené lekce už řeší [D07](rozhodnuti.md).
- **Q05** – Zda a jak posílat notifikace. Do té doby žádné notifikace.

## Uzavřené otázky

- **Q16 · 18. 12. 2026** – Ověření e-mailu a obnova hesla ano. Přihlašovací e-mail zatím pouze ke čtení. [Zrušení účtu](README.md#zrušení-účtu) v šesti krocích bez ochranné lhůty. [D27](rozhodnuti.md#d27) a [D28](rozhodnuti.md#d28)

- **Q13–Q15 · 18. 12. 2026** – Služby v hlavní navigaci, uložení lekce před přechodem do Financí a datum zpětně zapsané úhrady. [D26](rozhodnuti.md#d26)

- **Q12 · 18. 12. 2026** – Částečné úhrady i doplatky řeší lektor pouze ve Financích. Z Karty lze přejít přímo k dané lekci ve Financích. [D17](rozhodnuti.md#d17)
- **Q11 · 18. 12. 2026** – Rychlá úhrada jedné lekce používá novou nebo existující platbu. Stav Zaplaceno otevírá příslušnou platbu či platby ve Financích. [D14](rozhodnuti.md#d14)
- **Q08 · 18. 12. 2026** – Každá zapsaná lekce je odučená. Storno bez poplatku se nezapisuje, poplatek patří do ostatních služeb. [D09](rozhodnuti.md#d09)
- Q04 a Q06 byly vyřazeny 18. 12. 2026. Viz [rozhodnutí D08](rozhodnuti.md#d08).
