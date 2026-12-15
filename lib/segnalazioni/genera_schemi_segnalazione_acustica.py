import html, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files/agenti/spie_segnalazioni/"
COL = {0: "#eee", 1: "#f5b9b9", 2: "#fff3c4", 3: "#bcd7f5"}
NAME = {0: "RIPOSO", 1: "FISSO", 2: "IMPULSIVO", 3: "TACITATA"}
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
A('<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="640" font-family="Arial" font-size="13">')
A('<rect width="100%" height="100%" fill="white"/>')
A('<defs><marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker></defs>')
txt(20, 30, f"FB_SegnalazioneAcustica {VER} – statechart", anchor="start", size=17, bold=True, c="#000")
W, H = 200, 64
B = {0: (60, 250), 1: (450, 100), 2: (450, 400), 3: (840, 250)}
# RIPOSO -> FISSO / IMPULSIVO
line(260, 265, 450, 140); txt(330, 180, "Abilita AND SuonoFisso", anchor="end")
line(260, 300, 450, 430); txt(330, 395, "Abilita AND SuonoImpulsivo", anchor="end"); txt(330, 410, "AND NOT SuonoFisso", anchor="end")
# FISSO -> RIPOSO, IMPULSIVO -> RIPOSO
line(450, 155, 260, 278, "#888"); txt(390, 230, "NOT Abilita o richiesta", c="#888", size=11); txt(390, 244, "finita", c="#888", size=11)
line(450, 415, 260, 290, "#888")
# FISSO <-> IMPULSIVO
line(530, 164, 530, 400); txt(522, 270, "NOT SuonoFisso AND", anchor="end", size=11); txt(522, 284, "SuonoImpulsivo", anchor="end", size=11)
line(570, 400, 570, 164); txt(578, 277, "SuonoFisso", anchor="start", size=11)
# -> TACITATA
line(650, 140, 840, 265); txt(760, 185, "fronte Tacita", anchor="start")
line(650, 430, 840, 300); txt(760, 395, "fronte Tacita", anchor="start")
# TACITATA -> FISSO/IMPULSIVO
line(840, 255, 650, 120); txt(720, 105, "T_Ripresa AND SuonoFisso", anchor="start")
line(840, 310, 650, 450); txt(720, 470, "T_Ripresa AND SuonoImpulsivo", anchor="start"); txt(720, 485, "AND NOT SuonoFisso", anchor="start")
# TACITATA -> RIPOSO
A('<path d="M940,314 C940,560 160,560 160,314" fill="none" stroke="#888" stroke-width="2" marker-end="url(#a)"/>')
txt(550, 548, "NOT Abilita, o nessuna richiesta (NOT SuonoFisso AND NOT SuonoImpulsivo)", c="#888", size=11)
info = {0: "Sirena = 0", 1: "Sirena = 1", 2: "Sirena = Clock", 3: "Sirena = 0, conta T_Ripresa"}
for k, (x, y) in B.items():
    A(f'<rect x="{x}" y="{y}" width="{W}" height="{H}" rx="10" fill="{COL[k]}" stroke="#333" stroke-width="1.5"/>')
    txt(x + W / 2, y + 28, NAME[k], bold=True, size=13, c="#000"); txt(x + W / 2, y + 46, f"#Stato = {k}", c="#555", size=11)
    txt(x + W / 2, y + H + 16 if k not in (0, 1) else y - 10, info[k], c="#555", size=11)
notes = ["Priorità: NOT Abilita > Tacita > SuonoFisso > SuonoImpulsivo. Con Abilita = 0 la sirena è sempre spenta, da qualsiasi stato.",
         "Tacita sul fronte di salita. Una nuova richiesta durante TACITATA non riattiva il suono: riprende solo allo scadere di T_Ripresa, se la richiesta c'è ancora.",
         "Uscita in fondo: Sirena := (#Stato = FISSO) OR (#Stato = IMPULSIVO AND Clock)."]
for i, n in enumerate(notes): txt(20, 590 + i * 18, n, c="#555", anchor="start", size=11)
A('</svg>')
open(OUT + "statechart_segnalazione_acustica.svg", "w").write("\n".join(s))

# ---------- simulazione (stessa logica dell'FB)
dt = 0.1; TE = 30.0; TR = 6.0; TCLK = 0.5
def iv(t, ints): return any(a <= t < b for a, b in ints)
ABIL = [(0.5, 28.0)]
FISSO = [(11.0, 24.0)]
IMP = [(2.0, 9.0), (15.0, 30.0)]
TAC = [(4.0, 4.4), (13.0, 13.4), (16.0, 16.4), (25.0, 25.4)]
st = 0; tm = 0.0; tacOld = False; rows = []; t = 0.0
while t < TE + 1e-9:
    ab = iv(t, ABIL); fi = iv(t, FISSO); im = iv(t, IMP); ta = iv(t, TAC)
    clk = int(round(t / TCLK, 6)) % 2 == 0
    ft = ta and not tacOld; tacOld = ta
    tm = tm + dt if st == 3 else 0.0
    q = tm >= TR - 1e-9
    if st == 0:
        if ab and fi: st = 1
        elif ab and im: st = 2
    elif st == 1:
        if not ab: st = 0
        elif ft: st = 3
        elif not fi and im: st = 2
        elif not fi: st = 0
    elif st == 2:
        if not ab: st = 0
        elif ft: st = 3
        elif fi: st = 1
        elif not im: st = 0
    elif st == 3:
        if not ab or (not fi and not im): st = 0
        elif q and fi: st = 1
        elif q and im: st = 2
    else:
        st = 0
    rows.append(dict(t=t, ab=ab, fi=fi, im=im, clk=clk, ta=ta, st=st, si=(st == 1) or (st == 2 and clk)))
    t = round(t + dt, 6)

# ---------- timechart
X0, X1 = 200, 1170; sc = (X1 - X0) / TE
def X(t): return X0 + t * sc
s, A = mk()
rowsdef = [("Abilita", "IN", "ab", "#1f5fbf"), ("SuonoFisso", "IN", "fi", "#1f5fbf"), ("SuonoImpulsivo", "IN", "im", "#1f5fbf"),
           ("Clock", "IN", "clk", "#1f5fbf"), ("Tacita", "IN", "ta", "#1f5fbf"), ("Stato", "", "st", None), ("Sirena", "OUT", "si", "#c0392b")]
Hh = 60 + 46 * len(rowsdef) + 130
A(f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{Hh}" font-family="Arial" font-size="13">')
A('<rect width="100%" height="100%" fill="white"/>')
txt(20, 28, f"FB_SegnalazioneAcustica {VER} – timechart (T_Ripresa 6 s, Clock 1 Hz)", anchor="start", size=17, bold=True, c="#000")
y = 60
for lab, kind, key, c in rowsdef:
    if key == "st":
        txt(20, y + 17, lab, anchor="start", bold=True, c="#000")
        seg = []; cur = rows[0]["st"]; t0 = 0
        for r in rows[1:]:
            if r["st"] != cur: seg.append((t0, r["t"], cur)); cur = r["st"]; t0 = r["t"]
        seg.append((t0, TE, cur))
        for a, b, k in seg:
            A(f'<rect x="{X(a):.1f}" y="{y}" width="{(b - a) * sc:.1f}" height="24" fill="{COL[k]}" stroke="#555"/>')
            if (b - a) * sc > 70: txt((X(a) + X(b)) / 2, y + 16, NAME[k], size=10, c="#000")
    else:
        base = y + 24
        txt(20, y + 17, lab, anchor="start", c=c); txt(20, y + 31, kind, anchor="start", size=10, c="#888")
        A(f'<line x1="{X0}" y1="{base}" x2="{X1}" y2="{base}" stroke="#ddd"/>')
        pts = []; prev = None
        for r in rows:
            v = bool(r[key]); yy = base - 24 if v else base
            if prev is None: pts.append(f"M{X(r['t']):.1f},{yy}")
            elif v != prev: pts.append(f"L{X(r['t']):.1f},{base - 24 if prev else base} L{X(r['t']):.1f},{yy}")
            prev = v
        pts.append(f"L{X(TE):.1f},{base - 24 if prev else base}")
        A(f'<path d="{" ".join(pts)}" fill="none" stroke="{c}" stroke-width="2"/>')
    y += 46
yb = y
marks = [(2.0, "impulsivo", 0), (4.0, "Tacita", 1), (9.0, "richiesta finita: RIPOSO", 0), (11.0, "fisso", 1),
         (13.0, "Tacita", 0), (19.0, "T_Ripresa: riprende fisso", 1), (24.0, "fine fisso: impulsivo", 0),
         (25.0, "Tacita", 1), (28.0, "Abilita = 0", 0)]
for t, l, lv in marks:
    yy = yb + 12 + lv * 22
    A(f'<line x1="{X(t):.1f}" y1="60" x2="{X(t):.1f}" y2="{yy - 12}" stroke="#999" stroke-dasharray="4,3"/>')
    txt(X(t), yy, l, size=11)
txt(X0, yb + 70, "Tacita a 16 s ignorata (già TACITATA). Tempo → (1 tacca = 1 s; uscita simulata con la logica dell'FB)", anchor="start", size=11, c="#555")
for i in range(int(TE) + 1):
    A(f'<line x1="{X(i):.1f}" y1="{yb - 6}" x2="{X(i):.1f}" y2="{yb - 2}" stroke="#999"/>')
A('</svg>')
open(OUT + "timechart_segnalazione_acustica.svg", "w").write("\n".join(s))
for r in rows[::10]: print(r["t"], r["st"], end=" | ")
