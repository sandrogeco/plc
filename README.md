# plc

Libreria e standard per la programmazione PLC Siemens (TIA Portal, SCL, S7-1200).

| Cartella | Contenuto |
|---|---|
| `standard/` | Requisiti di programmazione e convenzioni comuni |
| `agenti/` | Definizioni degli agenti Claude (es. `protezioni.md`, subagent Claude Code) |
| `lib/` | FB generici riutilizzabili, ognuno con la sua documentazione |
| `progetti/<commessa>/` | Codice specifico di commessa |

## Contenuto attuale
- [`standard/requisiti_programmazione.md`](standard/requisiti_programmazione.md) – Req. 1 struttura FB banalmente debuggabile, Req. 2 mai leggere la Q di un timer nel suo IN.
- [`agenti/protezioni.md`](agenti/protezioni.md) – agente per porte, carter, barriere. Da copiare in `.claude/agents/`.
- [`agenti/spie_segnalazioni.md`](agenti/spie_segnalazioni.md) – agente per torre luminosa, sirena/buzzer, spie e lampeggi.
- [`lib/protezioni/FB_PortaSicurezza`](lib/protezioni/FB_PortaSicurezza.md) v0.4 – porta di sicurezza con comando apertura, collaudata in campo.
- [`lib/tracking/`](lib/tracking/Tracking_Flaconi.md) v0.3 – tracking flaconi su nastro con encoder: fotocellula di ingresso, wrapper di stazione generico, uscita/scarto, uscita con pistone di scarto. Primo funzionamento ok in TIA.
- [`lib/utility/FB_PuliziaNastro`](lib/utility/FB_PuliziaNastro.md) v0.3 – pulizia nastro a tempo con cancello ingresso, uscita aperta e attesa stop nastro, `NastroPulito` InOut, sporco all'accensione; da collaudare.

- [`lib/segnalazioni/FB_SegnalazioneAcustica`](lib/segnalazioni/FB_SegnalazioneAcustica.md) v0.1 – segnalazione acustica: abilitazione, suono fisso, suono impulsivo su clock esterno, tacitazione con ripresa dopo T_Ripresa; non ancora testato.

## Import in TIA
I file `.scl` si importano come sorgenti esterne (Sorgenti esterne → Aggiungi nuova sorgente esterna → Genera blocchi dalla sorgente).
