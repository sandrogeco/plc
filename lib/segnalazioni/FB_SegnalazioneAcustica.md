# FB_SegnalazioneAcustica – v0.1

Segnalazione acustica (sirena/buzzer) con abilitazione, suono fisso, suono impulsivo su clock esterno e tacitazione con ripresa a tempo.
Target **Siemens S7-1200**, linguaggio **SCL**, accesso ottimizzato. **Non ancora testato** (15/12/2026).

## Interfaccia

| Tipo | Nome | Tipo dato | Default | Descrizione |
|---|---|---|---|---|
| IN | `Abilita` | Bool | | Abilitazione segnalazione acustica |
| IN | `SuonoFisso` | Bool | | Richiesta suono continuo |
| IN | `SuonoImpulsivo` | Bool | | Richiesta suono intermittente |
| IN | `Clock` | Bool | | Clock per il suono intermittente (dato da fuori) |
| IN | `Tacita` | Bool | | Tacitazione (fronte di salita) |
| IN | `T_Ripresa` | Time | T#60S | Tempo dopo il quale la sirena tacitata riprende |
| OUT | `Sirena` | Bool | | Comando sirena/buzzer |

## Stati (`#Stato`)

| Valore | Costante | Significato | Sirena |
|---|---|---|---|
| 0 | `ST_RIPOSO` | Nessuna richiesta o non abilitata | 0 |
| 1 | `ST_FISSO` | Suono continuo | 1 |
| 2 | `ST_IMPULSIVO` | Suono intermittente | = `Clock` |
| 3 | `ST_TACITATA` | Tacitata, conta `T_Ripresa` | 0 |

## Transizioni (priorità: NOT Abilita > Tacita > SuonoFisso > SuonoImpulsivo)

| Da | A | Condizione |
|---|---|---|
| RIPOSO | FISSO | `Abilita AND SuonoFisso` |
| RIPOSO | IMPULSIVO | `Abilita AND SuonoImpulsivo AND NOT SuonoFisso` |
| FISSO | IMPULSIVO | `NOT SuonoFisso AND SuonoImpulsivo` |
| IMPULSIVO | FISSO | `SuonoFisso` |
| FISSO / IMPULSIVO | TACITATA | fronte `Tacita` |
| TACITATA | FISSO | `T_Ripresa` scaduto `AND SuonoFisso` |
| TACITATA | IMPULSIVO | `T_Ripresa` scaduto `AND SuonoImpulsivo AND NOT SuonoFisso` |
| FISSO / IMPULSIVO / TACITATA | RIPOSO | `NOT Abilita`, oppure nessuna richiesta |
| valore non previsto | RIPOSO | ramo `ELSE` del CASE |

## Note
- In TACITATA nuove richieste e nuovi Tacita non cambiano niente: si aspetta `T_Ripresa` (proposta, da confermare).
- Se le richieste finiscono durante la tacitazione si torna a RIPOSO: il prossimo evento suona subito.
- Il clock è esterno (clock memory CPU o lampeggio comune): l'FB lo copia sull'uscita in IMPULSIVO.

## Struttura del codice (Req. 1)
Fronti/Timer → Sequenza (CASE) → Uscite. Vedi [`standard/requisiti_programmazione.md`](../../standard/requisiti_programmazione.md).

## Schemi
- `statechart_segnalazione_acustica.svg`
- `timechart_segnalazione_acustica.svg` (simulato con la stessa logica, `genera_schemi_segnalazione_acustica.py`)

## Registro versioni

| Versione | Modifica |
|---|---|
| 0.1 | Prima stesura: RIPOSO, FISSO, IMPULSIVO, TACITATA con ripresa a T_Ripresa |
