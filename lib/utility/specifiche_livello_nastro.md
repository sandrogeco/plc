# FB_LivelloNastro – specifiche (proposta v0.1, 28/11/2026)

Stato: proposta 3 approvata da sandro, programmata in `FB_LivelloNastro.scl` v0.1.

## Richiesta di sandro
Nastro trasportatore motorizzato con fotocellula di minimo e di massimo; timeout che danno livello minimo e massimo con isteresi.
Deve funzionare anche con una sola delle due fotocellule.

## Risposte di sandro (28/11/2026)
1. I tempi contano solo con il motore in marcia: sì.
2. Tempi separati per minimo e massimo: sì.
3. Al posto di `Richiesta`: due uscite complementari `OkRiempimento` / `OkSvuotamento` con isteresi.
4. Fotocellule 1 = occupata: sì.

## Interfaccia (proposta 3)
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

## Stati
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
| valore non previsto | SOTTO_MIN | ramo `ELSE` |

Tutti i tempi contano solo con `Marcia = 1`; a motore fermo lo stato resta congelato.

Schemi: `statechart_livello_nastro.svg`, `timechart_livello_nastro.svg` (generati da `genera_schemi_livello_nastro.py`).
