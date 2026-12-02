# FB_PortaSicurezza – v0.4

Porta di sicurezza con comando di apertura (elettromagnete), pulsante di richiesta, consenso e spia.
Target **Siemens S7-1200**, linguaggio **SCL**, accesso ottimizzato. Collaudato in campo da sandro il 26/11/2026.

> La funzione di sicurezza (arresto macchina, categoria/PL) resta sul relè/modulo di sicurezza.
> Questo FB gestisce solo richiesta, sblocco, spia e diagnostica del feedback.

## Interfaccia

| Tipo | Nome | Tipo dato | Default | Descrizione |
|---|---|---|---|---|
| IN | `Richiesta` | Bool | | Pulsante richiesta apertura |
| IN | `OkApertura` | Bool | | Consenso apertura |
| IN | `PortaChiusa` | Bool | | Stato porta: 1 = chiusa |
| IN | `Feedback` | Bool | | Stato comando elettromagnete: 1 = comandato |
| IN | `Reset` | Bool | | Reset allarme |
| IN | `T_Richiesta` | Time | T#1S | Tempo pressione pulsante |
| IN | `T_Timeout` | Time | T#30S | Tempo max comando senza apertura porta |
| IN | `T_Feedback` | Time | T#1S | Tempo max discordanza feedback/comando |
| IN | `T_Lampeggio` | Time | T#500MS | Semiperiodo lampeggio spia |
| OUT | `Comando` | Bool | | Comando elettromagnete (apertura) |
| OUT | `Spia` | Bool | | Spia luminosa |
| OUT | `AllarmeFeedback` | Bool | | Feedback diverso dal comando |

## Stati (`#Stato`)

| Valore | Costante | Significato | Comando | Spia |
|---|---|---|---|---|
| 0 | `ST_RIPOSO` | Porta chiusa, nessuna richiesta | 0 | spenta |
| 1 | `ST_RICHIESTA` | Pulsante premuto, conteggio T_Richiesta | 0 | lampeggia |
| 2 | `ST_ATTESA_OK` | Richiesta accettata, attesa OkApertura | 0 | lampeggia |
| 3 | `ST_COMANDO` | Elettromagnete comandato | 1 | fissa |
| 4 | `ST_PORTA_APERTA` | Porta aperta fisicamente | 0 | fissa |

## Transizioni

| Da | A | Condizione |
|---|---|---|
| RIPOSO | PORTA_APERTA | `NOT PortaChiusa` |
| RIPOSO | RICHIESTA | `Richiesta AND NOT AllarmeFeedback` |
| RICHIESTA | ATTESA_OK | pulsante premuto per `T_Richiesta` |
| RICHIESTA | RIPOSO | pulsante rilasciato prima di `T_Richiesta` |
| ATTESA_OK | COMANDO | `OkApertura` |
| COMANDO | PORTA_APERTA | `NOT PortaChiusa` |
| COMANDO | RIPOSO | `T_Timeout` scaduto oppure `AllarmeFeedback` |
| PORTA_APERTA | RIPOSO | `PortaChiusa` |
| qualsiasi valore non previsto | RIPOSO | ramo `ELSE` del CASE |

## Allarme feedback
`AllarmeFeedback` va a 1 se `Feedback` è diverso da `Comando` per più di `T_Feedback`, in qualsiasi stato:
manca a comando attivo oppure resta presente a comando spento. Resta memorizzato fino a `Reset`
(se la discordanza persiste si riattiva subito). Con allarme attivo la richiesta non è accettata e COMANDO torna a RIPOSO.

## Note
- In ATTESA_OK l'FB aspetta l'Ok senza limite di tempo (nessun annullo previsto).
- Nessun filtro sullo stato porta.
- Lampeggio: il timer si riavvia tramite la statica `LampRiavvio` (Req. 2: mai leggere la Q di un timer nel suo IN).

## Struttura del codice (Req. 1)
Timer → Lampeggio → Allarme → Sequenza (CASE) → Uscite. Vedi [`standard/requisiti_programmazione.md`](../../standard/requisiti_programmazione.md).

## Schemi
- `statechart_porta_sicurezza.svg`
- `timechart_porta_sicurezza.svg` (disegnato su v0.2: allarme solo per feedback mancante)

## Registro versioni

| Versione | Modifica |
|---|---|
| 0.1 | Prima stesura: RIPOSO, RICHIESTA, ATTESA_OK, COMANDO |
| 0.2 | Stato PORTA_APERTA, AllarmeFeedback (feedback mancante), ingresso Reset |
| 0.3 | AllarmeFeedback anche per feedback presente a comando spento (XOR) |
| 0.4 | Corretto lampeggio: Q del timer non più letta nel suo IN |
