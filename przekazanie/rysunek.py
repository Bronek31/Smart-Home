"""Rysunek: RainPoint IK149 przy szklarni na parapecie. Pionowy, do czytania na telefonie.
Skala sceny 13,4 px = 1 cm (szklarnia 45 x 35 cm, wiaderko ok. 5 l, 3 l wody = ok. 10,6 cm)."""
import math
import pathlib
import random

random.seed(7)
W, H = 1200, 2262
o = []
a = o.append
TUSZ, SZARY = '#22302a', '#55645c'
WODA, WODA_C = '#1683d8', '#0b5a9b'
CZER = '#d9480f'


def T(x, y, s, z=24, w=400, c=TUSZ, an='start', e=''):
    a(f'<text x="{x}" y="{y}" font-size="{z}" font-weight="{w}" fill="{c}" text-anchor="{an}" {e}>{s}</text>')


def R(x, y, w, h, f, r=0, s='none', sw=2, e=''):
    a(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}" {e}/>')


def P(d, s='none', w=3, f='none', e=''):
    a(f'<path d="{d}" stroke="{s}" stroke-width="{w}" fill="{f}" stroke-linecap="round" stroke-linejoin="round" {e}/>')


def C(x, y, r, f, s='none', sw=2, e=''):
    a(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}" {e}/>')


def E(x, y, rx, ry, f, s='none', sw=2, e=''):
    a(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}" stroke="{s}" stroke-width="{sw}" {e}/>')


def N(n, x, y):
    C(x, y, 23, CZER, '#fff', 4)
    T(x, y + 9, n, 27, 800, '#fff', 'middle')


def kropla(x, y, k=1.0, c=WODA):
    P(f'M{x} {y} q{-9 * k} {13 * k} 0 {17 * k} q{9 * k} {-4 * k} 0 {-17 * k}z', c, 1.5, c)


# ---------------------------------------------------------------- rośliny (jak na rysunku w aplikacji)
def lisc(x, y, dl, sz, kat, kol, jas):
    k = math.radians(kat)
    tx, ty = x + dl * math.cos(k), y + dl * math.sin(k)
    nx, ny = -math.sin(k), math.cos(k)
    mx, my = (x + tx) / 2, (y + ty) / 2
    c1, c2 = (mx + nx * sz, my + ny * sz), (mx - nx * sz, my - ny * sz)
    j = c1 if sum(c1) < sum(c2) else c2
    return (f'<path d="M{x:.1f} {y:.1f}Q{c1[0]:.1f} {c1[1]:.1f} {tx:.1f} {ty:.1f}Q{c2[0]:.1f} {c2[1]:.1f} {x:.1f} {y:.1f}Z" fill="{kol}"/>'
            f'<path d="M{x:.1f} {y:.1f}Q{j[0]:.1f} {j[1]:.1f} {tx:.1f} {ty:.1f}Z" fill="{jas}" opacity=".55"/>')


def lod(x, y, x2, y2, gr, kol, wyg=0):
    return (f'<path d="M{x:.1f} {y:.1f}Q{(x + x2) / 2 + wyg:.1f} {(y + y2) / 2:.1f} {x2:.1f} {y2:.1f}" fill="none" '
            f'stroke="{kol}" stroke-width="{gr}" stroke-linecap="round"/>')


def g(x, y, k, s):
    a(f'<g transform="translate({x} {y}) scale({k})">{s}</g>')


def bazylia(s):
    h, p, dl = 13 + 26 * s, random.uniform(-3, 3), 9 + 5 * s
    r = lod(0, 0, p, -h, 1.4, '#a3c072', p)
    if s > .3:
        r += lisc(p * .5, -h * .55, dl * .6, dl * .45, -165, '#5aa644', '#a3dc7b') + lisc(p * .5, -h * .55, dl * .6, dl * .45, -15, '#5aa644', '#a3dc7b')
    r += lisc(p, -h, dl, dl * .72, -172, '#4f9a3a', '#93d36c') + lisc(p, -h, dl, dl * .72, -8, '#4f9a3a', '#93d36c')
    return r + lisc(p, -h, dl * .7, dl * .5, -118, '#5ba845', '#a8e081') + lisc(p, -h, dl * .7, dl * .5, -62, '#5ba845', '#a8e081')


def melisa(s):
    r, k = '', 3 + round(5 * s)
    for i in range(k):
        kat = -165 + 130 * (i + .5) / k + random.uniform(-5, 5)
        dl = 5 + 14 * s * random.uniform(.6, 1)
        ex, ey = dl * math.cos(math.radians(kat)), dl * math.sin(math.radians(kat)) - 3 * s
        ld = 4.5 + 5 * s
        r += lod(0, 0, ex, ey, .9, '#6e9a3e') + lisc(ex, ey, ld, ld * .62, kat, '#5f9a45', '#a9d47a')
    return r


def szczypior(s, gr, kol, n):
    r, dl = '', 5 + 46 * s
    for i in range(n):
        p = (i - (n - 1) / 2) * 1.5
        l = dl * random.uniform(.65, 1)
        r += lod(p * .4, 0, p * random.uniform(1.6, 3.2), -l, gr, random.choice(kol), p * .3)
    return r


def kwiatki(s):
    r, k = '', 3 + round(4 * s)
    for i in range(k):
        kat = -160 + 140 * (i + .5) / k
        dl = 6 + 14 * s * random.uniform(.6, 1)
        ex, ey, rr = dl * math.cos(math.radians(kat)), dl * math.sin(math.radians(kat)) - 4 * s, 2.4 + 3 * s
        r += lod(0, 0, ex, ey, .9, '#6a9c45')
        r += f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{rr:.1f}" fill="#5f9e4a"/><circle cx="{ex - rr * .25:.1f}" cy="{ey - rr * .25:.1f}" r="{rr * .6:.1f}" fill="#9bd07a" opacity=".6"/>'
    return r


def pomidor(h, n):
    r = lod(0, 0, 1.5, -h, 1.8, '#8fae6a', 2)
    for i in range(n):
        st, yy = 1 if i % 2 else -1, -h * (.45 + .5 * i / (n - 1))
        dl, kat = 17 - 1.2 * i, (-14 - 5 * i) if st > 0 else (-166 + 5 * i)
        k = math.radians(kat)
        ex, ey = dl * math.cos(k), yy + dl * math.sin(k)
        r += lod(0, yy, ex, ey, 1, '#7fa35a')
        for t in (.5, .8):
            for z in (-1, 1):
                r += lisc(ex * t, yy + (ey - yy) * t, 6.4, 3.4, kat + z * 58, '#3f7d36', '#73b05d')
        r += lisc(ex, ey, 9, 4.6, kat + st * 12, '#3f7d36', '#73b05d')
    return r + lisc(1.5, -h, 8, 4, -120, '#4b8c40', '#83bf6b') + lisc(1.5, -h, 8, 4, -60, '#4b8c40', '#83bf6b')


# ---------------------------------------------------------------- tło i definicje
a('<defs>'
  '<linearGradient id="niebo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cfe4f0"/><stop offset="1" stop-color="#eaf4f8"/></linearGradient>'
  '<linearGradient id="swiatlo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3bf" stop-opacity=".85"/><stop offset="1" stop-color="#fff3bf" stop-opacity="0"/></linearGradient>'
  '<linearGradient id="korpus" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#777d82"/><stop offset="1" stop-color="#565b60"/></linearGradient>'
  '<linearGradient id="wodag" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a9d8f5"/><stop offset="1" stop-color="#7fbfe9"/></linearGradient>'
  '<clipPath id="scena"><rect x="30" y="150" width="1140" height="650" rx="18"/></clipPath>'
  '</defs>')
R(0, 0, W, H, '#f6f4ee')
T(40, 74, 'Podlewanie szklarni: RainPoint IK149', 47, 800)
T(40, 120, 'Podlewa sam co 12 godzin. 3 litry wody na 7 dni.', 29, 400, SZARY)

# ---------------------------------------------------------------- scena: okno, parapet, kaloryfer
Y0 = 690                                   # wierzch parapetu
a('<g clip-path="url(#scena)">')
R(30, 150, 1140, 650, '#efece3')
R(30, 150, 1140, 552, '#fff')
R(54, 174, 530, 516, 'url(#niebo)')
R(612, 174, 534, 516, 'url(#niebo)')
for x in range(210, 1010, 40):
    R(x, 746, 30, 80, '#fbfaf7', 7, '#d2cfc6')
R(30, Y0, 1140, 34, '#fff', 0, '#cfcdc4', 3)
# słoik
R(50, 596, 86, 94, '#eef6f8', 14, '#9fb3b8', 3)
R(56, 580, 74, 20, '#b98d5a', 5)
# storczyk
P('M1138 610 q-10 -120 -58 -196', '#5c8a4b', 5)
for x, y in ((1080, 412), (1100, 448), (1118, 490)):
    for k in range(5):
        E(round(x + 13 * math.cos(k * 1.257)), round(y + 13 * math.sin(k * 1.257)), 11, 9, '#d78bc0')
    C(x, y, 5, '#f3d34a')
a('<ellipse cx="1118" cy="606" rx="38" ry="10" fill="#4d8a48" transform="rotate(16 1118 606)"/>')
P('M1096 612 h110 l-14 78 h-82z', '#a9886a', 2, '#c9a585')

# ---------------------------------------------------------------- szklarnia: wnętrze i tylny rząd
G0, G1, GT = 150, 752, 221
R(G0, GT, G1 - G0, Y0 - GT, '#f4faf9', 4, e='opacity=".82"')
P(f'M250 268 H626 L706 500 H176 Z', f='url(#swiatlo)')
R(236, 248, 402, 16, '#fffbe0', 8, '#cfc68a')
P('M638 256 H733 V684', '#8a8f92', 4)
T(437, 298, 'lampa', 22, 400, '#6b6a45', 'middle')
X = [(168, 204), (380, 126), (513, 206)]   # duża, mała, duża
RT, RP = 437, 502                          # wysokość krawędzi doniczek: tył, przód


def doniczka(x, y, w, h):
    P(f'M{x} {y} h{w} l-13 {h} h{-(w - 26)}z', f='#33383a')
    R(x - 4, y - 5, w + 8, 14, '#454c4f', 4)
    E(x + w / 2, y + 1, w / 2 - 7, 5, '#5b3b28')


for (x, w) in X:
    doniczka(x + 6, RT, w - 12, 80)
for dx, s in ((38, .55), (72, .66), (108, .7), (146, .6), (172, .5)):
    g(168 + dx, RT + 1, 2.1, szczypior(s, 1.2, ['#4d8f4a', '#6cae5c', '#3f7f42'], 6))
for dx, s in ((36, .5), (66, .62), (94, .45)):
    g(380 + dx, RT + 1, 2.0, kwiatki(s))
g(596, RT + 1, 2.75, pomidor(44, 5))
g(662, RT + 1, 2.1, pomidor(24, 3))

# wężyk główny: od zaworka za ramą szklarni, w dół tylnym rogiem, potem między rzędami
MY = 486
GLOWNY = f'M884 440 V414 Q884 396 866 396 H738 Q716 396 716 418 V{MY - 20} Q716 {MY} 696 {MY} H196'
P(GLOWNY, '#fff', 13)
P(GLOWNY, WODA, 8)
R(180, MY - 9, 20, 18, WODA_C, 4)          # korek na końcu
TYL = (252, 430, 548, 672)                 # szalotka, kwiatki, pomidor x2
for x in TYL:
    P(f'M{x} {MY} V{RT - 16}', '#fff', 10)
    P(f'M{x} {MY} V{RT - 16}', WODA, 5.5)
    P(f'M{x + 3} {RT - 16} L{x + 12} {RT + 4}', '#1f2426', 5.5)
    R(x - 8, RT - 27, 16, 16, WODA_C, 4)
    C(x, MY, 7, WODA_C, '#fff', 2)
    kropla(x + 23, RT - 17, 1.05)

# przedni rząd
for (x, w) in X:
    R(x - 2, 634, w + 4, 56, '#fff', 5, '#c9cdc9', 2)
for (x, w) in X:
    doniczka(x, RP, w, 134)
for dx, s in ((34, .42), (100, .62), (166, .6)):
    g(168 + dx, RP + 1, 2.1, szczypior(s, 1.2, ['#4d9a48', '#6cb55c', '#3a803d'], 8))
for dx, s in ((30, .3), (60, .42), (94, .34)):
    g(380 + dx, RP + 1, 2.1, melisa(s))
for i, v in enumerate((.3, .5, .2, .55, .35, .6, .25, .45)):
    g(513 + 22 + i * 23, RP + 1, 1.75, bazylia(v))
PRZOD = (236, 484, 570, 664)               # cebula, melisa, bazylia x2
for x in PRZOD:
    P(f'M{x} {MY} V{RP - 2}', '#fff', 10)
    P(f'M{x} {MY} V{RP - 2}', WODA, 5.5)
    R(x - 7, RP - 9, 14, 16, WODA_C, 4)
    C(x, MY, 7, WODA_C, '#fff', 2)
    kropla(x + 18, RP - 9, 1.05)
for (x, w), n in zip(X, ('cebula', 'melisa', 'bazylia')):
    T(x + w / 2, 606, n, 25, 700, '#fff', 'middle')
for (x, w), n in zip(X, ('tył: szalotka', 'tył: kwiatki', 'tył: pomidor')):
    T(x + w / 2, 670, n, 20, 500, TUSZ, 'middle')
# czujnik na lewej ścianie
R(160, 332, 58, 66, '#fff', 11, '#aab2ad', 3)
R(169, 342, 40, 44, '#c9d1cb', 4)
T(189, 361, '19,8', 15, 700, TUSZ, 'middle')
T(189, 379, '66%', 14, 700, TUSZ, 'middle')
# rama
R(G0, GT, G1 - G0, Y0 - GT, 'none', 4, '#fff', 15)
R(G0 - 8, GT - 8, G1 - G0 + 16, Y0 - GT + 8, 'none', 6, '#b4bbb6', 2)
R(G0 + 8, GT + 8, G1 - G0 - 16, Y0 - GT - 14, 'none', 2, '#b4bbb6', 2)
P('M232 410 L352 286 M262 416 L388 286', '#fff', 6, e='opacity=".6"')

# ---------------------------------------------------------------- wiaderko z wodą i pompka
B0, B1, BT = 806, 1078, 437                # góra wiaderka
WY = Y0 - 142                              # lustro 3 l wody, ok. 10,6 cm


def skos(y):                               # boki wiaderka zwężają się ku dołowi
    k = 16 * (y - BT) / (Y0 - BT)
    return B0 + k, B1 - k


(l0, p0), (l1, p1), (l2, p2) = skos(BT), skos(WY), skos(Y0)
P(f'M{l0} {BT} H{p0} L{p2} {Y0 - 2} H{l2} Z', f='#edf5f9', e='opacity=".9"')
P(f'M{l1 + 2:.1f} {WY} H{p1 - 2:.1f} L{p2 - 2} {Y0 - 5} H{l2 + 2} Z', f='url(#wodag)')
P('M1044 430 V618', '#fff', 13)
P('M1044 430 V618', WODA, 8)
R(1038, 610, 12, 16, '#dfe5e8', 2, '#8d979c', 2)
R(1023, 624, 38, 56, '#f3f6f7', 7, '#8d979c', 2.5)
for y in (634, 656):
    R(1028, y, 28, 17, '#aeb9bf', 3)
P(f'M{l1 + 2:.1f} {WY} H{p1 - 2:.1f} L{p2 - 2} {Y0 - 5} H{l2 + 2} Z', f='#9fd2f2', e='opacity=".35"')
P(f'M{l1 + 2:.1f} {WY} H{p1 - 2:.1f}', '#5fa9d8', 3)
P(f'M{l0} {BT} L{l2} {Y0 - 2} H{p2} L{p0} {BT}', '#7f98a6', 4)
R(B0 - 8, BT - 13, B1 - B0 + 16, 15, '#8fa6b3', 6)
T(906, 628, '3 l wody', 34, 800, '#0b4d85', 'middle')
T(1012, 674, 'filtr', 21, 600, '#0b4d85', 'end')
P('M1002 440 V416 Q1002 398 1023 398 Q1044 398 1044 416 V432', '#fff', 13)
P('M1002 440 V416 Q1002 398 1023 398 Q1044 398 1044 416 V432', WODA, 8)
# kabel USB-C z lewej strony pompki
P('M848 498 H800 Q786 498 786 514 V684', '#3a3f43', 5)
a('<g transform="translate(-8 0)">')
# pompka (skośna, jak na zdjęciu producenta)
R(906, 420, 68, 26, '#565b60', 8)
P('M866 436 H1014 Q1022 436 1024 444 L1036 520 V536 Q1036 546 1026 546 H854 Q844 546 844 536 V520 L856 444 Q858 436 866 436Z', '#474c50', 2.5, 'url(#korpus)')
P('M844 522 H1036', '#474c50', 2)
P('M872 446 H1008 L1018 514 H862Z', f='#8d9194')
for cx, kat in ((901, 0), (979, -30)):
    E(cx, 480, 35, 29, '#474b4f')
    E(cx, 480, 24, 20, '#8d9194', '#dcdedf', 4)
    E(cx, 480, 11, 9.5, '#7ac214', '#fff', 2)
    x, y = cx + 24 * math.cos(math.radians(kat)), 480 + 20 * math.sin(math.radians(kat))
    E(round(x, 1), round(y, 1), 5, 5, '#25e63f')
R(926, 507, 28, 10, '#7ac214', 5, '#fff', 1.5)
a('</g>')
# zaworek tuż za pompką
R(806, 383, 38, 26, '#eef3f5', 8, '#7f8c93', 3)
P('M825 386 V406', '#7f8c93', 3)
# lustro wody niżej niż kroplowniki
P(f'M170 {WY} H806', CZER, 2.5, e='stroke-dasharray="11 9"')
a('</g>')
N(1, 1090, 560)
N(2, 932, 392)
N(3, 825, 350)
N(4, 716, 356)
N(5, 508, 440)
N(6, 786, 612)

# ---------------------------------------------------------------- legenda
def karta(y, h, tytul=None):
    R(30, y, 1140, h, '#fff', 18, '#e0ddd3')
    if tytul:
        T(62, y + 50, tytul, 32, 800)


karta(816, 272)
L = [('1', 'Wiaderko ok. 5 l, przykryte', 'woda stoi niżej niż kroplowniki (kreski)'),
     ('2', 'Pompka IK149', 'wisi na krawędzi, zawsze nad wodą'),
     ('3', 'Zaworek z zestawu', 'tuż za pompką, żeby woda nie ciekła sama'),
     ('4', 'Wężyk', 'tylnym prawym rogiem, obok kabla lampy'),
     ('5', '8 kroplowników', 'wbite w ziemię, na końcu wężyka korek'),
     ('6', 'Kabel USB-C', 'zasilacz 5 V/1 A dołóż swój, np. od telefonu')]
for i, (n, b, t) in enumerate(L):
    x, y = (74, 1 + 868 + i * 82) if i < 3 else (636, 869 + (i - 3) * 82)
    N(n, x, y)
    T(x + 38, y - 1, b, 26, 700)
    T(x + 38, y + 30, t, 23, 400, '#44524a')

# ---------------------------------------------------------------- tarcze z ustawieniem
karta(1104, 432, 'Tak ustaw pompkę')
R(62, 1180, 708, 330, 'url(#korpus)', 34, '#474c50', 3)
R(82, 1196, 668, 298, '#8d9194', 118)


def tarcza(cx, cy, napis, pola, wyb, ikony):
    r1, r2 = 88, 136
    for i in range(12):
        s0, s1 = math.radians(i * 30 - 105 + 1.2), math.radians(i * 30 - 75 - 1.2)
        kol = '#2fbf3a' if i == wyb else '#474b4f'
        p = [(cx + r * math.cos(s), cy + r * math.sin(s)) for r, s in ((r1, s0), (r2, s0), (r2, s1), (r1, s1))]
        if napis == 'HOW OFTEN' and i in (0, 11):
            if i:
                continue
            s0 -= math.radians(30)
            p = [(cx + r * math.cos(s), cy + r * math.sin(s)) for r, s in ((r1, s0), (r2, s0), (r2, s1), (r1, s1))]
        P(f'M{p[0][0]:.1f} {p[0][1]:.1f} L{p[1][0]:.1f} {p[1][1]:.1f} A{r2} {r2} 0 0 1 {p[2][0]:.1f} {p[2][1]:.1f} '
          f'L{p[3][0]:.1f} {p[3][1]:.1f} A{r1} {r1} 0 0 0 {p[0][0]:.1f} {p[0][1]:.1f}Z', f=kol)
    C(cx, cy, 76, 'none', '#dcdedf', 14)
    s0, s1 = math.radians(wyb * 30 - 105), math.radians(wyb * 30 - 75)
    P(f'M{cx + 76 * math.cos(s0):.1f} {cy + 76 * math.sin(s0):.1f} A76 76 0 0 1 {cx + 76 * math.cos(s1):.1f} {cy + 76 * math.sin(s1):.1f}',
      '#25e63f', 14, e='style="stroke-linecap:butt"')
    for i, t in enumerate(pola):
        if t is None:
            continue
        k = math.radians(i * 30 - 90)
        x, y = cx + 112 * math.cos(k), cy + 112 * math.sin(k)
        if ' ' in t:
            T(round(x, 1), round(y - 2, 1), t.split()[0], 15, 700, '#fff', 'middle')
            T(round(x, 1), round(y + 14, 1), t.split()[1], 15, 700, '#fff', 'middle')
        else:
            z = 24 if i == wyb else 22
            T(round(x, 1), round(y + z * .36, 1), t, z, 800 if i == wyb else 600, '#fff', 'middle')
    for i, rodzaj in ikony:
        k = math.radians(i * 30 - (105 if napis == 'HOW OFTEN' else 90))
        x, y = cx + 112 * math.cos(k), cy + 112 * math.sin(k)
        if rodzaj == 'kropla':
            kropla(round(x, 1) + 2, round(y, 1) - 11, 1.2, '#fff')
        else:
            R(round(x - 13, 1), round(y - 10, 1), 13, 20, 'none', 3, '#fff', 2)
            T(round(x + 9, 1), round(y + 9, 1), '!', 24, 700, '#fff', 'middle')
        if rodzaj == 'kropla' and napis == 'HOW LONG':
            T(round(x + 17, 1), round(y + 8, 1), '!', 24, 700, '#fff', 'middle')
    T(cx, cy - 39, napis, 14, 800, '#3b3f42', 'middle')
    C(cx, cy + 4, 34, '#7ac214', '#fff', 5)
    for s in (0, 180):
        a(f'<g transform="rotate({s} {cx} {cy + 4})"><path d="M{cx - 14} {cy + 1} A14 14 0 0 1 {cx + 10} {cy - 6}" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'
          f'<path d="M{cx + 15} {cy + 1} L{cx + 15} {cy - 13} L{cx + 3} {cy - 3}Z" fill="#fff"/></g>')


tarcza(240, 1345, 'HOW OFTEN', [None, '6h', '8h', '12h', '1d', '2d', '3d', '5d', '7d', '14d', 'ONE TIME', None], 3, [(0, 'kropla')])
tarcza(592, 1345, 'HOW LONG', [None, 'OFF', '15s', '30s', '1m', '2m', '3m', '5m', '10m', '15m', '20m', None], 2, [(0, 'bateria'), (11, 'kropla')])
T(416, 1434, 'MANUAL', 16, 800, '#fff', 'middle')
R(382, 1442, 68, 32, '#7ac214', 16, '#fff', 3)
R(411, 1447, 7, 16, '#fff', 3.5)
P('M411 1456 h9 q6 0 6 6 v1 q0 6 -6 6 h-4 q-3 0 -5 -3 l-4 -5 q2 -3 4 -1z', '#fff', 1, '#fff')
for y, b, t in ((1214, '12h', 'co 12 godzin'), (1284, '15s', 'ok. 125 ml na raz'), (1354, 'MANUAL', 'próba ręczna')):
    T(800, y, b, 32, 800, '#1f8a2a' if b != 'MANUAL' else TUSZ)
    T(800, y + 30, t, 24, 400, '#44524a')
T(800, 1432, 'Ustaw to ok. 7:00 lub 19:00.', 24, 600)
T(800, 1468, 'Brak prądu kasuje program,', 24, 600, CZER)
T(800, 1498, 'wtedy ustaw go od nowa.', 24, 600, CZER)

# ---------------------------------------------------------------- widok z góry
karta(1552, 430, 'Widok z góry: 8 kroplowników')
R(62, 1626, 640, 330, '#f3f8f7', 10, '#b4bbb6', 3)
XG = [(80, 200), (292, 132), (436, 204)]
for (x, w), t, f in zip(XG, ('szalotka', 'kwiatki', 'pomidor'), ('cebula', 'melisa', 'bazylia')):
    for y, n in ((1642, t), (1810, f)):
        R(x, y, w, 130, '#33383a', 9)
        R(x + 10, y + 10, w - 20, 110, '#6d4a34', 6)
        T(x + w / 2, y + (38 if y < 1700 else 110), n, 23, 700, '#fff', 'middle')
MG = 1791
P(f'M740 1660 H690 Q672 1660 672 1678 V{MG - 16} Q672 {MG} 656 {MG} H112', '#fff', 14)
P(f'M740 1660 H690 Q672 1660 672 1678 V{MG - 16} Q672 {MG} 656 {MG} H112', WODA, 9)
R(94, MG - 10, 22, 20, WODA_C, 4)
for x, y in ((166, 1722), (340, 1722), (486, 1722), (590, 1722), (196, 1862), (376, 1862), (486, 1862), (590, 1862)):
    P(f'M{x} {MG} V{y}', '#fff', 11)
    P(f'M{x} {MG} V{y}', WODA, 6)
    C(x, y, 13, WODA_C, '#fff', 3.5)
T(750, 1668, 'od pompki', 24, 700, WODA_C)
for y, s, w in ((1728, 'Bazylia i pomidor: po 2,', 600), (1760, 'bo piją najwięcej.', 400), (1806, 'Reszta: po 1.', 600),
                (1852, 'W zestawie jest 10 sztuk,', 400), (1884, 'więc 2 zostają w zapasie.', 400),
                (1930, 'Przód (pokój) jest na dole.', 400)):
    T(750, y, s, 25, w, TUSZ if w == 600 else '#44524a')

# ---------------------------------------------------------------- woda
R(30, 1998, 1140, 234, '#e4f1fb', 18, '#b9d8ee')
T(166, 2122, '3 l', 104, 800, '#0b4d85', 'middle')
T(166, 2172, 'wlej na 7 dni', 27, 700, '#0b4d85', 'middle')
T(320, 2058, 'Pompka zużyje ok. 1,75 l', 32, 800)
T(320, 2098, 'ok. 125 ml × 2 razy na dobę × 7 dni', 26, 400, '#33423a')
T(320, 2140, 'Reszta to zapas: filtr ma być cały czas pod wodą.', 26, 400, '#33423a')
T(320, 2194, 'Liczone z danych producenta. Najpierw zrób tydzień próby w domu.', 25, 600, CZER)

(pathlib.Path(__file__).parent / 'podlewanie-ik149.svg').write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
    f'font-family="Inter,DejaVu Sans,Arial,sans-serif">' + ''.join(o) + '</svg>', encoding='utf-8')
