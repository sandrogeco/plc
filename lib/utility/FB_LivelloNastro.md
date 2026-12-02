# FB_LivelloNastro – v0.1

Livello minimo/massimo di occupazione di un nastro trasportatore motorizzato, con fotocellula di minimo e di massimo, filtri a tempo e isteresi.
Funziona anche con una sola fotocellula. Target **Siemens S7-1200**, **SCL**, accesso ottimizzato. Agente: `utility`.

## Interfaccia

| Tipo | Nome | Tipo dato | Default | Descrizione |
|---|---|---|---|---|
| IN | `Marcia` | Bool | | Motore nastro in marcia (i tempi contano solo con Marcia) |
| IN | `FcMin` | Bool | | Fotocellula minimo: 1 = occupata |
| IN | `FcMax` | Bool | | Fotocellula massimo: 1 = occupata |
| IN | `HasFcMin` | Bool | TRUE | Fotocellula minimo presente |
| IN | `HasFcMax` | Bool | TRUE | Fotocellula massimo presente |
| IN | `T_OccMin` | Time | T#2S | FcMin occupata per questo tempo = minimo raggiunto |
| IN | `T_LibMin` | Time | T#2S | FcMin libera per questo tempo = sotto minimo |
| IN | `T_OccMax` | Time | T#2S | FcMax occupata per questo tempo = pieno |
| IN | `T_LibMax` | Time | T#2S | FcMax libera per questo tempo = non più pieno |
| OUT | `Minimo` | Bool | | Occupazione almeno al minimo |
| OUT | `Massimo` | Bool | | Nastro pieno |
| OUT | `OkRiempimento` | Bool | | 1 da sotto il minimo fino al massimo |
| OUT | `OkSvuotamento` | Bool | | 1 dal massimo fino a sotto il minimo (= NOT OkRiempimento) |

Fotocellula mancante: `FcX := FALSE`, `HasFcX := FALSE`.

## Stati (`#Stato`)

| Valore | Costante | Significato | Minimo | Massimo | OkRiempimento | OkSvuotamento |
|---|---|---|---|---|---|---|
| 0 | `ST_SOTTO_MIN` | FcMin libera | 0 | 0 | 1 | 0 |
| 1 | `ST_RIEMPIMENTO` | Tra min e max, in salita | 1 | 0 | 1 | 0 |
| 2 | `ST_SVUOTAMENTO` | Tra min e max, in discesa | 1 | 0 | 0 | 1 |
| 3 | `ST_PIENO` | FcMax occupata | 1 | 1 | 0 | 1 |

Minimo/Massimo valgono 0 se la relativa fotocellula non c'è.

## Transizioni

| Da | A | Condizione |
|---|---|---|
| SOTTO_MIN | RIEMPIMENTO | `NOT HasFcMin` (subito), oppure FcMin occupata per T_OccMin e c'è FcMax |
| SOTTO_MIN | SVUOTAMENTO | FcMin occupata per T_OccMin e manca FcMax |
| RIEMPIMENTO / SVUOTAMENTO | SOTTO_MIN | `HasFcMin` e FcMin libera per T_LibMin |
| RIEMPIMENTO / SVUOTAMENTO | PIENO | `HasFcMax` e FcMax occupata per T_OccMax |
| PIENO | SVUOTAMENTO | FcMax libera per T_LibMax e c'è FcMin |
| PIENO | RIEMPIMENTO | FcMax libera per T_LibMax e manca FcMin |
| valore non previsto | SOTTO_MIN | ramo `ELSE` del CASE |

## Note
- "Occupata/libera per T" = senza interruzioni: un pezzo che passa o un buco più corto del tempo non cambia lo stato.
- Tutti i tempi contano solo con `Marcia = 1`: a motore fermo il timer si azzera e lo stato resta com'è.
- Solo FcMax: alterna RIEMPIMENTO ↔ PIENO. Solo FcMin: alterna SOTTO_MIN ↔ SVUOTAMENTO. Nessuna fotocellula: resta in RIEMPIMENTO.
- All'avvio (`Stato = 0`) parte da SOTTO_MIN; con merce già sul nastro sale dopo i tempi di occupato.
- Nessun allarme previsto.

## Struttura del codice (Req. 1)
Timer → Sequenza (CASE) → Uscite. Nessun timer letto nel proprio IN (Req. 2). Vedi `standard/requisiti_programmazione.md`.

## Schemi
- `statechart_livello_nastro.svg` / `.png`
- `timechart_livello_nastro.svg` / `.png` (simulato con la stessa logica, generato da `genera_schemi_livello_nastro.py`)

## Registro versioni

| Versione | Modifica |
|---|---|
| 0.1 | Prima stesura (28/11/2026) |
