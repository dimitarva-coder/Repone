"""Етикети за гърло на бутилка (спийдрейл): Citronista лимон / лайм.
Размер на етикет: 65 x 15 mm. Лист A4, 3 колони x 15 реда = 45 етикета на страница.
Стр. 1: английски (lemon / lime), стр. 2: български (лимон / лайм).
Логото и полутоновите резенчета са изрязани от Citronista_Logo_page.pdf (папка assets/).
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
A = lambda n: os.path.join(HERE, "assets", n)
pdfmetrics.registerFont(TTFont("Italic", "/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf"))

W, H = 65 * mm, 15 * mm
COLS, ROWS = 3, 15
GX, GY = 2 * mm, 3 * mm   # отстояние между етикетите (за рязане)
INK = HexColor("#1E1E1C")  # цвят на текста в логото

LOGO = Image.open(A("logo.png"))
THEMES = {
    "lemon": dict(color="#FFDF5A", img=Image.open(A("lemon.png"))),  # дъгата гледа надясно
    "lime":  dict(color="#C2EF03", img=Image.open(A("lime.png"))),   # дъгата гледа наляво
}
for k, t in THEMES.items():
    img = t["img"]
    # left = резенче за лявия край (дъгата навътре, т.е. надясно), right = огледално
    if k == "lemon":
        t["left"], t["right"] = img, ImageOps.mirror(img)
    else:
        t["left"], t["right"] = ImageOps.mirror(img), img
    t["left"], t["right"] = ImageReader(t["left"]), ImageReader(t["right"])
    t["ratio"] = img.width / img.height
LOGO_R = ImageReader(LOGO)
LOGO_RATIO = LOGO.width / LOGO.height

def label(c, x, y, kind, word):
    t = THEMES[kind]
    col = HexColor(t["color"])
    c.saveState()
    p = c.beginPath(); p.rect(x, y, W, H); c.clipPath(p, stroke=0, fill=0)
    c.setFillColor(white); c.rect(x, y, W, H, stroke=0, fill=1)
    # полутонови половинки резен в двата края
    ew = H * t["ratio"]
    c.drawImage(t["left"], x, y, ew, H, mask="auto")
    c.drawImage(t["right"], x + W - ew, y, ew, H, mask="auto")
    # цветни ивици горе и долу – цветът се вижда отдалеч
    c.setFillColor(col)
    c.rect(x, y, W, 1.3 * mm, stroke=0, fill=1)
    c.rect(x, y + H - 1.3 * mm, W, 1.3 * mm, stroke=0, fill=1)
    # лого – основният елемент
    lw = 37 * mm; lh = lw / LOGO_RATIO
    c.drawImage(LOGO_R, x + (W - lw) / 2, y + 5.3 * mm, lw, lh, mask="auto")
    # вид – курсив, като в слогана на марката
    c.setFillColor(INK); c.setFont("Italic", 9)
    c.drawCentredString(x + W / 2, y + 2.5 * mm, word)
    c.restoreState()

def page(c, words):
    pw, ph = A4
    mx = (pw - (COLS * W + (COLS - 1) * GX)) / 2
    my = (ph - (ROWS * H + (ROWS - 1) * GY)) / 2
    for r in range(ROWS):
        kind = "lemon" if r < 8 else "lime"   # 8 реда лимон, 7 реда лайм
        for col in range(COLS):
            x = mx + col * (W + GX)
            y = ph - my - (r + 1) * H - r * GY
            label(c, x, y, kind, words[kind])
    c.showPage()

c = canvas.Canvas(os.path.join(HERE, "lemon_lime_neck_labels.pdf"), pagesize=A4)
c.setTitle("Citronista lemon / lime neck labels 65x15 mm")
page(c, {"lemon": "lemon", "lime": "lime"})
page(c, {"lemon": "лимон", "lime": "лайм"})
c.save()
