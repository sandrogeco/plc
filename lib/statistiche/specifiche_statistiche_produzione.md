# FB_StatisticheProduzione – specifiche (bozza v0.1, 14/12/2026)

Stato: **bozza da confermare**. Nessun codice finché sandro non risponde alle domande aperte. Agente: `statistiche`.

## Richiesta di sandro
FB per le statistiche di produzione (14/12/2026). Nessun dettaglio ancora: sotto la proposta minima.

## Proposta
Un'istanza per macchina (o stazione). Riceve impulsi pezzo e segnali di stato, accumula contatori e tempi del periodo corrente (turno), calcola cadenza e OEE. `Azzera` chiude il periodo.

### Stato macchina (`#Stato`), un secondo = un solo contatore
Priorità (dall'alto):
| Valore | Costante | Condizione | Contatore |
|---|---|---|---|
| 3 | `ST_ALLARME` | `AllarmePresente` | `TempoAllarme` |
| 2 | `ST_MARCIA` | `InMarcia` | `TempoMarcia` |
| 1 | `ST_ATTESA` | `Automatico` e non in marcia (mancanza pezzi / uscita piena) | `TempoAttesa` |
| 0 | `ST_FERMA` | tutto il resto (manuale, ciclo fermo) | `TempoFermo` |

Non è una sequenza: `#Stato` è ricalcolato ogni ciclo dagli ingressi, serve solo per il debug (Req. 1) e per sapere su quale contatore va il secondo.

### Interfaccia proposta
| Tipo | Nome | Tipo dato | Default | Descrizione |
|---|---|---|---|---|
| IN | `PezzoBuono` | Bool | | Impulso pezzo buono (conta sul fronte di salita) |
| IN | `PezzoScarto` | Bool | | Impulso pezzo scartato (fronte di salita) |
| IN | `InMarcia` | Bool | | Macchina in produzione |
| IN | `Automatico` | Bool | | Macchina in automatico (per distinguere ATTESA da FERMA) |
| IN | `AllarmePresente` | Bool | | Riepilogo allarmi macchina |
| IN | `Clock1Hz` | Bool | | Bit 1 Hz dei merker di clock della CPU (base tempi) |
| IN | `TempoCicloTeorico` | Real | 1.0 | Tempo ciclo nominale [s/pz], per la Prestazione |
| IN | `Azzera` | Bool | | Fine periodo: copia in "precedente" e azzera (fronte di salita) |
| OUT | `PezziBuoni` | DInt | | Pezzi buoni del periodo |
| OUT | `PezziScarto` | DInt | | Pezzi scartati del periodo |
| OUT | `PezziTotali` | DInt | | Buoni + scarti |
| OUT | `TempoMarcia` | DInt | | [s] |
| OUT | `TempoAttesa` | DInt | | [s] |
| OUT | `TempoAllarme` | DInt | | [s] |
| OUT | `TempoFermo` | DInt | | [s] |
| OUT | `CadenzaMedia` | Real | | Pezzi totali / TempoMarcia [pz/min] |
| OUT | `Disponibilita` | Real | | TempoMarcia / (TempoMarcia + TempoAttesa + TempoAllarme) [0..1] |
| OUT | `Prestazione` | Real | | PezziTotali × TempoCicloTeorico / TempoMarcia [0..1] |
| OUT | `Qualita` | Real | | PezziBuoni / PezziTotali [0..1] |
| OUT | `OEE` | Real | | Disponibilita × Prestazione × Qualita [0..1] |
| OUT | `PrecPezziBuoni`, `PrecPezziScarto`, `PrecOEE` | | | Valori del periodo precedente (copiati su `Azzera`) |

Note di calcolo:
- Il tempo FERMA non entra nella Disponibilità (macchina non pianificata per produrre). Da confermare.
- Denominatore 0 → indice 0. `Prestazione` limitata a 1.0? (vedi domande).
- Base tempi: fronte di salita di `Clock1Hz` (merker di clock della CPU, nessuna deriva). Alternativa: TON da 1 s che si riavvia (Req. 2), con piccola deriva di una scansione al secondo.

### Struttura codice (Req. 1)
Fronti (pezzi, clock, azzera) → Azzeramento → Stato macchina (IF a priorità) → Conteggi (+1 sul contatore dello stato a ogni secondo) → Indici e uscite in fondo.

## Domande aperte per sandro
1. **Macchina/stazione**: per quale impianto? Da dove arrivano gli impulsi pezzo buono/scarto (es. `FB_TrkUscitaScarto.Uscito` con/senza `Scartato`, sensore, fine ciclo)?
2. **Statistiche volute**: va bene la lista sopra (contapezzi, 4 tempi, cadenza, OEE)? Qualcosa da togliere o aggiungere (es. cadenza istantanea, numero fermate, contatore totale mai azzerato)?
3. **Stati macchina**: quali segnali esistono per marcia, automatico, allarme presente? Serve distinguere "attesa a monte" (mancanza pezzi) da "attesa a valle" (uscita piena)?
4. **Azzeramento**: solo manuale da pannello, oppure automatico a orari di cambio turno (lettura orologio CPU)? Serve il "periodo precedente"?
5. **Ritenzione**: i contatori devono sopravvivere allo spegnimento?
6. **Base tempi**: c'è il byte dei merker di clock abilitato in CPU (bit 1 Hz)? Altrimenti uso un TON da 1 s.
7. **Indici**: in 0..1 o in %? `TempoCicloTeorico` fisso o da pannello?

## Risposte di sandro (14/12/2026)
1. Impulsi pezzo come ingressi dell'FB, sempre con fronte di salita interno.
2. Statistiche: pezzi buoni e scarti, scarti divisi per tipo generico oltre al totale. Niente indici (OEE, disponibilità...), niente storici. Ogni contatore di pezzi ha il suo reset, i tempi cumulati un solo reset.
3. Marcia, automatico, allarme presente: bit in ingresso.
4. Azzeramenti: bit in ingresso.
5. Contatori ritentivi. Base tempi: bit in ingresso (clock 1 Hz).
6. Indici: non interessano.
7. In più: velocità macchina in pz/min.

Programmato in `FB_StatisticheProduzione.scl` v0.1: vedi `FB_StatisticheProduzione.md`. Ipotesi da confermare: 4 tipi di scarto; velocità su finestra di 60 s.

## Richiesta v0.2 (sandro, 14/12/2026)
Ingresso pezzi prodotti al posto dei pezzi buoni; i buoni si ricavano per sottrazione (prodotti − scarti totali).
