"""Generate outlined SVG artwork and 3072px masks. Requires fontTools and resvg-py."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import resvg_py

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"assets"/"labels"
OUT.mkdir(parents=True,exist_ok=True)
FONT=Path(r"C:\Windows\Fonts\GARA.TTF")
ITALIC=Path(r"C:\Windows\Fonts\GARAIT.TTF")
W,H=860,900

def lettering(text, font, cx, baseline, cap_height, tracking):
    f=TTFont(font); gs=f.getGlyphSet(); cmap=f.getBestCmap()
    cap=f["OS/2"].sCapHeight if hasattr(f["OS/2"],"sCapHeight") else 0
    if not cap:
        from fontTools.pens.boundsPen import BoundsPen
        bp=BoundsPen(gs); gs[cmap[ord("H")]].draw(bp); cap=bp.bounds[3]
    scale=cap_height/cap
    names=[cmap[ord(c)] for c in text]
    widths=[gs[n].width*scale for n in names]
    x=cx-(sum(widths)+tracking*(len(names)-1))/2
    paths=[]
    for n,advance in zip(names,widths):
        pen=SVGPathPen(gs)
        gs[n].draw(TransformPen(pen,(scale,0,0,-scale,x,baseline)))
        d=pen.getCommands()
        if d: paths.append(f'<path d="{d}"/>')
        x+=advance+tracking
    f.close()
    return "".join(paths)

def stroke(d,w=1.2):
    return f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'

# Original line engraving, drawn in a 360 × 340 coordinate system.
outline="M 111,85 C 107,70 108,49 119,24 C 124,41 134,57 143,64 C 148,45 161,28 173,19 C 171,41 174,54 184,68 C 203,76 221,94 230,118 C 248,159 252,204 277,248 C 286,269 304,289 322,304 C 272,315 205,319 130,310 C 142,292 160,272 166,245 C 173,215 165,188 151,168 C 134,170 119,183 104,195 C 91,205 79,208 65,203 L 39,194 C 27,190 24,181 29,170 C 34,157 49,148 61,136 L 92,100 C 99,92 104,88 111,85 Z"
cheek="M 142,104 C 168,99 188,116 190,143 C 194,166 181,184 164,191 C 176,217 185,247 166,278 L 143,305 L 296,305 C 265,270 240,224 231,180 C 223,140 210,103 179,82 Z"
muzzle="M 30,170 C 43,153 65,145 77,131 C 72,159 92,174 119,183 C 102,207 81,214 58,202 L 31,191 Z"
defs=f'<defs><clipPath id="horse"><path d="{outline}"/></clipPath><clipPath id="cheek"><path d="{cheek}"/></clipPath><clipPath id="muzzle"><path d="{muzzle}"/></clipPath></defs>'
horse=[stroke(outline,2.1)]
for d,w in [
 ("M 116,79 Q 113,58 120,35 Q 126,58 137,69",1.35),
 ("M 149,67 Q 154,42 168,28 Q 162,52 173,70",1.3),
 ("M 115,87 Q 130,72 145,74 Q 155,68 169,72",1.7),
 ("M 102,104 Q 111,90 127,92 Q 137,93 144,100",1.3),
 ("M 96,112 Q 110,101 123,104 Q 131,106 137,111 Q 121,121 108,118 Q 101,116 96,112 Z",1.55),
 ("M 109,110 Q 116,104 123,109 Q 119,115 111,115 Z",1.15),
 ("M 98,120 Q 88,133 76,140 Q 64,146 57,153",1.15),
 ("M 43,164 Q 53,157 62,162 Q 70,167 62,175 Q 53,180 44,176 Q 39,172 43,164 Z",1.65),
 ("M 45,171 Q 53,163 61,167 Q 59,173 49,174",1.1),
 ("M 30,183 Q 45,188 59,188 Q 75,187 84,192",1.45),
 ("M 38,194 Q 58,195 70,200 Q 88,203 100,194",1.15),
 ("M 82,184 Q 98,174 112,157 Q 124,142 139,140",1.25),
 ("M 136,119 Q 154,109 167,121 Q 182,136 178,151 Q 175,166 157,173",1.45),
 ("M 147,128 Q 167,126 172,145 Q 174,159 158,166",1.1),
 ("M 151,168 Q 155,150 144,143",1.2),
 ("M 166,192 Q 180,208 180,229 Q 181,254 166,273",1.5),
 ("M 175,190 Q 193,208 195,235 Q 198,261 180,286",1.2),
 ("M 135,306 Q 175,285 197,261",1.3),
 ("M 150,308 Q 194,285 212,256",1.1),
 ("M 183,71 Q 206,89 215,119 Q 224,150 230,186 Q 241,252 294,301",1.5),
 ("M 190,77 Q 212,87 230,105 Q 247,128 252,156 Q 258,185 271,209 Q 286,238 309,250 Q 294,248 279,238",1.4),
 ("M 207,91 Q 233,98 245,121 Q 258,144 265,174 Q 272,205 292,223 Q 280,220 271,213",1.3),
 ("M 227,112 Q 247,123 255,148 Q 266,179 279,195",1.15),
 ("M 233,143 Q 243,177 251,210 Q 263,253 298,285",1.15),
 ("M 239,164 Q 248,197 260,226 Q 275,265 310,292",1.05),
]: horse.append(stroke(d,w))
horse.append('<circle cx="116" cy="110" r="2.1" fill="currentColor"/>')
horse.append('<g clip-path="url(#horse)">')
# Curved burin strokes follow the planes of the neck and face.
for i in range(49):
    y=109+i*4.1
    x=181+0.19*(y-109)
    horse.append(stroke(f'M {x:.2f},{y:.2f} q 13,10 20,26',0.78))
horse.append('<g clip-path="url(#cheek)">')
for i in range(55):
    y=102+i*4.1
    horse.append(stroke(f'M 139,{y:.2f} q 34,-5 69,27',0.78))
for i in range(24):
    y=148+i*6
    horse.append(stroke(f'M 169,{y} q 23,-5 45,-21',0.63))
horse.append('</g><g clip-path="url(#muzzle)">')
for i in range(24):
    y=149+i*2.7
    horse.append(stroke(f'M 28,{y:.2f} q 26,13 53,15',0.75))
horse.append('</g>')
horse.append('<g clip-path="url(#horse)">')
horse.append('<g clip-path="url(#cheek)">')
for i in range(19):
    y=117+i*2.0
    horse.append(stroke(f'M 144,{y:.1f} q 15,-1 24,10',0.66))
horse.append('</g>')
for i in range(15):
    x=77+i*2.0; y=146-i*1.8
    horse.append(stroke(f'M {x:.1f},{y:.1f} q 5,-2 9,-8',0.65))
horse.append('</g>')
for i in range(13):
    x=91+i*2.6
    horse.append(stroke(f'M {x:.2f},94 q -3,4 -8,9',0.65))
horse.append('<g clip-path="url(#horse)">')
for i in range(24):
    x=68+i*2.8
    y=132-(x-68)*.42
    horse.append(stroke(f'M {x:.2f},{y:.2f} q -2,7 -9,15',0.62))
for i in range(14):
    x=112+i*2.2
    y=162-(x-112)*.35
    horse.append(stroke(f'M {x:.2f},{y:.2f} q 4,4 10,6',0.65))
horse.append('</g>')
horse.append('</g>')
for i in range(22):
    x=193+i*2.25
    y=82+i*2.9
    horse.append(stroke(f'M {x:.2f},{y:.2f} q 18,8 25,31 q 6,22 17,32',0.85))
horse_svg='<g transform="translate(230 57) scale(1.10)">'+"".join(horse)+'</g>'

ornaments=[]
ornaments.append('<rect x="22" y="22" width="816" height="856" rx="3" fill="none" stroke="currentColor" stroke-width="1.3"/>')
for x,y,sx,sy in [(34,34,1,1),(826,34,-1,1),(34,866,1,-1),(826,866,-1,-1)]:
    ornaments.append(f'<g transform="translate({x} {y}) scale({sx} {sy})">'+stroke("M 0,32 L 0,0 L 32,0 M 5,24 Q 5,5 24,5",1.1)+'</g>')
ornaments.append(stroke("M 264,611 H 405 M 455,611 H 596 M 421,611 l 9,-5 9,5 -9,5 Z",1.2))
ornaments.append(stroke("M 310,768 H 402 M 458,768 H 550 M 424,768 l 6,-4 6,4 -6,4 Z",1.1))
foil=horse_svg+"".join(ornaments)+lettering("CAVALLO",FONT,430,530,88,8)
ink=lettering("RESERVA ESPECIAL",FONT,430,584,27,5)
ink+=lettering("Cabernet Sauvignon",ITALIC,430,685,41,1.5)
ink+=lettering("Safra 2022",FONT,430,739,26,2)
ink+=lettering("750 ml",FONT,430,829,23,2)

def svg(body,color,background=None):
    bg=f'<rect width="{W}" height="{H}" fill="{background}"/>' if background else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{defs}{bg}<g color="{color}" fill="{color}">{body}</g></svg>'
def write(name,source,png=True):
    (OUT/(name+".svg")).write_text(source,encoding="utf-8")
    if png:
        (OUT/(name+".png")).write_bytes(resvg_py.svg_to_bytes(svg_string=source,width=3072,height=3215))

# Masks are linear data, with white marking the affected regions.
write("Cavallo_Artwork",svg(foil,"#a8803b","#f2ead8").replace('</svg>',f'<g color="#322a23" fill="#322a23">{ink}</g></svg>'))
write("Cavallo_FoilMask",svg(foil,"white","black"))
emboss_defs='<filter id="soft"><feGaussianBlur stdDeviation="0.38"/></filter>'
emboss=svg('<g filter="url(#soft)">'+foil+'</g>',"white","black")
emboss=emboss.replace('</defs>',emboss_defs+'</defs>')
write("Cavallo_EmbossMask",emboss)
write("Cavallo_InkMask",svg(ink,"white","black"))
