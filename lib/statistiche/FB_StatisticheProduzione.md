# FB_StatisticheProduzione – v0.2

Statistiche di produzione di una macchina: pezzi prodotti, scarti per tipo (4 tipi) e totali, pezzi buoni (prodotti meno scarti), tempi per stato macchina, velocità in pz/min.
L'FB osserva e basta: non comanda nulla e non genera allarmi. Contatori e tempi sono ritentivi.
Target **Siemens S7-1200**, **SCL**, accesso ottimizzato. Agente: `statistiche`.

## Interfaccia
| Tipo | Nome | Tipo dato | Default | Descrizione |
|---|---|---|---|---|
| IN | `PezzoProdotto` | Bool | | Impulso pezzo prodotto, buono o scarto (conta sul fronte di salita) |
| IN | `Scarto1`…`Scarto4` | Bool | | Impulso scarto di tipo 1…4 (fronte di salita) |
| IN | `ResetProdotti` | Bool | | Azzera `PezziProdotti` (a livello) |
| IN | `ResetScartiTotali` | Bool | | Azzera `ScartiTotali` (a livello) |
| IN | `ResetScarto1`…`ResetScarto4` | Bool | | Azzera `Scarti1`…`Scarti4` (a livello) |
| IN | `InMarcia` | Bool | | Macchina in produzione |
| IN | `Automatico` | Bool | | Macchina in automatico |
| IN | `AllarmePresente` | Bool | | Riepilogo allarmi macchina |
| IN | `Clock1Hz` | Bool | | Bit 1 Hz dei merker di clock CPU (base tempi) |
| IN | `ResetTempi` | Bool | | Azzera tutti i tempi (a livello) |
| IN | `FinestraVelocita` | Int | 60 | Finestra di calcolo della velocità [s] |
| OUT | `PezziProdotti` | DInt | | Pezzi prodotti (buoni + scarti) |
| OUT | `PezziBuoni` | DInt | | `PezziProdotti` − `ScartiTotali`, minimo 0 |
| OUT | `ScartiTotali` | DInt | | Scarti di tutti i tipi |
| OUT | `Scarti1`…`Scarti4` | DInt | | Scarti per tipo |
| OUT | `TempoMarcia` | DInt | | [s] |
| OUT | `TempoAttesa` | DInt | | [s] |
| OUT | `TempoAllarme` | DInt | | [s] |
| OUT | `TempoFermo` | DInt | | [s] |
| OUT | `Velocita` | Real | | Velocità macchina [pz/min] |
| OUT | `StatoMacchina` | Int | | Copia di `#Stato` per il pannello |

## Stato macchina (`#Stato`)
Ricalcolato a ogni ciclo dagli ingressi (non è una sequenza). Priorità dall'alto:
| Valore | Costante | Condizione | Tempo |
|---|---|---|---|
| 3 | `ST_ALLARME` | `AllarmePresente` | `TempoAllarme` |
| 2 | `ST_MARCIA` | `InMarcia` | `TempoMarcia` |
| 1 | `ST_ATTESA` | `Automatico` e non in marcia | `TempoAttesa` |
| 0 | `ST_FERMA` | tutto il resto | `TempoFermo` |

A ogni fronte di `Clock1Hz` si aggiunge 1 s al tempo dello stato attuale: la somma dei quattro tempi è il tempo totale dall'ultimo `ResetTempi`.

## Note
- Tutti gli impulsi (pezzi, scarti, clock) contano sul fronte di salita, fatto dentro l'FB.
- `ScartiTotali` sale di 1 per ogni fronte di `Scarto1`…`Scarto4`. Ha un suo reset, indipendente da quelli per tipo. Tipi non usati: ingresso a FALSE.
- `PezziBuoni` non ha un contatore suo: è `PezziProdotti` − `ScartiTotali`. Ha senso se i due si azzerano insieme (stesso bit su `ResetProdotti` e `ResetScartiTotali`); se la differenza è negativa vale 0.
- Ogni scarto deve dare anche l'impulso `PezzoProdotto`.
- I reset sono a livello: finché sono a 1 il contatore resta a 0. Un pezzo nello stesso ciclo del reset viene contato dopo il reset.
- Velocità = pezzi prodotti contati in `FinestraVelocita` secondi × 60 / `FinestraVelocita`. Si aggiorna a fine finestra (ogni 60 s di default) e vale 0 dopo una finestra senza pezzi. Non è ritentiva.
- Ritenzione: contatori e tempi sono in `VAR RETAIN`; le uscite ne sono la copia.
- Base tempi: abilitare in CPU il byte dei merker di clock e collegare il bit 1 Hz (es. `%M0.5` se il byte è MB0).

## Struttura del codice (Req. 1)
Fronti → Reset → Stato macchina → Conteggio pezzi → Tempi → Velocità → Uscite. Nessun timer. Vedi `../../standard/requisiti_programmazione.md`.

## Registro versioni
| Versione | Modifica |
|---|---|
| 0.1 | Prima stesura (14/12/2026) |
| 0.2 | `PezzoBuono` → `PezzoProdotto`, nuovo `PezziProdotti`; `PezziBuoni` = prodotti − scarti totali; `ResetBuoni` → `ResetProdotti`; velocità sui soli prodotti (14/12/2026) |
