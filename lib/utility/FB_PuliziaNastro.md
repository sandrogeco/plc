# FB_PuliziaNastro – v0.4

Pulizia di un nastro trasportatore con pezzi da smaltire. All'accensione il nastro è sempre da pulire.
Con `Pulisci` il nastro parte e l'uscita si apre; il cancello d'ingresso si chiude appena la fotocellula d'ingresso si libera; il nastro va per un tempo impostabile, si ferma, e dopo `T_AttesaStopNastro` il cancello si riapre e `NastroPulito` = 1.
`NastroPulito` è un InOut: resta a 1 finché `ResetPulito` o una scrittura a 0 da fuori dicono che il nastro è di nuovo sporco.
Target **Siemens S7-1200**, **SCL**, accesso ottimizzato. Agente: `utility`.

## Interfaccia
| Tipo | Nome | Tipo dato | Default | Descrizione |
|---|---|---|---|---|
| IN | `Pulisci` | Bool | | Avvia la pulizia se il nastro non è pulito (a livello) |
| IN | `ResetPulito` | Bool | | Nastro non più pulito |
| IN | `FtcIngresso` | Bool | | Fotocellula ingresso (al cancello): 1 = pezzo presente |
| IN | `FtcUscita` | Bool | | Fotocellula uscita: 1 = pezzo presente |
| IN | `HasFtcUscita` | Bool | FALSE | Fotocellula uscita presente (di solito assente) |
| IN | `T_Pulizia` | Time | T#10S | Marcia dopo la chiusura del cancello (con FtcUscita libera) |
| IN | `T_AttesaStopNastro` | Time | T#2S | Attesa a nastro fermo prima di riaprire il cancello |
| OUT | `MarciaNastro` | Bool | | Comando motore nastro |
| OUT | `ChiudiCancello` | Bool | | Comando chiusura cancello ingresso |
| OUT | `ApriUscita` | Bool | | Comando apertura uscita |
| OUT | `PuliziaInCorso` | Bool | | Pulizia in corso (da Pulisci a cancello riaperto) |
| IN_OUT | `NastroPulito` | Bool | | Nastro pulito; messo a 0 da fuori = nastro sporco |

## Stati (`#Stato`)
| Valore | Costante | Significato | MarciaNastro | ApriUscita | ChiudiCancello | PuliziaInCorso | NastroPulito |
|---|---|---|---|---|---|---|---|
| 0 | `ST_SPORCO` | Da pulire (anche all'accensione) | 0 | 0 | 0 | 0 | 0 |
| 1 | `ST_ATTESA_CANCELLO` | Nastro in marcia, attesa FtcIngresso libera | 1 | 1 | 0 | 1 | 0 |
| 2 | `ST_SVUOTAMENTO` | Cancello chiuso, conta T_Pulizia | 1 | 1 | 1 | 1 | 0 |
| 3 | `ST_ATTESA_STOP` | Nastro fermo, cancello ancora chiuso | 0 | 1 | 1 | 1 | 0 |
| 4 | `ST_PULITO` | Pulizia finita | 0 | 0 | 0 | 0 | 1 |

## Transizioni
| Da | A | Condizione |
|---|---|---|
| SPORCO | ATTESA_CANCELLO | `Pulisci` |
| ATTESA_CANCELLO | SVUOTAMENTO | `NOT FtcIngresso` |
| SVUOTAMENTO | ATTESA_STOP | FtcUscita libera per T_Pulizia (senza FtcUscita: T_Pulizia) |
| ATTESA_STOP | PULITO | T_AttesaStopNastro |
| PULITO | SPORCO | `ResetPulito`, oppure `NastroPulito` messo a 0 da fuori |
| valore non previsto | SPORCO | ramo `ELSE` |

## Note
- All'accensione `#Stato` (statica non ritentiva) riparte da 0 = SPORCO: la pulizia serve sempre, anche se il bit collegato a `NastroPulito` è ritentivo.
- `NastroPulito` è scritto dall'FB in fondo (= Stato PULITO). Metterlo a 0 da fuori equivale a `ResetPulito`; un 1 scritto da fuori viene ignorato.
- `Pulisci` è a livello e conta solo da SPORCO: se resta a 1, la pulizia riparte appena il nastro torna sporco. Durante la pulizia è ignorato.
- Il cancello si chiude sul fronte di discesa di FtcIngresso, o subito se è già libera. Si riapre dopo T_AttesaStopNastro a nastro fermo; durante l'attesa l'uscita resta aperta.
- T_Pulizia conta dalla chiusura del cancello. Di solito FtcUscita manca (`FtcUscita := FALSE`, `HasFtcUscita := FALSE`): tempo fisso. Se c'è, ogni pezzo in uscita riavvia il tempo.
- Nessun allarme, nessun ingresso di arresto (decisione di sandro, 10/12/2026).

## Struttura del codice (Req. 1)
Timer → Sequenza (CASE) → Uscite. Nessun timer letto nel proprio IN (Req. 2). Vedi [`standard/requisiti_programmazione.md`](../../standard/requisiti_programmazione.md).

## Schemi
- `statechart_pulizia_nastro.svg` / `.png`
- `timechart_pulizia_nastro.svg` / `.png` (simulato con la stessa logica, generato da `genera_schemi_pulizia_nastro.py`)

## Registro versioni

| Versione | Modifica |
|---|---|
| 0.1 | Prima stesura (10/12/2026) |
| 0.2 | Sporco all'accensione; `Avvio` → `Pulisci` (a livello, solo da SPORCO); `NastroOk` → `NastroPulito` VAR_IN_OUT; nuovo ingresso `ResetPulito`; `HasFtcUscita` default FALSE (10/12/2026) |
| 0.3 | Nuovo stato `ATTESA_STOP` (4 = PULITO): dopo T_Pulizia il nastro si ferma e il cancello si riapre dopo `T_AttesaStopNastro` (10/12/2026) |
| 0.4 | Nuova uscita `PuliziaInCorso` = stati ATTESA_CANCELLO, SVUOTAMENTO, ATTESA_STOP (14/12/2026) |
