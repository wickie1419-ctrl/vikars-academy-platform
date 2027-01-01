#!/usr/bin/env python3
"""Builds the free PDFs, their thumbnails and the share image in site/downloads.

Run:  python3 free-resources-src/build.py
Needs: node + playwright (Chromium), pdftoppm, Pillow.
"""
import base64, os, re, subprocess, tempfile, pathlib
HERE = pathlib.Path(__file__).resolve().parent
SITE = HERE.parent / "site"
OUT = SITE / "downloads"
OUT.mkdir(exist_ok=True)
LOGO = "data:image/webp;base64," + base64.b64encode((SITE / "images/logo-icon.webp").read_bytes()).decode()

def F(a, b): return f'<span class="fr"><span>{a}</span><span>{b}</span></span>'
def R(x): return f'<span class="rt">√<span>{x}</span></span>'
def chem(s):
    """H2O -> H<sub>2</sub>O. Leading numbers stay full size."""
    return re.sub(r'(?<=[A-Za-z\)])(\d+)', r'<sub>\1</sub>', s).replace('->', '<b class="ar">→</b>')

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter+Tight:wght@700;800&family=Inter:wght@400;600;700&family=Instrument+Serif:ital@1&display=swap');
@page{size:A4;margin:0}
*{box-sizing:border-box}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:12.6px/1.45 Inter,sans-serif;color:#1d2b22}
.pg{width:210mm;height:297mm;padding:11mm 13mm 17mm;position:relative;overflow:hidden;break-after:page;background:#fff}
.pg:last-child{break-after:auto}
.hd{background:#22492E;color:#FBF3E1;border-radius:16px;padding:16px 20px;display:flex;justify-content:space-between;align-items:center;gap:16px;margin-bottom:13px}
.hd h1{font:800 26px/1.08 'Inter Tight';letter-spacing:-.025em;margin:0}
.hd h1 em{font:italic 400 29px/1 'Instrument Serif';color:#D7B56D;letter-spacing:0}
.hd p{margin:5px 0 0;font-size:12px;color:#d3dccf}
.hd .tag{flex:none;background:#D7B56D;color:#22492E;font:700 11.5px Inter;border-radius:99px;padding:7px 13px}
.hd.sm{padding:9px 18px}.hd.sm h1{font-size:17px}.hd.sm h1 em{font-size:20px}
.ft{position:absolute;left:13mm;right:13mm;bottom:7mm;display:flex;align-items:center;gap:8px;font-size:10.5px;color:#56645a;border-top:1px solid #e5dcc7;padding-top:6px}
.ft img{width:18px;height:18px;border-radius:5px}.ft b{color:#22492E}.ft a{color:#22492E;font-weight:600;text-decoration:none}.ft span:last-child{margin-left:auto}
.cols{columns:2;column-gap:12px}
.c{break-inside:avoid;border:1px solid #e5dcc7;border-radius:12px;padding:10px 13px;margin:0 0 10px;background:#fffdf8}
.c h2{font:800 14.5px/1.2 'Inter Tight';color:#22492E;margin:0 0 6px;letter-spacing:-.01em}
.c h2::before{content:"";display:inline-block;width:8px;height:8px;border-radius:3px;background:#C87955;margin-right:7px;vertical-align:1px}
.c p{margin:0 0 5px}.c ul,.c ol{margin:0;padding-left:16px}.c li{margin:0 0 4px}.c>:last-child{margin-bottom:0}
.k{font-weight:600;color:#22492E}
.tip{background:#f7ecd2;border-radius:8px;padding:6px 9px;font-size:11.8px}
.fr{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;line-height:1.22;font-size:.92em;margin:0 2px}
.fr>span:first-child{border-bottom:1px solid currentColor;padding:0 3px}.fr>span:last-child{padding:0 3px}
.rt>span{border-top:1px solid currentColor;padding:0 1px}
sup,sub{font-size:.7em;line-height:0}
i.v{font-family:Inter}
table{border-collapse:collapse;width:100%;font-size:12px}
th,td{border:1px solid #e0d6bf;padding:4px 7px;text-align:left}
th{background:#22492E;color:#FBF3E1;font-weight:600}
table.n td,table.n th{text-align:center;padding:3px 4px}
.ar{color:#C87955;padding:0 3px}
.nm{display:flex;gap:18px;font-size:12px;margin:0 2px 11px}.nm span{flex:1;border-bottom:1px solid #a9b3a4;padding-bottom:3px}
.sec{font:800 15px 'Inter Tight';color:#22492E;margin:12px 0 6px;display:flex;justify-content:space-between;border-bottom:2px solid #D7B56D;padding-bottom:4px}
.sec small{font:600 11.5px Inter;color:#56645a}
.q{display:flex;gap:9px;margin:0 0 4px;break-inside:avoid}
.q>b{flex:none;width:23px;color:#a85a37}.q>div{flex:1}.q .m{flex:none;color:#56645a;font-size:11px}
.sp{height:var(--h,30px)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:0 20px}
.an p{margin:0 0 3px}.an .q{margin-bottom:8px}
.pl td{height:var(--h,58px);vertical-align:top}.pl td:first-child{font-weight:600;color:#22492E;background:#fbf6ea;width:74px}
.bx{display:inline-block;width:12px;height:12px;border:1.5px solid #22492E;border-radius:3px;margin-right:8px;vertical-align:-2px;flex:none}
.ck{list-style:none;padding:0!important}.ck li{display:flex;align-items:flex-start;margin-bottom:6px}.ck .bx{margin-top:2px}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:10px}.g2 .c{margin:0}
.ln{border-bottom:1px solid #cfc6b0;height:21px}
"""

def page(title, sub, tag, body, first=True, n=1, total=1):
    h = (f'<div class="hd"><div><h1>{title}</h1><p>{sub}</p></div><span class="tag">{tag}</span></div>' if first
         else f'<div class="hd sm"><h1>{title}</h1><span class="tag">{tag}</span></div>')
    return (f'<section class="pg">{h}{body}<div class="ft"><img src="{LOGO}"><span><b>Vikar\'s Academy</b> · Live online tuition, Classes 6 to 12 · '
            f'<a href="https://vikarsacademy.in/free-resources">vikarsacademy.in/free-resources</a></span><span>Page {n} of {total}</span></div></section>')

def card(h, *ps): return f'<div class="c"><h2>{h}</h2>{"".join(ps)}</div>'
def P(*a): return "".join(f"<p>{x}</p>" for x in a)
def UL(*a): return "<ul>" + "".join(f"<li>{x}</li>" for x in a) + "</ul>"
def CK(*a): return '<ul class="ck">' + "".join(f'<li><span class="bx"></span><span>{x}</span></li>' for x in a) + "</ul>"
def TIP(x): return f'<p class="tip"><b>Watch out:</b> {x}</p>'
def T(rows, cls="", head=True):
    o = f'<table class="{cls}">'
    for i, r in enumerate(rows):
        t = "th" if head and i == 0 else "td"
        o += "<tr>" + "".join(f"<{t}>{c}</{t}>" for c in r) + "</tr>"
    return o + "</table>"
def Q(n, t, m="", sp=0):
    return f'<div class="q"><b>{n}.</b><div>{t}</div><span class="m">{m}</span></div>' + (f'<div class="sp" style="--h:{sp}px"></div>' if sp else "")
def SEC(t, r=""): return f'<div class="sec"><span>{t}</span><small>{r}</small></div>'

DOCS = {}

# ---------------------------------------------------------------- 1. Maths formula sheet
t = "Class 10 Maths <em>formula sheet</em>"
s = "Every key formula on two pages. Based on the CBSE 2026–27 syllabus."
p1 = '<div class="cols">' + "".join([
 card("Real numbers", P('Every composite number is a product of primes in <b>one way only</b> (order aside).', '<span class="k">For two positive integers:</span><br>HCF(a, b) × LCM(a, b) = a × b'), TIP("this product rule does not work for three numbers.")),
 card("Polynomials", P('For ax² + bx + c with zeroes α and β:', f'α + β = −{F("b","a")} &nbsp;&nbsp;&nbsp; αβ = {F("c","a")}', '<span class="k">Build one from its zeroes:</span><br>k[x² − (α + β)x + αβ], where k ≠ 0'), TIP("do not miss the minus sign in the sum.")),
 card("Pair of linear equations", P('a₁x + b₁y + c₁ = 0 and a₂x + b₂y + c₂ = 0'), T([["Compare", "Lines", "Solutions"], [f'{F("a₁","a₂")} ≠ {F("b₁","b₂")}', "Intersect", "One"], [f'{F("a₁","a₂")} = {F("b₁","b₂")} ≠ {F("c₁","c₂")}', "Parallel", "None"], [f'{F("a₁","a₂")} = {F("b₁","b₂")} = {F("c₁","c₂")}', "Coincide", "Infinite"]])),
 card("Quadratic equations", P(f'ax² + bx + c = 0, a ≠ 0', f'x = {F("−b ± "+R("b² − 4ac"),"2a")}', '<span class="k">Discriminant D = b² − 4ac</span>'), UL("D > 0: two distinct real roots", "D = 0: two equal real roots", "D &lt; 0: no real roots")),
 card("Arithmetic progressions", P('nth term: a<sub>n</sub> = a + (n − 1)d', f'Sum: S<sub>n</sub> = {F("n","2")}[2a + (n − 1)d] = {F("n","2")}(a + l)', 'Term from sums: a<sub>n</sub> = S<sub>n</sub> − S<sub>n−1</sub>'), TIP("n must be a positive whole number. If not, recheck.")),
 card("Coordinate geometry", P(f'<span class="k">Distance</span> = {R("(x₂ − x₁)² + (y₂ − y₁)²")}', f'<span class="k">Section formula</span> (ratio m₁ : m₂, internal)<br>( {F("m₁x₂ + m₂x₁","m₁ + m₂")} , {F("m₁y₂ + m₂y₁","m₁ + m₂")} )', f'<span class="k">Midpoint</span> = ( {F("x₁ + x₂","2")} , {F("y₁ + y₂","2")} )')),
 card("Triangles", P(f'<span class="k">Basic Proportionality Theorem:</span> if DE ∥ BC in △ABC, then {F("AD","DB")} = {F("AE","EC")}. The converse is also true.', '<span class="k">Similar if:</span> AAA (or AA), SSS, or SAS', 'In similar triangles, matching angles are equal and matching sides are in the same ratio.')),
 card("Circles", UL("A tangent is perpendicular to the radius at the point of contact.", "The two tangents from an outside point are equal in length.", f'Tangent length = {R("d² − r²")}, where d is the distance of the point from the centre.')),
]) + "</div>"
trig = T([["θ", "0°", "30°", "45°", "60°", "90°"],
 ["sin", "0", F(1,2), F(1,R(2)), F(R(3),2), "1"],
 ["cos", "1", F(R(3),2), F(1,R(2)), F(1,2), "0"],
 ["tan", "0", F(1,R(3)), "1", R(3), "n.d."],
 ["cosec", "n.d.", "2", R(2), F(2,R(3)), "1"],
 ["sec", "1", F(2,R(3)), R(2), "2", "n.d."],
 ["cot", "n.d.", R(3), "1", F(1,R(3)), "0"]], "n")
p2 = '<div class="cols">' + "".join([
 card("Trigonometric ratios", P(f'sin θ = {F("opposite","hypotenuse")} &nbsp; cos θ = {F("adjacent","hypotenuse")}', f'tan θ = {F("opposite","adjacent")} = {F("sin θ","cos θ")}', f'cosec θ = {F(1,"sin θ")} &nbsp; sec θ = {F(1,"cos θ")} &nbsp; cot θ = {F(1,"tan θ")}')),
 card("Standard angles", trig, '<p style="font-size:10.5px;margin-top:4px">n.d. = not defined</p>'),
 card("Identities", P("sin² θ + cos² θ = 1", "1 + tan² θ = sec² θ", "1 + cot² θ = cosec² θ"), '<p class="tip"><b>Stuck on a proof?</b> Change everything to sin and cos.</p>'),
 card("Heights and distances", UL("Elevation: you look <b>up</b> from the horizontal.", "Depression: you look <b>down</b> from the horizontal.", "Draw the figure first. Most answers start with tan θ.")),
 card("Areas related to circles", P('Circumference = 2πr &nbsp;&nbsp; Area = πr²', f'Length of arc = {F("θ","360")} × 2πr', f'Area of sector = {F("θ","360")} × πr²', 'Area of minor segment<br>= area of sector − area of triangle')),
 card("Surface areas and volumes", T([["Solid", "Curved area", "Total area", "Volume"],
  ["Cuboid", "2h(l + b)", "2(lb + bh + hl)", "lbh"], ["Cube", "4a²", "6a²", "a³"],
  ["Cylinder", "2πrh", "2πr(r + h)", "πr²h"], ["Cone", "πrl", "πr(l + r)", F(1,3)+"πr²h"],
  ["Sphere", "4πr²", "4πr²", F(4,3)+"πr³"], ["Hemisphere", "2πr²", "3πr²", F(2,3)+"πr³"]]),
  f'<p style="margin-top:5px">Cone slant height l = {R("r² + h²")}. For cuboids and cubes, curved area means the four walls.</p>', TIP("when two solids are joined, leave out the faces that touch.")),
 card("Statistics (grouped data)", P(f'<span class="k">Mean, direct:</span> {F("Σf<sub>i</sub>x<sub>i</sub>","Σf<sub>i</sub>")}', f'<span class="k">Mean, assumed:</span> a + {F("Σf<sub>i</sub>d<sub>i</sub>","Σf<sub>i</sub>")}, where d<sub>i</sub> = x<sub>i</sub> − a', f'<span class="k">Mean, step deviation:</span> a + h × {F("Σf<sub>i</sub>u<sub>i</sub>","Σf<sub>i</sub>")}', f'<span class="k">Median</span> = l + {F("<sup>n</sup>⁄<sub>2</sub> − cf","f")} × h', f'<span class="k">Mode</span> = l + {F("f₁ − f₀","2f₁ − f₀ − f₂")} × h', '3 Median = Mode + 2 Mean (approximate)'), TIP("cf is the total <b>before</b> the median class.")),
 card("Probability", P(f'P(E) = {F("favourable outcomes","all equally likely outcomes")}', "0 ≤ P(E) ≤ 1 &nbsp;&nbsp; P(not E) = 1 − P(E)", "<span class='k'>Cards:</span> 52 in all, 13 in each suit, 26 red, 26 black, 12 face cards. <span class='k'>Two dice:</span> 36 outcomes.")),
]) + "</div>"
DOCS["class-10-maths-formula-sheet"] = [(t, s, "CBSE Class 10", p1), (t, s, "CBSE Class 10", p2)]

# ---------------------------------------------------------------- 2. Science sheet
t = "Class 10 Science <em>quick revision</em>"
s = "Equations, formulas and facts to revise the night before. Based on the CBSE 2026–27 syllabus."
C = chem
p1 = '<div class="cols">' + "".join([
 card("Types of chemical reactions", T([["Type", "Example"],
  ["Combination", C("CaO + H2O -> Ca(OH)2 + heat")], ["Decomposition (heat)", C("2FeSO4 -> Fe2O3 + SO2 + SO3")], ["Decomposition (light)", C("2AgCl -> 2Ag + Cl2")],
  ["Displacement", C("Fe + CuSO4 -> FeSO4 + Cu")], ["Double displacement", C("Na2SO4 + BaCl2 -> BaSO4↓ + 2NaCl")], ["Redox", C("CuO + H2 -> Cu + H2O")]]),
  '<p style="margin-top:6px"><b>Oxidation:</b> gains oxygen or loses hydrogen. <b>Reduction:</b> loses oxygen or gains hydrogen.</p>'),
 card("Acids, bases and salts", UL("acid + metal → salt + hydrogen", "acid + base → salt + water", "acid + metal carbonate → salt + water + carbon dioxide", "pH below 7 is acidic, 7 is neutral, above 7 is basic."),
  T([["Indicator", "Acid", "Base"], ["Litmus", "Red", "Blue"], ["Methyl orange", "Red", "Yellow"], ["Phenolphthalein", "Colourless", "Pink"]])),
 card("Salts to remember", P("<span class='k'>Sodium hydroxide (chlor-alkali):</span><br>" + C("2NaCl + 2H2O -> 2NaOH + Cl2 + H2"), "<span class='k'>Bleaching powder:</span><br>" + C("Ca(OH)2 + Cl2 -> CaOCl2 + H2O"),
  "<span class='k'>Baking soda:</span><br>" + C("NaCl + H2O + CO2 + NH3 -> NH4Cl + NaHCO3"), "<span class='k'>Washing soda:</span><br>" + C("Na2CO3 + 10H2O -> Na2CO3") + "·10H<sub>2</sub>O",
  "<span class='k'>Plaster of Paris (at 373 K):</span><br>CaSO<sub>4</sub>·2H<sub>2</sub>O <b class='ar'>→</b> CaSO<sub>4</sub>·½H<sub>2</sub>O + 1½H<sub>2</sub>O")),
 card("Metals and non-metals", P("<span class='k'>Reactivity, high to low:</span><br>K, Na, Ca, Mg, Al, Zn, Fe, Pb, [H], Cu, Hg, Ag, Au"), UL("Roasting: sulphide ore heated in plenty of air.", "Calcination: carbonate ore heated in limited air.", "Thermit: " + C("2Al + Fe2O3 -> 2Fe + Al2O3 + heat"), "Ionic compounds have high melting points and conduct when molten or dissolved in water."), P("<span class='k'>Alloys:</span> brass = Cu + Zn, bronze = Cu + Sn, solder = Pb + Sn")),
 card("Carbon compounds", T([["Family", "General formula", "First member"], ["Alkane", "C<sub>n</sub>H<sub>2n+2</sub>", "Methane"], ["Alkene", "C<sub>n</sub>H<sub>2n</sub>", "Ethene"], ["Alkyne", "C<sub>n</sub>H<sub>2n−2</sub>", "Ethyne"]]),
  '<p style="margin-top:6px"><b>Endings:</b> alcohol -ol, aldehyde -al, ketone -one, carboxylic acid -oic acid</p>', UL("Addition: " + C("C2H4 + H2 -> C2H6") + " (Ni catalyst)", "Ester: " + C("CH3COOH + C2H5OH -> CH3COOC2H5 + H2O") + " (acid catalyst)", "Ethanol to ethene: hot conc. " + C("H2SO4") + ", 443 K")),
]) + "</div>"
p2 = '<div class="cols">' + "".join([
 card("Light: mirrors and lenses", T([["", "Mirror", "Lens"], ["Formula", f'{F(1,"v")} + {F(1,"u")} = {F(1,"f")}', f'{F(1,"v")} − {F(1,"u")} = {F(1,"f")}'], ["Magnification", f'm = −{F("v","u")}', f'm = {F("v","u")}'], ["f is positive", "Convex", "Convex"], ["f is negative", "Concave", "Concave"]]),
  P('<span style="display:block;height:5px"></span>' + f'm = {F("height of image","height of object")} &nbsp;&nbsp; Mirror: f = {F("R","2")}', f'<span class="k">Power</span> P = {F(1,"f (in metres)")}, in dioptre (D)', f'<span class="k">Refractive index</span> n = {F("speed of light in air","speed of light in medium")}', f'<span class="k">Snell’s law:</span> {F("sin i","sin r")} = constant'),
  TIP("u is negative for a real object. Real images are inverted, so m is negative.")),
 card("The human eye", UL("Myopia: far objects blurred. Use a <b>concave</b> lens.", "Hypermetropia: near objects blurred. Use a <b>convex</b> lens.", "Dispersion order: VIBGYOR. Violet bends most, red least.")),
 card("Electricity", P(f'I = {F("Q","t")} &nbsp;&nbsp; V = {F("W","Q")} &nbsp;&nbsp; V = IR', f'R = ρ{F("l","A")} &nbsp;&nbsp; (ρ depends on material, in Ω m)', '<span class="k">Series:</span> R = R₁ + R₂ + R₃ (same current)', f'<span class="k">Parallel:</span> {F(1,"R")} = {F(1,"R₁")} + {F(1,"R₂")} + {F(1,"R₃")} (same voltage)', f'<span class="k">Heat</span> H = I²Rt &nbsp;&nbsp; <span class="k">Power</span> P = VI = I²R = {F("V²","R")}', '1 kWh = 3.6 × 10⁶ J')),
 card("Magnetic effects", UL("Right-hand thumb rule: thumb shows current, curled fingers show the field.", "Fleming’s left hand: <b>f</b>orefinger = <b>f</b>ield, <b>c</b>entre finger = <b>c</b>urrent, thumb = force.", "Field lines never cross. Inside a long solenoid the field is uniform.")),
 card("Life processes", P("<span class='k'>Photosynthesis</span> (light, chlorophyll):<br>" + C("6CO2 + 12H2O -> C6H12O6 + 6O2 + 6H2O")), T([["Glucose, then pyruvate", "Products"], ["With oxygen (mitochondria)", "CO<sub>2</sub> + water + most energy"], ["No oxygen, yeast", "Ethanol + CO<sub>2</sub> + less energy"], ["Low oxygen, muscle", "Lactic acid + less energy"]]),
  '<p style="margin-top:6px"><b>Heart:</b> right side pumps blood to the lungs, left side to the body. <b>Kidney unit:</b> nephron.</p>'),
 card("Control and coordination", P("<span class='k'>Reflex arc:</span> receptor → sensory neuron → spinal cord → motor neuron → muscle"), T([["Hormone", "Job"], ["Auxin", "Plant cell growth, bending to light"], ["Insulin", "Lowers blood sugar"], ["Adrenaline", "Gets the body ready for action"], ["Thyroxine", "Controls metabolism, needs iodine"]])),
 card("Reproduction and heredity", UL("Flower: pollen from anther → stigma → ovule. Ovule becomes seed, ovary becomes fruit.", "Mendel’s F₂ ratio: one trait 3 : 1, two traits 9 : 3 : 3 : 1.", "XX = girl, XY = boy. The father’s sperm decides.")),
 card("Our environment", UL("About 10% of energy passes to the next level of a food chain.", "Ozone blocks harmful UV rays. CFCs damage it.")),
]) + "</div>"
DOCS["class-10-science-quick-revision"] = [(t, s, "CBSE Class 10", p1), (t, s, "CBSE Class 10", p2)]

# ---------------------------------------------------------------- 3. Class 10 practice paper
t = "Class 10 Maths <em>practice paper</em>"
s = "20 questions across all 7 units, with worked answers. Keep the answer pages aside until you finish."
NM = '<div class="nm"><span>Name</span><span>Date</span><span style="flex:.5">Score &nbsp;&nbsp;&nbsp;&nbsp;/ 40</span></div>'
p1 = NM + '<p style="margin:0 2px 2px"><b>Time: 75 minutes. Marks: 40.</b> Solve in your notebook and show your steps. Use π = 22/7 and √3 = 1.732 where needed.</p>' + \
 SEC("Section A", "8 questions × 1 mark") + "".join([
 Q(1, "Find the HCF and LCM of 84 and 120.", "1", 17), Q(2, "Find the zeroes of x² − 2x − 15.", "1", 17),
 Q(3, "For which values of k does 2x² + kx + 8 = 0 have two equal roots?", "1", 17), Q(4, "Which term of the AP 7, 11, 15, … is 95?", "1", 17),
 Q(5, "Find the distance between (−2, 3) and (4, 11).", "1", 17), Q(6, f"If tan A = {F(5,12)}, find sin A + cos A.", "1", 17),
 Q(7, "One card is drawn from a well-shuffled deck of 52. Find the probability that it is a red face card.", "1", 17),
 Q(8, "A point is 13 cm from the centre of a circle of radius 5 cm. Find the length of the tangent from the point.", "1", 17)]) + \
 SEC("Section B", "5 questions × 2 marks") + "".join([
 Q(9, "Given that √3 is irrational, prove that 5 − 2√3 is irrational.", "2", 17), Q(10, "Solve by elimination: 4x + 3y = 18 and 3x − 2y = 5.", "2", 17),
 Q(11, "Find the point that divides the line joining A(−3, 5) and B(7, −5) in the ratio 3 : 2.", "2", 17),
 Q(12, "In △ABC, D lies on AB and E on AC, with DE ∥ BC. AD = 3 cm, DB = x cm, AE = (x + 1) cm and EC = 10 cm. Find x.", "2", 17),
 Q(13, f"Prove that {F('1 + tan² A','1 + cot² A')} = tan² A.", "2", 17)]) + \
 SEC("Section C", "6 questions × 3 marks") + "".join([
 Q(14, "A train covers 360 km at a steady speed. If it were 12 km/h faster, the trip would take 1 hour less. Find its speed.", "3", 17),
 Q(15, "Meera saves ₹200 in the first month and ₹50 more each month than the month before. In which month will she save ₹1,000? How much will she save in 2 years?", "3", 17)])
p2 = SEC("Section C, continued", "") + "".join([
 Q(16, "From a point on the ground 20 m from the foot of a building, the angle of elevation of the top of the building is 45°. The angle of elevation of the top of a flagpole standing on the building is 60°. Find the height of the flagpole.", "3", 44),
 Q(17, "A chord of a circle of radius 21 cm makes an angle of 60° at the centre. Find the area of the minor segment.", "3", 44),
 Q(18, "A solid is a cylinder with a hemisphere at each end. Its total length is 34 cm and its radius is 7 cm. Find its surface area and volume.", "3", 44),
 Q(19, "The table shows the marks of 50 students. Find the median and the mode." + '<div style="height:6px"></div>' + T([["Marks", "0–10", "10–20", "20–30", "30–40", "40–50"], ["Students", "5", "8", "15", "16", "6"]], "n"), "3", 44)]) + \
 SEC("Section D: case study", "1 question × 4 marks") + \
 Q(20, "A school wants a rectangular garden. Its length is 4 m more than its width, and its area is 96 m²." + '<ol type="i" style="margin:6px 0 0;padding-left:22px"><li>Taking the width as w metres, write a quadratic equation in w. <b>(1)</b></li><li>Find the length and width of the garden. <b>(2)</b></li><li>A path 1 m wide is built all around the outside. Find the area of the path. <b>(1)</b></li></ol>', "4", 40) + \
 SEC("After you finish", "Mark it honestly") + '<div class="g2">' + \
 card("Where did I lose marks?", T([["Reason", "Question numbers"], ["Did not know the method", "&nbsp;"], ["Calculation slip", "&nbsp;"], ["Misread the question", "&nbsp;"], ["Ran out of time", "&nbsp;"]])) + \
 card("What my score means", UL("<b>34 to 40:</b> ready for full three-hour papers.", "<b>24 to 33:</b> redo every question you missed, then revise those chapters.", "<b>Below 24:</b> go back to NCERT examples, one chapter at a time. A teacher can speed this up.")) + "</div>"
p3 = '<div class="an">' + SEC("Worked answers", "Section A") + '<div class="two">' + "".join([
 Q(1, "84 = 2² × 3 × 7 and 120 = 2³ × 3 × 5.<br><b>HCF = 12, LCM = 840</b>"), Q(2, "(x − 5)(x + 3) = 0. <b>Zeroes: 5 and −3</b>"),
 Q(3, "D = k² − 64 = 0. <b>k = 8 or −8</b>"), Q(4, "7 + (n − 1)4 = 95, so n − 1 = 22. <b>23rd term</b>"),
 Q(5, f"{R('6² + 8²')} = {R('100')} = <b>10 units</b>"), Q(6, f"Hypotenuse = 13. {F(5,13)} + {F(12,13)} = <b>{F(17,13)}</b>"),
 Q(7, f"6 red face cards. {F(6,52)} = <b>{F(3,26)}</b>"), Q(8, f"{R('13² − 5²')} = {R('144')} = <b>12 cm</b>")]) + "</div>" + SEC("", "Section B") + "".join([
 Q(9, f"Suppose 5 − 2√3 = r, where r is rational. Then √3 = {F('5 − r','2')}, which is rational. But √3 is irrational, so this is a contradiction. <b>Hence 5 − 2√3 is irrational.</b>"),
 Q(10, "Multiply the first equation by 2 and the second by 3: 8x + 6y = 36 and 9x − 6y = 15. Add: 17x = 51, so x = 3. Then 12 + 3y = 18. <b>x = 3, y = 2</b>"),
 Q(11, f"x = {F('3(7) + 2(−3)','5')} = 3 and y = {F('3(−5) + 2(5)','5')} = −1. <b>The point is (3, −1)</b>"),
 Q(12, f"{F(3,'x')} = {F('x + 1',10)}, so x² + x − 30 = 0 and (x + 6)(x − 5) = 0. A length cannot be negative. <b>x = 5</b>"),
 Q(13, f"LHS = {F('sec² A','cosec² A')} = {F(1,'cos² A')} × sin² A = {F('sin² A','cos² A')} = tan² A = RHS. <b>Proved</b>")]) + SEC("", "Section C") + "".join([
 Q(14, f"{F(360,'s')} − {F(360,'s + 12')} = 1 gives s² + 12s − 4320 = 0, so (s − 60)(s + 72) = 0. Speed is positive. <b>60 km/h</b>"),
 Q(15, f"200 + (n − 1)50 = 1000, so n = 17. For 24 months, S = {F(24,2)}[2(200) + 23(50)] = 12 × 1550. <b>17th month; ₹18,600 in 2 years</b>"),
 Q(16, "Building: tan 45° = h/20, so h = 20 m. Building and pole together: 20 tan 60° = 20√3 = 34.64 m. <b>Flagpole = 20(√3 − 1) = 14.64 m</b>"),
 Q(17, f"Sector = {F(60,360)} × {F(22,7)} × 21² = 231 cm². The triangle is equilateral: {F(R(3),4)} × 21² = 190.95 cm². <b>Segment = 40.05 cm² (approx.)</b>"),
 Q(18, f"Cylinder height = 34 − 14 = 20 cm. Surface area = 2πrh + 4πr² = 880 + 616 = <b>1496 cm²</b>. Volume = πr²h + {F(4,3)}πr³ = 3080 + 1437.33 = <b>4517.33 cm³ (approx.)</b>"),
 Q(19, f"n/2 = 25, so the median class is 20–30 with cf = 13 and f = 15. Median = 20 + {F('25 − 13',15)} × 10 = <b>28</b>. The modal class is 30–40. Mode = 30 + {F('16 − 15','32 − 15 − 6')} × 10 = <b>30.91 (approx.)</b>")]) + SEC("", "Section D") + \
 Q(20, "(i) w(w + 4) = 96, so <b>w² + 4w − 96 = 0</b>. (ii) (w − 8)(w + 12) = 0, so w = 8. <b>Width 8 m, length 12 m</b>. (iii) Outer area = 14 × 10 = 140 m². Path = 140 − 96 = <b>44 m²</b>") + "</div>"
DOCS["class-10-maths-practice-paper"] = [(t, s, "With answers", p1), (t, s, "With answers", p2), (t, s, "Answers", p3)]

# ---------------------------------------------------------------- 4. Class 6-8 worksheet
t = "Class 6 to 8 Maths <em>skills check</em>"
s = "21 questions in three levels. Find the gaps before they grow. Suits every board."
def lvl(a, qs, gap): return SEC(*a) + '<div class="two">' + "".join(f"<div>{Q(n, q, '', gap)}</div>" for n, q in qs) + "</div>"
p1 = '<div class="nm"><span>Name</span><span>Class</span><span>Date</span></div>' + '<p style="margin:0 2px 2px">Start at Level 1 even if you are in Class 8. Write your working in the space. No calculator.</p>' + \
 lvl(("Level 1: Class 6 skills", "Score &nbsp;&nbsp;&nbsp;/ 7"), [(1, f"{F(3,4)} + {F(5,6)} ="), (2, "2.5 × 0.4 ="), (3, "Find the HCF and LCM of 18 and 24."), (4, "(−7) + 12 − 9 ="), (5, "A rectangle is 12 cm by 7.5 cm. Find its perimeter and area."), (6, "Share ₹450 between two friends in the ratio 4 : 5."), (7, f"A jug holds 1{F(1,2)} litres. How many {F(1,4)} litre cups can it fill?")], 52) + \
 lvl(("Level 2: Class 7 skills", "Score &nbsp;&nbsp;&nbsp;/ 7"), [(8, f"{F(3,5)} ÷ {F(9,10)} ="), (9, "Solve: 3x − 7 = 14"), (10, "Find 35% of 240."), (11, "(−6) × (−4) ÷ 8 ="), (12, "The angles of a triangle are in the ratio 2 : 3 : 4. Find them."), (13, "Simplify: 5a + 3b − 2a + 4b"), (14, "A train covers 180 km in 2.5 hours. Find its average speed.")], 52)
p2 = lvl(("Level 3: Class 8 skills", "Score &nbsp;&nbsp;&nbsp;/ 7"), [(15, "Expand: (x + 5)(x − 3)"), (16, "2⁵ × 2⁻² ="), (17, "A shirt marked ₹800 has a 15% discount. Find the selling price."), (18, "Solve: 5(x − 2) = 3x + 6"), (19, "Find the compound interest on ₹10,000 at 10% a year for 2 years, compounded yearly."), (20, "6 workers paint a hall in 10 days. How long will 4 workers take at the same rate?"), (21, "Find the square root of 1764.")], 62) + \
 SEC("What to practise next", "Tick the ones you missed") + T([["Skill", "Questions", "Needs practice"], ["Fractions and decimals", "1, 2, 7, 8", '<span class="bx"></span>'], ["Integers and exponents", "4, 11, 16", '<span class="bx"></span>'], ["Factors, multiples and roots", "3, 21", '<span class="bx"></span>'], ["Ratio, percentage and money", "6, 10, 17, 19", '<span class="bx"></span>'], ["Speed and work", "14, 20", '<span class="bx"></span>'], ["Algebra", "9, 13, 15, 18", '<span class="bx"></span>'], ["Shapes and angles", "5, 12", '<span class="bx"></span>']]) + \
 '<p class="tip" style="margin-top:12px"><b>For parents:</b> if your child scores 4 or less at a level below their class, fix that level first. New chapters get easier once the older skill is solid.</p>'
p3 = '<div class="an">' + SEC("Answers: Level 1", "Questions 1 to 7") + "".join([
 Q(1, f"{F(9,12)} + {F(10,12)} = {F(19,12)} = <b>1{F(7,12)}</b>"), Q(2, "25 × 4 = 100, with two decimal places. <b>1</b>"), Q(3, "18 = 2 × 3² and 24 = 2³ × 3. <b>HCF = 6, LCM = 72</b>"), Q(4, "5 − 9 = <b>−4</b>"),
 Q(5, "2(12 + 7.5) = <b>39 cm</b> and 12 × 7.5 = <b>90 cm²</b>"), Q(6, "9 parts, and one part is ₹50. <b>₹200 and ₹250</b>"), Q(7, f"{F(3,2)} ÷ {F(1,4)} = {F(3,2)} × 4 = <b>6 cups</b>")]) + SEC("Answers: Level 2", "Questions 8 to 14") + "".join([
 Q(8, f"{F(3,5)} × {F(10,9)} = {F(30,45)} = <b>{F(2,3)}</b>"), Q(9, "3x = 21. <b>x = 7</b>"), Q(10, f"{F(35,100)} × 240 = <b>84</b>"), Q(11, "24 ÷ 8 = <b>3</b>"), Q(12, "9 parts = 180°, so one part = 20°. <b>40°, 60° and 80°</b>"), Q(13, "Group like terms. <b>3a + 7b</b>"), Q(14, "180 ÷ 2.5 = <b>72 km/h</b>")]) + SEC("Answers: Level 3", "Questions 15 to 21") + "".join([
 Q(15, "x² − 3x + 5x − 15 = <b>x² + 2x − 15</b>"), Q(16, "2⁵⁻² = 2³ = <b>8</b>"), Q(17, "Discount = ₹120. <b>₹680</b>"), Q(18, "5x − 10 = 3x + 6, so 2x = 16. <b>x = 8</b>"), Q(19, "Amount = 10,000 × 1.1 × 1.1 = ₹12,100. <b>Interest = ₹2,100</b>"), Q(20, "Total work = 60 worker-days, and 60 ÷ 4 = <b>15 days</b>"), Q(21, "1764 = 2² × 3² × 7², so the root is 2 × 3 × 7 = <b>42</b>")]) + "</div>"
DOCS["class-6-to-8-maths-skills-check"] = [(t, s, "With answers", p1), (t, s, "With answers", p2), (t, s, "Answers", p3)]

# ---------------------------------------------------------------- 5. Study planner
t = "Student <em>study planner</em>"
s = "A weekly timetable, a 6-week exam countdown and a mistake log. Print as many copies as you need."
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
p1 = '<div class="nm"><span>Name</span><span>Week starting</span></div><div style="--h:95px">' + T([["Day", "Session 1: hardest subject", "Session 2: homework", "Session 3: revise old work", "Done"]] + [[d, "", "", "", '<span class="bx" style="margin:0"></span>'] for d in days], "pl") + '</div><div class="g2" style="margin-top:12px">' + \
 card("My 3 goals this week", *['<div class="ln"></div>'] * 3) + card("How to use it", UL("Study for 40 minutes, then rest for 10.", "Put the hardest subject first, when you are fresh.", "Leave Sunday evening free. You will need it.")) + "</div>"
weeks = [("6 weeks left", "Find the gaps. Mark every chapter strong, shaky or weak."), ("5 weeks left", "Fix the weak chapters in your two hardest subjects."), ("4 weeks left", "Fix the shaky chapters in all subjects."), ("3 weeks left", "Practise by question type. Time yourself."), ("2 weeks left", "Write full papers and check them with a marking scheme."), ("1 week left", "Revise formulas, diagrams and your mistake log. Sleep on time.")]
p2 = SEC("6-week exam countdown", "My first exam is on: ____ / ____ / ______") + '<div style="--h:104px">' + T([["When", "Focus", "My chapters for this week", "Done"]] + [[a, b, "", '<span class="bx" style="margin:0"></span>'] for a, b in weeks], "pl cd") + "</div>" + SEC("The day before and the exam day", "Tick as you go") + '<div class="g2">' + \
 card("The day before", CK("Admit card, pens, pencils and geometry box packed", "Transparent water bottle and analogue watch, if your school allows them", "Exam centre and reporting time checked", "Light revision only, no new chapters", "In bed on time")) + card("In the exam hall", CK("Use the reading time to pick your first questions", "Start with what you know best", "Note the marks and give each answer a time limit", "Attempt every question", "Keep 10 minutes to check")) + "</div>"
p3 = SEC("Mistake log", "The fastest way to gain marks") + '<p style="margin:0 2px 8px">After every test, write down each lost mark. Try the question again after three days. If you get it right, tick the last box.</p><div style="--h:50px">' + T([["Date", "Subject and chapter", "What went wrong", "The right method", "Redone"]] + [["", "", "", "", '<span class="bx" style="margin:0"></span>'] for _ in range(17)], "pl ml") + "</div>"
DOCS["student-study-planner"] = [(t, s, "All classes", p1), (t, s, "All classes", p2), (t, s, "All classes", p3)]

# ---------------------------------------------------------------- 6. Parents' guide
t = "Parents’ <em>exam season guide</em>"
s = "How to help your child at home, without doing the studying for them."
p1 = '<div class="g2" style="margin-bottom:10px">' + "".join([
 card("Set up the home", CK("One fixed study spot with good light", "Phone outside the room during study time", "Same sleep and wake time, even at weekends", "Regular meals, water and a short walk daily", "Visitors and loud TV kept away from study hours")),
 card("Your 10-minute daily check-in", "<ol><li>Ask what went well today.</li><li>Ask what felt hard.</li><li>Ask how you can help tomorrow.</li></ol>", '<p class="tip" style="margin-top:6px">Listen more than you advise. Keep marks out of this chat.</p>')]) + "</div>" + \
 SEC("Say this instead", "Small words, big difference") + T([["Instead of", "Try"], ["“How many marks will you get?”", "“Which chapter feels better than last week?”"], ["“Your cousin scored 95.”", "“You have improved since your last test.”"], ["“You only have a few weeks left!”", "“Let us plan this week together.”"], ["“Why did you make such a silly mistake?”", "“What will you check next time?”"], ["“Study for five hours today.”", "“Finish these two chapters, then take a break.”"]]) + \
 SEC("Is it a study problem or a stress problem?", "") + '<div class="g2">' + card("Signs of a study gap", UL("The same type of question goes wrong every time", "Your child can follow a solution but cannot start one alone", "One subject is always left for last")) + card("Signs of stress", UL("Poor sleep, headaches or skipped meals for many days", "Anger or tears over small things", "Saying “I can’t do this” often")) + "</div>" + \
 '<p class="tip" style="margin-top:12px;font-size:12.6px"><b>If you are worried:</b> Tele MANAS is India’s free mental health helpline, open 24 hours. Call <b>14416</b>. In an emergency, call <b>112</b>.</p>'
p2 = SEC("10 questions to ask your child’s teacher", "Take this to the next meeting") + '<div class="c"><ol style="font-size:13.4px;line-height:1.5">' + "".join(f'<li style="margin-bottom:7px">{x}</li>' for x in [
 "Which two chapters need the most work right now?", "Are the lost marks from concepts, careless slips or time?", "Does my child ask questions in class?", "How does my child do on application and case-based questions?", "Is the handwriting and presentation costing marks?", "How many full papers should be done before the exam?", "Which book or sample papers do you suggest?", "What should we stop doing at home?", "How will we know in two weeks if things are improving?", "What is my child really good at?"]) + "</ol></div>" + \
 SEC("What to do, week by week", "") + T([["Time left", "Your child", "You"], ["6 weeks", "Lists weak chapters", "Help make a realistic timetable"], ["4 weeks", "Fixes weak chapters", "Check in daily, for ten minutes only"], ["2 weeks", "Writes timed full papers", "Keep the house quiet during papers"], ["1 week", "Revises formulas and mistakes", "Protect sleep and plan travel to the centre"], ["Exam day", "Reads, plans, writes, checks", "Say “I am proud of you” before the paper, not after the result"], ["After each paper", "Rests, then moves on", "Skip the answer-by-answer discussion"]]) + \
 SEC("My notes", "") + '<div class="ln" style="height:28px"></div>' * 6
DOCS["parents-exam-season-guide"] = [(t, s, "For parents", p1), (t, s, "For parents", p2)]

EXTRA = ".cd td:nth-child(2){width:220px}.cd td:nth-child(4),.pl td:last-child{width:46px;text-align:center}.ml td:first-child{width:62px!important}.ml td:nth-child(2){width:150px}"
TITLES = {k: re.sub("<[^>]+>", "", v[0][0]) + " | Vikar's Academy" for k, v in DOCS.items()}

def main():
    tmp = pathlib.Path(tempfile.mkdtemp())
    for k, pages in DOCS.items():
        b = "".join(page(t, s, g, body, i == 0, i + 1, len(pages)) for i, (t, s, g, body) in enumerate(pages))
        (tmp / f"{k}.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{TITLES[k]}</title><style>{CSS}{EXTRA}</style></head><body>{b}</body></html>')
    js = tmp / "print.js"
    js.write_text("""const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
await Promise.all(process.argv.slice(3).map(async k=>{const p=await b.newPage();await p.goto('file://'+__dirname+'/'+k+'.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
const o=await p.evaluate(()=>[...document.querySelectorAll('.pg')].map(g=>{const f=g.querySelector('.ft').getBoundingClientRect(),r=g.getBoundingClientRect();let m=0,x=0;g.querySelectorAll(':scope>*:not(.ft), :scope>*:not(.ft) *').forEach(e=>{const q=e.getBoundingClientRect();m=Math.max(m,q.bottom);x=Math.max(x,q.right)});return [Math.round(f.top-m),Math.round(r.right-x)]}));
console.log(k,'space above footer, right margin:',JSON.stringify(o));
await p.pdf({path:process.argv[2]+'/'+k+'.pdf',preferCSSPageSize:true,printBackground:true,tagged:true})}));await b.close()})()""")
    subprocess.run(["node", str(js), str(OUT), *DOCS], check=True)
    from PIL import Image
    for k in [*DOCS, 'board-exam-repeated-questions-prompt']:  # the last one is the academy's own PDF
        subprocess.run(["pdftoppm", "-r", "80", "-f", "1", "-l", "1", "-singlefile", "-png", str(OUT / f"{k}.pdf"), str(tmp / k)], check=True)
        Image.open(tmp / f"{k}.png").convert("RGB").save(OUT / f"{k}.webp", quality=82, method=6)
if __name__ == "__main__":
    main()
