"""Лента с повтарящ се етикет Citronista за гърло на бутилка – режеш колкото ти трябва.
Модул: ½ резен | лого + вид | ½ резен. Между два модула резенчетата образуват цял резен –
режеш през средата му (малките черти горе и долу), така всеки етикет завършва с половин резен.
Височина 15 mm, модул 57 mm. Можеш да режеш и на друго място – фонът е непрекъснат.

home_sheet:  A4 хоризонтално, 11 ленти x 5 модула, по една страница за всеки вид/език.
print_shop:  една лента 5 модула (285 x 15 mm) + 2 mm bleed на страница.
"""
import os
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
A = lambda n: os.path.join(HERE, "assets", n)
pdfmetrics.registerFont(TTFont("Italic", "/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf"))

H = 15 * mm          # височина на лентата
M = 57 * mm          # дължина на един модул (един етикет)
N = 5                # модула в една лента
LOGO_W = 36 * mm
INK = HexColor("#1E1E1C")
BLEED = 2 * mm

THEMES = {}
for k, color in (("lemon", "#FFDF5A"), ("lime", "#C2EF03")):
    img = Image.open(A(f"{k}.png"))
    if k == "lime":                     # да е като лимона: дъгата надясно
        img = ImageOps.mirror(img)
    logo = Image.open(A(f"logo_on_{k}.png"))
    THEMES[k] = dict(
        color=HexColor(color),
        arc_right=ImageReader(img),                 # дясна половина на резен
        arc_left=ImageReader(ImageOps.mirror(img)), # лява половина на резен
        ratio=img.width / img.height,
        logo=ImageReader(logo), logo_ratio=logo.width / logo.height,
    )

def strip(c, x, y, kind, word, n=N, b=0):
    """Лента от n модула; x, y = долен ляв ъгъл на линията на рязане; b = bleed."""
    t = THEMES[kind]
    L = n * M
    c.saveState()
    p = c.beginPath(); p.rect(x - b, y - b, L + 2 * b, H + 2 * b); c.clipPath(p, stroke=0, fill=0)
    c.setFillColor(t["color"]); c.rect(x - b, y - b, L + 2 * b, H + 2 * b, stroke=0, fill=1)
    eh = H + 2 * b; ew = eh * t["ratio"]
    # резенчета на всяка граница между модули (вкл. двата края – там половината е в bleed-а)
    for i in range(n + 1):
        cx = x + i * M
        c.drawImage(t["arc_left"], cx - ew, y - b, ew, eh, mask="auto")
        c.drawImage(t["arc_right"], cx, y - b, ew, eh, mask="auto")
    for i in range(n):
        mx = x + i * M + M / 2
        lh = LOGO_W / t["logo_ratio"]
        c.drawImage(t["logo"], mx - LOGO_W / 2, y + 5.6 * mm, LOGO_W, lh, mask="auto")
        c.setFillColor(INK); c.setFont("Italic", 9)
        c.drawCentredString(mx, y + 2.3 * mm, word)
    # маркери за рязане през средата на резена (вътрешните граници)
    c.setStrokeColor(INK); c.setLineWidth(0.5)
    for i in range(1, n):
        cx = x + i * M
        c.line(cx, y, cx, y + 1.2 * mm)
        c.line(cx, y + H - 1.2 * mm, cx, y + H)
    c.restoreState()

WORDS = [("lemon", "lemon", "EN"), ("lime", "lime", "EN"), ("lemon", "лимон", "BG"), ("lime", "лайм", "BG")]

# --- Лист за домашен печат ---
ROWS, GY = 11, 3 * mm
pw, ph = landscape(A4)
c = canvas.Canvas(os.path.join(HERE, "citronista_neck_strips_A4.pdf"), pagesize=(pw, ph))
c.setTitle("Citronista neck label strips – cut to length")
for kind, word, _ in WORDS:
    mx = (pw - N * M) / 2
    my = (ph - (ROWS * H + (ROWS - 1) * GY)) / 2
    for r in range(ROWS):
        strip(c, mx, ph - my - (r + 1) * H - r * GY, kind, word)
    c.showPage()
c.save()

# --- Файлове за печатница (с bleed) ---
os.makedirs(os.path.join(HERE, "print_shop"), exist_ok=True)
for kind, word, lang in WORDS:
    L = N * M
    pw2, ph2 = L + 2 * BLEED, H + 2 * BLEED
    c = canvas.Canvas(os.path.join(HERE, "print_shop", f"citronista_strip_{kind}_{lang}_{int(L/mm)}x15_bleed2mm.pdf"),
                      pagesize=(pw2, ph2))
    c.setTitle(f"Citronista {word} neck label strip, bleed 2 mm")
    c.setBleedBox((0, 0, pw2, ph2)); c.setTrimBox((BLEED, BLEED, BLEED + L, BLEED + H))
    strip(c, BLEED, BLEED, kind, word, b=BLEED)
    c.showPage(); c.save()

# =====================================================================
# Двупосочна лента („като игрална карта“): горният ред е изправен, долният –
# завъртян на 180°. В спийдрейла се чете горният ред, а когато барманът обърне
# бутилката с гърлото надолу, за да налее – долният ред се чете от клиента.
# =====================================================================
R_LOGO_W = 27 * mm
R_WORD_PT = 8
BASE = 0.18   # базова линия на буквите в логото (част от височината му, отдолу)

def rev_row(c, cx, cy, t, word):
    """Един ред: лого + вид, центриран в (cx, cy). Рисува се в текущата система (може да е завъртяна)."""
    lh = R_LOGO_W / t["logo_ratio"]
    ww = pdfmetrics.stringWidth(word, "Italic", R_WORD_PT)
    gap = 1.8 * mm
    gw = R_LOGO_W + gap + ww
    x0 = cx - gw / 2; y0 = cy - lh / 2
    c.drawImage(t["logo"], x0, y0, R_LOGO_W, lh, mask="auto")
    c.setFillColor(INK); c.setFont("Italic", R_WORD_PT)
    c.drawString(x0 + R_LOGO_W + gap, y0 + BASE * lh, word)

def strip_rev(c, x, y, kind, word, n=N, b=0):
    t = THEMES[kind]
    L = n * M
    c.saveState()
    p = c.beginPath(); p.rect(x - b, y - b, L + 2 * b, H + 2 * b); c.clipPath(p, stroke=0, fill=0)
    c.setFillColor(t["color"]); c.rect(x - b, y - b, L + 2 * b, H + 2 * b, stroke=0, fill=1)
    eh = H + 2 * b; ew = eh * t["ratio"]
    for i in range(n + 1):   # резенът е кръгъл – изглежда еднакво и обърнат
        cx = x + i * M
        c.drawImage(t["arc_left"], cx - ew, y - b, ew, eh, mask="auto")
        c.drawImage(t["arc_right"], cx, y - b, ew, eh, mask="auto")
    off = 3.75 * mm          # центровете на двата реда са на H/2 ± (H/2 - off)
    for i in range(n):
        mx = x + i * M + M / 2
        rev_row(c, mx, y + H - off, t, word)                  # изправен ред
        c.saveState(); c.translate(mx, y + off); c.rotate(180)
        rev_row(c, 0, 0, t, word)                             # обърнат ред
        c.restoreState()
    c.setStrokeColor(INK); c.setLineWidth(0.5)
    for i in range(1, n):
        cx = x + i * M
        c.line(cx, y, cx, y + 1.2 * mm); c.line(cx, y + H - 1.2 * mm, cx, y + H)
    c.restoreState()

pw, ph = landscape(A4)
c = canvas.Canvas(os.path.join(HERE, "citronista_neck_strips_reversible_A4.pdf"), pagesize=(pw, ph))
c.setTitle("Citronista neck label strips – reversible (reads upright and when pouring)")
for kind, word, _ in WORDS:
    mx = (pw - N * M) / 2
    my = (ph - (ROWS * H + (ROWS - 1) * GY)) / 2
    for r in range(ROWS):
        strip_rev(c, mx, ph - my - (r + 1) * H - r * GY, kind, word)
    c.showPage()
c.save()

for kind, word, lang in WORDS:
    L = N * M
    pw2, ph2 = L + 2 * BLEED, H + 2 * BLEED
    c = canvas.Canvas(os.path.join(HERE, "print_shop",
                      f"citronista_strip_reversible_{kind}_{lang}_{int(L/mm)}x15_bleed2mm.pdf"), pagesize=(pw2, ph2))
    c.setTitle(f"Citronista {word} reversible neck label strip, bleed 2 mm")
    c.setBleedBox((0, 0, pw2, ph2)); c.setTrimBox((BLEED, BLEED, BLEED + L, BLEED + H))
    strip_rev(c, BLEED, BLEED, kind, word, b=BLEED)
    c.showPage(); c.save()
