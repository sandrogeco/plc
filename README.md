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
- [`lib/protezioni/FB_PortaSicurezza`](lib/protezioni/FB_PortaSicurezza.md) v0.4 – porta di sicurezza con comando apertura, collaudata in campo.
- [`agenti/utility.md`](agenti/utility.md) – agente per livelli, isteresi, filtri a tempo su sensori.
- [`lib/utility/FB_LivelloNastro`](lib/utility/FB_LivelloNastro.md) v0.1 – livello min/max occupazione nastro con isteresi, anche con una sola fotocellula. Da collaudare.

## Import in TIA
I file `.scl` si importano come sorgenti esterne (Sorgenti esterne → Aggiungi nuova sorgente esterna → Genera blocchi dalla sorgente).
