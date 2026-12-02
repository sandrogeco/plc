import html
import os
OUT=os.path.dirname(os.path.abspath(__file__))+"/"
COL={0:"#eee",1:"#fff3c4",2:"#bcd7f5",3:"#b9e3b0"}
NAME={0:"SOTTO_MIN",1:"RIEMPIMENTO",2:"SVUOTAMENTO",3:"PIENO"}
# ---------- statechart
s=[]
A=s.append
A('<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="640" font-family="Arial" font-size="13">')
A('<rect width="100%" height="100%" fill="white"/>')
A('<defs><marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker><marker id="b" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#1f5fbf"/></marker></defs>')
A('<text x="20" y="30" font-size="17" font-weight="bold">FB_LivelloNastro v0.1 – statechart</text>')
def line(x1,y1,x2,y2,c="#333",m="a",dash=False):
    d=' stroke-dasharray="6,4"' if dash else ''
    A(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="2"{d} marker-end="url(#{m})"/>')
def txt(x,y,t,c="#333",anchor="middle",size=12,bold=False):
    b=' font-weight="bold"' if bold else ''
    A(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{c}" font-size="{size}"{b}>{html.escape(t)}</text>')
B={0:(40,250),1:(430,90),3:(840,250),2:(430,420)}
W,H=200,64
line(240,268,445,154); txt(370,238,"FcMin occupata per T_OccMin",anchor="start"); txt(370,253,"(HasFcMax)",anchor="start",c="#666",size=11)
line(430,110,200,250); txt(300,170,"FcMin libera per T_LibMin",anchor="end")
line(630,130,840,265); txt(712,208,"FcMax occupata per T_OccMax",anchor="end")
line(840,300,630,440); txt(760,395,"FcMax libera per T_LibMax",anchor="start"); txt(760,410,"(HasFcMin)",anchor="start",c="#666",size=11)
line(630,420,840,290); txt(690,360,"FcMax occupata per T_OccMax",anchor="end")
line(430,440,240,300); txt(300,410,"FcMin libera per T_LibMin",anchor="end")
A('<path d="M90,250 L90,66 L480,66 L480,90" fill="none" stroke="#1f5fbf" stroke-width="2" stroke-dasharray="6,4" marker-end="url(#b)"/>'); txt(100,60,"solo FcMax: subito (NOT HasFcMin)",c="#1f5fbf",anchor="start",size=11)
line(200,314,430,470,c="#1f5fbf",m="b",dash=True); txt(150,500,"solo FcMin: FcMin occupata per T_OccMin",c="#1f5fbf",anchor="start",size=11)
line(940,250,630,100,c="#1f5fbf",m="b",dash=True); txt(800,85,"solo FcMax: FcMax libera per T_LibMax",c="#1f5fbf",anchor="start",size=11)
info={0:"OkRiempimento=1",1:"Minimo=1, OkRiempimento=1",3:"Minimo=1, Massimo=1, OkSvuotamento=1",2:"Minimo=1, OkSvuotamento=1"}
for k,(x,y) in B.items():
    A(f'<rect x="{x}" y="{y}" width="{W}" height="{H}" rx="10" fill="{COL[k]}" stroke="#333" stroke-width="1.5"/>')
    txt(x+W/2,y+30,NAME[k],bold=True,size=13,c="#000"); txt(x+W/2,y+48,f"#Stato = {k}",c="#555",size=11)
    txt(x+W/2,y+H+16,info[k],c="#555",size=11)
notes=["Isteresi: OkRiempimento=1 da sotto il minimo fino al massimo; OkSvuotamento=1 dal massimo fino a sotto il minimo. Sono sempre complementari.",
"Filtro: una fotocellula conta come occupata (libera) solo se resta così senza interruzioni per T_Occ... (T_Lib...), e solo con Marcia=1. Fotocellule: 1 = occupata.",
"Fotocellula mancante (HasFcX=FALSE): le transizioni che la usano sono saltate, la sua uscita Minimo/Massimo resta 0. Frecce blu = percorsi con una sola fotocellula.",
"Nessuna fotocellula: va in RIEMPIMENTO e ci resta (OkRiempimento=1). Valore non previsto di #Stato: ramo ELSE del CASE → SOTTO_MIN.",
"Uscite solo in fondo: Minimo = HasFcMin AND Stato<>SOTTO_MIN; Massimo = HasFcMax AND Stato=PIENO; OkRiempimento = Stato=SOTTO_MIN OR Stato=RIEMPIMENTO; OkSvuotamento = NOT OkRiempimento."]
for i,n in enumerate(notes): txt(20,560+i*16,n,c="#555",anchor="start",size=11)
A('</svg>')
open(OUT+"statechart_livello_nastro.svg","w").write("\n".join(s))

# ---------- simulation (mirrors SCL)
dt=0.1; TE=44.0; TOcc=2.0; TLib=2.0
def iv(t,ints): return any(a<=t<b for a,b in ints)
MARCIA_OFF=[(26,28.5)]
FCMIN=[(1.0,1.6),(4,12),(12.8,27)]
FCMAX=[(9,10.2),(15,23)]
TT={"mo":2.0,"ml":3.0,"xo":2.0,"xl":1.5}
def sim(hasMin,hasMax):
    st=0; tm={k:0.0 for k in TT}
    rows=[]; t=0.0
    while t<TE:
        m=not iv(t,MARCIA_OFF); fmin=iv(t,FCMIN) and hasMin; fmax=iv(t,FCMAX) and hasMax
        ins={"mo":fmin and m and st==0,"ml":(not fmin) and m and st in(1,2),
             "xo":fmax and m and st in(1,2),"xl":(not fmax) and m and st==3}
        q={}
        for k,v in ins.items():
            tm[k]=tm[k]+dt if v else 0.0
            q[k]=tm[k]>=TT[k]-1e-9
        if st==0:
            if not hasMin: st=1
            elif q["mo"]: st=1 if hasMax else 2
        elif st in (1,2):
            if hasMin and q["ml"]: st=0
            elif hasMax and q["xo"]: st=3
        elif st==3:
            if q["xl"]: st=2 if hasMin else 1
        rows.append(dict(t=t,m=m,fmin=fmin,fmax=fmax,st=st,mn=hasMin and st!=0,mx=hasMax and st==3,rq=st in(0,1),sv=st in(2,3)))
        t=round(t+dt,6)
    return rows
both=sim(True,True); onlyMax=sim(False,True)
# ---------- timechart
X0,X1=190,1170; sc=(X1-X0)/TE
def X(t): return X0+t*sc
s=[];A=s.append
rowsdef=[("Marcia","IN","m","#1f5fbf",both),("FcMin","IN","fmin","#1f5fbf",both),("FcMax","IN","fmax","#1f5fbf",both),
 ("Stato","","st",None,both),("Minimo","OUT","mn","#c0392b",both),("Massimo","OUT","mx","#c0392b",both),("OkRiempimento","OUT","rq","#c0392b",both),("OkSvuotamento","OUT","sv","#c0392b",both),
 ("Stato – solo FcMax","","st",None,onlyMax),("OkRiempimento – solo FcMax","OUT","rq","#c0392b",onlyMax),("Massimo – solo FcMax","OUT","mx","#c0392b",onlyMax)]
Hh=60+46*len(rowsdef)+110
A(f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{Hh}" font-family="Arial" font-size="13">')
A('<rect width="100%" height="100%" fill="white"/>')
txt(20,28,"FB_LivelloNastro v0.1 – timechart (T_OccMin 2 s, T_LibMin 3 s, T_OccMax 2 s, T_LibMax 1,5 s)",anchor="start",size=17,bold=True,c="#000")
y=60
for lab,kind,key,c,data in rowsdef:
    if key=="st":
        txt(20,y+17,lab,anchor="start",bold=True,c="#000")
        seg=[];cur=data[0]["st"];t0=0
        for r in data[1:]:
            if r["st"]!=cur: seg.append((t0,r["t"],cur));cur=r["st"];t0=r["t"]
        seg.append((t0,TE,cur))
        for a,b,k in seg:
            A(f'<rect x="{X(a):.1f}" y="{y}" width="{(b-a)*sc:.1f}" height="24" fill="{COL[k]}" stroke="#555"/>')
            if (b-a)*sc>70: txt((X(a)+X(b))/2,y+16,NAME[k],size=10,c="#000")
    else:
        base=y+24
        txt(20,y+17,lab,anchor="start",c=c); txt(20,y+31,kind,anchor="start",size=10,c="#888")
        A(f'<line x1="{X0}" y1="{base}" x2="{X1}" y2="{base}" stroke="#ddd"/>')
        pts=[];prev=None
        for r in data:
            v=bool(r[key]); yy=base-24 if v else base
            if prev is None: pts.append(f"M{X(r['t']):.1f},{yy}")
            elif v!=prev: pts.append(f"L{X(r['t']):.1f},{base-24 if prev else base} L{X(r['t']):.1f},{yy}")
            prev=v
        pts.append(f"L{X(TE):.1f},{base-24 if prev else base}")
        A(f'<path d="{" ".join(pts)}" fill="none" stroke="{c}" stroke-width="2"/>')
    y+=46
    if lab=="OkSvuotamento": 
        A(f'<line x1="20" y1="{y-8}" x2="{X1}" y2="{y-8}" stroke="#bbb"/>'); txt(20,y+4,"Stesso ingresso, FB con HasFcMin = FALSE (solo fotocellula di massimo):",anchor="start",size=11,c="#555"); y+=14
yb=y
marks=[(1.0,"passaggio pezzo <2 s: ignorato",0),(6,"FcMin occupata 2 s",1),(9,"FcMax <2 s: ignorata",0),(12,"buco 0,8 s: ignorato",1),
 (17,"FcMax occupata 2 s → PIENO",0),(24.5,"FcMax libera 1,5 s",1),(26,"motore fermo: tempi fermi",0),(31.5,"FcMin libera 3 s (con Marcia)",1)]
for t,l,lv in marks:
    yy=yb+12+lv*22
    A(f'<line x1="{X(t):.1f}" y1="60" x2="{X(t):.1f}" y2="{yy-12}" stroke="#999" stroke-dasharray="4,3"/>')
    txt(X(t),yy,l,size=11)
txt(X0,yb+70,"Tempo → (1 tacca = 1 s di simulazione; uscite simulate con la logica dell'FB proposto)",anchor="start",size=11,c="#555")
for i in range(int(TE)+1):
    A(f'<line x1="{X(i):.1f}" y1="{yb-6}" x2="{X(i):.1f}" y2="{yb-2}" stroke="#999"/>')
A('</svg>')
open(OUT+"timechart_livello_nastro.svg","w").write("\n".join(s))
for r in both[::10]: print(r["t"],r["st"],end=" | ")
print()
for r in onlyMax[::10]: print(r["t"],r["st"],end=" | ")
