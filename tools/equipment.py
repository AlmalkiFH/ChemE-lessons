"""Every machine on the home page plate. EQ holds pieces first drawn for a lesson (keyed by its number), X the others.
Each is drawn in its own coordinates, standing on y = 870 (or 1095 for some front-row pieces); tools/plant.py places it."""
from engrave import *

EQ = {}
def eq(n, area, name, box, tag, art, lead=None):
    EQ[n] = dict(area=area, name=name, box=box, tag=tag, art=art, lead=lead)

# ---- storage and pipelines ------------------------------------------------------------------------
s = rect(50, 615, 260, 255) + P("M44 615L180 572L316 615Z", "o") + P("M180 572L110 615M180 572L250 615M180 572L285 615", "t") + shade_v(50, 615, 260, 255)
s += P("M50 666H310M50 717H310M50 768H310M50 819H310", "t")
s += P("M92 648C130 636 190 654 232 642C240 690 228 740 238 846C190 838 130 852 90 844C98 780 84 700 92 648Z", "cut")
s += P("M91 726C120 720 150 732 180 726S220 722 234 726C233 760 234 800 238 846C190 838 130 852 90 844C95 800 92 770 91 726Z", "q")
s += pipe("M150 562V690", 13) + flange(150, 562, 22) + P("M144 692L138 726M150 692V728M156 692L163 726", "t")
s += P("".join(f"M{x} {y}h12" for x, y in ((106,752),(134,768),(168,752),(200,770),(116,796),(150,806),(186,798),(212,812),(128,826))), "chg")
s += P("M196 650V694L188 706L200 710L190 725", "bolt") + P("M196 640V690", "l") + circ(196, 692, 4, "k")
s += ladder(300, 600, 870)
eq(10, 0, "Storage tank, filling", (40, 545, 285, 330), (75, 560), s)

s = saddle(400, 815, 870) + saddle(520, 815, 870) + drum(350, 735, 222, 92)
s += P("M372 784C400 776 430 792 462 784S520 778 549 786C548 806 540 818 530 826H392C380 820 374 804 372 784Z", "ice")
s += P("".join(f"M{x} 827l3 {l}l3 -{l}" for x, l in ((394,12),(408,20),(421,10),(440,16),(456,24),(470,12),(486,18),(502,10),(515,15))), "t")
s += "".join(P(f"M{x-6} {y}h12M{x-3} {y-5}l6 10M{x+3} {y-5}l-6 10", "t") for x, y in ((396,801),(432,808),(470,799),(508,808),(534,797)))
s += P("M446 826l4 -14l-7 -9l6 -12l-5 -11l4 -10", "crk") + pipe("M500 735V700H526", 10) + flange(527, 700, 16, False) + plume(535, 700, .55) + flange(500, 732, 22)
eq(21, 0, "Chilled pressure vessel", (342, 660, 238, 212), (385, 700), s)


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


s = pipe("M1218 506V396H1421.400V432", 12) + skirt(1190, 830, 56) + vessel(1186, 500, 64, 345)      # its overhead line feeds the converter next door
s += "" + P("M1196 560H1240V780H1196Z", "cut") + P("M1202 560V780M1234 560V780", "l")
s += P("M1196 590l5 5l-4 7l5 5M1196 640l6 4l-5 8l5 6M1240 612l-6 5l5 7l-4 6M1240 690l-5 4l4 8l-5 6M1196 716l5 6l-4 6l5 7M1240 742l-5 5l4 8", "crk")
s += "".join(circ(1208+R.random()*20, 566+R.random()*206, 2.4, "ring") for _ in range(20)) + flange(1218, 492, 26)
s += platform(1172, 548, 14) + P("M1186 548H1250", "t")
eq(13, 1, "Hot hydrogen vessel", (1172, 455, 96, 416), (1180, 462), s)

s = skirt(1296, 826, 92) + vessel(1290, 390, 104, 452)
for i, y in enumerate((446, 566, 686)):
    s += rect(1300, y, 84, 74, "cut") + "".join(circ(1303+4+(j % 11)*7.6+(3.8 if (j//11) % 2 else 0), y+6+(j//11)*7.8, 2.5, "cat") for j in range(99) if (j % 11) < 10 or not (j//11) % 2) + P(f"M1300 {y+74}H1384M1300 {y}H1384", "l")
for y in (540, 660): s = pipe(f"M1390 {y-8}H1417V{y+16}H1390", 9) + s + circ(1417, y+4, 13) + P(f"M1407 {y+8}l6 -9l8 9l6 -9", "l")
eq(23, 1, "Converter with interbed cooling", (1284, 330, 160, 542), (1390, 366), s)


# ---- separation ------------------------------------------------------------------------------------
s = pipe("M1650 126V92H1704V742", 12) + flange(1704, 742, 20) + skirt(1624, 830, 52) + vessel(1622, 120, 56, 726, 18) + P("".join(f"M1622 {y}H1678" for y in range(160, 830, 14)), "t")
for y in (210, 370, 530, 690): s += platform(1600, y, 22) + platform(1678, y, 18)
s += ladder(1610, 210, 860)
eq(3, 2, "Tall splitter column", (1592, 70, 122, 802), (1590, 130), s)

s = pipe("M1756 616V584H1828V616", 11) + pipe("M1756 840V858H1828V840", 9) + bow(1792, 584, 12, 9)
for x, wet in ((1728, .62), (1800, .18)):
    s += P(f"M{x+6} 830V870M{x+50} 830V870", "l") + vessel(x, 610, 56, 236) + rect(x+9, 648, 38, 160, "cut")
    s += rect(x+9, 648, 38, 160*wet, "q") + "".join(circ(x+13+(j % 5)*7.4+(3.7 if (j//5) % 2 else 0), 653+(j//5)*7.7, 2.3, "cat") for j in range(100) if (j % 5) < 4 or not (j//5) % 2)
eq(17, 2, "Molecular-sieve dryers", (1722, 560, 142, 312), (1740, 556), s)


# ---- utilities and control ------------------------------------------------------------------------

s = P("M3076 600H3200V734H3076Z", "o") + P("M3068 600H3200V588H3068Z", "o") + rect(3090, 618, 110, 100, "win") + P("M3098 640q8 -9 16 0t16 0t16 0t16 0t16 0M3098 662l12 -5l10 7l14 -12l12 6l14 -9l16 7M3098 684h30l4 -10h22l6 6h20", "trend") + P("M3098 700H3188", "l")
s += circ(3142, 686, 9, "k") + P("M3126 718C3126 696 3158 696 3158 718Z", "k")
eq(7, 3, "Control room", (3066, 584, 134, 148), (3050, 566), s)

# ---- parts that belong to a place but had no lesson of their own, and places still waiting --------
X = {}
X["absorber"] = ((2052, 250, 80, 622), pipe("M2093 266V232H2140V741", 11) + flange(2140, 741, 19) + skirt(2070, 830, 46) + vessel(2066, 260, 54, 586) + rect(2075, 304, 36, 476, "cut") + "".join(P(f"M2075 {y}h36v92h-36Z" + "".join(f"M2075 {y+k}l36 23M2111 {y+k}l-36 23" for k in (0, 23, 46, 69)), "t") + P(f"M2075 {y}h36M2075 {y+92}h36", "l") for y in (336, 456, 576)) + P("M2081 314l5 10M2093 314v11M2105 314l-5 10", "rain") + P("M2075 726q9 -5 18 0t18 0V780H2075Z", "q") + platform(2120, 440, 14))
X["basin"] = ((3158, 1062, 206, 116), P("M3164 1100V1128L3244 1174H3280L3358 1128V1100Z", "o") + P("M3172 1112H3350V1126L3277 1168H3247L3172 1126Z", "q") + P("M3172 1112q11 -4 22 0t22 0t22 0M3284 1112q11 -4 22 0t22 0t22 0", "t") + P("M3158 1086H3364M3164 1086v14M3358 1086v14M3261 1086V1160", "l") + P("M3158 1074H3364" + "".join(f"M{x} 1086v-12" for x in range(3164, 3364, 22)), "t") + '<g class="stir">' + P("M3196 1132L3261 1162L3328 1132M3214 1141v8M3234 1150v8M3290 1150v8M3310 1141v8", "l") + "</g>")
X["control"] = ((3384, 644, 176, 228), rect(3392, 668, 160, 202) + P("M3384 668L3392 646H3552L3560 668Z", "o") + rect(3406, 684, 132, 90, "win") + P("M3414 702q8 -9 16 0t16 0t16 0t16 0t16 0t16 0t16 0M3414 720l12 -5l10 7l14 -12l12 6l14 -9l18 8l16 -5M3414 738h36l4 -9h22l6 6h42", "trend")
              + "".join(circ(x, 740, 8, "k") + P(f"M{x-15} 774C{x-15} 749 {x+15} 749 {x+15} 774Z", "k") for x in (3444, 3500)) + P("M3406 757H3538", "l") + P("M3392 784H3552", "t")
              + rect(3452, 796, 38, 74) + rect(3459, 804, 24, 22, "win") + P("M3483 838v5M3446 870h50", "l") + P("M3462 792h18l-4 -6h-10Z", "o") + rect(3404, 802, 36, 28, "win") + rect(3502, 802, 36, 28, "win") + P("M3422 802v28M3520 802v28", "l"))
# the site's name in Greek as the rooftop sign of the control room: mētis is practical wisdom, and this is where it is used
SIGN = "μῆτις"
X["sign"] = ((3384, 566, 176, 112), P("M3404 678V660M3438 678V660M3472 678V660M3506 678V660M3540 678V660M3404 678L3438 660M3472 678L3438 660M3472 678L3506 660M3540 678L3506 660", "t")
             + P("M3392 660H3552", "l") + "".join(f'<text class="{c}" lang="grc" x="3472" y="638">{SIGN}</text>' for c in ("sign halo h1", "sign halo h2", "sign halo", "sign")))
X["crew"] = ((3410, 1030, 120, 66), man(3440, 1095, 1.25) + man(3476, 1095, 1.2) + P("M3449 1062h14v11h-14Z", "o"))


# ==== redrawn December 2026, after a review of every piece =========================================
sin, cos, rad = math.sin, math.cos, math.radians
def pts(p, close=False): return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in p) + ("Z" if close else "")

# ---- storage -------------------------------------------------------------------------------------
# A real sphere sits low: its columns meet it at the equator and it clears the ground by about a fifth of its height
cx, cy, r = 394, 752, 90
s = P(f"M{cx-46} {cy+60}V870M{cx+46} {cy+60}V870", "l") + P(f"M{cx-r} 806L{cx-46} 866M{cx-46} 806L{cx-r} 866M{cx-46} 822L{cx+46} 868M{cx+46} 822L{cx-46} 868M{cx+46} 806L{cx+r} 866M{cx+r} 806L{cx+46} 866", "t")
s += pipe(f"M{cx} {cy+r-4}V862H{cx+66}", 9) + bow(cx+24, 862, 8, 6) + flange(cx+66, 862, 15, False)
s += circ(cx, cy, r) + ball_shade(cx, cy, r) + P(f"M{f(cx-r*.5)} {f(cy-r*.866)}A{f(r*.62)} {r} 0 0 0 {f(cx-r*.5)} {f(cy+r*.866)}M{f(cx-r*.06)} {f(cy-r*.99)}A{f(r*.12)} {r} 0 0 0 {f(cx-r*.06)} {f(cy+r*.99)}", "t")
s += P("".join(f"M{f(cx-r*cos(rad(a)))} {f(cy-r*sin(rad(a)))}A{f(r*cos(rad(a)))} {f(r*cos(rad(a))*.13)} 0 0 0 {f(cx+r*cos(rad(a)))} {f(cy-r*sin(rad(a)))}" for a in (38, 0, -38)), "t")
for dx, w in ((-r, 9), (r-9, 9)): s += rect(cx+dx, cy+2, w, 870-cy-2)
for dx in (-50, 41): s += rect(cx+dx, cy+16, 9, 870-cy-16) + P(f"M{cx+dx-3} {cy+16}h15l-3 -10h-9Z", "o")
q = [(cx+r*cos(rad(-8+88*t/16))*sin(rad(84-120*t/16)), cy-r*sin(rad(-8+88*t/16))) for t in range(17)]
s += P(pts([(cx+r+6, 870), (cx+r+6, 800), q[0]] + q), "l") + P(pts([(x, y-8) for x, y in q]), "t") + P("".join(f"M{f(x)} {f(y)}v-8" for x, y in q[::2]) + "".join(f"M{cx+r+2} {y}h8" for y in range(806, 868, 9)), "t")
s += rect(cx-24, cy-r-4, 48, 5) + P(f"M{cx-24} {cy-r-4}v-13h48v13M{cx-8} {cy-r-4}v-13M{cx+8} {cy-r-4}v-13", "t") + rect(cx-13, cy-r-14, 7, 10) + P(f"M{cx-9} {cy-r-14}v-8", "l") + pipe(f"M{cx+4} {cy-r-4}V{cy-r-24}", 7) + flange(cx+4, cy-r-25, 13)
X["sphere"] = ((296, 632, 200, 240), s)

# ---- pumps, pipes and valves -----------------------------------------------------------------------
# globe control valve: flanged body, bonnet, yoke with the stem in it, spring-and-diaphragm actuator, positioner
s = pipe("M1078 908H1190", 16, True) + P("M1062 893L1082 900V916L1062 923Z", "oq") + P("M1206 893L1186 900V916L1206 923Z", "oq") + "".join(P(f"M{x-6} 917L{x-10} 934H{x+10}L{x+6} 917Z", "o") for x in (1080, 1188)) + flanged(1096, 908, 26) + flanged(1166, 908, 26)
s += P("M1102 900Q1112 898 1118 890H1144Q1150 898 1160 900V916Q1148 920 1142 926H1120Q1114 920 1102 916Z", "o") + P("M1108 908Q1120 908 1124 903H1138Q1142 908 1154 908", "t") + rect(1117, 882, 28, 8)
s += P("M1120 882L1116 842M1142 882L1146 842", "l") + P("M1131 890V838", "l") + rect(1126, 858, 10, 5, "k") + P("M1138 850v18M1138 853h5M1138 859h5M1138 865h5", "t")
s += P("M1098 832C1098 804 1164 804 1164 832Z", "o") + rect(1094, 830, 74, 6) + P("M1098 836C1100 846 1112 846 1118 846H1144C1150 846 1162 846 1164 836Z", "o") + P("".join(f"M{x} 829.500v-5" for x in range(1099, 1168, 11)), "t") + rect(1127, 804, 8, 7) + P("M1144 817l8 9M1151 818l6 8", "t")
s += rect(1156, 852, 20, 22, "o", 2) + circ(1163, 859, 3) + circ(1171, 859, 3) + P("M1156 862L1136 860M1170 852V834", "l")
s += P("M1100 796q8 -17 16 0t16 0t16 0t16 0", "wv")
eq(5, 1, "Control valve", (1062, 776, 144, 160), (1078, 826), s)

# a line shut in between two valves, with nowhere for the warming liquid to go. It comes in through the culvert (in the corridor piece) and ends on a blind flange
s = "".join(P(f"M{x-6} 914L{x-10} 970H{x+10}L{x+6} 914Z", "o") for x in (400, 475)) + pipe("M318 905H562", 20, wall=7) + rect(560, 889, 7, 32, "k")
s += "".join(rect(x-23, 892, 5, 26) + rect(x+18, 892, 5, 26) + handvalve(x, 905, 18, 14, 19, 26) for x in (352, 523))
s += P("M437.500 895V884", "l") + circ(437.5, 872, 12) + P("M437.500 872l6 -6M430 878l-1 1M437.500 863v-1", "l")
s += P("M392 886c5 -6 -5 -10 0 -16M407 886c5 -6 -5 -10 0 -16M468 886c5 -6 -5 -10 0 -16M483 886c5 -6 -5 -10 0 -16", "t")
eq(2, 0, "Pipe shut in between two valves", (314, 856, 246, 116), (318, 962), s)

# end-suction centrifugal pump, casing cut open: in at the left, on the axis, into the eye of the impeller; thrown out to the volute;
# up and out at the top. The impeller is whole, seen from the side, its blades passing. Then seal, bearings, coupling, motor.
ax = 890
s = P("M566 942H745V931H566Z", "o") + "".join(P(f"M{x} 931v-4M{x-3} 927h6", "l") for x in (573, 739)) + P("M662 931V904M670 931V904", "l")
s += P(f"M577 {ax-14}H584Q592 {ax-15} 593 {ax-25}V{ax-38}C593 {ax-52} 604 {ax-52} 607 {ax-56}V{ax-60}H633V{ax-56}C637 {ax-52} 647 {ax-52} 647 {ax-38}V{ax+32}C647 {ax+40} 640 {ax+41} 620 {ax+41}S593 {ax+40} 593 {ax+32}V{ax+25}Q592 {ax+15} 584 {ax+14}H577Z", "o")
s += P(f"M572 {ax-9}H586Q597 {ax-10} 598 {ax-22}V{ax-38}C598 {ax-47} 608 {ax-48} 611 {ax-54}V{ax-66}H629V{ax-54}C632 {ax-48} 642 {ax-47} 642 {ax-38}V{ax+32}C642 {ax+36} 638 {ax+37} 620 {ax+37}S598 {ax+36} 598 {ax+32}V{ax+22}Q597 {ax+10} 586 {ax+9}H572Z", "q")
s += rect(612, ax-31, 21, 62, "cut") + P(f"M602 {ax-12}C608 {ax-14} 611 {ax-20} 613 {ax-33}V{ax+33}C611 {ax+20} 608 {ax+14} 602 {ax+12}Z", "o") + rect(632, ax-33, 6, 66)
s += P(f"M602 {ax-5}q-8 5 0 10Z", "k") + rect(638, ax-4, 50, 8) + rect(641, ax-14, 9, 28, "cut") + P(f"M644 {ax-13}v26M647 {ax-13}v26", "t")
s += P(f"M650 {ax-23}H655L660 {ax-15}H681V{ax+15}H660L655 {ax+23}H650Z", "o") + "".join(rect(x, ax-9, 7, 18, "cut") + P(f"M{x} {ax-9}l7 18M{x+7} {ax-9}l-7 18", "t") for x in (661, 672)) + rect(650, ax-3.5, 34, 7)
s += P(f"M682 {ax-17}h17v34h-17Z", "cut") + P("".join(f"M{x} {ax-16}v32" for x in (685.5, 689, 692.5, 696)) + f"M683 {ax-8}h15M683 {ax}h15M683 {ax+8}h15", "t")
s += motor(699, ax-24, 50, 48, False) + P(f"M706 {ax+24}V931M714 {ax+24}V931M728 {ax+24}V931M736 {ax+24}V931", "l")
s += rect(571, ax-19, 6, 38) + rect(565, ax-19, 6, 38) + rect(601, ax-66, 38, 6) + rect(601, ax-72, 38, 6)
s += "".join(move("vane", P(f"M614.500 {ax-2.5}Q622 {ax-1.5} 630.500 {ax+2.5}", "bl"), f"{-i*.4:.1f}") for i in range(6))
s += move("flow", P(f"M578 {ax-3}H598M615 {ax-37}V{ax-59}", "fa") + P(f"M578 {ax+3}H598M625 {ax-37}V{ax-59}", "fb"))
eq(1, 0, "Centrifugal pump", (556, 808, 196, 134), (658, 790), s)

# ---- heaters and exchangers ------------------------------------------------------------------------
# shell-and-tube: channel with its pass partition, tube sheet, baffles that send the shell fluid up and down, fouled tubes
s = saddle(972, 806, 870, 28) + saddle(1026, 806, 870, 28) + pipe("M910 732V706", 12, True) + pipe("M910 812V832", 12) + pipe("M968 732V710", 13) + pipe("M1062 812V834", 13)
s += drum(938, 728, 158, 88) + rect(958, 737, 116, 70, "cut", 2)
ty = [745+i*7.8 for i in range(8)]
s += P("".join(f"M958 {f(y)}H1074" for y in ty), "coil") + "".join(P(f"M{x} {a}V{b}", "l") for x, a, b in ((978, 737, 790), (998, 754, 807), (1018, 737, 790), (1038, 754, 807), (1058, 737, 790)))
s += "".join(P("M" + f"{f(x0)} {f(y-1.6)}" + "".join(f"q{f(st/2)} {f(-3-2.4*((j*7+int(y))%3)/2)} {st} 0" for j in range(n)) + f"V{f(y+1.6)}" + "".join(f"q{f(-st/2)} {f(3+2*((j*5+int(y))%3)/2)} {-st} 0" for j in range(n)) + "Z", "foul") for y, x0, st, n in ((ty[2], 1019, 5, 8), (ty[4], 1000, 5, 14), (ty[5], 1024, 5, 9), (ty[6], 1000, 5, 7)))
s += move("flow", P("M968 726V796H988V746H1008V796H1028V746H1048V796H1062V820", "fl2"))
s += rect(934, 720, 7, 104) + rect(925, 720, 7, 104) + P("M925 728H908Q896 728 896 742V802Q896 816 908 816H925Z", "o") + P("M925 772H897", "l") + P("M903 790h20M901 800h22M905 808h18", "t") + "".join(P(f"M922 {y}h22", "l") for y in (726, 748, 772, 796, 818))
s += flanged(910, 712, 22, True) + flanged(968, 710, 24, True) + flanged(910, 832, 22, True) + flanged(1062, 834, 24, True)
eq(6, 1, "Shell-and-tube exchanger", (890, 690, 212, 182), (1010, 660), s)

def bladefan(x, y, w=31):
    """an axial fan seen from the side: tapered, twisted blades on a hub"""
    return P(f"M{x-6} {y-3}L{x-w} {y-5}Q{x-w-3} {y} {x-w+1} {y+2}L{x-6} {y+4}ZM{x+6} {y-4}L{x+w} {y-2}Q{x+w+3} {y+2} {x+w-1} {y+5}L{x+6} {y+3}Z", "k") + rect(x-7, y-6, 14, 11, "o", 2)
s = P("M1138 1040V1095M1229 1040V1095M1320 1040V1095M1138 1090L1229 1046L1320 1090", "l") + "".join(rect(x-7, 1089, 14, 6) for x in (1138, 1229, 1320))
s += pipe("M1129 966V944H1112", 10) + flange(1112, 944, 18, False) + pipe("M1329 1002V1022H1344", 9) + flange(1344, 1022, 17, False)
s += rect(1136, 968, 186, 32) + P("".join(f"M{x} 970V998" for x in range(1141, 1320, 5)), "t") + P("M1136 976H1322M1136 984H1322M1136 992H1322", "t")
s += rect(1122, 962, 15, 44) + rect(1321, 962, 15, 44) + "".join(circ(x, y, 2, "k") for x in (1129.5, 1328.5) for y in (970, 977, 984, 991, 998))
s += "".join(P(f"M{x-46} 1000L{x-36} 1027H{x+36}L{x+46} 1000Z", "o") + shade_v(x-34, 1001, 68, 26) + rect(x-38, 1027, 76, 16) + P(f"M{x-38} 1043h76M{x-20} 1043l6 18h28l6 -18M{x} 1040v22", "l") + rect(x-10, 1060, 20, 16, "o", 2) + fins(x-8, 1062, 16, 12, 3) for x in (1182, 1276))
s += move("fan", bladefan(1182, 1034)) + move("fan", bladefan(1276, 1034)) + "".join(P(f"M{x} 958c-7 -10 7 -18 0 -30s6 -14 0 -22", "bub") for x in (1160, 1196, 1229, 1262, 1298))
X["aircooler"] = ((1110, 900, 234, 196), s)

# ---- reactors --------------------------------------------------------------------------------------
# stirred tank: jacket with its nozzles, baffles, two pitched-blade impellers, gearbox and motor, dosing funnel
s = pipe("M1456 786H1438", 9) + pipe("M1572 704H1590", 9) + pipe("M1514 828V852", 10) + rect(1474, 660, 16, 12) + P("M1476 660q6 -6 12 0", "o") + P("M1551 653V672", "l") + P("M1466 806L1462 870M1562 806L1566 870", "l") + rect(1454, 866, 16, 5) + rect(1558, 866, 16, 5)
s += P("M1452 694V792C1452 848 1576 848 1576 792V694Z", "o") + P("M1462 682V788C1462 834 1566 834 1566 788V682C1566 660 1462 660 1462 682Z", "o")
s += P("M1470 694H1558V786C1558 824 1470 824 1470 786Z", "cut") + P("M1470 720" + "q5.500 -5 11 0t11 0t11 0t11 0t11 0t11 0t11 0t11 0" + "V786C1558 824 1470 824 1470 786Z", "q")
s += P("M1478 704V796M1482 704V799M1550 704V796M1546 704V799", "l") + P("M1452 706l10 5M1452 722l10 5M1452 738l10 5M1452 754l10 5M1452 770l10 5M1453 786l9 4M1576 706l-10 5M1576 722l-10 5M1576 738l-10 5M1576 754l-10 5M1576 770l-10 5M1575 786l-9 4", "t")
s += rect(1434, 779, 4, 14) + rect(1590, 697, 4, 14) + rect(1504, 850, 20, 5)
s += P("M1500 664L1503 646H1525L1528 664Z", "o") + rect(1498, 636, 32, 11) + rect(1502, 604, 24, 32, "o", 3) + P("M1505 610h18M1505 616h18M1505 622h18M1505 628h18", "t") + rect(1505, 599, 18, 6) + P("M1514 664V796", "l")
s += P("M1538 624h26v18l-9 11h-8l-9 -11Z", "o") + P("M1541 632h20", "t")
s += move("stir", P("M1510 743L1488 737L1489 746L1510 751ZM1518 743L1540 749L1539 757L1518 751ZM1510 785L1486 779L1487 789L1510 794ZM1518 785L1542 791L1541 800L1518 794Z", "k") + rect(1510, 741, 8, 11, "k") + rect(1510, 783, 8, 12, "k")) + move("drip", circ(1551, 676, 3.2, "k"))
s += "".join(circ(1490+R.random()*50, 756+R.random()*24, R.uniform(1.4, 2.6), "ring") for _ in range(9))
eq(4, 1, "Semi-batch reactor", (1432, 594, 164, 278), (1478, 610), s)

# pressurised water electrolyser: a stack of thin cells squeezed between end plates by tie rods; one separator for each gas
s = rect(2, 858, 152, 12) + P("M10 858V870M146 858V870M52 858V870M104 858V870", "t") + rect(22, 850, 12, 9) + rect(122, 850, 12, 9)
s += rect(32, 786, 92, 66, "cut") + "".join(rect(33+i*5.3, 783, 2.6, 72, "k") if i % 4 == 0 else rect(33+i*5.3, 784, 2.6, 70) for i in range(17))
s += pipe("M50 784V762", 8) + pipe("M106 784V762", 8) + pipe("M40 740H1V806H24", 7) + pipe("M116 740H155V806H132", 7)
s += "".join(P(f"M8 {y}H148", "l") + "".join(rect(x, y-4, 6, 8, "k") for x in (10, 140)) for y in (793, 819, 845)) + rect(20, 778, 13, 82) + rect(123, 778, 13, 82)
for x, lv in ((34, 742), (90, 736)):
    s += pipe(f"M{x+16} 706V682H{x+42}", 7) + flange(x+43, 682, 14, False) + vessel(x, 700, 32, 70, 9, shade=False) + rect(x+7, 713, 18, 46, "cut", 3) + P(f"M{x+7} {lv}q4.500 -4 9 0t9 0V756Q{x+25} 759 {x+22} 759H{x+10}Q{x+7} 759 {x+7} 756Z", "q") + P(f"M{x+28} 712V758", "t")
s += bow(64, 682, 8, 6) + bow(120, 682, 8, 6)
s += move("vap", "".join(circ(x+dx, 752, 1.8, "ring") for x in (50, 106) for dx in (-5, 0, 5)), 0) + move("vap", "".join(circ(x+dx, 754, 1.5, "ring") for x in (50, 106) for dx in (-3, 3)), 1.1)
s += P("M163 832H138", "l") + rect(163, 814, 13, 56) + P("M166 822h7M166 828h7M166 834h7", "t")
eq(19, 3, "Water electrolyser", (-4, 674, 182, 198), (0, 762), s)

# fluid catalytic cracker: regenerator (wide, with its cyclones) and reactor over stripper, joined by the riser and two standpipes
s = P("M10 660V870M100 660V870M128 560V870M196 560V870", "l") + P("M10 760H100M10 700L100 760M100 700L10 760M10 780L100 864M100 780L10 864M128 700H196M128 760L196 700M128 700L196 760M128 780L196 864M196 780L128 864", "t")
s += joined(("M112 851V452Q112 436 128 436H140", 17, False), ("M72 718L112 812", 13, False), ("M112 838H152", 10, False)) + rect(99, 850, 26, 5) + P("M112 855V870", "l") + flange(152, 838, 18, False)      # riser, the regenerated catalyst that runs to its foot, and the oil feed
s += pipe("M157 640V668L86 703", 13) + P("M127 675l9 15M119 679l9 15", "l")         # spent catalyst from the stripper to the regenerator, passing in front of the riser
s += pipe("M55 500V396", 15) + flange(55, 397, 23) + pipe("M55 722V748H20", 11) + flange(20, 748, 19, False) + pipe("M163 390V350H214V734", 14) + flange(214, 734, 24)      # flue gas, air, product vapour to the rack
s += P("M8 520C8 488 102 488 102 520V676C102 700 78 712 70 728H40C32 712 8 700 8 676Z", "o") + shade_v(8, 508, 94, 176, 8, 8) + P("M8 520H102M8 676H102", "t")
s += P("M20 528H90V672C90 690 72 700 66 712H44C38 700 20 690 20 672Z", "cut") + P("M20 612q6 -7 12 0t12 0t12 0t11 0t12 0t11 0V672C90 690 72 700 66 712H44C38 700 20 690 20 672Z", "q")
s += dots(24, 618, 62, 60, 46, 1.4) + dots(46, 680, 18, 24, 12, 1.4) + dots(26, 574, 58, 34, 14, 1.1)
for x in (30, 58): s += P(f"M{x} 540h18v18l-6 22h-6l-6 -22Z", "o") + P(f"M{x+9} 580V620", "l") + P(f"M{x+9} 540v-10h8", "l") + P(f"M{x+3} 546h12M{x+3} 552h12", "t")
s += bow(37, 748, 8, 7)
s += P("M34 700H76M38 706H72", "l")                                                # air grid
s += P("M132 402C132 376 194 376 194 402V508L180 540V652C180 662 146 662 146 652V540L132 508Z", "o") + shade_v(132, 396, 62, 112, 8) + shade_v(146, 540, 34, 112) + P("M132 402H194M132 508H194M146 540H180", "t")
s += P("M142 412H184V500L172 532V640H154V532L142 500Z", "cut") + P("M148 420h14v14l-5 18h-4l-5 -18Z", "o") + P("M165 420h14v14l-5 18h-4l-5 -18Z", "o") + P("M155 452V478M172 452V478", "l")
s += "".join(P(f"M154 {y}l12 7M172 {y+13}l-12 7", "l") for y in (546, 572, 598)) + dots(147, 484, 32, 20, 16, 1.3) + dots(156, 540, 14, 96, 26, 1.2) + P("M142 474H116", "t")
s += platform(194, 508, 12) + platform(-12, 620, 20) + ladder(-8, 520, 866)
s += move("flow", P("M112 836V452Q112 436 128 436H146M157 664V668L104 694M78 732L108 804", "fl3"))
X["fcc"] = ((-20, 340, 244, 532), s)

# ---- distillation and gas --------------------------------------------------------------------------
# flooding tray column: liquid runs across each tray and down its downcomer, vapour bubbles up through it
s = pipe("M1945 256V216H2032V734", 13) + flange(2032, 734, 22) + pipe("M1898 312H1874", 9) + flange(1874, 312, 17, False) + pipe("M1898 556H1870", 10) + flange(1870, 556, 18, False) + skirt(1900, 826, 90) + vessel(1894, 250, 102, 592) + P("M1906 292H1984V800H1906Z", "cut")
run, vap = "", ""
for i in range(10):
    y = 338+i*46; left = i % 2 == 0; hh = 9 + max(0, i-3)*4.6
    x0, x1 = (1906, 1968) if left else (1922, 1984)
    s += P(f"M{x0} {y}V{f(y-hh)}q5 -4 10 0t10 0t10 0t10 0t10 0t12 0V{y}Z", "q") + (P(f"M1968 {y-10}V{y+34}", "l") if left else P(f"M1922 {y-10}V{y+34}", "l"))
    s += P(f"M{x0} {y}H{x1}", "l") + P(f"M{x0+8} {y}h{x1-x0-16}", "tray")
    a, b = (1911, 1976) if left else (1979, 1914)
    run += f"{'M' if i == 0 else 'L'}{a} {f(y-4)}H{b}V{y+36}"
    vap += move("vap", "".join(circ(x0+10+R.random()*42, y-3-R.random()*8, R.uniform(1.8, 3.4), "ring") for _ in range(5)), f"{-R.random()*2.2:.2f}")
s += P("M1906 782q10 -5 19.500 0t19.500 0t19.500 0t19.500 0V800H1906Z", "q") + move("flow", P(f"M1911 300V334{run[len('M1911 334'):] if run.startswith('M1911 334') else ''}", "fl1")) + vap
s += platform(1874, 596, 20) + ladder(1880, 596, 866)
eq(14, 2, "Tray column, flooding", (1862, 196, 160, 676), (1906, 214), s)

# overhead condenser, opened to show its tubes, above the reflux drum with its level gauge
s = saddle(1734, 1066, 1095, 18) + saddle(1812, 1066, 1095, 18) + pipe("M1774 984V1030", 10) + pipe("M1774 1066V1084H1792", 8) + flange(1792, 1084, 15, False) + pipe("M1699 956V940", 8) + flange(1699, 940, 15) + pipe("M1699 986V1002", 8) + flange(1699, 1002, 15) + pipe("M1780 956V936", 11) + flange(1780, 936, 19) + drum(1702, 1026, 144, 44) + P("M1716 1036H1832V1062H1716Z", "cut") + P("M1716 1046" + "q7.250 -4 14.500 0" + "t14.500 0"*7 + "V1062H1716Z", "q")
s += P("M1843 1036h9v24h-9", "l") + P("M1726 988V1026M1822 988V1026", "l") + flanged(1774, 1008, 18, True)
s += drum(1716, 952, 124, 38, shade=False) + rect(1732, 959, 92, 24, "cut", 2) + P("".join(f"M1732 {y}H1824" for y in (964, 968.5, 973, 977.5)), "t") + P("M1755 959V977M1778 964V983M1801 959V977", "l")
s += rect(1712, 947, 5, 48) + rect(1706, 947, 5, 48) + P("M1706 953H1700Q1692 953 1692 962V980Q1692 989 1700 989H1706Z", "o") + P("M1706 971H1693", "l")
X["reflux"] = ((1688, 932, 164, 164), s)

# kettle reboiler: the weir keeps the tubes covered; what spills over it leaves as bottoms
s = saddle(2070, 842, 870, 20) + saddle(2140, 842, 870, 20) + pipe("M2156 764V507H2142.500", 12) + pipe("M2003 800V780", 8) + flange(2003, 780, 15) + pipe("M2003 838V858", 8) + flange(2003, 858, 15) + pipe("M2162 846V862H2184", 9) + flange(2184, 862, 16, False) + P("M2024 800H2054L2070 758H2166C2190 758 2190 850 2166 850H2070L2054 838H2024Z", "o") + shade_h(2072, 758, 98, 92)
s += P("M2064 786H2172V842H2068L2058 836V802Z", "cut") + P("M2064 796" + "q7.250 -4 14.500 0" + "t14.500 0"*5 + "V842H2068L2058 836V802Z", "q") + P("M2151 818q5 -3 10.500 0t10.500 0V842H2151Z", "q")
s += P("M2032 808H2140M2032 815H2142M2032 822H2142M2032 829H2140", "coil") + P("M2140 804q9 15 0 30", "coil") + P("M2151 790V842", "l") + P("M2146 797q8 0 8 18", "t") + P("M2070 804V836M2092 804V836M2114 804V836", "t")
s += rect(2018, 792, 6, 54) + rect(2011, 792, 6, 54) + P("M2011 797H2004Q1996 797 1996 806V832Q1996 841 2004 841H2011Z", "o") + P("M2011 819H1997", "l")
s += flanged(2156, 742, 24, True)
s += "".join(move("vap", "".join(circ(2072+R.random()*66, 800-R.random()*8, R.uniform(2, 3.2), "ring") for _ in range(5)), d) for d in (0, -.7, -1.5))
eq(20, 2, "Kettle reboiler", (1990, 726, 200, 146), (2084, 722), s)

# three-phase separator: inlet deflector, oil and water layers, weir, mist pad, water boot, an outlet for each phase
s = saddle(2110, 1040, 1095) + saddle(2272, 1040, 1095) + pipe("M2100 976V952H2078", 11) + flange(2078, 952, 19, False) + pipe("M2271 976V950H2298", 11) + flange(2298, 950, 19, False) + pipe("M2182 1074V1088H2214", 7) + flange(2214, 1088, 14, False) + pipe("M2234 1040V1066", 8) + rect(2226, 1064, 16, 4) + drum(2070, 970, 242, 76) + P("M2090 980H2290V1036H2090Z", "cut")
s += P("M2090 1006" + "q9.125 -4 18.250 0" + "t18.250 0"*7 + "V1020H2090Z", "oil") + P("M2090 1020H2236V1036H2090Z", "q") + P("M2236 1000V1036", "l") + P("M2236 1016q9 -3 18 0t18 0t18 0V1036H2236Z", "oil") + P("M2232 1003q9 1 9 12", "t")
s += P("M2100 980V990M2091 996q14 4 18 -12", "l") + P("M2112 992l8 4M2110 998l6 6M2104 1000l2 6", "t")
s += P("M2256 980V998H2286V980Z", "o") + P("".join(f"M{x} 980L{x-6} 998M{x-6} 980L{x} 998" for x in range(2262, 2287, 6)), "t")
s += P("M2168 1044V1072Q2168 1080 2182 1080T2196 1072V1044Z", "o") + P("M2171 1048H2193V1071Q2193 1076 2182 1076T2171 1071Z", "q") + bow(2200, 1088, 7, 5)
s += dots(2104, 1009, 116, 8, 14, 1.5) + dots(2112, 1022, 100, 10, 8, 1.2) + P("M2130 1040V1010M2136 1010v30", "t") + move("vap", "".join(circ(2116+i*26, 1003, 1.8, "ring") for i in range(5)), -.4)
X["separator"] = ((2066, 940, 252, 156), s)

# ---- solids ----------------------------------------------------------------------------------------
# spray dryer: a wide chamber. Hot air enters round a spinning atomiser, droplets dry as they fall, powder slides down the cone
s = pipe("M98 678H140V486H152", 13) + pipe("M50 422H-6V400", 16) + flange(-6, 399, 25) + P("M8 612V870M122 612V870", "l") + P("M8 720L122 790M122 720L8 790M8 790H122", "t") + rect(1, 864, 14, 6) + rect(115, 864, 14, 6)
s += P("M2 452L48 432H82L128 452V612L78 758H52L2 612Z", "o") + shade_v(2, 452, 126, 160) + P("M2 452H128M2 612H128", "t")
s += P("M14 462H116V608L73 748H57L14 608Z", "cut") + P("M" + "L".join(f"{f(x)} {f(y)}" for x, y in ((40, 694), (52, 688), (64, 692), (77, 687), (90, 694))) + "L73 748H57Z", "q")
s += P("M44 432V414H86V432Z", "o") + rect(56, 382, 18, 32, "o", 2) + P("M59 389h12M59 395h12M59 401h12", "t") + P("M65 414V474", "l") + P("M52 474H78L74 482H56Z", "k")
s += P("M52 480q-22 6 -32 52M54 483q-14 14 -18 58M78 480q22 6 32 52M76 483q14 14 18 58M62 484q-4 20 -6 50M68 484q4 20 6 50", "t") + dots(24, 520, 82, 74, 52, 1.5) + dots(38, 600, 54, 60, 34, 1.4) + dots(50, 664, 30, 30, 22, 1.4)
s += P("M50 758H80V770H50Z", "o") + circ(65, 780, 10) + P("M65 770v20M55 780h20", "l") + P("M58 790V804H72V790", "o") + P("M44 870q4 -22 21 -24t21 24Z", "q") + move("drip", dots(61, 808, 8, 6, 5, 1.6))
X["solids"] = ((-16, 376, 160, 496), s)

# cyclone: dusty gas enters at a tangent, dust spins down the wall, clean gas turns and leaves up the middle
s = pipe("M38 446V420H82", 13) + P("M10 560V870M66 560V870", "l") + P("M10 700L66 640M10 640L66 700M10 700H66", "t") + rect(4, 864, 12, 6) + rect(60, 864, 12, 6)
s += P("M12 470H64V566L45 690H31L12 566Z", "o") + rect(8, 464, 60, 7) + shade_v(12, 472, 52, 94) + P("M12 566H64", "t") + P("M0 476H20V502H0Z", "o")
s += P("M20 478H56V564L42 680H34L20 564Z", "cut") + rect(29, 440, 18, 84) + P("M29 516h18", "t")
s += move("flow", P("M22 490Q38 502 55 494Q38 512 21 508Q38 524 54 516Q38 534 22 530Q38 546 54 538Q38 556 22 552Q38 566 53 560Q38 580 25 576Q38 590 50 584Q38 602 27 600Q38 612 47 608Q38 626 30 624Q38 636 44 632L38 676", "fl3"))
s += P("M38 668V540", "t") + P("M35 546l3 -7l3 7", "t") + P("M26 690H50V716H26Z", "o") + circ(38, 726, 9) + P("M38 717v18M29 726h18", "l") + P("M32 735V748H44V735", "o") + move("drip", dots(34, 750, 8, 6, 5, 1.5)) + P("M24 870q3 -14 14 -16t14 16Z", "q")
X["cyclone"] = ((-2, 408, 82, 464), s)

# bag filter: the bags hang in a housing that rests on its legs; a jet of air from the header knocks the dust off
s = pipe("M-24 420H-14V640H8", 13) + pipe("M84 562V520H112", 12) + flange(112, 520, 20, False) + P("M10 700V870M102 700V870", "l") + P("M10 800L102 730M10 730L102 800M10 800H102", "t") + rect(3, 864, 14, 6) + rect(95, 864, 14, 6)
s += rect(4, 556, 104, 30) + rect(4, 586, 104, 114) + shade_v(4, 556, 104, 144) + P("M4 700L42 776H70L108 700Z", "o") + shade_v(30, 702, 52, 62) + rect(14, 596, 84, 98, "cut")
s += "".join(rect(x, 590, 13, 88, "o", 5) + P(f"M{x+4.300} 598V672M{x+8.700} 598V672", "t") for x in (19, 38, 57, 76)) + P("M4 590H108", "l")
s += circ(114, 548, 8) + P("M106 548H22", "l") + "".join(P(f"M{x} 548V558", "l") + P(f"M{x-3} 562l3 6l3 -6", "t") for x in (25, 44, 63, 82))
s += rect(38, 776, 36, 7) + circ(56, 792, 9) + P("M56 783v18M47 792h18", "l") + P("M50 801V812H62V801", "o") + dots(24, 682, 64, 10, 18, 1.3) + move("drip", dots(52, 816, 8, 6, 5, 1.6)) + P("M36 870q4 -18 20 -20t20 20Z", "q")
X["bagfilter"] = ((-20, 410, 146, 462), s)

# rotary dryer: hot end with its burner, tyres on rollers, girth gear and pinion, wet solids in, dry product out
s = "".join(P(f"M{x-20} {y}L{x-24} 1095H{x+24}L{x+20} {y}Z", "o") for x, y in ((66, 1070), (208, 1076))) + rect(122, 1070, 42, 25) + rect(6, 1068, 26, 27) + rect(254, 1072, 24, 23)
s += pipe("M267 1010V986", 11) + flange(267, 986, 19) + P("M18 1002L262 1016V1064L18 1050Z", "o") + P("M34 1013L250 1025.400V1032L34 1019.600ZM34 1040L250 1052.400V1058L34 1046Z", "t")
s += P("M88 1011L190 1017V1055L88 1049Z", "cut") + P("M88 1040L104 1030L122 1042L140 1033L160 1045L176 1036L190 1046V1055L88 1049Z", "q") + dots(94, 1018, 90, 14, 26, 1.3) + P("M96 1012v7M112 1013v7M128 1014v7M144 1015v7M160 1016v7M176 1017v7", "l")
s += "".join(P(f"M{x} {y}h14v62h-14Z", "o") + P(f"M{x+4} {y}v62M{x+10} {y}v62", "t") + circ(x-3, y+66, 6.5) + circ(x+17, y+66, 6.500) for x, y in ((59, 997), (201, 1005)))
s += P("M136 1002h12v62h-12Z", "o") + P("".join(f"M136 {y}h12" for y in range(1005, 1064, 4)), "t") + move("spin", circ(142, 1070, 9) + P("M142 1061v18M133 1070h18", "l"))
s += P("M4 994H22V1068H4Z", "o") + P("M-14 1018H4V1040H-14Z", "o") + P("M-14 1029h-12", "l") + P("M6 1000h14M6 1062h14", "t") + P("M258 1006H276V1074H258Z", "o") + P("M8 994L2 976H26L20 994Z", "o") + dots(8, 972, 12, 8, 8, 1.6)
s += move("flame", P("M22 1036C34 1034 40 1022 58 1026C46 1030 44 1040 22 1042Z", "fi") + P("M22 1037C30 1036 34 1030 44 1030C36 1034 34 1040 22 1040Z", "fi2")) + P("M280 1095q3 -14 14 -16t16 16Z", "q") + P("M276 1070l10 8", "l")
X["dryer"] = ((-28, 966, 340, 130), s)

# ---- compressors and vacuum ------------------------------------------------------------------------
# steam ejector on its deck: the steam nozzle, the suction chamber, the throat and the widening diffuser
s = P("M62 562V530M158 562V524", "l") + rect(54, 556, 16, 6) + rect(150, 556, 16, 6)
s += pipe("M58 486V418", 17.6) + flanged(58, 470, 32, True) + flanged(58, 420, 32, True) + pipe("M4 432V505H38", 9) + flange(4, 432, 17) + bow(18, 505, 8, 6) + pipe("M186 505H202V442", 13)
s += P("M36 480H78L106 494H122L178 484V526L122 516H106L78 530H36Z", "o") + P("M42 487H76L105 500H123L172 491V519L123 510H105L76 523H42Z", "cut") + rect(30, 494, 7, 22) + rect(176, 480, 6, 50) + rect(184, 480, 6, 50)
s += P("M37 498H54L66 502.500L78 500V510L66 507.500L54 512H37Z", "o") + P("M80 505H168M80 502L104 503.500M80 508L104 506.500", "t") + move("flow", P("M80 505H170M50 489Q60 494 78 498", "fl2"))
s += P("M193 446V404H211V446Z", "o") + shade_v(193, 404, 18, 42) + plume(198, 396, .8)
eq(22, 2, "Steam ejector", (-6, 330, 222, 232), (108, 424), s)

# reciprocating compressor under the deck: two opposed cylinders, crankcase, spoked flywheel, pulsation bottles
s = joined(("M32 748V728H160V748", 9, False), ("M96 728V692H62", 9, False)) + flange(62, 692, 17, False) + rect(4, 856, 184, 14) + P("M20 856v14M172 856v14", "t")
s += "".join(P(f"M{x-7} 800V770M{x+7} 800V770", "l") + drum(x-28, 744, 56, 24) for x in (32, 160))
s += "".join(P(f"M{x-6} 836V850M{x+6} 836V850", "l") + rect(x-20, 846, 40, 10, "o", 4) for x in (32, 160))
s += rect(50, 806, 24, 26, "cut") + rect(118, 806, 24, 26, "cut") + rect(70, 788, 52, 68, "o", 3) + P("M70 798H122", "t")
for x, m in ((10, 1), (138, -1)):
    s += rect(x, 794, 44, 48, "o", 3) + rect(x+7, 803, 30, 30, "cut") + rect(x-4 if m > 0 else x+42, 798, 6, 40) + "".join(rect(x+a, 789, 9, 6, "o", 1) + rect(x+a, 841, 9, 6, "o", 1) for a in (8, 27))
s += move("rod", P("M30 818H78", "l") + rect(21, 804, 11, 28) + P("M24 804v28M28 804v28", "t") + rect(56, 812, 9, 12, "k")) + move("rod r", P("M162 818H114", "l") + rect(160, 804, 11, 28) + P("M163 804v28M167 804v28", "t") + rect(127, 812, 9, 12, "k"))
s += circ(96, 818, 38) + circ(96, 818, 31, "cut") + move("spin slow", circ(96, 818, 30.5, "t") + "".join(P(f"M{f(96+7*cos(rad(a-9)))} {f(818+7*sin(rad(a-9)))}Q{f(96+19*cos(rad(a-3)))} {f(818+19*sin(rad(a-3)))} {f(96+30.5*cos(rad(a+5)))} {f(818+30.5*sin(rad(a+5)))}L{f(96+30.5*cos(rad(a-7)))} {f(818+30.5*sin(rad(a-7)))}Q{f(96+17*cos(rad(a+4)))} {f(818+17*sin(rad(a+4)))} {f(96+7*cos(rad(a+9)))} {f(818+7*sin(rad(a+9)))}", "o") for a in range(0, 360, 60)) + circ(96, 818, 8) + circ(96, 818, 2.6, "k"))
X["recip"] = ((-2, 684, 196, 188), s)

# centrifugal compressor, casing opened: five impellers on one shaft, smaller as the gas gets denser; recycle valve above
s = rect(0, 854, 204, 16) + P("M22 854v16M100 854v16M182 854v16", "t") + P("M22 856L26 842H38L42 856ZM88 856L92 842H104L108 856Z", "o")
s += joined(("M34 774V716", 19, False), ("M96 774V716", 13, False), ("M34 738H96", 9, False)) + flange(34, 716, 29) + flange(96, 716, 23) + bow(66, 738, 9, 7) + P("M66 738v-12", "l") + P("M58 726q8 -11 16 0Z", "o") + flanged(34, 760, 30, True) + flanged(96, 760, 22, True)
s += rect(12, 768, 106, 80, "o", 12) + P("M20 778H110V838H20Z", "cut")
s += "".join(P(f"M{x} 778V{808-rr-5}M{x} 838V{808+rr+5}M{x} {808-rr-5}q-5 1 -6 6V{f(808-rr*.45)}M{x} {808+rr+5}q-5 -1 -6 -6V{f(808+rr*.45)}", "l") for x, rr in ((44, 23), (61, 21), (77, 19), (92, 17)))
s += "".join("".join(P(f"M{x} {808-m*4}V{808-m*rr}H{x+3.5}Q{x+4.5} {f(808-m*rr*.42)} {x+13} {808-m*8}V{808-m*4}Z", "o") + P(f"M{x+1.5} {f(808-m*rr*.9)}Q{x+3} {f(808-m*rr*.4)} {x+9} {808-m*7}", "t") for m in (1, -1)) for x, rr in ((27, 25), (46, 23), (63, 21), (79, 19), (94, 17)))
s += rect(-2, 804, 144, 8) + rect(4, 796, 11, 24) + rect(115, 796, 11, 24) + "".join(rect(x, 805, 5, 6, "k") for x in (7, 118)) + P("M8 836h-6M122 836h6", "t")
s += P("M128 796H144V820H128Z", "cut") + P("M131 797V819M134.500 797V819M138 797V819M141.500 797V819M129 804H143M129 812H143", "t") + motor(146, 780, 56, 66) + rect(150, 850, 44, 5)
eq(12, 3, "Centrifugal compressor", (-6, 708, 214, 162), (0, 806), s)

# ---- steam and power -------------------------------------------------------------------------------
# water-tube boiler: burner, bent tubes between the two drums, windbox, gauge glass and safety valve
s = pipe("M2716 572V530H2814V749", 13) + flange(2814, 749, 21) + rect(2768, 350, 30, 300) + shade_v(2768, 350, 30, 300) + P("M2764 360h38", "l") + rect(2630, 650, 172, 220) + shade_v(2630, 650, 172, 220) + rect(2642, 672, 140, 186, "cut")
s += P("".join(f"M{f(2716+dx)} 640C{f(2716+dx*2.6)} 700 {f(2716+dx*2.6)} 780 {f(2716+dx*.8)} 826" for dx in (-30, -20, -10, 10, 20, 30)), "coil")
s += '<g class="flame">' + P("M2646 850C2640 812 2656 806 2656 780C2668 806 2680 816 2674 850Z", "fi") + P("M2653 850C2652 830 2660 824 2660 810C2666 824 2670 834 2667 850Z", "fi2") + "</g>"
s += circ(2716, 828, 27) + pipe("M2694 574V546", 7) + circ(2716, 616, 52) + circ(2716, 616, 45, "cut") + P("M2672 606q11 -6 22 0t22 0t22 0t22 0A45 45 0 0 1 2672 606Z", "q") + '<g class="rise">' + "".join(circ(2690+R.random()*52, 618+R.random()*32, R.uniform(2, 4.2), "ring") for _ in range(12)) + "</g>"
s += P("M2768 420h30M2768 500h30M2768 580h30", "l") + pipe("M2618 668V624H2598", 9) + flange(2598, 624, 17, False) + P("M2606 664H2630V850H2606Z", "o") + P("M2611 672V842M2617 672V842M2623 672V842", "t") 
s += P("M2630 812H2612M2630 838H2612", "l") + rect(2632, 806, 11, 38) + P("M2634 812h7M2634 819h7M2634 826h7M2634 833h7", "t")
s += P("M2688 548h12v-12h-12ZM2691 536v-9h6v9", "o") + P("M2688 542h-9", "l") + rect(2696, 858, 40, 12) + P("M2642 864H2782", "t") + P("".join(f"M{x} 856l6 -6" for x in range(2644, 2780, 9)), "t")
s += P("M2670 640h-22v-52h22", "l") + rect(2644, 598, 7, 32, "cut", 3) + rect(2644.500, 614, 6, 15, "q")
eq(18, 3, "Boiler and steam drum", (2594, 340, 238, 532), (2652, 560), s)

# steam trap: the real one is the size of a boot, so it is shown under a loupe, with the little one it enlarges beside it
# inverted bucket, opened: steam lifts the bucket and shuts the valve, water lets it sink and opens it
s = pipe("M12 958V1074H50", 11) + flanged(12, 984, 21, True) + bow(12, 1016, 10, 8) + P("M12 1016H-3M-3 1010v12", "l") + pipe("M12 1076V1083", 8) + P("M7 1083h10", "l")
s += P("M28 1006H90V1078Q90 1090 78 1090H40Q28 1090 28 1078Z", "o") + rect(23, 996, 72, 6) + rect(23, 1003, 72, 6) + "".join(rect(x, 992, 6, 20, "k") for x in (27, 85)) + P("M34 996Q34 984 46 984H72Q84 984 84 996Z", "o")
s += P("M34 1012H84V1076Q84 1084 76 1084H42Q34 1084 34 1076Z", "cut") + P("M34 1018q6.250 -3 12.500 0t12.500 0t12.500 0t12.500 0V1076Q84 1084 76 1084H42Q34 1084 34 1076Z", "q")
s += pipe("M34 1074H59V1050", 7) + P("M40 1013L80 1017", "l") + circ(80, 1017, 2.400, "k") + P("M69 1008l4 6h-8Z", "k") + pipe("M69 1006V990H104V1026", 9)
s += move("bob", P("M43 1066V1034Q43 1026 51 1026H67Q75 1026 75 1034V1066", "o") + P("M59 1026V1014M39 1066h8M71 1066h8", "l") + P("M43 1050q4 -2.500 8 0t8 0t8 0t8 0V1066H43Z", "q"))
s += move("drip", circ(104, 1034, 2.6, "k")) + P("M112 1026c6 -8 -2 -13 6 -21M108 1040c10 -7 4 -14 14 -20", "bub")
trap = s
s = pipe("M-6 1020H12V1078H34", 9) + flange(-6, 1020, 16, False) + P("M12 1078V1090M6 1090h12", "l") + rect(34, 1070, 13, 14, "o", 3) + rect(33, 1068, 15, 4) + pipe("M47 1074H58V1088", 6) + bow(24, 1078, 5, 4) 
s += P("M44 1066L72 1016M50 1084L98 1068", "t") + f'<circle class="o loupe" cx="112" cy="1004" r="66"/>'
def halves(a):
    mv = "".join(MOVING.findall(a)); return MOVING.sub("", a), mv
still, _ = halves(trap)
s += sub(-6, 938, 130, 158, 112-57*.8, 1004-81*.8, .8, still) + "".join(m.replace(">", ">" + '<svg x="%s" y="%s" width="%s" height="%s" viewBox="-6 938 130 158" overflow="visible" style="--k:1.12">' % (f(112-57*.8), f(1004-81*.8), f(130*.8), f(158*.8)), 1)[:-4] + "</svg></g>" for m in re.findall(MOVING.pattern, trap, re.S))
chord = lambda y: (66*66-(y-1004)**2)**.5
s += P(f"M{f(112-chord(943.6))} 943.600H{f(112+chord(943.6))}A66 66 0 0 1 {f(112+chord(957.2))} 957.200H{f(112-chord(957.2))}A66 66 0 0 1 {f(112-chord(943.6))} 943.600Z", "o") + P("M96 944v13M128 944v13", "t") + '<circle class="l loupe" cx="112" cy="1004" r="66"/>'
eq(11, 3, "Steam trap", (-28, 936, 208, 160), (0, 790), s)

# steam turbine, casing opened: blade rows grow as the steam expands towards the exhaust; generator behind
s = rect(2844, 1080, 206, 15) + P("M2866 1080v15M2948 1080v15M3030 1080v15", "t") + P("M2856 1082L2860 1058H2872L2876 1082Z", "o")
s += pipe("M2872 1026V976H2844", 11) + flange(2844, 976, 19, False) + P("M2858 1022H2880L2946 992H2962V1080H2934V1072L2880 1050H2858Q2852 1036 2858 1022Z", "o") + P("M2866 1028H2882L2944 1000V1070L2882 1044H2866Z", "cut")
s += "".join(P(f"M{x} {f(1036-h)}V{f(1036+h)}", "l") for x, h in ((2876, 6), (2886, 10), (2897, 14.5), (2908, 19), (2920, 24), (2933, 29))) + "".join(P(f"M{x} {f(1036-h)}V{f(1030)}M{x} {f(1042)}V{f(1036+h)}", "t") for x, h in ((2881, 9.5), (2891, 14), (2902, 18.5), (2914, 24), (2926, 29), (2939, 34)))
s += rect(2850, 1033, 130, 6) + rect(2846, 1026, 10, 20) + P("M2952 1000V1074M2957 1000V1074", "t")
s += rect(2862, 996, 20, 14) + P("M2882 1003h9M2891 996v14", "l") + rect(2964, 1026, 12, 20, "cut") + P("M2967 1027V1045M2970 1027V1045M2973 1027V1045", "t")
s += rect(2978, 1002, 62, 72, "o", 8) + shade_h(2980, 1002, 58, 72) + P("M2992 1002V1074M3004 1002V1074M3016 1002V1074M3028 1002V1074", "t") + P("M2990 1002V990H3028V1002Z", "o") + P("M2996 996h26", "t") + rect(3040, 1020, 10, 34, "o", 2) + P("M2986 1080L2990 1074H3028L3032 1080Z", "o")
X["turbine"] = ((2840, 978, 214, 118), s)

# ---- cooling ---------------------------------------------------------------------------------------
# natural-draught tower: a concrete hyperbola. Warm water rains through the fill at its foot, air is drawn in under the
# shell, and the damp air condenses into a cloud above the rim
hyp = lambda y: 68*(1+((y-520)/196)**2)**.5
ys = list(range(430, 801, 10))
s = pipe("M120 860V690", 9) + P("M2 856H238V870H2Z", "o") + P("M8 859" + "q7 -3 14 0t14 0"*8 + "V867H8Z", "q") + P("".join(f"M{x} {R.randint(800, 806)}V{R.randint(846, 854)}" for x in range(20, 222, 8)), "t")
s += "".join(P(f"M{f(120-112+i*32)} 856L{f(120-112+i*32+16)} 800L{f(120-112+(i+1)*32)} 856", "l") for i in range(7))
s += P(pts([(120-hyp(y), y) for y in ys] + [(120+hyp(y), y) for y in reversed(ys)], True), "o")
s += P("".join(pts([(120+hyp(y)*k, y) for y in ys]) for k in (.44, .57, .68, .765, .835, .89, .935, .97)) + pts([(120-hyp(y)*.9, y) for y in ys]) + pts([(120-hyp(y)*.62, y) for y in ys]), "t")
s += P("".join(f"M{f(120-hyp(y))} {y}Q120 {y+9} {f(120+hyp(y))} {y}" for y in (470, 520, 570, 620)), "t") + P("M46 430Q120 441 194 430", "l") + P(f"M{f(120-hyp(430))} 430Q120 417 {f(120+hyp(430))} 430Q120 443 {f(120-hyp(430))} 430Z", "cut")
wy = list(range(650, 801, 10))
s += P(pts([(120-hyp(y)*.84, y) for y in wy] + [(120+hyp(y)*.84, y) for y in reversed(wy)], True), "cut")
s += P("M" + "L".join(f"{f(54+i*5.5)} {664 if i % 2 else 670}" for i in range(25)), "l") + pipe("M52 690H188", 7) + "".join(P(f"M{x} 694v4M{x} 698l-7 9M{x} 698v9M{x} 698l7 9", "t") for x in range(60, 188, 15))
s += rect(44, 712, 152, 36, "cut") + P("".join(f"M44 {y}H196" for y in (718, 724, 730, 736, 742)) + "".join(f"M{x} 712l12 36M{x+12} 712l-12 36" for x in range(46, 186, 12)), "t") + P("".join(f"M{x} {R.randint(752, 760)}v{R.randint(10, 18)}M{x+3} {R.randint(774, 780)}v{R.randint(8, 16)}" for x in range(36, 206, 9)), "rain")
def cloud(p, base): return P("M" + f"{p[0][0]} {p[0][1]}" + "".join(f"A{f(math.dist(a, b)*.56)} {f(math.dist(a, b)*.56)} 0 0 1 {b[0]} {b[1]}" for a, b in zip(p, p[1:])) + base + "Z", "mist")
s += move("plume", cloud([(84, 318), (92, 294), (124, 276), (166, 284), (186, 312), (172, 340), (132, 350), (92, 340), (84, 318)], "") + P("M96 306q4 -14 18 -16M160 332q14 -4 14 -16", "t"), -2.5)
s += move("plume", cloud([(66, 424), (58, 392), (74, 362), (106, 346), (142, 350), (168, 370), (176, 400), (170, 422)], "Q120 440 66 424") + P("M80 388q6 -20 26 -20M112 372q8 -6 16 -4M150 408q14 0 16 -14", "t"))
s += move("drip", "".join(circ(x, y, 1.7, "k") for x, y in ((92, 798), (128, 792), (160, 800), (64, 796))))
eq(9, 3, "Cooling tower", (-14, 262, 268, 610), (0, 660), s)

def gasdots(at): return "".join(circ(x, y, 1.3, "gd") for x, y in at)      # gas at rest in a vapour space
# ---- relief and flare ------------------------------------------------------------------------------
# air-assisted flare: two pipes, one inside the other, cut open from top to bottom. The gas riser comes up from the seal drum
# through the middle; the blower fills the space round it. Gas is pale with loose dots all the way from the relief valve, air has fine dashes. They meet only at the tip, where the air is swirled into the gas
c, half = 130, lambda y: 20+(y-236)*42/634
lv = [236, 292, 352, 416, 484, 556, 632, 712, 792, 870]
s = P("".join(f"M{f(c-half(a))} {a}L{f(c+half(b))} {b}M{f(c+half(a))} {a}L{f(c-half(b))} {b}M{f(c-half(b))} {b}H{f(c+half(b))}" for a, b in zip(lv, lv[1:-1] + [862])), "t")
s += P(f"M{f(c-half(236))} 236L{f(c-half(870))} 870M{f(c+half(236))} 236L{f(c+half(870))} 870", "l") + P(f"M{f(c-half(236)+4)} 236L{f(c-half(870)+7)} 870M{f(c+half(236)-4)} 236L{f(c+half(870)-7)} 870", "t") + rect(c-70, 864, 18, 6) + rect(c+52, 864, 18, 6)
s += platform(c-34, 236, 68) + platform(c-36, 484, 17) + ladder(c+17, 238, 848)
s += f'<path class="bore" d="M36 833H{c}V847H36ZM{c-14} 852V176L{c-21} 143H{c+21}L{c+14} 176V852Z"/>'                          # the air: duct and outer pipe are one space
s += pipe(f"M{c} 866V158", 13, "gas") + P(f"M{c-6.5} 162L{c-11} 147H{c+11}L{c+6.5} 162Z", "og")                                       # the gas riser and its burner head
s += P("".join(f"M{c-13} {y}h6M{c+7} {y}h6" for y in (268, 384, 520, 672, 806)), "l") + P(f"M{c-17} 158l5 -9M{c-13} 168l5 -9M{c+17} 158l-5 -9M{c+13} 168l-5 -9", "l")      # lugs that centre it, swirl vanes
s += P(f"M36 833H{c-14}V176L{c-21} 143M50 847H{c-14}V852M{c+14} 852V176L{c+21} 143", "l") + rect(c-19, 851, 38, 5) + P(f"M{c-26} 212V137l5 -4M{c+26} 212V137l-5 -4M{c-26} 196h12M{c+26} 196h-12", "l")
s += move("flame", P(f"M{c-17} 143C{c-36} 108 {c-9} 92 {c-15} 44C{c+20} 74 {c+36} 104 {c+17} 143Z", "fi") + P(f"M{c-8} 143C{c-15} 120 {c-1} 112 {c-3} 88C{c+12} 106 {c+16} 124 {c+8} 143Z", "fi2"))
s += rect(14, 864, 44, 6) + P("M22 864L26 852H46L50 864Z", "o") + circ(36, 849, 16) + circ(36, 849, 11, "cut") + rect(76, 829, 5, 22)
s += move("spin", circ(36, 849, 10.5, "t") + "".join(P(f"M36 849m{f(3*cos(rad(a)))} {f(3*sin(rad(a)))}Q{f(36+7*cos(rad(a+18)))} {f(849+7*sin(rad(a+18)))} {f(36+10*cos(rad(a+50)))} {f(849+10*sin(rad(a+50)))}", "l") for a in range(0, 360, 60)) + circ(36, 849, 3, "k"))
s += move("flow", P(f"M54 840H74M84 840H{c-10}V178M{c+10} 846V178", "air") + vapour(f"M{c-1.8} 846V152", f"M{c+1.8} 846V152"))
X["flare"] = ((12, 34, 186, 838), s)

# relief valve on a pressure vessel it protects (not on the knock-out drum it discharges to); outlet runs down to the flare
s = pipe("M2300 752V728H2322", 9) + flange(2322, 728, 16, False) + pipe("M2259 752V716", 10, "gas") + P("M2198 838L2194 870H2226L2222 838ZM2296 838L2292 870H2324L2320 838Z", "o") + drum(2180, 748, 158, 92) + P("M2204 760H2314V826H2204Z", "cut gv") + gasdots(((2212, 768), (2224, 777), (2239, 766), (2251, 779), (2266, 769), (2278, 780), (2291, 767), (2304, 775))) + P("M2204 790" + "q6.875 -4 13.750 0" + "t13.750 0"*7 + "V826H2204Z", "q")
s += move("vap", "".join(circ(2212+R.random()*94, 796+R.random()*8, R.uniform(1.8, 3), "ring") for _ in range(7)), 0) + move("vap", "".join(circ(2212+R.random()*94, 798+R.random()*8, R.uniform(1.8, 3), "ring") for _ in range(6)), -1.1)
s += P("M2180 772h-8v36h8M2172 778v24", "l") + rect(2202, 738, 26, 6) + rect(2205, 743, 20, 7) + P("M2210 735h10", "l") + rect(2247, 742, 24, 6) + sub(2150, 360, 206, 204, 2259-109*.45, 716-198*.45, .45,
    flange(2259, 558, 38) + P("M2237 552L2281 552L2271 522H2247Z", "og") + P("M2247 522H2300V496H2283V478H2235V522Z", "og") + rect(2237, 398, 44, 82, "cut", 3) + rect(2231, 474, 56, 8) + rect(2243, 380, 32, 18) + rect(2252, 368, 14, 13) + P("M2266 376L2290 384v6", "l") + rect(2300, 492, 6, 34) + rect(2308, 492, 6, 34))
s += move("lift", sub(2150, 360, 206, 204, 2259-109*.45, 716-198*.45, .45, P("M2242 470L2276 463L2242 453L2276 446L2242 436L2276 429L2242 419L2276 412L2246 404", "spr") + line(2259, 404, 2259, 540) + rect(2246, 536, 26, 7, "k")))
s += pipe("M2284 694H2431.200V764", 12, "gas") + move("flow", vapour("M2257.500 741V721", "M2260.500 741V721") + vapour("M2290 692.300H2432.900V758", "M2290 695.700H2429.500V758"))
s += "".join(move("puls", P(d, "wave"), f"{i*.18:.2f}") for i, d in enumerate(("M2239 663q-6 8 0 17", "M2233 658q-9 13 0 27", "M2227 653q-12 18 0 37")))
eq(24, 2, "Relief valve on a pressure vessel", (2166, 624, 206, 248), (2208, 372), s)

# flare seal drum: the gas has to push down through the water, so air can never find its way back
s = saddle(3640, 1056, 1095, 24) + saddle(3742, 1056, 1095, 24) + pipe("M3782 1000V820", 15, "gas") + pipe("M3776 1052V1074H3790V1064H3808", 7) + flange(3809, 1064, 14, False) + drum(3606, 996, 200, 62) + P("M3622 1006H3790V1048H3622Z", "cut gv") + gasdots(((3658, 1012), (3672, 1016), (3688, 1010.5), (3703, 1015.5), (3719, 1011), (3735, 1016), (3750, 1011), (3772, 1013), (3782, 1022), (3774, 1030))) + P("M3622 1022" + "q7.875 -4 15.750 0" + "t15.750 0"*8 + "V1048H3622Z", "q")
s += P("M3764 1016V1048", "l") + P("M3764 1036H3790V1048H3764Z", "q") + pipe("M3640 984V1036", 13, "gas") + P("M3628 1040l4 -5h16l4 5", "l") + flanged(3782, 986, 26, True) + flanged(3782, 826, 25, True) + flanged(3640, 988, 26, True)
s += move("vap", "".join(circ(x, 1034-(i % 2)*4, 2.4, "ring") for i, x in enumerate((3624.5, 3631, 3650, 3657, 3666))), 0) + move("vap", "".join(circ(x, 1035-(i % 2)*4, 2, "ring") for i, x in enumerate((3627, 3654, 3661))), -1.1)
s += P("M3808 1012h7v30h-7M3815 1016v22", "l")
s += move("flow", vapour("M3638 1000V1032", "M3642 1000V1032") + vapour("M3779.500 976V836", "M3784.500 976V836"))
X["sealdrum"] = ((3600, 976, 222, 120), s)

# ==== giants for the back stage (9 units to a metre) ===================================================
# amine regenerator, the absorber's partner: trayed column with its overhead condenser and drum on a platform
s = pipe("M46 406V376H95V424", 9) + pipe("M95 432V452", 6) + pipe("M81 460V480H68", 6) + pipe("M68 798H113V842", 7) + pipe("M68 820H92V842", 7) + skirt(26, 836, 40) + vessel(20, 400, 52, 452, 15) + rect(29, 446, 34, 340, "cut") + "".join(P(f"M{29 if i%2 else 35} {470+i*26}H{57 if i%2 else 63}M{57 if i%2 else 35} {466+i*26}v16", "l") + P(f"M{29 if i%2 else 35} {466+i*26}q3.500 -2 7 0t7 0t7 0t7 0", "t") for i in range(12))
s += P("M29 772q4.250 -3 8.500 0t8.500 0t8.500 0t8.500 0V786H29Z", "q") + drum(76, 420, 38, 16, shade=False) + drum(76, 448, 38, 16) + P("M72 470H118M118 470L72 498", "l")
s += platform(4, 560, 16) + platform(4, 690, 16) + ladder(6, 560, 866) + saddle(90, 852, 870, 7) + saddle(114, 852, 870, 7) + drum(80, 838, 44, 17)      # its reboiler
X["regen"] = ((0, 366, 122, 506), s)

# vacuum column: wide in the middle, where the vapour takes most room; its overhead line goes to the ejector
s = skirt(38, 838, 44) + P("M34 372C34 352 86 352 86 372V452L112 486V690L84 728V840C84 854 36 854 36 840V728L8 690V486L34 452Z", "o")
s += shade_v(8, 488, 104, 202) + shade_v(34, 372, 52, 82) + shade_v(36, 728, 48, 108) + P("M34 372H86M34 452H86M8 486H112M8 690H112M36 728H84", "t")
s += P("M18 500H102V682H18Z", "cut") + "".join(P(f"M18 {y}h84v34H18Z" + "".join(f"M{18+i*14} {y}l14 34M{32+i*14} {y}l-14 34" for i in range(6)), "t") + P(f"M18 {y}h84M18 {y+34}h84", "l") + P("".join(f"M{x} {y-9}l-4 7M{x} {y-9}v7M{x} {y-9}l4 7" for x in (32, 46, 60, 74, 88)), "t") for y in (516, 576, 636))
s += platform(112, 600, 18) + platform(86, 440, 16) + ladder(118, 600, 866) + pipe("M36 800H14V870", 10) + "".join(P(f"M{x} {y}v8", "l") for x, y in ((8, 540), (112, 540)))
s = pipe("M60 362V322H-116.500V816", 12) + flanged(-116.5, 600, 24, True) + s      # overhead line to the ejector
X["vacuum"] = ((-12, 350, 146, 522), s)

# machine hall: two compressors stand under a deck that carries the ejector set
s = "".join(P(f"M{x-4} 700V870M{x+4} 700V870", "l") + rect(x-10, 864, 20, 6) + P(f"M{x} 742L{x-34 if x > 40 else x+34} 706", "l") for x in (10, 178, 346)) + rect(-2, 692, 360, 9) + P("".join(f"M{x} 692v9" for x in range(6, 356, 12)), "t")
s += P("M-2 692v-36M88 692v-36M178 692v-36M268 692v-36M358 692v-36M-2 656H358M-2 674H358", "t")
X["deck"] = ((-4, 652, 364, 220), s)

# the second cooling tower, farther off: only its shell, pale
s = P("M4 858H236V870H4Z", "o") + "".join(P(f"M{f(8+i*32)} 858L{f(24+i*32)} 800L{f(40+i*32)} 858", "l") for i in range(7))
s += P(pts([(120-hyp(y), y) for y in ys] + [(120+hyp(y), y) for y in reversed(ys)], True), "o") + P("".join(pts([(120+hyp(y)*k, y) for y in ys]) for k in (.44, .57, .68, .765, .835, .89, .935, .97)) + pts([(120-hyp(y)*.9, y) for y in ys]), "t")
s += P(f"M{f(120-hyp(430))} 430Q120 417 {f(120+hyp(430))} 430Q120 443 {f(120-hyp(430))} 430Z", "cut") + cloud([(70, 422), (60, 392), (78, 362), (110, 350), (146, 352), (172, 374), (178, 402), (170, 422)], "Q120 440 70 422")
X["tower2"] = ((0, 340, 240, 532), s)

# ==== the pipeline corridor and the piping system, at the front-stage scale (33 units to a metre) ======
# Drawn on the plate's own x and y, as one flow that can be followed from the left edge:
#   lane 1  a bare line      in, round the loop, up a steep ramp and along the top of the rack
#   lane 2  the insulated line (piece 8), beside it the whole way
#   lane 3  the main line    in, round the loop, to its pig receiver; the liquid leaves by a branch to the pump, then goes up through
#           check valve and block valve, along the rack past the flow meter, down to the control valve, up and out
# Every bend in the corridor is a long sweep of the same angle, because a pig has to get round it.
ANGLE, SWEEP = 60, 74                                  # every bend, in degrees, and its radius
_t, _g = math.tan(rad(ANGLE)), math.tan(rad(ANGLE/2))
def lane(d, ramp=None):
    """a lane d units nearer the reader than the first one, kept the same distance from it all the way round"""
    y, k = 966+d, d*_g; h = 80/_t
    p = [(-8, y), (110+k, y), (110+k+h, y-80), (416-k-h, y-80), (416-k, y)]
    return p + ([(543+k, y), (543+k+(y-ramp)/_t, ramp), (1019, ramp)] if ramp else [(478, y)])
L1, L2, L3 = lane(0, 742), lane(29, 778), lane(60)
BRANCH = [(440, 1026), (440+30/_t, 1056), (666, 1056)]
def deep(x, y0, y1, w=7): return rect(x-w/2, y0, w, y1-y0, "cut")                       # a sleeper or cross-beam, seen running away from the reader
s = "".join(deep(x, 952, 1042) for x in (22, 78)) + "".join(deep(x, 872, 962) for x in (222, 304)) + deep(414, 952, 1042) + "".join(deep(x, 745, 797) for x in (742, 808, 982))
# culvert: the small line dips, runs through a tunnel under a road, and comes up on the other side. The ground is cut away
# only where the pipe goes down and comes up; between the two banks it carries on, with the road on top
CULVERT = [(-8, 1068), (38, 1068), (38+72/_t, 1140), (252-72/_t, 1140), (252, 1068), (270, 1068)]
s += '<path class="tun" d="M70 1124H220V1152H70Z"/>' + "".join(f'<path class="open" d="M{a} 1096L{b} 1152H{c}V1096Z"/>' for a, b, c in ((25.5, 57, 82), (264.5, 233, 208)))
s += P("M27.700 1100L57 1152H233L262.300 1100", "l") + "".join(P(f"M{x} 1100V1124", "l") for x in (82, 208)) + P("M82 1124H208", "l")
s += '<path class="k" d="M88 1100L92 1095H198L202 1100Z"/>' + P("M16 1072L14 1095H22L20 1072Z", "o")
s += "".join(rect(x-3.5, 1144, 7, 8) for x in (112, 178)) + pipe(route(CULVERT, 20), 8.3, wall=2.9)
s += "".join(P(f"M{x-4} {f(y0)}V{y1}M{x+4} {f(y0)}V{y1}", "l") + rect(x-9, y1-4, 18, 5) for x, y0, y1 in ((585, 952, 1002), (628, 877, 1002)))
s += pipe(route(L1, SWEEP), 13) + rect(1013, 732, 6, 20) + P("".join(across(q, 11) for q in trace(L1, SWEEP)[40::62]), "t")
# pig receiver on its own two legs, which stand behind the line to the pump: valve, oversize barrel opened to show the pig, quick-opening door
s += "".join(rect(x-2.5, 1036, 5, 56) + rect(x-7, 1091, 14, 4) for x in (508, 544))
s += joined((route(BRANCH, 24), 14, True), (route(L3, SWEEP), 16, True)) + P("".join(across(q, 14) for q in trace(L3, SWEEP)[40:440:62]), "t")
s += rect(477, 1016, 4, 20) + P("M481 1020L492 1014H562V1038H492L481 1032Z", "o") + rect(497, 1018, 58, 16, "cut", 2)
s += P("M510 1019h4v14h-4ZM522 1019h4v14h-4ZM534 1019h4v14h-4Z", "k") + rect(508, 1023, 32, 6) + P("M540 1024q6 2 0 4Z", "k") + rect(562, 1011, 5, 30, "o", 1) + P("M567 1026h7M574 1020v12", "l")
s += handvalve(466, 1026, 10, 9, 4, 14)
s += man(263, 1046, 1.05)
s += "".join(arrow(x, y, a, .72) for x, y, a in ((56, 966, 0), (56, 1026, 0), (f(543+116/_t), 850, -ANGLE), (263, 946, 0), (530, 1056, 0)))
s += move("flow", stream(L3[:-1] + BRANCH, [SWEEP]*4 + [24]*2, 16, [(583, 1040, 650, 1070)]))
X["corridor"] = ((0, 880, 590, 172), s)

# the rack and everything on the main line
def post(x, y0): return P(f"M{x-4} 1095V{y0}M{x+4} 1095V{y0}", "l") + P("".join(f"M{x-4} {y}h8" for y in range(y0+14, 1090, 16)), "t") + rect(x-9, 1089, 18, 6)
s = post(808, 804) + post(982, 804) + P("M812 852L854 806M978 852L936 806", "l")
s += rect(712, 796, 282, 8) + rect(700, 906, 294, 8) + P("".join(f"M{x} {y}v8" for y in (796, 906) for x in range(714 if y > 900 else 722, 992, 14)), "t")
MAIN = [(700, 1008), (700, 896), (828, 896), (828, 1081), (962, 1081), (962, 896), (1025.6, 896), (1025.6, 930)]      # the last leg drops to the exchanger
MAIN_A, MAIN_B = MAIN[:4] + [(862, 1081)], [(930, 1081)] + MAIN[4:]                                                      # either side of the control valve
s += joined((route(MAIN_A, 15), 16, True), (route(MAIN_B, 15), 16, True), ("M828 1000H962", 9, True), ("M1025.600 930V952", 10.6, True)) + P("M1017.600 926H1033.600L1031 938H1020.200Z", "oq")
s += "".join(P(f"M{x-7} 1062L{x-9} 1095H{x+9}L{x+7} 1062Z", "o") for x in (486, 572)) + rect(583, 1046, 4, 20) + rect(606, 1046, 4, 20) + handvalve(596.5, 1056, 10, 9, 9, 17)
s += rect(619, 1045, 4, 22) + rect(646, 1045, 4, 22) + P("M623 1048H646V1064H623Z", "o") + P("M626 1064L634 1080H644L638 1064", "o") + P("M628 1050l8 12M633 1050l8 12M638 1050l6 9", "t")                                  # strainer
s += rect(689, 966, 22, 24, "o", 4) + P("M694 986L707 972M694 986h4", "l") + rect(691, 961, 18, 5) + rect(691, 990, 18, 5) + upvalve(700, 938) + rect(691, 922, 18, 5) + rect(691, 949, 18, 5)              # check valve, block valve
s += rect(733, 884, 5, 24) + rect(742, 884, 5, 24) + P("M735 908V928M745 908V928", "t") + rect(729, 928, 22, 13, "o", 2) + circ(740, 949, 8) + P("M740 949l4 -4", "l")                                         # flow meter
s += P("M758 804V834M758 860V888", "l") + rect(751, 834, 14, 26, "cut", 2) + P("M753 839l10 3l-10 4l10 4l-10 4l10 3", "l") + P("M751 887h14v5h-14Z", "o")                                                   # spring hanger
s += rect(774, 885, 5, 22) + rect(785, 885, 5, 22) + rect(780, 864, 4, 44, "k") + circ(782, 866, 9, "k")                                                                                                     # spectacle blind, open
s += bow(895, 1000, 11, 8) + circ(895, 1000, 4.5, "k") + P("M895 1000V980M886 980h18", "l")                                                                                       # bypass, globe valve
s += "".join(handvalve(x, 1081, 9, 9, 9, 15) for x in (850, 940)) + "".join(P(f"M{x-4} 1088L{x-6} 1095H{x+6}L{x+4} 1088Z", "o") for x in (839, 951))
s += "".join(arrow(x, y, a, .72) for x, y, a in ((700, 1003, -90), (828, 958, 90), (962, 940, -90)))
s += move("flow", stream(MAIN, 15, 16, [(690, 918, 710, 1000), (729, 884, 751, 908), (749, 886, 767, 893), (771, 884, 793, 908), (838, 1070, 952, 1092)]))
X["pipes"] = ((600, 800, 392, 296), s)

# the insulated line, from the edge of the plate to the heater; on the rack its jacket is torn open over a rusting pipe
s = jacketed(L2, SWEEP, 23) + "".join(P(f"M{x-6} 790L{x-8} 796H{x+8}L{x+6} 790Z", "o") for x in (742, 808, 982))
s += P("M860 765C868 770 876 763 886 767S910 764 926 767L928 791C916 787 902 794 890 790S870 793 858 790Z", "cut") + P("".join(f"M{f(863+i*6.4)} {768+(i%3)}q2 2 0 4M{f(863+i*6.4)} {785+(i%2)}q2 2 0 4" for i in range(10)), "t")
s += P("M860 765q-7 -6 -13 -2l5 6M926 767q8 -6 13 0l-6 5", "o") + rect(858, 773, 70, 11) + "".join(P(f"M{x} {y}q3 -3.500 7 -.5t5 2.500q-3 3.500 -7 1.500t-5 -3.500Z", "rust") for x, y in ((863, 776), (878, 781), (894, 775), (910, 780)))
s += move("drip", circ(884, 812, 2.6, "k") + circ(908, 818, 2.4, "k"))
eq(8, 3, "Insulated line, jacket torn open", (730, 732, 266, 62), (0, 740), s)
