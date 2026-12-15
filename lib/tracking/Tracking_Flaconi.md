# Tracking flaconi su nastro – v0.6

Tracking a buffer circolare dei flaconi su un nastro con encoder e fotocellula di ingresso, con più stazioni identiche in parallelo: ogni flacone viene lavorato dalla prima stazione libera che incontra, e all'uscita si ha l'esito.
Target **Siemens S7-1200 G2**, **SCL**, accesso ottimizzato. Agente: `utility`.

## File

| File | Cosa |
|---|---|
| `Dati_Flacone` | UDT del singolo flacone, **già nel progetto di sandro** (non fornito) |
| `UDT_Tracking.udt` | Buffer `Flaconi : Array[0..63]` + `Coda`, `Testa`, `Generazione` |
| `DB_Tracking.db` | DB globale della linea, di tipo `UDT_Tracking` |
| `FB_TrkIngresso.scl` | Fotocellula di ingresso: registra i flaconi, reset buffer |
| `FB_TrkStazione.scl` | Wrapper generico di stazione: sceglie il flacone e fa l'handshake con l'FB di processo |
| `FB_TestEsempio.scl` | Scheletro di FB di processo con l'interfaccia standard |
| `FB_TrkUscita.scl` | Punto di uscita/scarto: dà l'esito e libera il record |
| `FB_TrkUscitaScarto.scl` | Uscita con pistone di scarto a distanza (in alternativa a `FB_TrkUscita`) |
| `FB_TrkUscitaScartoFc.scl` | Uscita con pistone di scarto comandata da fotocellula + ritardo (in alternativa) |
| `Esempio_OB_Tracking.scl` | Esempio di chiamata nell'OB |

## Import in TIA (ordine obbligatorio)
Gli FB usano `"UDT_Tracking"`: se gli UDT non sono già nel progetto e compilati, l'FB dà "Data type UDT_Tracking is unknown" e tutti gli altri errori a cascata.
1. Verifica che l'UDT `Dati_Flacone` esista e sia compilato (è quello del progetto, non viene fornito).
2. Sorgenti esterne → aggiungi `UDT_Tracking.udt` (contiene `Array[0..63] of "Dati_Flacone"`) → *Genera blocchi dalla sorgente*.
3. `DB_Tracking.db` → genera.
4. `FB_TrkIngresso.scl`, `FB_TrkStazione.scl`, `FB_TrkUscita.scl` o `FB_TrkUscitaScarto.scl` o `FB_TrkUscitaScartoFc.scl`, `FB_TestEsempio.scl` → genera.
5. Compila (software, solo modifiche). Poi istanze e chiamate come in `Esempio_OB_Tracking.scl` (da copiare nell'OB, non è una sorgente da importare).

## Principio
- Ogni flacone è un record del buffer. La fotocellula scrive in `Coda` la quota encoder di ingresso (`PosIngresso`).
- Distanza percorsa dal flacone = `PosNastro - PosIngresso`. La quota del nastro deve **crescere sempre, senza modulo** (TO_ExternalEncoder in mm, LReal).
- Ogni stazione ha il suo indice `Idx` (statica nell'istanza): quando il flacone `Idx` arriva alla stazione (`distanza >= Offset - Anticipo`) lo prende se può, e in ogni caso `Idx` avanza di uno.
- `FB_TrkUscita` è l'unico che fa avanzare `Testa`: il record viene liberato solo lì.
- Avanzamento indici: `(x + 1) MOD N`, con `N = 64`.

### Scelta: buffer in DB globale passato in InOut
Il buffer sta in un DB globale (`DB_Tracking`) ma gli FB lo ricevono in `VAR_IN_OUT Trk : "UDT_Tracking"` (passato per riferimento, nessuna copia).
- Gli FB non contengono nomi di DB globali: con un secondo nastro basta un secondo DB dello stesso tipo.
- Online si vede tutto il buffer in un solo DB, e l'FB di processo riceve direttamente `"DB_Tracking".Flaconi[IdxInCorso]`.

### Eccezione al Req. 1 (accesso indiretto)
Il buffer richiede l'accesso ad array con indice variabile (`Trk.Flaconi[#Idx]`). È l'unico accesso indiretto, sempre con indici che restano in `0..N-1` per costruzione (MOD N). Nessun FOR, nessun puntatore.

## FB_TrkIngresso

| Tipo | Nome | Tipo dato | Default | Descrizione |
|---|---|---|---|---|
| IN | `Fotocellula` | Bool | | Fotocellula ingresso: 1 = flacone |
| IN | `PosNastro` | LReal | | Quota attuale nastro [mm] |
| IN | `QuotaCattura` | LReal | | Quota catturata in hardware sul fronte (MC_MeasuringInput / capture HSC) |
| IN | `HasCattura` | Bool | FALSE | Usa `QuotaCattura` invece di `PosNastro` |
| IN | `ResetBuffer` | Bool | | Fronte: svuota il buffer; livello: resetta l'allarme |
| OUT | `NumFlaconi` | Int | | Flaconi registrati sul nastro |
| OUT | `AllarmeBufferPieno` | Bool | | Flacone non registrato per buffer pieno, fino al reset |
| IN_OUT | `Trk` | UDT_Tracking | | Buffer della linea |

- Fronte di `Fotocellula`: inizializza il record `Coda` (presente, esiti e pressioni a zero, `PosIngresso`) e avanza `Coda`.
- Buffer pieno = `(Coda + 1) MOD N = Testa`: il flacone **non** viene registrato (all'uscita non avrà esito: va gestito come anomalia).
- Senza cattura hardware l'errore di quota è al massimo velocità × tempo di ciclo (es. 0,5 m/s × 10 ms = 5 mm).
- Reset buffer: `Coda = Testa = 0` e `Generazione + 1`. I record vecchi non si cancellano (servirebbe un FOR): non vengono più letti perché fuori da `Testa..Coda`, e vengono riscritti per intero al prossimo ingresso.

## FB_TrkStazione (wrapper)

| Tipo | Nome | Tipo dato | Default | Descrizione |
|---|---|---|---|---|
| IN | `Abil` | Bool | TRUE | Stazione abilitata a prendere flaconi |
| IN | `Libera` | Bool | | Stazione reale pronta |
| IN | `Fine` | Bool | | Fine lavorazione dall'FB di processo (`Done OR Error`) |
| IN | `PosNastro` | LReal | | Quota attuale nastro [mm] |
| IN | `Offset` | LReal | | Distanza fotocellula → stazione [mm] |
| IN | `Anticipo` | LReal | 0.0 | Anticipo di presa [mm] (latenza di avvio) |
| IN | `T_Avvio` | Time | T#200MS | Tempo concesso alla stazione per passare a non `Libera` dopo `Avvia` |
| OUT | `Avvia` | Bool | | Start all'FB di processo, tenuto fino a fine prova (`Fine` o ritorno di `Libera`) |
| OUT | `IdxInCorso` | Int | | Indice del flacone in lavorazione |
| OUT | `Occupata` | Bool | | Stazione con un flacone in lavorazione |
| IN_OUT | `Trk` | UDT_Tracking | | Buffer della linea |

### Stati (`#Stato`)

| Valore | Costante | Significato | Avvia / Occupata |
|---|---|---|---|
| 0 | `ST_RIPOSO` | Nessun flacone in lavorazione | 0 |
| 1 | `ST_AVVIO` | Flacone preso, si aspetta che la stazione reale parta (max `T_Avvio`) | 1 |
| 2 | `ST_IN_CORSO` | Stazione reale al lavoro (`Libera` = 0) | 1 |

### Transizioni

| Da | A | Condizione | Azione |
|---|---|---|---|
| RIPOSO | AVVIO | flacone `Idx` davanti, presente, non `InProva`, né buono né scarto, `Abil` e `Libera` | `InProva := TRUE`, `FlaconeInCorso := Idx` |
| AVVIO | IN_CORSO | `NOT Libera` (la stazione ha preso il lavoro) | |
| AVVIO | RIPOSO | `Fine`, oppure `Libera` ancora a 1 dopo `T_Avvio` | `InProva := FALSE` |
| IN_CORSO | RIPOSO | `Fine` oppure `Libera` = 1 | `InProva := FALSE` |
| qualsiasi | RIPOSO | `Trk.Generazione` cambiata (reset buffer) | `Idx := Coda` |
| valore non previsto | RIPOSO | ramo `ELSE` | |

**`Libera` forza RIPOSO** (v0.4): con `Libera` = 1 il wrapper torna sempre a RIPOSO, salvo i primi `T_Avvio` dopo la presa (al momento della presa `Libera` è ancora a 1 e la stazione deve avere il tempo di partire). Se la stazione non parte entro `T_Avvio`, il flacone torna libero (`InProva := FALSE`, nessun esito) e una stazione successiva può prenderlo. L'FB di processo deve aver scritto l'esito prima di tornare libero.

`Idx` avanza ogni volta che il flacone `Idx` è davanti, preso o no: un flacone che passa mentre la stazione è occupata va alla stazione successiva.

### Handshake con l'FB di processo (interfaccia standard)
Ogni tipo di stazione ha il suo FB di processo, chiamato subito dopo il wrapper, con questa interfaccia:

| Tipo | Nome | Collegamento |
|---|---|---|
| IN | `Start` | `wrapper.Avvia` |
| OUT | `Busy` | (facoltativo, diagnostica) |
| OUT | `Done` | in `wrapper.Fine` |
| OUT | `Error` | in `wrapper.Fine` |
| IN_OUT | `Dati : "Dati_Flacone"` | `"DB_Tracking".Flaconi[wrapper.IdxInCorso]`, passato a ogni ciclo |

Regole per l'FB di processo:
1. Parte sul **fronte** di `Start`; con `Start` a 0 torna a riposo (se a metà prova: prova interrotta, nessun esito).
2. Scrive in `Dati` solo durante la lavorazione; a riposo non tocca `Dati` (l'indice resta quello dell'ultimo flacone).
3. Scrive l'esito (`Flacone_Buono` o `Flacone_da_scartare`, pressioni) **prima o nello stesso ciclo** in cui dà `Done`.
4. Tiene `Done`/`Error` finché `Start` è a 1 (il wrapper toglie `Avvia` al ciclo dopo).
5. Con `Error` non scrive l'esito: il flacone resta "non giudicato" e una stazione successiva libera può riprovarlo; se nessuna lo prova, all'uscita risulta non testato.

`Fine` è letto dall'istanza del ciclo precedente: un ciclo di ritardo, ininfluente.

## FB_TestEsempio
Scheletro con l'interfaccia standard: RIPOSO → PROVA (fronte Start, azzera pressioni) → FINE (dopo `T_Prova` scrive `Min_Press_Fine_Prova` ed esito con soglia `PressMin`), `Max_press_ragg` aggiornata in PROVA. Da adattare alla prova reale (valvole, soglie, errori).

## FB_TrkUscita

| Tipo | Nome | Tipo dato | Default | Descrizione |
|---|---|---|---|---|
| IN | `PosNastro` | LReal | | Quota attuale nastro [mm] |
| IN | `Offset` | LReal | | Distanza fotocellula → punto di uscita/scarto [mm] |
| IN | `ScartaNonTestati` | Bool | TRUE | Scarta i flaconi né buoni né scarto |
| IN | `ResetAllarme` | Bool | | Reset allarme |
| OUT | `Uscito` | Bool | | Impulso 1 ciclo: flacone al punto di uscita |
| OUT | `Buono` / `Scarto` / `NonTestato` | Bool | | Esito, valido con `Uscito` (impulso) |
| OUT | `AllarmeInProva` | Bool | | Flacone arrivato all'uscita ancora in prova, fino al reset |
| IN_OUT | `Trk` | UDT_Tracking | | Buffer della linea |

- Flacone `Testa` arrivato e non `InProva`: impulso con esito, `Flacone_presente := FALSE`, `Testa` avanza.
- Flacone `Testa` arrivato ma ancora **InProva**: il record **non** viene liberato né sovrascritto, `Testa` resta ferma (anche i flaconi dietro aspettano) e `AllarmeInProva`. Quando la prova finisce il flacone esce con il suo esito, ma in ritardo rispetto alla posizione reale: l'allarme serve a segnalarlo.
- `Scarto = Flacone_da_scartare OR (NonTestato AND ScartaNonTestati)`.

## FB_TrkUscitaScarto
Uscita con pistone che espelle i flaconi da scartare. Si usa **al posto** di `FB_TrkUscita` (una sola delle due per buffer: tutte e due fanno avanzare `Testa`).

| Tipo | Nome | Tipo dato | Default | Descrizione |
|---|---|---|---|---|
| IN | `PosNastro` | LReal | | Quota attuale nastro [mm] |
| IN | `Abil` | Bool | TRUE | Scarto abilitato. A 0 il pistone non esce, tutti i flaconi passano e sono registrati buoni (`Flacone_Buono := TRUE`), nessun allarme |
| IN | `Offset` | LReal | | Distanza fotocellula → pistone [mm] |
| IN | `Anticipo` | LReal | 0.0 | Correzione attivazione pistone [mm]: > 0 anticipo, < 0 ritardo. Arrivo quando distanza ≥ `Offset - Anticipo` |
| IN | `ScartaNonTestati` | Bool | TRUE | Espelle anche i flaconi né buoni né scarto |
| IN | `T_Fuori` | Time | T#300MS | Tempo pistone fuori |
| IN | `T_Rientro` | Time | T#300MS | Tempo di rientro: fine operazione e stazione di nuovo libera |
| IN | `ResetAllarme` | Bool | | Reset allarmi |
| OUT | `Pistone` | Bool | | Comando pistone: 1 = fuori |
| OUT | `Libera` | Bool | | Pistone a riposo e rientrato |
| OUT | `Uscito` | Bool | | Impulso 1 ciclo: flacone uscito dal tracking |
| OUT | `Scartato` | Bool | | Con `Uscito`: flacone espulso |
| OUT | `NonTestato` | Bool | | Con `Uscito`: flacone né buono né scarto |
| OUT | `AllarmeInProva` | Bool | | Flacone arrivato al pistone ancora in prova, fino a reset |
| OUT | `AllarmeScartoMancato` | Bool | | Flacone da scartare arrivato con pistone non libero (è passato), fino a reset |
| IN_OUT | `Trk` | UDT_Tracking | | Buffer della linea |

### Stati (`#Stato`)

| Valore | Costante | Pistone | Libera |
|---|---|---|---|
| 0 | `ST_RIPOSO` | 0 | 1 |
| 1 | `ST_FUORI` | 1 | 0 |
| 2 | `ST_RIENTRO` | 0 | 0 |

| Da | A | Condizione |
|---|---|---|
| RIPOSO | FUORI | flacone da scartare arrivato al pistone |
| FUORI | RIENTRO | `T_Fuori` |
| RIENTRO | RIPOSO | `T_Rientro` |

### Flacone al pistone
- Arrivato e non `InProva`: esce dal tracking in quel ciclo (`Flacone_presente := FALSE`, `Testa` avanza, quindi `NumFlaconi` scende), che venga espulso o no.
- Da scartare = `Flacone_da_scartare OR (non testato AND ScartaNonTestati)`. Per un non testato da scartare il record viene marcato `Flacone_da_scartare := TRUE`.
- Da scartare e pistone `Libera`: il pistone esce. Pistone non libero (ancora fuori o in rientro): il flacone passa e scatta `AllarmeScartoMancato`.
- Buono: passa, il pistone non si muove, anche se non è libero.
- Ancora `InProva`: come `FB_TrkUscita`, `Testa` resta ferma e scatta `AllarmeInProva`.
- Nessun sensore di fine corsa: le posizioni del pistone sono solo a tempo.
- `Abil` = 0: anche un flacone ancora `InProva` passa subito (nessuna attesa), registrato buono. Uno scarto già avviato quando `Abil` va a 0 viene completato.

## FB_TrkUscitaScartoFc
Come `FB_TrkUscitaScarto`, ma il flacone arriva al pistone sul **fronte di salita di una fotocellula** e il pistone parte dopo un **tempo di ritardo**, invece che a distanza dall'ingresso. Non serve la quota del nastro. Si usa **al posto** delle altre uscite (una sola per buffer).

| Tipo | Nome | Tipo dato | Default | Descrizione |
|---|---|---|---|---|
| IN | `Fotocellula` | Bool | | Fotocellula di scarto: 1 = flacone |
| IN | `Abil` | Bool | TRUE | Scarto abilitato. A 0 il pistone non esce, tutti i flaconi passano e sono registrati buoni (`Flacone_Buono := TRUE`), nessun allarme |
| IN | `ScartaNonTestati` | Bool | TRUE | Espelle anche i flaconi né buoni né scarto |
| IN | `T_Ritardo` | Time | T#100MS | Ritardo tra fronte fotocellula e uscita pistone |
| IN | `T_Fuori` | Time | T#300MS | Tempo pistone fuori |
| IN | `T_Rientro` | Time | T#300MS | Tempo di rientro pistone |
| IN | `T_Filtro` | Time | T#20MS | Filtro fotocellula: occupata per questo tempo = flacone (il fronte conta dopo il filtro) |
| IN | `T_Libera` | Time | T#200MS | Fotocellula libera per questo tempo dopo il rientro = scarto finito, stazione di nuovo libera |
| IN | `T_Mancato` | Time | T#1S | Max tempo in ATTESA (deve essere > `T_Libera`): oltre = flacone non espulso |
| IN | `ResetAllarme` | Bool | | Reset allarmi |
| OUT | `Pistone`, `Libera`, `Uscito`, `Scartato`, `NonTestato` | Bool | | Come `FB_TrkUscitaScarto` (`Uscito` = fronte fotocellula) |
| OUT | `AllarmeInProva` | Bool | | Flacone alla fotocellula con prova ancora in corso, fino a reset |
| OUT | `AllarmeScartoMancato` | Bool | | Flacone non espulso: dopo il rientro la fotocellula non si libera entro `T_Mancato`, fino a reset |
| IN_OUT | `Trk` | UDT_Tracking | | Buffer della linea |

Stati: `ST_RIPOSO` (0, Libera) → `ST_RITARDO` (1, `T_Ritardo`) → `ST_FUORI` (2, Pistone, `T_Fuori`) → `ST_RIENTRO` (3, `T_Rientro`) → `ST_ATTESA` (4, fotocellula libera per `T_Libera`) → RIPOSO.

Il ritardo `T_Ritardo` parte dal fronte filtrato, cioè `T_Filtro` dopo l'arrivo reale del flacone.

Al fronte della fotocellula il flacone `Testa` esce sempre dal tracking (`Testa` avanza): la fotocellula vede passare il flacone, non si può aspettare.
- **La fotocellula conta solo in RIPOSO** (v0.4). Durante lo scarto (RITARDO … ATTESA) è ignorata: vede il flacone spinto o il pistone e, prima, li contava come un flacone in più, facendo avanzare `Testa` per errore (sfasamento del tracking). Lo scarto finisce solo con la fotocellula libera per `T_Libera`, quindi al ritorno in RIPOSO il flacone scartato è già sparito.
- Conseguenza: un flacone che passa davanti alla fotocellula mentre è in corso uno scarto non viene contato. La distanza tra flaconi deve coprire tutto lo scarto.
- Da scartare: parte il ritardo, poi il pistone.
- **AllarmeScartoMancato** (v0.5): se dopo il rientro la stazione resta in ATTESA oltre `T_Mancato` (fotocellula non libera per `T_Libera`), il flacone non è stato espulso. La stazione resta in ATTESA finché la fotocellula si libera.
- Ancora `InProva`: trattato come non testato (scartato se `ScartaNonTestati`) e `AllarmeInProva`. La stazione che lo stava provando scriverà su un record già liberato: innocuo, viene reinizializzato al prossimo ingresso.
- Buffer vuoto (flacone non registrato all'ingresso, es. buffer pieno o fotocellula d'ingresso mancata): trattato come non testato.
- Una fotocellula che vede un flacone due volte (es. collo/fondo, flaconi attaccati) sfasa il tracking: va regolata o filtrata.
- `T_Filtro + T_Ritardo + T_Fuori + T_Rientro + T_Libera` deve essere più corto del tempo minimo tra due flaconi da scartare.

## Vincoli e note
- **Offset di ogni stazione < Offset uscita**, e il buffer (64) deve contenere tutti i flaconi tra fotocellula e uscita con la cadenza massima, con margine.
- Ogni FB processa **un flacone per ciclo**: il tempo di ciclo deve essere più corto del tempo tra due flaconi (con cadenze alte chiamare tutto in un OB a tempo).
- Una sola istanza di `FB_TrkIngresso` e di `FB_TrkUscita` per buffer; `Coda` la scrive solo l'ingresso, `Testa` solo l'uscita.
- Cambiando la dimensione del buffer: aggiornare `Array[0..63]` in `UDT_Tracking` e la costante `N` nei tre FB `FB_Trk…`.
- `T_Fuori + T_Rientro` deve essere più corto del tempo minimo tra due flaconi da scartare, altrimenti il secondo non viene espulso (`AllarmeScartoMancato`).
- Gli impulsi di `FB_TrkUscita` durano un ciclo: per un soffio di scarto allungarli con un TP.
- Allarmi solo come uscite degli FB: collegamento a DBALL da decidere con l'agente `allarmi`.

## Schemi
- `statechart_scarto.svg` / `.png` – `FB_TrkUscitaScarto`
- `statechart_scarto_fc.svg` / `.png` – `FB_TrkUscitaScartoFc`
- generati da `genera_statechart_scarti.py` (`python3 genera_statechart_scarti.py <cartella_uscita>/`)

## Registro versioni

| Versione | Modifica |
|---|---|
| 0.1 | Prima stesura (04/12/2026) |
| 0.2 | Errori di import TIA: `Fc` → `Fotocellula` (FC è parola chiave), `Reset` → `ResetBuffer` / `ResetAllarme`, tolti apostrofi dai commenti, tolto TITLE dagli UDT, ordine di import nel .md, record = UDT `Dati_Flacone` di sandro (04/12/2026) |
| 0.3 | `FB_TrkStazione` v0.3: stato AVVIO, fine prova anche dal ritorno di `Libera`; v0.4: `Libera` forza RIPOSO dopo `T_Avvio` (10/12/2026). Aggiunto `FB_TrkUscitaScarto` v0.1, uscita con pistone di scarto; v0.2 con ingresso `Anticipo` (09/12/2026) |
| 0.4 | Aggiunto `FB_TrkUscitaScartoFc` v0.1: scarto da fotocellula con ritardo (14/12/2026) |
| 0.5 | Ingresso `Abil` su `FB_TrkUscitaScarto` v0.3 e `FB_TrkUscitaScartoFc` v0.2 (14/12/2026) |
| 0.6 | `FB_TrkUscitaScartoFc` v0.5: `AllarmeScartoMancato` = flacone non espulso (`T_Mancato`). v0.4: fotocellula contata solo in RIPOSO (15/12/2026). v0.3: filtro fotocellula `T_Filtro`, fine scarto con fotocellula libera per `T_Libera` dopo il rientro (15/12/2026) |
