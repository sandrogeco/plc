import html, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "./"
COL = {0: "#eee", 1: "#fff3c4", 2: "#bcd7f5", 3: "#b9e3b0"}
NAME = {0: "RIPOSO", 1: "ATTESA_CANCELLO", 2: "SVUOTAMENTO", 3: "PULITO"}
VER = "v0.1"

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
B = {0: (60, 110), 1: (440, 110), 2: (820, 110), 3: (440, 330)}
line(280, 142, 440, 142); txt(360, 132, "fronte salita Avvio")
line(660, 142, 820, 142); txt(740, 122, "FtcIngresso libera"); txt(740, 165, "(fronte discesa, o subito", c="#666", size=11); txt(740, 180, "se già libera)", c="#666", size=11)
line(930, 174, 660, 350); txt(830, 290, "FtcUscita libera per T_Pulizia", anchor="start"); txt(830, 305, "(un pezzo su FtcUscita riavvia il tempo)", anchor="start", c="#666", size=11)
line(550, 330, 550, 174); txt(560, 255, "fronte salita Avvio", anchor="start")
info = {0: "tutto a riposo, NastroOk=0",
        1: "MarciaNastro=1, ApriUscita=1",
        2: "MarciaNastro=1, ApriUscita=1, ChiudiCancello=1",
        3: "tutto a riposo, NastroOk=1"}
for k, (x, y) in B.items():
    A(f'<rect x="{x}" y="{y}" width="{W}" height="{H}" rx="10" fill="{COL[k]}" stroke="#333" stroke-width="1.5"/>')
    txt(x + W / 2, y + 30, NAME[k], bold=True, size=13, c="#000"); txt(x + W / 2, y + 48, f"#Stato = {k}", c="#555", size=11)
    txt(x + W / 2, (y + H + 16) if k == 3 else (y - 10), info[k], c="#555", size=11)
notes = ["Avvio conta solo sul fronte di salita; durante la pulizia è ignorato. NastroOk si resetta all'avvio e torna a 1 solo a pulizia finita (PULITO).",
         "All'accensione (#Stato = 0) parte da RIPOSO con NastroOk = 0. Valore non previsto di #Stato: ramo ELSE del CASE → RIPOSO.",
         "FtcIngresso e FtcUscita: 1 = pezzo presente. Senza FtcUscita (HasFtcUscita = FALSE) il nastro va per T_Pulizia fisso dalla chiusura del cancello.",
         "Uscite solo in fondo: MarciaNastro = ApriUscita = Stato ATTESA_CANCELLO o SVUOTAMENTO; ChiudiCancello = Stato SVUOTAMENTO; NastroOk = Stato PULITO."]
for i, n in enumerate(notes): txt(20, 490 + i * 18, n, c="#555", anchor="start", size=11)
A('</svg>')
open(OUT + "statechart_pulizia_nastro.svg", "w").write("\n".join(s))

# ---------- simulazione (stessa logica dell'FB)
dt = 0.1; TE = 26.0; TP = 4.0
def iv(t, ints): return any(a <= t < b for a, b in ints)
AVVIO = [(1.0, 1.5), (5.0, 5.4), (17.0, 17.5)]
FTCIN = [(0.0, 3.0), (18.5, 19.0)]
FTCOUT = [(4.5, 5.0), (7.0, 7.8)]
def sim(hasOut):
    st = 0; tm = 0.0; mem = False; rows = []; t = 0.0
    while t < TE:
        av = iv(t, AVVIO); fi = iv(t, FTCIN); fo = iv(t, FTCOUT) and hasOut
        # timer
        tm = tm + dt if (st == 2 and not (hasOut and fo)) else 0.0
        q = tm >= TP - 1e-9
        # fronte Avvio
        fr = av and not mem; mem = av
        # sequenza
        if st in (0, 3):
            if fr: st = 1
        elif st == 1:
            if not fi: st = 2
        elif st == 2:
            if q: st = 3
        else:
            st = 0
        rows.append(dict(t=t, av=av, fi=fi, fo=fo, st=st, mn=st in (1, 2), au=st in (1, 2), cc=st == 2, ok=st == 3))
        t = round(t + dt, 6)
    return rows
con = sim(True); senza = sim(False)

# ---------- timechart
X0, X1 = 200, 1170; sc = (X1 - X0) / TE
def X(t): return X0 + t * sc
s, A = mk()
rowsdef = [("Avvio", "IN", "av", "#1f5fbf", con), ("FtcIngresso", "IN", "fi", "#1f5fbf", con), ("FtcUscita", "IN", "fo", "#1f5fbf", con),
           ("Stato", "", "st", None, con), ("MarciaNastro", "OUT", "mn", "#c0392b", con), ("ApriUscita", "OUT", "au", "#c0392b", con),
           ("ChiudiCancello", "OUT", "cc", "#c0392b", con), ("NastroOk", "OUT", "ok", "#c0392b", con),
           ("Stato – senza FtcUscita", "", "st", None, senza), ("NastroOk – senza FtcUscita", "OUT", "ok", "#c0392b", senza)]
Hh = 60 + 46 * len(rowsdef) + 110
A(f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{Hh}" font-family="Arial" font-size="13">')
A('<rect width="100%" height="100%" fill="white"/>')
txt(20, 28, f"FB_PuliziaNastro {VER} – timechart (T_Pulizia 4 s)", anchor="start", size=17, bold=True, c="#000")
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
    if lab == "NastroOk":
        A(f'<line x1="20" y1="{y - 8}" x2="{X1}" y2="{y - 8}" stroke="#bbb"/>')
        txt(20, y + 4, "Stessi ingressi, FB con HasFtcUscita = FALSE (tempo fisso dalla chiusura del cancello):", anchor="start", size=11, c="#555"); y += 14
yb = y
marks = [(1.0, "Avvio: NastroOk=0", 0), (3.0, "FtcIngresso scende: chiude", 1), (5.0, "Avvio ripetuto: ignorato", 0),
         (7.8, "ultimo pezzo su FtcUscita", 1), (11.8, "4 s senza pezzi: PULITO", 0), (17.0, "Avvio con FtcIngresso libera: chiude subito", 1),
         (18.5, "pezzo contro cancello chiuso: ignorato", 0)]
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
