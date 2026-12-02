# Requisiti di programmazione FB (SCL, S7-1200)

Raccolti da sandro. Valgono per tutti gli FB del progetto (protezioni e non).

## Req. 1 – Struttura FB banalmente debuggabile
Online in TIA (monitor SCL / tabella di controllo) si deve capire subito cosa sta facendo l'FB e perché.
Interpretazione (da confermare):
- **Stato in una sola variabile** `#Stato` (Int statica), valori come `VAR CONSTANT` (`ST_RIPOSO`, ...). Guardando `#Stato` si sa dove si trova la sequenza.
- **Timer tutti in un punto**, all'inizio, un'istanza per scopo, `IN` scritto sullo stato in una riga sola.
- **Una transizione = un IF** nel `CASE`, condizione leggibile. Niente IF annidati oltre due livelli.
- **Uscite scritte in un solo punto**, in fondo, come funzione dello stato. Mai assegnate dentro il CASE.
- **Allarmi**: settati in un solo punto, resettati in un solo punto.
- Niente cicli FOR, puntatori, accesso indiretto, salti o codice "furbo".

## Req. 2 – Mai leggere la Q di un timer nel suo stesso IN
Su S7-1200 i timer IEC aggiornano Q/ET anche quando vengono letti fuori dalla chiamata: `IN := ... AND NOT #ton.Q` può resettare il timer prima che il resto del codice veda Q (es. lampeggio che non commuta).
Per un timer che si riavvia da solo, memorizzare Q in una statica dopo la chiamata e usare quella nell'IN del ciclo dopo:
```
#tonLamp(IN := #Lampeggia AND NOT #LampRiavvio, PT := #T_Lampeggio);
#LampRiavvio := #tonLamp.Q;
```
