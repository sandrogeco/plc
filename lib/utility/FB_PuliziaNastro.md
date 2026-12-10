# FB_PuliziaNastro – v0.1

Pulizia di un nastro trasportatore con pezzi da smaltire: avviata la pulizia il nastro parte e l'uscita si apre, il cancello d'ingresso si chiude appena la fotocellula d'ingresso si libera, il nastro va per un tempo impostabile e poi dà `NastroOk`.
Target **Siemens S7-1200**, **SCL**, accesso ottimizzato. Agente: `utility`.

## Interfaccia
| Tipo | Nome | Tipo dato | Default | Descrizione |
|---|---|---|---|---|
| IN | `Avvio` | Bool | | Avvio pulizia (fronte di salita) |
| IN | `FtcIngresso` | Bool | | Fotocellula ingresso (al cancello): 1 = pezzo presente |
| IN | `FtcUscita` | Bool | | Fotocellula uscita: 1 = pezzo presente |
| IN | `HasFtcUscita` | Bool | FALSE | Fotocellula uscita presente (di solito assente) |
| IN | `T_Pulizia` | Time | T#10S | Marcia con FtcUscita libera dopo la chiusura del cancello |
| OUT | `MarciaNastro` | Bool | | Comando motore nastro |
| OUT | `ChiudiCancello` | Bool | | Comando chiusura cancello ingresso |
| OUT | `ApriUscita` | Bool | | Comando apertura uscita |
| OUT | `NastroOk` | Bool | | Nastro pulito |

## Stati (`#Stato`)
| Valore | Costante | Significato | MarciaNastro | ApriUscita | ChiudiCancello | NastroOk |
|---|---|---|---|---|---|---|
| 0 | `ST_RIPOSO` | Accensione, mai pulito | 0 | 0 | 0 | 0 |
| 1 | `ST_ATTESA_CANCELLO` | Nastro in marcia, attesa FtcIngresso libera | 1 | 1 | 0 | 0 |
| 2 | `ST_SVUOTAMENTO` | Cancello chiuso, conta T_Pulizia | 1 | 1 | 1 | 0 |
| 3 | `ST_PULITO` | Pulizia finita | 0 | 0 | 0 | 1 |

## Transizioni
| Da | A | Condizione |
|---|---|---|
| RIPOSO / PULITO | ATTESA_CANCELLO | fronte di salita `Avvio` |
| ATTESA_CANCELLO | SVUOTAMENTO | `NOT FtcIngresso` |
| SVUOTAMENTO | PULITO | FtcUscita libera per T_Pulizia (senza FtcUscita: T_Pulizia) |
| valore non previsto | RIPOSO | ramo `ELSE` |

## Note
- Avvio conta solo sul fronte di salita; ripetuto durante la pulizia è ignorato.
- Il cancello si chiude sul fronte di discesa di FtcIngresso, o subito se all'avvio è già libera. Si riapre a fine pulizia.
- T_Pulizia conta dalla chiusura del cancello, solo con FtcUscita libera: ogni pezzo in uscita riavvia il tempo. Senza FtcUscita (`FtcUscita := FALSE`, `HasFtcUscita := FALSE`) il tempo è fisso.
- NastroOk vale 0 all'accensione e durante la pulizia, 1 a pulizia finita fino all'avvio successivo.
- Nessun allarme, nessun ingresso di arresto.

## Decisioni di sandro (10/12/2026)
1. FtcUscita quasi mai presente: `HasFtcUscita` di default FALSE, quindi T_Pulizia fisso dalla chiusura del cancello. Se c'è, ogni pezzo in uscita riavvia il tempo.
2. Arresto a metà pulizia: non serve.
3. Nessun allarme.

## Struttura del codice (Req. 1)
Timer → Fronte Avvio → Sequenza (CASE) → Uscite. Nessun timer letto nel proprio IN (Req. 2). Vedi [`standard/requisiti_programmazione.md`](../../standard/requisiti_programmazione.md).

## Schemi
- `statechart_pulizia_nastro.svg` / `.png`
- `timechart_pulizia_nastro.svg` / `.png` (simulato con la stessa logica, generato da `genera_schemi_pulizia_nastro.py`)

## Registro versioni

| Versione | Modifica |
|---|---|
| 0.1 | Prima stesura (10/12/2026) |
