"""The home page plate: one engraved elevation of a working plant, drawn in code.

The drawing is permanent. It has twelve named places (PLACES) and every lesson is filed under one of them by the
"place" in its meta file, so a new lesson never needs a new drawing: its place turns red while it is the latest,
and a place with no lesson yet is drawn in pencil. EQ holds pieces first drawn for a lesson (keyed by its number),
X the others. Light comes from the left; shade is ruled lines that tighten towards the dark side."""
import random, re
R = random.Random(7)
W, H, GB, GF, GS = 3900, 1310, 870, 1100, 1186      # width, height, back-row grade, front edge, foot of the soil      # sheet, back-row grade, front edge of the ground
f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
def P(d, c="l", **k): return f'<path class="{c}" d="{d}"{"".join(f" {a.replace("_","-")}={chr(34)}{v}{chr(34)}" for a, v in k.items())}/>'
def rect(x, y, w, h, c="o", r=0): return f'<rect class="{c}" x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"' + (f' rx="{r}"' if r else "") + "/>"
def circ(x, y, r, c="o"): return f'<circle class="{c}" cx="{f(x)}" cy="{f(y)}" r="{f(r)}"/>'
def line(x1, y1, x2, y2, c="l"): return P(f"M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}", c)
DARK = (.5, .6, .685, .755, .815, .865, .905, .94, .97)
def shade_v(x, y, w, h, top=0, bot=0):
    return P("".join(f"M{f(x+w*k)} {f(y+top*(1-(1-(2*k-1)**2)**.5))}V{f(y+h-bot*(1-(1-(2*k-1)**2)**.5))}" for k in DARK) + f"M{f(x+w*.06)} {f(y+top*.5)}V{f(y+h-bot*.5)}", "t")
def shade_h(x, y, w, h, r=0):
    return P("".join(f"M{f(x+r*(1-(1-(2*k-1)**2)**.5))} {f(y+h*k)}H{f(x+w-r*(1-(1-(2*k-1)**2)**.5))}" for k in DARK), "t")
def vessel(x, y, w, h, dome=None, c="o", shade=True):
    """vertical vessel with dished heads; y is the crown, h the full height"""
    d = dome or w*.28
    s = P(f"M{f(x)} {f(y+d)}C{f(x)} {f(y-d*.33)} {f(x+w)} {f(y-d*.33)} {f(x+w)} {f(y+d)}V{f(y+h-d)}C{f(x+w)} {f(y+h+d*.33)} {f(x)} {f(y+h+d*.33)} {f(x)} {f(y+h-d)}Z", c)
    if shade: s += shade_v(x, y+d*.45, w, h-d*.9, d*.6, d*.6) + P(f"M{f(x)} {f(y+d)}H{f(x+w)}M{f(x)} {f(y+h-d)}H{f(x+w)}", "t")
    return s
def drum(x, y, w, h, c="o", shade=True):
    d = h*.3
    s = P(f"M{f(x+d)} {f(y)}H{f(x+w-d)}C{f(x+w+d*.33)} {f(y)} {f(x+w+d*.33)} {f(y+h)} {f(x+w-d)} {f(y+h)}H{f(x+d)}C{f(x-d*.33)} {f(y+h)} {f(x-d*.33)} {f(y)} {f(x+d)} {f(y)}Z", c)
    if shade: s += shade_h(x+2, y, w-4, h, d*.7) + P(f"M{f(x+d)} {f(y)}V{f(y+h)}M{f(x+w-d)} {f(y)}V{f(y+h)}", "t")
    return s
def pipe(d, w=11): return f'<path class="po" d="{d}" stroke-width="{w}"/><path class="pi" d="{d}" stroke-width="{f(w-4.6)}"/>'
def flange(x, y, w, vert=True): return rect(x-w/2, y-3, w, 6) if vert else rect(x-3, y-w/2, 6, w)
def bow(x, y, a=15, b=11, c="o"): return P(f"M{x-a} {y-b}L{x+a} {y+b}V{y-b}L{x-a} {y+b}Z", c)
def saddle(x, y0, y1, w=26): return P(f"M{x-w/2} {y0}L{x-w/2-4} {y1}H{x+w/2+4}L{x+w/2} {y0}Z", "o")
def skirt(x, y, w, base=GB): return P(f"M{x} {y}L{x-5} {base}H{x+w+5}L{x+w} {y}Z", "o") + P("".join(f"M{f(x+w*k)} {y}L{f(x+w*k+(k-.5)*10)} {base}" for k in DARK[2:]), "t") + P(f"M{x+w/2-7} {base}v-14a7 7 0 0 1 14 0v14", "l")
def platform(x, y, w): return P(f"M{x} {y}h{w}", "l") + P(f"M{x} {y-15}h{w}" + "".join(f"M{f(x+i*w/4)} {y}v-15" for i in range(5)), "t")
def ladder(x, y0, y1): return P(f"M{x} {y0}V{y1}M{x+8} {y0}V{y1}" + "".join(f"M{x} {y}h8" for y in range(int(y0)+6, int(y1), 10)), "t")
def dots(x, y, w, h, n, r=1.6, c="k"): return "".join(circ(x+R.random()*w, y+R.random()*h, r*(.7+.6*R.random()), c) for _ in range(n))
def plume(x, y, s=1, c="t"):
    return f'<g class="plume">' + P(f"M{x} {y}c{-14*s} {-14*s} {10*s} {-26*s} {-4*s} {-42*s}s{8*s} {-30*s} {-6*s} {-50*s}M{x+7*s} {y}c{12*s} {-16*s} {-8*s} {-28*s} {8*s} {-46*s}s{-6*s} {-26*s} {10*s} {-44*s}M{x+15*s} {y}c{14*s} {-12*s} {4*s} {-26*s} {18*s} {-38*s}s{0} {-24*s} {14*s} {-34*s}", c) + "</g>"

EQ = {}
def eq(n, area, name, box, tag, art, lead=None):
    EQ[n] = dict(area=area, name=name, box=box, tag=tag, art=art, lead=lead)

# ---- storage and pipelines ------------------------------------------------------------------------
s = rect(50, 615, 260, 255) + P("M44 615L180 572L316 615Z", "o") + P("M180 572L110 615M180 572L250 615M180 572L285 615", "t") + shade_v(50, 615, 260, 255)
s += P("M50 666H310M50 717H310M50 768H310M50 819H310", "t")
s += P("M92 648C130 636 190 654 232 642C240 690 228 740 238 846C190 838 130 852 90 844C98 780 84 700 92 648Z", "cut")
s += P("M91 726C120 720 150 732 180 726S220 722 234 726C233 760 234 800 238 846C190 838 130 852 90 844C95 800 92 770 91 726Z", "q")
s += pipe("M150 560V690", 13) + P("M144 692L138 726M150 692V728M156 692L163 726", "t")
s += P("".join(f"M{x} {y}h12" for x, y in ((106,752),(134,768),(168,752),(200,770),(116,796),(150,806),(186,798),(212,812),(128,826))), "chg")
s += P("M196 650V694L188 706L200 710L190 725", "bolt") + P("M196 640V690", "l") + circ(196, 692, 4, "k")
s += ladder(300, 600, 870)
eq(10, 0, "Storage tank, filling", (40, 545, 285, 330), (75, 560), s)

s = saddle(400, 815, 870) + saddle(520, 815, 870) + drum(350, 735, 222, 92)
s += P("M372 784C400 776 430 792 462 784S520 778 549 786C548 806 540 818 530 826H392C380 820 374 804 372 784Z", "ice")
s += P("".join(f"M{x} 827l3 {l}l3 -{l}" for x, l in ((394,12),(408,20),(421,10),(440,16),(456,24),(470,12),(486,18),(502,10),(515,15))), "t")
s += "".join(P(f"M{x-6} {y}h12M{x-3} {y-5}l6 10M{x+3} {y-5}l-6 10", "t") for x, y in ((396,801),(432,808),(470,799),(508,808),(534,797)))
s += P("M446 826l4 -14l-7 -9l6 -12l-5 -11l4 -10", "crk") + pipe("M500 737V700H528", 10) + plume(532, 700, .55) + flange(500, 733, 22)
eq(21, 0, "Chilled pressure vessel", (342, 660, 238, 212), (385, 700), s)

s = P("M352 918v20M345 938h14M520 918v20M513 938h14", "l") + pipe("M322 905H566", 20) + bow(360, 905, 17, 14) + bow(515, 905, 17, 14)
s += P("M360 891v-14M350 877h20M515 891v-14M505 877h20", "l") + circ(437, 878, 12) + P("M437 890v6M437 878l6 -6", "l")
s += P("M392 890c5 -6 -5 -10 0 -16M407 890c5 -6 -5 -10 0 -16M467 890c5 -6 -5 -10 0 -16M482 890c5 -6 -5 -10 0 -16", "t")
eq(2, 0, "Pipe shut in between two valves", (318, 866, 246, 76), (318, 962), s)

s = P("M578 938H706V926H578Z", "o") + pipe("M566 905H600", 20) + pipe("M622 880V815H706", 13)
s += circ(612, 900, 31) + circ(612, 900, 12) + P("M612 869a31 31 0 0 1 31 31M612 878a22 22 0 0 1 22 22M590 922a31 31 0 0 0 44 0", "t") + rect(643, 894, 12, 12)
s += rect(655, 880, 46, 40, "o", 4) + shade_h(657, 880, 42, 40) + rect(670, 872, 14, 8) + flange(622, 866, 24)
s += '<g class="spin" >' + P("M612 900m-10 0q5 -7 10 0t10 0M612 890q7 5 0 10t0 10", "l") + "</g>"
eq(1, 0, "Pump on variable speed", (572, 800, 136, 142), (658, 790), s)

s = pipe("M0 1008H1252", 30) + P("".join(f"M{x} 996V1021" for x in range(24, 1080, 60)), "t")
s += P("M1120 940V1046H1232V940", "pit") + pipe("M1120 1008H1232", 30) + bow(1176, 1008, 30, 23) + P("M1176 985V958M1160 958h32", "l")
s += "".join(P(f"M{1128-i*22-i*i*3} 996q-9 12 0 24", "wave") for i in range(9))
eq(15, 0, "Long liquid line, valve closing", (0, 978, 1250, 72), (1010, 968), s)

# ---- heat and reaction -----------------------------------------------------------------------------
s = P("M728 870v-16M872 870v-16M776 870v-16M824 870v-16", "l") + rect(782, 190, 36, 300) + shade_v(782, 190, 36, 300) + P("M778 200H822M778 230H822", "l")
s += rect(766, 478, 68, 82) + P("".join(f"M772 {y}H828" for y in (494, 508, 522, 536, 550)), "coil") + P("M766 560L720 640V856H880V640L834 560Z", "o")
s += P("M742 652H858V842H742Z", "cut") + "".join(circ(x, y, 6) for x in (751, 849) for y in range(664, 842, 17)) + P("M720 640H880", "l")
s += '<g class="flame">' + "".join(P(f"M{x-13} 842C{x-18} 806 {x-4} 794 {x-2} {t}C{x+6} 790 {x+18} 808 {x+13} 842Z", "fi") + P(f"M{x-6} 842C{x-8} 822 {x} 814 {x} {t+34}C{x+3} 814 {x+8} 824 {x+6} 842Z", "fi2") for x, t in ((778, 742), (801, 724), (824, 748))) + "</g>"
s += P("M868 650V850M873 650V850M877 650V850", "t") + plume(788, 184, 1.05)
eq(16, 1, "Fired heater", (712, 90, 176, 782), (738, 540), s)

s = saddle(950, 838, 870) + saddle(1060, 838, 870) + saddle(950, 740, 786) + saddle(1060, 740, 786)
for y, open_ in ((688, True), (784, False)):
    s += drum(918, y, 176, 56) + rect(944, y-5, 7, 66) + rect(953, y-5, 7, 66)
    if open_:
        s += rect(966, y+7, 104, 42, "cut", 5) + P("".join(f"M966 {y+y2}H1070" for y2 in (15, 24, 33, 42)), "coil")
        s += "".join(circ(972+R.random()*92, y+R.choice((15, 24, 33, 42))+R.uniform(-2, 2), R.uniform(2, 4.6), "foul") for _ in range(26))
s += pipe("M1068 686V664", 12) + pipe("M932 688V664", 12) + pipe("M1068 744V784", 12)
eq(6, 1, "Shell-and-tube exchanger", (912, 660, 188, 212), (1010, 660), s)

s = pipe("M1062 912H1202", 16) + bow(1131, 912, 19, 14) + P("M1131 898V858", "l") + P("M1101 846C1103 822 1159 822 1161 846Z", "o") + rect(1099, 846, 64, 8) + P("M1112 854L1126 872H1136L1150 854", "l") + P("M1140 829l9 14M1148 832l6 11", "t")
s += P("M1100 806q8 -17 16 0t16 0t16 0t16 0", "wv")
eq(5, 1, "Control valve", (1080, 786, 100, 146), (1078, 826), s)

s = skirt(1190, 830, 56) + vessel(1186, 500, 64, 345) + P("M1196 560H1240V780H1196Z", "cut") + P("M1202 560V780M1234 560V780", "l")
s += P("M1196 590l5 5l-4 7l5 5M1196 640l6 4l-5 8l5 6M1240 612l-6 5l5 7l-4 6M1240 690l-5 4l4 8l-5 6M1196 716l5 6l-4 6l5 7M1240 742l-5 5l4 8", "crk")
s += "".join(circ(1208+R.random()*20, 566+R.random()*206, 2.4, "ring") for _ in range(20)) + pipe("M1218 503V470H1388", 13) + flange(1218, 494, 28)
s += platform(1172, 548, 14) + P("M1186 548H1250", "t")
eq(13, 1, "Hot hydrogen vessel", (1172, 455, 96, 416), (1180, 462), s)

s = skirt(1296, 826, 92) + vessel(1290, 390, 104, 452)
for i, y in enumerate((446, 566, 686)):
    s += rect(1300, y, 84, 74, "cut") + "".join(circ(1303+4+(j % 11)*7.6+(3.8 if (j//11) % 2 else 0), y+6+(j//11)*7.8, 2.5, "cat") for j in range(99) if (j % 11) < 10 or not (j//11) % 2) + P(f"M1300 {y+74}H1384M1300 {y}H1384", "l")
for y in (540, 660): s += pipe(f"M1394 {y-8}H1424V{y+16}H1394", 9) + circ(1424, y+4, 13) + P(f"M1414 {y+8}l6 -9l8 9l6 -9", "l")
s += pipe("M1342 392V356H1268V470", 13)
eq(23, 1, "Converter with interbed cooling", (1284, 330, 160, 542), (1390, 366), s)

s = P("M1466 800V870M1562 800V870M1458 870h16M1554 870h16", "l") + P("M1452 690V790C1452 846 1576 846 1576 790V690Z", "o") + P("M1462 676V786C1462 832 1566 832 1566 786V676C1566 656 1462 656 1462 676Z", "o")
s += P("M1470 690H1558V784C1558 822 1470 822 1470 784Z", "cut") + P("M1470 724q11 -5 22 0t22 0t22 0t22 0V784C1558 822 1470 822 1470 784Z", "q") + P("M1452 706H1462M1452 724H1462M1452 742H1462M1452 760H1462M1452 778H1462M1566 706h10M1566 724h10M1566 742h10M1566 760h10M1566 778h10", "t")
s += rect(1502, 622, 24, 30, "o", 3) + rect(1506, 652, 16, 12) + line(1514, 664, 1514, 780) + '<g class="stir">' + P("M1490 780q12 -12 24 0t24 0q-12 12 -24 0t-24 0Z", "k") + "</g>"
s += P("M1536 614h26v22l-9 12h-8l-9 -12Z", "o") + P("M1549 648v20", "l") + '<g class="drip">' + circ(1549, 700, 3.4, "k") + "</g>" + P("M1484 740c6 -8 -4 -12 2 -20M1538 762c6 -8 -4 -12 2 -20", "bub")
eq(4, 1, "Semi-batch reactor", (1446, 604, 136, 268), (1478, 610), s)

# ---- separation ------------------------------------------------------------------------------------
s = skirt(1624, 830, 52) + vessel(1622, 120, 56, 726, 18) + P("".join(f"M1622 {y}H1678" for y in range(160, 830, 14)), "t")
for y in (210, 370, 530, 690): s += platform(1600, y, 22) + platform(1678, y, 18)
s += ladder(1610, 210, 860) + pipe("M1650 122V92H1704V736", 12)
eq(3, 2, "Tall splitter column", (1592, 70, 122, 802), (1590, 130), s)

s = ""
for x, wet in ((1728, .62), (1800, .18)):
    s += P(f"M{x+6} 830V870M{x+50} 830V870", "l") + vessel(x, 610, 56, 236) + rect(x+9, 648, 38, 160, "cut")
    s += rect(x+9, 648, 38, 160*wet, "q") + "".join(circ(x+13+(j % 5)*7.4+(3.7 if (j//5) % 2 else 0), 653+(j//5)*7.7, 2.3, "cat") for j in range(100) if (j % 5) < 4 or not (j//5) % 2)
s += pipe("M1756 612V584H1828V612", 11) + pipe("M1756 844V858H1828V844", 9) + bow(1792, 584, 12, 9)
eq(17, 2, "Molecular-sieve dryers", (1722, 560, 142, 312), (1740, 556), s)

s = skirt(1900, 826, 90) + vessel(1894, 250, 102, 592)
s += P("M1906 292H1984V800H1906Z", "cut")
for i in range(10):
    y = 338+i*46; left = i % 2 == 0; hh = 9 + max(0, i-3)*4.6
    x0, x1 = (1906, 1968) if left else (1922, 1984)
    s += P(f"M{x0} {y}V{f(y-hh)}q5 -4 10 0t10 0t10 0t10 0t10 0t12 0V{y}Z", "q") + P(f"M{x0} {y}H{x1}", "l") + (P(f"M1968 {y-10}V{y+34}", "l") if left else P(f"M1922 {y-10}V{y+34}", "l"))
s += '<g class="rise">' + "".join(circ(1926+R.random()*40, 330+i*46-R.uniform(4, 30), R.uniform(1.8, 3.6), "ring") for i in range(10) for _ in range(5)) + "</g>"
s += pipe("M1945 252V216H2014V738", 13) + platform(1874, 560, 20)
eq(14, 2, "Tray column, flooding", (1872, 196, 150, 676), (1906, 214), s)

s = P("M2036 520V870M2176 520V870M2030 700H2182M2030 520H2182", "l") + P("M2042 520V870M2170 520V870M2036 700L2176 520M2036 520L2176 700", "t")
s += pipe("M2044 470V440", 12) + P("M2034 462H2060L2084 472H2098L2150 458V506L2098 492H2084L2060 502H2034Z", "o") + P("M2036 494H2150M2040 489H2130M2060 484H2140", "t") + P("M2040 482H2062l12 -4M2040 482H2062l12 4", "l") + pipe("M2066 520V498", 13)
s += drum(2100, 640, 74, 38) + pipe("M2152 482H2166V640", 11) + P("M2080 482h20M2086 477l14 5l-14 5M2108 482h30M2126 476l14 6l-14 6", "jet")
s += pipe("M2137 678V712", 8) + ""
eq(22, 2, "Steam ejector", (2024, 424, 176, 276), (2132, 424), s)

s = saddle(2060, 842, 870, 20) + saddle(2146, 842, 870, 20) + P("M2024 800H2054L2070 762H2160C2182 762 2182 850 2160 850H2070L2054 838H2024Z", "o") + shade_h(2070, 762, 92, 88)
s += P("M2064 790H2162V842H2068L2058 836V802Z", "cut") + P("M2064 796q8 -4 16 0t16 0t16 0t16 0t16 0t18 0V842H2068L2058 836V802Z", "q") + P("M2032 810H2150M2032 819H2150M2032 828H2150", "coil") + P("M2032 806H2152q6 13 0 26H2032", "film")
s += rect(2018, 792, 7, 54) + pipe("M2112 764V577", 12) + flange(2112, 577, 24) + '<g class="rise">' + "".join(circ(2070+R.random()*84, 790-R.random()*22, 2.6, "ring") for _ in range(9)) + "</g>"
eq(20, 2, "Kettle reboiler", (2012, 726, 172, 146), (2084, 722), s)

s = skirt(2226, 830, 66) + vessel(2222, 640, 74, 206) + P("M2222 762H2296", "t") + pipe("M2222 700H2196", 12)
s += pipe("M2259 642V560", 17) + flange(2259, 636, 32) + flange(2259, 558, 38)
s += P("M2237 552L2281 552L2271 522H2247Z", "o") + P("M2247 522H2300V496H2283V478H2235V522Z", "o") + rect(2237, 398, 44, 82, "cut", 3) + rect(2231, 474, 56, 8) + rect(2243, 380, 32, 18) + rect(2252, 368, 14, 13)
s += '<g class="lift">' + P("M2242 470L2276 463L2242 453L2276 446L2242 436L2276 429L2242 419L2276 412L2246 404", "spr") + line(2259, 404, 2259, 540) + rect(2246, 536, 26, 7, "k") + "</g>"
s += pipe("M2300 509H2328V330", 19) + plume(2320, 322, 1.0)
s += "".join(f'<g class="puls" style="animation-delay:{i*.18:.2f}s">'+P(d, "wave")+"</g>" for i, d in enumerate(("M2214 440q-12 18 0 36", "M2202 430q-18 28 0 56", "M2190 420q-24 38 0 76")))
eq(24, 2, "Relief valve on a knock-out drum", (2182, 200, 168, 672), (2208, 372), s)

# ---- utilities and control ------------------------------------------------------------------------
s = P("M2372 560V870M2572 560V870", "l") + P("M2380 560V870M2580 560V870M2372 720L2580 640M2372 640L2580 720", "t") + rect(2362, 632, 228, 9) + rect(2362, 718, 228, 7)
s += rect(2340, 580, 274, 52, "o") + shade_h(2340, 580, 274, 52) + P("M2380 580v52M2430 580v52M2566 580v52", "l")
s += P("M2440 576C2456 584 2470 572 2488 580S2526 574 2552 580V634C2530 626 2508 640 2488 632S2456 640 2440 634Z", "cut") + rect(2440, 592, 112, 27, "o") + "".join(P(f"M{x} {y}q6 -7 13 -1t10 5q-6 7 -13 3t-10 -7Z", "rust") for x, y in ((2448, 602), (2476, 611), (2500, 600), (2526, 609)))
s += '<g class="drip">' + circ(2476, 646, 3.2, "k") + circ(2520, 652, 3, "k") + "</g>"
eq(8, 3, "Insulated line, cladding cut away", (2336, 566, 282, 92), (2466, 548), s)

s = P("M2384 870V846H2566V870", "o") + drum(2388, 772, 104, 72) + P("M2408 772V844M2424 772V844M2440 772V844M2456 772V844M2472 772V844", "l") + rect(2492, 800, 14, 14) + rect(2506, 780, 58, 60, "o", 4) + shade_h(2508, 780, 54, 60) + rect(2526, 770, 18, 10)
s += pipe("M2408 772V744", 14) + pipe("M2470 772V736", 11) + pipe("M2408 748H2470", 7) + bow(2440, 748, 10, 7)
eq(12, 3, "Centrifugal compressor", (2376, 704, 200, 168), (2358, 806), s)

s = rect(2768, 350, 30, 300) + shade_v(2768, 350, 30, 300) + P("M2764 360h38", "l") + rect(2630, 650, 172, 220) + shade_v(2630, 650, 172, 220) + rect(2642, 672, 140, 186, "cut")
s += P("".join(f"M{f(2716+dx)} 640C{f(2716+dx*2.6)} 700 {f(2716+dx*2.6)} 780 {f(2716+dx*.8)} 826" for dx in (-30, -20, -10, 10, 20, 30)), "coil")
s += '<g class="flame">' + P("M2646 850C2640 812 2656 806 2656 780C2668 806 2680 816 2674 850Z", "fi") + P("M2653 850C2652 830 2660 824 2660 810C2666 824 2670 834 2667 850Z", "fi2") + "</g>"
s += circ(2716, 828, 27) + circ(2716, 616, 52) + circ(2716, 616, 45, "cut") + P("M2672 606q11 -6 22 0t22 0t22 0t22 0A45 45 0 0 1 2672 606Z", "q") + '<g class="rise">' + "".join(circ(2690+R.random()*52, 618+R.random()*32, R.uniform(2, 4.2), "ring") for _ in range(12)) + "</g>"
s += pipe("M2716 565V530H2824V690", 13) + P("M2664 594h-12v44h12M2652 606h-6", "l")
eq(18, 3, "Boiler and steam drum", (2624, 340, 182, 532), (2652, 560), s)

s = pipe("M2824 690V878", 13) + P("M2806 878H2842V894C2842 910 2806 910 2806 894Z", "o") + P("M2812 890h24", "t") + pipe("M2842 896H2866V924", 9) + pipe("M2806 896H2796V934", 7) + flange(2824, 872, 24) + P("M2872 922c8 -10 -2 -16 8 -26s0 -18 8 -26M2880 926c12 -8 4 -16 14 -24s2 -14 12 -22M2868 918c-2 -10 6 -14 2 -24", "bub")
eq(11, 3, "Steam trap", (2796, 700, 112, 240), (2852, 790), s)

s = P("M2902 700L2886 870H3062L3046 700Z", "o") + P("M2922 714H3026L3034 850H2914Z", "cut") + P("".join(f"M2918 {y}l{l} 0" for y, l in ()) + "".join(f"M{f(2921-i*.9)} {742+i*7}L{f(3027+i*.9)} {742+i*7}" for i in range(9)) + "".join(f"M{x} 742l-16 56M{x-16} 742l16 56" for x in range(2938, 3034, 14)), "coil")
s += P("".join(f"M{x} {R.randint(804, 822)}v{R.randint(8, 16)}" for x in range(2924, 3028, 9)), "rain") + P("M2911 848q10 -5 20 0t20 0t20 0t20 0t20 0t24 0L3036 862H2912Z", "q")
s += P("M2896 760l-9 5M2894 778l-9 5M2892 796l-9 5M2890 814l-9 5M2889 832l-9 5M3052 760l9 5M3054 778l9 5M3056 796l9 5M3058 814l9 5M3059 832l9 5", "l") + P("M2936 700L2944 650H3004L3012 700Z", "o") + shade_v(2944, 652, 60, 46)
s += '<g class="fan" >' + P("M2974 648C2960 638 2946 640 2944 648C2952 654 2966 652 2974 648C2988 658 3002 656 3004 648C2996 642 2982 644 2974 648Z", "k") + "</g>" + P("M2944 650H3004", "l") + plume(2950, 636, 1.25) + plume(2976, 636, 1.1)
s += P("M2932 728H3016M2932 728v-6M2960 728v7M2988 728v7M3016 728v7", "t")
eq(9, 3, "Cooling tower", (2880, 470, 190, 402), (2898, 660), s)

s = rect(3086, 734, 114, 136) + rect(3094, 742, 106, 120, "cut") + P("M3104 856V790H3170V856", "o") + P("".join(f"M{x} 790V856" for x in range(3109, 3168, 5)), "t") + rect(3099, 784, 8, 78) + rect(3167, 784, 8, 78)
s += drum(3104, 748, 30, 20, shade=False) + drum(3142, 748, 30, 20, shade=False) + P("M3119 768V784M3157 768V784", "l") + '<g class="rise">' + "".join(circ(x+R.uniform(-5, 5), 772+R.random()*10, 2, "ring") for x in (3119, 3157) for _ in range(3)) + "</g>"
eq(19, 3, "Water electrolyser", (3080, 736, 120, 136), (3074, 762), s)
s = P("M3076 600H3200V734H3076Z", "o") + P("M3068 600H3200V588H3068Z", "o") + rect(3090, 618, 110, 100, "win") + P("M3098 640q8 -9 16 0t16 0t16 0t16 0t16 0M3098 662l12 -5l10 7l14 -12l12 6l14 -9l16 7M3098 684h30l4 -10h22l6 6h20", "trend") + P("M3098 700H3188", "l")
s += circ(3142, 686, 9, "k") + P("M3126 718C3126 696 3158 696 3158 718Z", "k")
eq(7, 3, "Control room", (3066, 584, 134, 148), (3050, 566), s)

# ---- parts that belong to a place but had no lesson of their own, and places still waiting --------
X = {}
X["sphere"] = ((524, 562, 160, 310), circ(604, 640, 72) + shade_v(556, 584, 96, 112) + P("M532 640q72 26 144 0M604 568q-34 72 0 144", "t") + P("M546 684L536 870M662 684L672 870M604 712V870M539 800L604 740L669 800", "l"))
X["truck"] = ((30, 1006, 220, 92), drum(34, 1012, 160, 54) + P("M74 1012v54M114 1012v54M154 1012v54", "t") + rect(96, 1004, 26, 9) + P("M200 1024H226L242 1048V1076H200Z", "o") + P("M208 1030H223L234 1048H208Z", "cut") + P("M34 1070H242", "l") + "".join(circ(x, 1082, 13) + circ(x, 1082, 4, "k") for x in (62, 94, 172, 222)))
X["hammer"] = ((0, 1106, 912, 74), pipe("M0 1144H912", 28) + P("".join(f"M{x} 1133V1155" for x in range(24, 760, 58)), "t") + P("M792 1100V1180H896V1100", "pit") + pipe("M792 1144H896", 28) + bow(844, 1144, 27, 21) + P("M844 1123V1108M829 1108h30", "l") + "".join(f'<g class="puls" style="animation-delay:{i*.16:.2f}s">'+P(f"M{800-i*21-i*i*2.6:.0f} 1132q-9 12 0 24", "wave")+"</g>" for i in range(9)))
_fan = lambda x: f'<g class="fan">' + P(f"M{x} 1036C{x-14} 1027 {x-30} 1029 {x-32} 1036C{x-24} 1042 {x-10} 1040 {x} 1036C{x+14} 1045 {x+30} 1043 {x+32} 1036C{x+24} 1030 {x+10} 1032 {x} 1036Z", "k") + "</g>"
X["aircooler"] = ((1126, 900, 206, 196), P("M1138 1040V1095M1229 1040V1095M1320 1040V1095M1138 1090L1229 1046L1320 1090", "l") + rect(1128, 968, 202, 34) + P("".join(f"M{x} 970V1000" for x in range(1136, 1328, 6)), "t") + P("M1134 1002L1148 1032H1212L1224 1002ZM1234 1002L1248 1032H1312L1324 1002Z", "o") + P("M1144 1032H1216V1042H1144ZM1244 1032H1316V1042H1244Z", "o") + _fan(1180) + _fan(1280) + pipe("M1140 970V946H1128", 10) + "".join(P(f"M{x} 958c-7 -10 7 -18 0 -30s6 -14 0 -22", "bub") for x in (1170, 1202, 1234, 1266, 1298)))
X["reflux"] = ((1698, 936, 152, 160), saddle(1732, 1066, 1095, 18) + saddle(1814, 1066, 1095, 18) + drum(1702, 1028, 144, 42) + P("M1716 1046q8 -4 16 0t16 0t16 0t16 0t16 0t16 0t16 0L1826 1064H1720Z", "q") + P("M1726 990V1030M1822 990V1030", "l") + drum(1710, 956, 128, 34) + rect(1726, 952, 6, 42) + pipe("M1774 958V936", 10) + pipe("M1774 990V1030", 10))
X["absorber"] = ((2052, 250, 80, 622), skirt(2070, 830, 46) + vessel(2066, 260, 54, 586) + rect(2075, 304, 36, 476, "cut") + "".join(P(f"M2075 {y}h36v92h-36Z" + "".join(f"M2075 {y+k}l36 23M2111 {y+k}l-36 23" for k in (0, 23, 46, 69)), "t") + P(f"M2075 {y}h36M2075 {y+92}h36", "l") for y in (336, 456, 576)) + P("M2081 314l5 10M2093 314v11M2105 314l-5 10", "rain") + P("M2075 726q9 -5 18 0t18 0V780H2075Z", "q") + pipe("M2093 262V232H2140V738", 11) + platform(2120, 440, 14))
X["separator"] = ((2066, 960, 246, 136), saddle(2106, 1042, 1095) + saddle(2272, 1042, 1095) + drum(2070, 976, 238, 72) + P("M2092 986H2286V1038H2092Z", "cut") + P("M2092 1008q9 -4 18 0t18 0t18 0t18 0t18 0t18 0t18 0t18 0V1022H2092Z", "oil") + P("M2092 1022H2236V1038H2092Z", "q") + P("M2236 1004V1038", "l") + P("M2240 1026H2286V1038H2240Z", "oil") + P("M2172 1048V1078H2196V1048", "o") + pipe("M2100 978V962", 11) + pipe("M2270 978V962", 11) + dots(2100, 1010, 120, 10, 14, 1.6))
X["solids"] = ((1466, 320, 128, 550), P("M1486 470V868M1552 470V868M1486 700L1552 600M1486 600L1552 700", "l") + P("M1480 350C1480 334 1558 334 1558 350V470L1526 556H1512L1480 470Z", "o") + shade_v(1480, 352, 78, 116) + P("M1480 470H1558", "t") + P("M1519 332V364M1510 364h18l5 10h-28Z", "l") + P("M1508 380l-16 40M1514 380l-6 44M1524 380l6 44M1530 380l16 40", "t") + dots(1500, 430, 38, 60, 26, 1.7) + dots(1510, 562, 18, 40, 14, 1.7) + P("M1494 868V640H1544V868", "l"))
X["bagfilter"] = ((2486, 560, 110, 312), P("M2500 760V870M2584 760V870", "l") + rect(2494, 620, 96, 100) + shade_v(2494, 620, 96, 100) + P("M2494 720L2534 790H2550L2590 720Z", "o") + "".join(rect(x, 636, 12, 74, "cut", 4) for x in (2502, 2520, 2538, 2556)) + pipe("M2494 646H2470V446", 13) + pipe("M2570 620V570H2596", 12) + dots(2536, 796, 12, 40, 12, 1.7))
X["dryer"] = ((2344, 976, 252, 122), P("M2376 1050V1095H2404V1050M2534 1058V1095H2562V1058", "o") + '<g>' + P("M2356 992L2584 1004V1058L2356 1046Z", "o") + P("M2356 1006L2584 1018M2356 1020L2584 1032M2356 1032L2584 1044M2356 1040L2584 1052", "t") + P("M2380 990V1050H2396V991ZM2538 999V1059H2554V1000Z", "o") + "</g>" + P("M2346 984H2358V1054H2346ZM2582 996H2594V1066H2582Z", "o") + dots(2588, 1070, 10, 22, 12, 1.8) + P("M2576 1095q12 -16 24 0", "l"))
X["turbine"] = ((2842, 984, 206, 112), rect(2846, 1074, 200, 21) + P("M2856 1040L2884 1020H2900L2936 1000V1074L2900 1060H2884L2856 1050Z", "o") + P("M2892 1022V1060M2904 1016V1062M2916 1010V1066M2926 1005V1070", "l") + rect(2936, 1034, 14, 10) + rect(2950, 1006, 84, 68, "o", 8) + shade_h(2952, 1006, 80, 68) + P("M2970 1006V1074M2986 1006V1074M3002 1006V1074M3018 1006V1074", "t") + rect(2974, 996, 34, 10) + pipe("M2866 1034V990H2844", 10))
X["transformer"] = ((3058, 976, 82, 120), rect(3064, 1022, 70, 62) + P("".join(f"M{x} 1028V1078" for x in range(3070, 3132, 6)), "t") + rect(3058, 1084, 82, 11) + "".join(P(f"M{x} 1022V994M{x-5} 1016h10M{x-5} 1009h10M{x-5} 1002h10", "l") + circ(x, 991, 3.4, "k") for x in (3078, 3099, 3120)))
X["basin"] = ((3158, 1062, 206, 116), P("M3164 1100V1128L3244 1174H3280L3358 1128V1100Z", "o") + P("M3172 1112H3350V1126L3277 1168H3247L3172 1126Z", "q") + P("M3172 1112q11 -4 22 0t22 0t22 0M3284 1112q11 -4 22 0t22 0t22 0", "t") + P("M3158 1086H3364M3164 1086v14M3358 1086v14M3261 1086V1160", "l") + P("M3158 1074H3364" + "".join(f"M{x} 1086v-12" for x in range(3164, 3364, 22)), "t") + '<g class="stir">' + P("M3196 1132L3261 1162L3328 1132M3214 1141v8M3234 1150v8M3290 1150v8M3310 1141v8", "l") + "</g>")
X["control"] = ((3384, 640, 176, 232), rect(3392, 700, 160, 170) + P("M3384 700L3392 678H3552L3560 700Z", "o") + rect(3406, 720, 132, 88, "win") + P("M3414 738q8 -9 16 0t16 0t16 0t16 0t16 0t16 0t16 0M3414 756l12 -5l10 7l14 -12l12 6l14 -9l18 8l16 -5M3414 773h36l4 -9h22l6 6h42", "trend") + P("M3406 790H3538", "l") + "".join(circ(x, 778, 8, "k") + P(f"M{x-15} 808C{x-15} 787 {x+15} 787 {x+15} 808Z", "k") for x in (3444, 3500)) + rect(3458, 826, 28, 44) + P("M3479 850v2M3406 826h38v20h-38ZM3500 826h38v20h-38Z", "l"))
def man(x, y, s=1): return circ(x, y-46*s, 5.5*s, "k") + P(f"M{x-8*s} {y-47*s}h{16*s}M{x-6*s} {y-49*s}a{6*s} {6*s} 0 0 1 {12*s} 0Z", "l") + P(f"M{x-6*s} {y-39*s}h{12*s}l{2*s} {20*s}h{-4*s}l{1*s} {19*s}h{-5*s}l{-1*s} {-15*s}l{-2*s} {15*s}h{-5*s}l{2*s} {-19*s}h{-3*s}Z", "k")
# the site's name in Greek as the rooftop sign of the control room: mētis is practical wisdom, and this is where it is used
SIGN = "μῆτις"
X["sign"] = ((3384, 566, 176, 112), P("M3404 678V660M3438 678V660M3472 678V660M3506 678V660M3540 678V660M3404 678L3438 660M3472 678L3438 660M3472 678L3506 660M3540 678L3506 660", "t")
             + P("M3392 660H3552", "l") + "".join(f'<text class="{c}" lang="grc" x="3472" y="638">{SIGN}</text>' for c in ("sign halo h1", "sign halo h2", "sign halo", "sign")))
X["crew"] = ((3410, 1030, 120, 66), man(3440, 1095, 1.25) + man(3476, 1095, 1.2) + P("M3449 1062h14v11h-14Z", "o"))
X["flare"] = ((2380, 96, 156, 776), P("M2451 170V870M2463 170V870M2446 170h22M2457 300L2388 870M2457 300L2526 870", "l") + P("".join(f"M2451 {y}h12" for y in range(190, 870, 16)), "t") + '<g class="flame">' + P("M2449 166C2436 136 2458 126 2455 92C2478 120 2480 144 2465 166Z", "fi") + P("M2453 166C2449 150 2458 144 2458 128C2468 144 2467 156 2462 166Z", "fi2") + "</g>")
X["sealdrum"] = ((3600, 984, 214, 112), saddle(3636, 1054, 1095) + saddle(3768, 1054, 1095) + drum(3606, 1000, 194, 60) + P("M3624 1034q10 -5 20 0t20 0t20 0t20 0t20 0t20 0t20 0t20 0L3772 1052H3632Z", "q") + pipe("M3634 1002V984", 11) + pipe("M3770 1002V978H3814", 13))

# ---- the twelve places. A lesson is filed under exactly one: where you would stand when it goes wrong ----
# Laid out as a site is: storage, then the process from left to right, utilities, the control room clear of the
# process, and the flare at the far end. (name on the plate, what belongs there, x0, x1, pieces, quiz lenses)
#   piece = (art, dx, dy): art is the number of the lesson it was first drawn for, or a name in X
B, F2 = 0, 225      # back row stays at grade; front row drops to the front edge
PLACES = {
 "storage":     ("Storage", "Tanks, spheres, cold vessels and loading", 20, 490, [("sphere", -212, B), (10, -15, B), (21, -85, F2), ("truck", 0, 0)]),
 "piping":      ("Pumps, pipes|and valves", "Moving liquids: head, surge, valves, insulation", 508, 908, [(8, -1820, B), (5, -466, -64), (2, 200, 157), (1, 200, 157), ("hammer", 0, 0)]),
 "heat":        ("Heaters and|exchangers", "Furnaces, shell-and-tube, air coolers", 924, 1332, [(16, 215, B), (13, -50, B), (6, 10, F2), ("aircooler", 0, 0)]),
 "reactors":    ("Reactors", "Fixed beds, stirred tanks, electrolysers", 1350, 1672, [(23, 70, B), (4, 84, B), (19, -1610, F2)]),
 "distillation":("Distillation", "Columns, trays, reboilers, condensers", 1690, 2036, [(3, 100, B), (14, 0, B), ("reflux", 0, 0), (20, -150, F2)]),
 "gas":         ("Gas treating", "Absorbers, dryers, separators, membranes", 2054, 2318, [("absorber", 0, 0), (17, 442, B), ("separator", 0, 0)]),
 "solids":      ("Solids", "Dryers, filters, crystals, powders and dust", 2338, 2598, [("solids", 880, B), ("bagfilter", 0, 0), ("dryer", 0, 0)]),
 "compressors": ("Compressors|and vacuum", "Moving gases: surge, seals, refrigeration, ejectors", 2616, 2822, [(22, 600, B), (12, 242, F2)]),
 "steam":       ("Steam and|power", "Boilers, turbines, traps and electrical", 2840, 3142, [(18, 220, B), (11, 220, B), ("turbine", 0, 0), ("transformer", 0, 0)]),
 "cooling":     ("Cooling|and water", "Cooling towers, treatment and effluent", 3160, 3362, [(9, 285, B), ("basin", 0, 0)]),
 "control":     ("Control|room", "Data, alarms, control, economics", 3380, 3562, [("sign", 0, 0), ("control", 0, 0), ("crew", 0, 0)]),
 "relief":      ("Relief and|flare", "Relief valves, blowdown and flaring", 3580, 3880, [("flare", 1345, B), (24, 1395, B), ("sealdrum", 0, 0)]),
}
# Round close-ups beside a question: a lesson's own piece where one is drawn, otherwise its place's.
#   (piece, x, y, radius) in the piece's own coordinates
LENS = {"storage": (10, 180, 730, 165), "piping": (1, 640, 880, 95), "heat": (16, 800, 745, 165), "reactors": (23, 1360, 620, 150), "distillation": (14, 1945, 640, 150), "gas": (17, 1792, 725, 160),
        "solids": ("solids", 1524, 440, 125), "compressors": (12, 2476, 795, 120), "steam": (18, 2716, 715, 195), "cooling": (9, 2974, 760, 150), "control": ("control", 3472, 770, 130), "relief": (24, 2272, 470, 150)}
LENS_ART = {20: (2094, 800, 112), 19: (3143, 800, 92), 21: (460, 790, 140), 5: (1131, 870, 85), 13: (1218, 660, 180), 22: (2110, 560, 150), 3: (1650, 460, 370), 4: (1514, 740, 145), 2: (440, 900, 130), 11: (2840, 880, 90), 6: (1005, 762, 120), 8: (2476, 620, 145)}

def far():
    """Low ground on the horizon. The sky itself, the sun, the clouds and the title are page layers behind the plate."""
    return '<path class="far" d="M0 838C300 800 520 826 820 806S1500 826 1900 800S2700 822 3200 792S3700 820 3900 804V880H0Z"/>'
def ground():
    g = f'<path class="gr" d="M0 {GB-6}H{W}V{GF}H0Z"/><path class="l gl" d="M0 {GB}H{W}"/>'
    g += P("".join(f"M{f(x)} {f(y)}h{R.randint(16, 90)}" for x, y in ((R.uniform(0, W), GB+10+(GF-GB-18)*R.random()) for _ in range(330))), "t gl")
    g += f'<path class="soil" d="M0 {GF}H{W}V{GS}H0Z"/><path class="l gl" d="M0 {GF}H{W}"/>'
    g += P("".join(f"M{x} {GF+4}l-22 {R.randint(16, 28)}" for x in range(10, W+26, 13)), "t gl")
    g += P("".join(f"M{f(x)} {f(y)}q5 -4 10 0" for x, y in ((R.uniform(0, W), R.uniform(GF+36, GS-8)) for _ in range(190))), "t gl")
    return g + f'<path class="base" d="M0 {GS}H{W}V{H}H0Z"/><path class="l gl" d="M0 {GS}H{W}"/>'
def rack():
    xs = range(850, 3180, 155)
    return '<g class="rack">' + pipe("M800 742H3190", 11) + pipe("M800 760H3190", 9) + pipe("M800 778H3190", 12) + P("".join(f"M{x} 734V870M{x-12} 786h24M{x-12} 768h24" for x in xs), "l") + "</g>"

def art_of(a): return (EQ[a]["art"], EQ[a]["box"]) if isinstance(a, int) else (X[a][1], X[a][0])
MOVING = re.compile(r'<g class="(?:plume|fan|flame|stir|drip|rise|spin|lift|puls)"[^>]*>.*?</g>', re.S)     # none of these holds another <g>


def svg():
    """Two layers of the same size: the still drawing, and above it only the parts that move, so the browser never has to
    repaint the drawing to turn a fan. In the still layer the back row comes first, so nearer pieces cover farther ones."""
    R.seed(11)      # the same drawing on every build
    back, front, live = [], [], []
    for k, (name, scope, x0, x1, pieces) in PLACES.items():
        for a, dx, dy in pieces:
            art, (x, y, w, h) = art_of(a)
            head = f'<g class="unit" data-p="{k}" data-a="{a}"' + (f' transform="translate({dx} {dy})"' if dx or dy else "") + ">"
            g = head + f'<rect class="hit" x="{x}" y="{y}" width="{w}" height="{h}"/><g class="art">{MOVING.sub("", art)}</g></g>'
            (front if y+h+dy > GB+75 else back).append(g)
            mv = "".join(MOVING.findall(art))
            if mv:
                live.append(head + f'<g class="art">{mv}</g></g>')
    labs = []
    for k, (name, scope, x0, x1, pieces) in PLACES.items():
        c = (x0+x1)/2; ls = name.split("|")
        labs.append(f'<g class="lab" data-p="{k}" tabindex="0" role="button" aria-label="{name.replace("|", " ")}"><rect class="hit" x="{x0-8}" y="{GS+2}" width="{x1-x0+16}" height="{H-GS-2}"/><path class="br" d="M{x0} {GS+12}v9H{x1}v-9"/>'
                    + "".join(f'<text x="{f(c)}" y="{GS+57+i*48}">{t}</text>' for i, t in enumerate(ls)) + "</g>")
    box = f'viewBox="0 0 {W} {H}"'
    return (f'<div id="plate"><div class="wipe"><div class="wi"><svg class="still" {box} role="group" aria-label="Engraved elevation of a working plant in twelve named places. Each place holds the lessons about it.">'
            + "".join([far(), rack(), ground()] + back + front + labs) + f'</svg><svg class="life" {box} aria-hidden="true">' + "".join(live) + '</svg></div></div><i class="glow" aria-hidden="true"></i><i class="nib" aria-hidden="true"></i></div>')
def places():
    return [dict(k=k, n=v[0].replace("|", " "), s=v[1], x=(v[2]+v[3])/2) for k, v in PLACES.items()]
def lens(number, place):
    return [str(number), *LENS_ART[number]] if number in LENS_ART else [str(LENS[place][0]), *LENS[place][1:]]
