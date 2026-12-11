"""Citronista – непрекъсната лента за гърло на бутилка: режеш КЪДЕТО И ДА Е.
Логото се повтаря през P = 35 mm. Всяко парче с дължина >= P + LOGO_W = 57 mm
съдържа поне едно цяло изправено и едно цяло обърнато лого (6 cm, 10 cm, ... – все работи).
Горният ред е изправен, долният – завъртян на 180° и изместен с P/2 (като тухли),
така се чете и в спийдрейла, и когато барманът обърне бутилката да налее.
"""
import os
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
A = lambda n: os.path.join(HERE, "assets", n)
pdfmetrics.registerFont(TTFont("Italic", "/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf"))

H = 15 * mm
LOGO_W = 22 * mm
GAP = 2 * mm
P = 35 * mm              # период на повторение
WORD_PT = 7.5
BASE = 0.18              # базова линия на буквите в логото (част от височината, отдолу)
OFF = 3.75 * mm          # център на реда от ръба
INK = HexColor("#1E1E1C")
BLEED = 2 * mm
MIN_CUT = P + LOGO_W     # 57 mm

THEMES = {}
for k, color in (("lemon", "#FFDF5A"), ("lime", "#C2EF03")):
    logo = Image.open(A(f"logo_on_{k}.png"))
    THEMES[k] = dict(color=HexColor(color), logo=ImageReader(logo), ratio=logo.width / logo.height)

def unit(c, x0, cy, t, word):
    """Лого + вид, левият край на логото в x0, центрирано вертикално в cy."""
    lh = LOGO_W / t["ratio"]
    y0 = cy - lh / 2
    c.drawImage(t["logo"], x0, y0, LOGO_W, lh, mask="auto")
    c.setFillColor(INK); c.setFont("Italic", WORD_PT)
    c.drawString(x0 + LOGO_W + GAP, y0 + BASE * lh, word)

def tape(c, x, y, L, kind, word, b=0):
    t = THEMES[kind]
    c.saveState()
    p = c.beginPath(); p.rect(x - b, y - b, L + 2 * b, H + 2 * b); c.clipPath(p, stroke=0, fill=0)
    c.setFillColor(t["color"]); c.rect(x - b, y - b, L + 2 * b, H + 2 * b, stroke=0, fill=1)
    n = int(L / P) + 3
    for i in range(-1, n):
        unit(c, x + i * P, y + H - OFF, t, word)                       # изправен ред
        lc = x + i * P + P / 2 + LOGO_W / 2   # център на обърнатото лого – изместено с P/2
        c.saveState(); c.translate(lc, y + OFF); c.rotate(180)
        unit(c, -LOGO_W / 2, 0, t, word)
        c.restoreState()
    c.restoreState()

WORDS = [("lemon", "lemon", "EN"), ("lime", "lime", "EN"), ("lemon", "лимон", "BG"), ("lime", "лайм", "BG")]

if __name__ == "__main__":
    # проверка: думата се събира в периода
    for _, w, _ in WORDS:
        assert LOGO_W + GAP + pdfmetrics.stringWidth(w, "Italic", WORD_PT) + GAP <= P, w

    # --- A4 за домашен печат: 11 ленти x 285 mm на страница ---
    ROWS, GY, L = 11, 3 * mm, 285 * mm
    pw, ph = landscape(A4)
    c = canvas.Canvas(os.path.join(HERE, "citronista_neck_tape_A4.pdf"), pagesize=(pw, ph))
    c.setTitle("Citronista neck tape – cut anywhere (min 57 mm)")
    for kind, word, _ in WORDS:
        mx = (pw - L) / 2
        my = (ph - (ROWS * H + (ROWS - 1) * GY)) / 2
        for r in range(ROWS):
            tape(c, mx, ph - my - (r + 1) * H - r * GY, L, kind, word)
        c.showPage()
    c.save()

    # --- Печатница: дълга лента с bleed + една плочка (1 период) за ролков печат ---
    os.makedirs(os.path.join(HERE, "print_shop"), exist_ok=True)
    for kind, word, lang in WORDS:
        for name, L in ((f"citronista_tape_{kind}_{lang}_285x15_bleed2mm.pdf", 285 * mm),
                        (f"citronista_tape_{kind}_{lang}_repeat-tile_35x15_bleed2mm.pdf", P)):
            pw2, ph2 = L + 2 * BLEED, H + 2 * BLEED
            c = canvas.Canvas(os.path.join(HERE, "print_shop", name), pagesize=(pw2, ph2))
            c.setTitle(f"Citronista {word} neck tape, bleed 2 mm")
            c.setBleedBox((0, 0, pw2, ph2)); c.setTrimBox((BLEED, BLEED, BLEED + L, BLEED + H))
            tape(c, BLEED, BLEED, L, kind, word, b=BLEED)
            c.showPage(); c.save()
