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
- [`agenti/statistiche.md`](agenti/statistiche.md) – agente per FB di statistiche di produzione (contapezzi, tempi, OEE).
- [`lib/protezioni/FB_PortaSicurezza`](lib/protezioni/FB_PortaSicurezza.md) v0.4 – porta di sicurezza con comando apertura, collaudata in campo.
- [`lib/utility/FB_PuliziaNastro`](lib/utility/FB_PuliziaNastro.md) v0.3 – pulizia nastro a tempo con cancello ingresso, uscita aperta e attesa stop nastro, `NastroPulito` InOut, sporco all'accensione; da collaudare.
- [`lib/statistiche/FB_StatisticheProduzione`](lib/statistiche/FB_StatisticheProduzione.md) v0.2 – pezzi prodotti, scarti per tipo e totali, buoni per differenza, tempi per stato macchina, velocità pz/min; da collaudare.

## Import in TIA
I file `.scl` si importano come sorgenti esterne (Sorgenti esterne → Aggiungi nuova sorgente esterna → Genera blocchi dalla sorgente).
