import html,sys
OUT=sys.argv[1]
COL=["#eee","#fff3c4","#f5c6c6","#bcd7f5","#b9e3b0"]
def chart(fname,title,states,trans,back,notes):
    n=len(states); W,H=160,70; gap=170
    width=max(1100,40+n*(W+gap)); height=300+len(notes)*17
    s=[];A=s.append
    A(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" font-family="Arial" font-size="13">')
    A('<rect width="100%" height="100%" fill="white"/>')
    A('<defs><marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker></defs>')
    def txt(x,y,t,c="#333",anchor="middle",size=12,bold=False):
        b=' font-weight="bold"' if bold else ''
        A(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{c}" font-size="{size}"{b}>{html.escape(t)}</text>')
    txt(20,30,title,anchor="start",size=17,bold=True,c="#000")
    y0=110; xs=[40+i*(W+gap) for i in range(n)]
    for i in range(n-1):
        x1=xs[i]+W; x2=xs[i+1]; ym=y0+H/2
        A(f'<line x1="{x1}" y1="{ym}" x2="{x2}" y2="{ym}" stroke="#333" stroke-width="2" marker-end="url(#a)"/>')
        for k,l in enumerate(trans[i]): txt((x1+x2)/2,ym-10-14*(len(trans[i])-1-k),l,size=11)
    # back arrow
    xl=xs[-1]+W/2; xf=xs[0]+W/2; yb=y0+H+60
    A(f'<path d="M{xl},{y0+H} L{xl},{yb} L{xf},{yb} L{xf},{y0+H}" fill="none" stroke="#333" stroke-width="2" marker-end="url(#a)"/>')
    txt((xl+xf)/2,yb-8,back)
    for i,(nm,out) in enumerate(states):
        x=xs[i]
        A(f'<rect x="{x}" y="{y0}" width="{W}" height="{H}" rx="10" fill="{COL[i%len(COL)]}" stroke="#333" stroke-width="1.5"/>')
        txt(x+W/2,y0+28,nm,bold=True,size=13,c="#000"); txt(x+W/2,y0+46,f"#Stato = {i}",c="#555",size=11)
        txt(x+W/2,y0+62,out,c="#555",size=11)
    for i,t in enumerate(notes): txt(20,yb+45+i*17,t,c="#444",anchor="start",size=12,bold=t.endswith(":"))
    A('</svg>')
    open(OUT+fname,"w").write("\n".join(s))

common=["Uscita del flacone dal tracking (sempre, a ogni flacone arrivato): Flacone_presente := FALSE, Testa avanza (NumFlaconi scende).",
"Da scartare = Flacone_da_scartare OR (non testato AND ScartaNonTestati). Buono: passa, il pistone non si muove.",
"Da scartare con stazione non Libera (stato diverso da RIPOSO): il flacone passa, AllarmeScartoMancato fino a ResetAllarme.",
"Abil = 0: pistone mai comandato, ogni flacone passa e viene registrato buono (Flacone_Buono := TRUE), nessun allarme. Uno scarto gia avviato viene completato.",
"Uscite solo in fondo: Pistone = (Stato = FUORI); Libera = (Stato = RIPOSO). Valore non previsto di #Stato: ramo ELSE -> RIPOSO."]

chart("statechart_scarto.svg","FB_TrkUscitaScarto v0.3 – statechart (arrivo a distanza)",
 [("RIPOSO","Libera = 1"),("FUORI","Pistone = 1"),("RIENTRO","")],
 [["flacone da scartare arrivato:","distanza >= Offset - Anticipo","e stazione Libera"],["T_Fuori"]],
 "T_Rientro (fine scarto, Libera = 1)",
 ["Arrivo del flacone Testa: PosNastro - PosIngresso >= Offset - Anticipo (Anticipo > 0 prima, < 0 dopo)."]+common+
 ["Flacone ancora InProva all'arrivo: Testa resta ferma (anche i successivi aspettano), AllarmeInProva; esce quando la prova finisce."])

chart("statechart_scarto_fc.svg","FB_TrkUscitaScartoFc v0.5 – statechart (arrivo da fotocellula)",
 [("RIPOSO","Libera = 1"),("RITARDO",""),("FUORI","Pistone = 1"),("RIENTRO",""),("ATTESA","")],
 [["fronte fotocellula filtrata","e flacone da scartare"],["T_Ritardo"],["T_Fuori"],["T_Rientro"]],
 "fotocellula libera per T_Libera (fine scarto, Libera = 1)",
 ["Arrivo del flacone Testa: fronte di salita della fotocellula dopo il filtro (occupata per T_Filtro), contato SOLO in RIPOSO.",
  "Da RITARDO ad ATTESA la fotocellula e ignorata (vede il flacone spinto o il pistone); lo scarto finisce con fotocellula libera per T_Libera."]+[c for c in common if not c.startswith("Da scartare con stazione")]+
 ["Flacone ancora InProva al fronte: esce lo stesso (e gia passato), trattato come non testato, AllarmeInProva.",
  "Fronte con buffer vuoto (flacone non registrato all'ingresso): trattato come non testato.",
  "AllarmeScartoMancato: ancora in ATTESA dopo T_Mancato (fotocellula non si libera, flacone non espulso), fino a ResetAllarme."])
