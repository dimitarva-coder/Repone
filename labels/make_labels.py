"""Етикети за гърло на бутилка (спийдрейл): Лимон / Лайм.
Размер на етикет: 65 x 15 mm. Лист A4, 3 колони x 15 реда = 45 етикета на страница.
Стр. 1: английски (LEMON / LIME), стр. 2: български (ЛИМОН / ЛАЙМ).
"""
import math
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

pdfmetrics.registerFont(TTFont("Bold", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))

W, H = 65 * mm, 15 * mm
COLS, ROWS = 3, 15
GX, GY = 2 * mm, 3 * mm  # отстояние между етикетите (за рязане)
BRAND = "CITRONISTA"

THEMES = {
    "lemon": dict(bg="#FFD60A", text="#3B2F00", stripe="#FFFFFF",
                  rind="#F2B705", pith="#FFF6C8", flesh="#FFE14D", seg="#FFF6C8"),
    "lime":  dict(bg="#2E7D32", text="#FFFFFF", stripe="#C6F36B",
                  rind="#1B5E20", pith="#E8F8C8", flesh="#8BC34A", seg="#E8F8C8"),
}

def slice_icon(c, cx, cy, r, t):
    c.setStrokeColor(white); c.setLineWidth(0.6)
    c.setFillColor(HexColor(t["rind"])); c.circle(cx, cy, r, stroke=1, fill=1)
    c.setFillColor(HexColor(t["pith"])); c.circle(cx, cy, r * 0.86, stroke=0, fill=1)
    c.setFillColor(HexColor(t["flesh"])); c.circle(cx, cy, r * 0.78, stroke=0, fill=1)
    c.setStrokeColor(HexColor(t["seg"])); c.setLineWidth(0.9)
    for i in range(8):
        a = i * math.pi / 4
        c.line(cx, cy, cx + r * 0.78 * math.cos(a), cy + r * 0.78 * math.sin(a))
    c.setFillColor(HexColor(t["seg"])); c.circle(cx, cy, r * 0.12, stroke=0, fill=1)

def label(c, x, y, kind, word):
    t = THEMES[kind]
    c.setFillColor(HexColor(t["bg"])); c.rect(x, y, W, H, stroke=0, fill=1)
    # тънки ивици горе и долу
    c.setFillColor(HexColor(t["stripe"]))
    c.rect(x, y + 1.2 * mm, W, 0.5 * mm, stroke=0, fill=1)
    c.rect(x, y + H - 1.7 * mm, W, 0.5 * mm, stroke=0, fill=1)
    r = 4.2 * mm
    slice_icon(c, x + 2.5 * mm + r, y + H / 2, r, t)
    slice_icon(c, x + W - 2.5 * mm - r, y + H / 2, r, t)
    avail = W - 2 * (2.5 * mm + 2 * r) - 3 * mm
    cx = x + W / 2
    c.setFillColor(HexColor(t["text"]))
    # марка – основният, най-голям надпис
    size = 20
    while pdfmetrics.stringWidth(BRAND, "Bold", size) > avail:
        size -= 0.25
    c.setFont("Bold", size)
    c.drawCentredString(cx, y + 6.0 * mm, BRAND)
    # вид – по-малък, разреден надпис отдолу
    psize, cs = 7, 1.6
    pw = pdfmetrics.stringWidth(word, "Bold", psize) + cs * (len(word) - 1)
    c.saveState()
    to = c.beginText(cx - pw / 2, y + 2.6 * mm)
    to.setFont("Bold", psize); to.setCharSpace(cs); to.textOut(word)
    c.drawText(to)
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

c = canvas.Canvas("/home/user/Repone/labels/lemon_lime_neck_labels.pdf", pagesize=A4)
c.setTitle("Lemon / Lime neck labels 65x15 mm")
page(c, {"lemon": "LEMON", "lime": "LIME"})
page(c, {"lemon": "ЛИМОН", "lime": "ЛАЙМ"})
c.save()
