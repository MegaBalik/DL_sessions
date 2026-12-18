# Otevřené otázky

[Specifikace](README.md) · [Rozhodnutí](rozhodnuti.md) · [Změny](zmeny.md)

## Produkt

| ID | Otázka | Další krok |
| --- | --- | --- |
| Q01 | Jak ověříme, že se zápisník používá snáz? | Cílem je zjednodušit práci z karty studenta. Při zkoušce prototypu ověřit W05 jedním kliknutím ze seznamu, W07 dvěma kliknutími z Karty a W11 bez kreditu nejvýše dvěma kliknutími. Porovnat i chyby a potřebu nápovědy. |
| Q02 | Potřebují lektoři import z Excelu? | Radim zjistí od Íčka, jak lektoři sešit používají. Pokud bude import užitečný, vyřešíme rozpoznání stejných studentů a lekcí při opakovaném importu. |
| Q09 | Potřebují lektoři, jejichž mateřštinou je španělština, také španělskou verzi rozhraní? | Zjistit u Íčka, kolik takových lektorů bude zápisník používat a zda jim vyhovuje čeština. Předmětem výuky je vždy španělština bez ohledu na jazyk rozhraní. |
| Q10 | Potřebuje lektor na kartě studenta samostatný odkaz na společnou tabuli? | Při přípravě na lekci (W05) ověřit, zda se studentem používá stálou tabuli a odkud ji otevírá. Zatím odkaz na kartě nebude. |

## Po konsolidaci

Následující návrhy z 18. 12. 2026 čekají na rozhodnutí. [Mapa](mapa.md) je odlišuje od schválených cest.

| ID | Co chybí | Doporučené řešení k diskusi |
| --- | --- | --- |
| Q13 | Kde lektor najde služby bez studenta, včetně již zaplacených, a opraví jejich úhradu? W16, W17, W19, W22 | Přidat do hlavní navigace **Služby**. Detail otevřít i z Nezaplaceno. U externí služby umožnit opravit údaje platby a po potvrzení smazat celou související úhradu. Nenechávat volný kredit bez studenta. |
| Q14 | Jak pokračovat z nové, dosud neuložené lekce do Financí při nedostatečném kreditu? W07, W11, W14 | Nabídnout **Uložit lekci a přejít do Financí**. Po úspěšném uložení otevřít vybranou lekci bez automatické úhrady. Při zrušení zachovat rozepsaný formulář. |
| Q15 | Jaké datum má nová platba při zpětném zápisu? W07, W11, W19, W21 | U dnešní lekce zachovat rychlou úhradu s dnešním datem. U staršího zápisu nabídnout upravitelné datum přijetí s výchozím dneškem. Při čerpání kreditu zůstane datum původní platby. |
| Q16 | Jak obnovit přístup, ověřit změnu e-mailu a co přesně znamená zrušení účtu s historií? W25, W27 | Před veřejným spuštěním dohodnout obnovu hesla, ověření adresy, potvrzení totožnosti a rozsah odstranění dat, fotky a konceptů. Rozlišit živá data a zálohy. |

## Před nasazením

**Q07 · Obnova při ztrátě serveru.** Záloha bude na jiném serveru. Zbývá nastavit zálohování, určit přípustnou ztrátu dat a dobu obnovy a vyzkoušet obnovu ze zálohy.

## K pozdějšímu řešení

- **W24 · Export dat (F10)** – Podle [D24](rozhodnuti.md#d24) je celý export odložený. Při návratu k tématu rozhodnout, jaké údaje potřebuje lektor odnést a v jakém formátu. Import z Excelu zůstává samostatnou otázkou Q02.

## Odloženo do návrhu modulu kalendáře

- **Q03** – Jak pracovat s časy, opakováním a změnami událostí v externím kalendáři? Volitelný čas u odučené lekce už řeší [D07](rozhodnuti.md).
- **Q05** – Zda a jak posílat notifikace. Do té doby žádné notifikace.

## Uzavřené otázky

- **Q12 · 18. 12. 2026** – Částečné úhrady i doplatky řeší lektor pouze ve Financích. Z Karty lze přejít přímo k dané lekci ve Financích. [D17](rozhodnuti.md#d17)
- **Q11 · 18. 12. 2026** – Rychlá úhrada jedné lekce používá novou nebo existující platbu. Stav Zaplaceno otevírá příslušnou platbu či platby ve Financích. [D14](rozhodnuti.md#d14)
- **Q08 · 18. 12. 2026** – Každá zapsaná lekce je odučená. Storno bez poplatku se nezapisuje, poplatek patří do ostatních služeb. [D09](rozhodnuti.md#d09)
- Q04 a Q06 byly vyřazeny 18. 12. 2026. Viz [rozhodnutí D08](rozhodnuti.md#d08).
