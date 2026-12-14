import html, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "./"
COL = {0: "#eee", 1: "#fff3c4", 2: "#bcd7f5", 3: "#f5d0b9", 4: "#b9e3b0"}
NAME = {0: "SPORCO", 1: "ATTESA_CANCELLO", 2: "SVUOTAMENTO", 3: "ATTESA_STOP", 4: "PULITO"}
VER = "v0.4"

def mk():
    s = []
    return s, s.append

# ---------- statechart
s, A = mk()
def line(x1, y1, x2, y2, c="#333"):
    A(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="2" marker-end="url(#a)"/>')
def txt(x, y, t, c="#333", anchor="middle", size=12, bold=False):
    b = ' font-weight="bold"' if bold else ''
    A(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{c}" font-size="{size}"{b}>{html.escape(t)}</text>')
A('<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="600" font-family="Arial" font-size="13">')
A('<rect width="100%" height="100%" fill="white"/>')
A('<defs><marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker></defs>')
txt(20, 30, f"FB_PuliziaNastro {VER} – statechart", anchor="start", size=17, bold=True, c="#000")
W, H = 220, 64
B = {0: (60, 110), 1: (440, 110), 2: (820, 110), 3: (820, 330), 4: (440, 330)}
line(280, 142, 440, 142); txt(360, 132, "Pulisci")
line(660, 142, 820, 142); txt(740, 122, "FtcIngresso libera"); txt(740, 165, "(fronte discesa, o subito", c="#666", size=11); txt(740, 180, "se già libera)", c="#666", size=11)
line(930, 174, 930, 330); txt(920, 250, "FtcUscita libera per T_Pulizia", anchor="end"); txt(920, 265, "(un pezzo su FtcUscita riavvia il tempo)", anchor="end", c="#666", size=11)
line(820, 362, 660, 362); txt(740, 352, "T_AttesaStopNastro"); txt(740, 382, "(nastro fermo)", c="#666", size=11)
line(440, 362, 160, 174); txt(270, 300, "ResetPulito, o NastroPulito", anchor="end"); txt(270, 315, "messo a 0 da fuori", anchor="end")
info = {0: "tutto a riposo, NastroPulito=0",
        1: "MarciaNastro=1, ApriUscita=1, PuliziaInCorso=1",
        2: "MarciaNastro, ApriUscita, ChiudiCancello, PuliziaInCorso=1",
        3: "ApriUscita=1, ChiudiCancello=1, PuliziaInCorso=1",
        4: "tutto a riposo, NastroPulito=1"}
for k, (x, y) in B.items():
    A(f'<rect x="{x}" y="{y}" width="{W}" height="{H}" rx="10" fill="{COL[k]}" stroke="#333" stroke-width="1.5"/>')
    txt(x + W / 2, y + 30, NAME[k], bold=True, size=13, c="#000"); txt(x + W / 2, y + 48, f"#Stato = {k}", c="#555", size=11)
    txt(x + W / 2, (y + H + 16) if k in (3, 4) else (y - 10), info[k], c="#555", size=11)
notes = ["All'accensione #Stato = 0 = SPORCO: la pulizia serve sempre. Pulisci avvia la pulizia solo da SPORCO (a livello: se resta a 1, riparte appena il nastro torna sporco).",
         "NastroPulito è VAR_IN_OUT: l'FB lo scrive in fondo (= Stato PULITO). Metterlo a 0 da fuori equivale a ResetPulito; un 1 scritto da fuori viene ignorato.",
         "FtcIngresso e FtcUscita: 1 = pezzo presente. Di solito FtcUscita manca (HasFtcUscita = FALSE): T_Pulizia fisso dalla chiusura del cancello.",
         "Uscite in fondo: MarciaNastro = ATTESA_CANCELLO o SVUOTAMENTO; ApriUscita = da ATTESA_CANCELLO ad ATTESA_STOP; ChiudiCancello = SVUOTAMENTO o ATTESA_STOP; NastroPulito = PULITO."]
for i, n in enumerate(notes): txt(20, 490 + i * 18, n, c="#555", anchor="start", size=11)
A('</svg>')
open(OUT + "statechart_pulizia_nastro.svg", "w").write("\n".join(s))

# ---------- simulazione (stessa logica dell'FB)
dt = 0.1; TE = 26.0; TP = 4.0; TS = 1.5
def iv(t, ints): return any(a <= t < b for a, b in ints)
PULISCI = [(1.0, 1.5), (5.0, 5.4), (14.0, 14.5)]
RESET = [(12.5, 12.9)]
EST0 = [(22.0, 22.1)]          # NastroPulito messo a 0 da fuori
FTCIN = [(0.0, 3.0), (15.5, 16.0)]
FTCOUT = [(4.5, 5.0), (5.8, 6.4)]
def sim(hasOut):
    st = 0; tm = 0.0; ts = 0.0; np_ = False; rows = []; t = 0.0
    while t < TE:
        pu = iv(t, PULISCI); rs = iv(t, RESET); fi = iv(t, FTCIN); fo = iv(t, FTCOUT) and hasOut
        if iv(t, EST0): np_ = False
        tm = tm + dt if (st == 2 and not (hasOut and fo)) else 0.0
        q = tm >= TP - 1e-9
        if st == 0:
            if pu: st = 1
        elif st == 1:
            if not fi: st = 2
        elif st == 2:
            if q: st = 3
        elif st == 3:
            ts = ts + dt
            if ts >= TS - 1e-9: st = 4
        elif st == 4:
            if rs or not np_: st = 0
        else:
            st = 0
        np_ = st == 4
        if st != 3: ts = 0.0
        rows.append(dict(t=t, pu=pu, rs=rs, fi=fi, fo=fo, st=st, mn=st in (1, 2), au=st in (1, 2, 3), cc=st in (2, 3), pc=st in (1, 2, 3), ok=np_))
        t = round(t + dt, 6)
    return rows
con = sim(False); senza = sim(True)

# ---------- timechart
X0, X1 = 200, 1170; sc = (X1 - X0) / TE
def X(t): return X0 + t * sc
s, A = mk()
rowsdef = [("Pulisci", "IN", "pu", "#1f5fbf", con), ("ResetPulito", "IN", "rs", "#1f5fbf", con), ("FtcIngresso", "IN", "fi", "#1f5fbf", con),
           ("Stato", "", "st", None, con), ("MarciaNastro", "OUT", "mn", "#c0392b", con), ("ApriUscita", "OUT", "au", "#c0392b", con),
           ("ChiudiCancello", "OUT", "cc", "#c0392b", con), ("PuliziaInCorso", "OUT", "pc", "#c0392b", con), ("NastroPulito", "IN_OUT", "ok", "#c0392b", con),
           ("FtcUscita", "IN", "fo", "#1f5fbf", senza), ("Stato – con FtcUscita", "", "st", None, senza), ("NastroPulito – con FtcUscita", "IN_OUT", "ok", "#c0392b", senza)]
Hh = 60 + 46 * len(rowsdef) + 110
A(f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{Hh}" font-family="Arial" font-size="13">')
A('<rect width="100%" height="100%" fill="white"/>')
txt(20, 28, f"FB_PuliziaNastro {VER} – timechart (T_Pulizia 4 s, T_AttesaStopNastro 1,5 s)", anchor="start", size=17, bold=True, c="#000")
y = 60
for lab, kind, key, c, data in rowsdef:
    if key == "st":
        txt(20, y + 17, lab, anchor="start", bold=True, c="#000")
        seg = []; cur = data[0]["st"]; t0 = 0
        for r in data[1:]:
            if r["st"] != cur: seg.append((t0, r["t"], cur)); cur = r["st"]; t0 = r["t"]
        seg.append((t0, TE, cur))
        for a, b, k in seg:
            A(f'<rect x="{X(a):.1f}" y="{y}" width="{(b - a) * sc:.1f}" height="24" fill="{COL[k]}" stroke="#555"/>')
            if (b - a) * sc > 80: txt((X(a) + X(b)) / 2, y + 16, NAME[k], size=10, c="#000")
    else:
        base = y + 24
        txt(20, y + 17, lab, anchor="start", c=c); txt(20, y + 31, kind, anchor="start", size=10, c="#888")
        A(f'<line x1="{X0}" y1="{base}" x2="{X1}" y2="{base}" stroke="#ddd"/>')
        pts = []; prev = None
        for r in data:
            v = bool(r[key]); yy = base - 24 if v else base
            if prev is None: pts.append(f"M{X(r['t']):.1f},{yy}")
            elif v != prev: pts.append(f"L{X(r['t']):.1f},{base - 24 if prev else base} L{X(r['t']):.1f},{yy}")
            prev = v
        pts.append(f"L{X(TE):.1f},{base - 24 if prev else base}")
        A(f'<path d="{" ".join(pts)}" fill="none" stroke="{c}" stroke-width="2"/>')
    y += 46
    if lab == "NastroPulito":
        A(f'<line x1="20" y1="{y - 8}" x2="{X1}" y2="{y - 8}" stroke="#bbb"/>')
        txt(20, y + 4, "Stessi ingressi, FB con HasFtcUscita = TRUE (ogni pezzo su FtcUscita riavvia T_Pulizia):", anchor="start", size=11, c="#555"); y += 14
yb = y
marks = [(1.0, "Pulisci", 1), (3.0, "FtcIngresso scende: chiude", 0), (5.0, "Pulisci ripetuto: ignorato", 1),
         (7.0, "4 s: nastro fermo", 0), (8.5, "1,5 s: PULITO", 1), (12.5, "ResetPulito: SPORCO", 0), (14.0, "Pulisci, FtcIngresso libera: chiude subito", 1),
         (22.0, "NastroPulito:=0 da fuori", 1)]
for t, l, lv in marks:
    yy = yb + 12 + lv * 22
    A(f'<line x1="{X(t):.1f}" y1="60" x2="{X(t):.1f}" y2="{yy - 12}" stroke="#999" stroke-dasharray="4,3"/>')
    txt(X(t), yy, l, size=11)
txt(X0, yb + 70, "Tempo → (1 tacca = 1 s di simulazione; uscite simulate con la logica dell'FB)", anchor="start", size=11, c="#555")
for i in range(int(TE) + 1):
    A(f'<line x1="{X(i):.1f}" y1="{yb - 6}" x2="{X(i):.1f}" y2="{yb - 2}" stroke="#999"/>')
A('</svg>')
open(OUT + "timechart_pulizia_nastro.svg", "w").write("\n".join(s))
for r in con[::5]: print(r["t"], r["st"], end=" | ")
print()
for r in senza[::5]: print(r["t"], r["st"], end=" | ")
