"""Opashko logo (2026-12): symbol (cat + dog peeking out of an open box, tails up) + 'опашко' wordmark.

Text is converted to outlines, so no font is needed at print time.
KO (#FFFFFE) marks knockout areas = NO INK (bare kraft / paper). The printer must not print it.
"""
import textpath as tp
from tails import symbol2, BASE

TEAL = '#1D5C63'; CORAL = '#F4895F'; CREAM = '#FFF7EC'; KO = '#FFFFFE'
APRICOT = CORAL  # old name, used by box.py

WORD_SIZE = 150
WORD_X = 232
WORD_BASE = 168
_word_w = tp.width('опашко', 'nunito900', WORD_SIZE)
BBOX = (-8, 0, WORD_X + _word_w + 6, 182)   # x0, y0, x1, y1 in logo units
HALF_H = (BBOX[3] - BBOX[1]) / (BBOX[2] - BBOX[0]) / 2  # half height per unit of width

def palette(mode, ink=TEAL, bg=KO):
    if mode == 'color':     # full colour (screen, labels, cards)
        return dict(BASE, bg=bg, muzzle=bg)
    if mode == 'kraft2':    # 2 inks on kraft: teal + coral; bare kraft for gaps
        return dict(bg=bg, box=TEAL, flap=TEAL, cat=CORAL, dog=CORAL, ear=TEAL, face=TEAL,
                    muzzle=bg, dnose=TEAL, cm=TEAL, dm=TEAL, tape=CORAL)
    # mono: one ink, gaps are bare material
    return dict(bg=bg, box=ink, flap=ink, cat=ink, dog=ink, ear=ink, face=bg,
                muzzle=bg, dnose=ink, cm=bg, dm=ink, tape=ink)

def group(mode='color', ink=TEAL, bg=KO, word=True):
    c = palette(mode, ink, bg)
    o = symbol2(c)
    if word:
        d, _ = tp.path('опашко', 'nunito900', WORD_SIZE, WORD_X, WORD_BASE)
        o += f'<path d="{d}" fill="{ink if mode == "mono" else TEAL}"/>'
    return o

def place(x, y, width, mode='color', ink=TEAL, bg=KO):
    """Place the logo so its bbox starts at (x,y) and is `width` wide. Returns (svg, height)."""
    x0, y0, x1, y1 = BBOX
    s = width / (x1 - x0)
    g = f'<g transform="translate({x - x0*s:.3f} {y - y0*s:.3f}) scale({s:.5f})">{group(mode, ink, bg)}</g>'
    return g, (y1 - y0) * s

def standalone(mode='color', ink=TEAL, bg=KO, pad=12, background=None, word=True):
    x0, y0, x1, y1 = BBOX if word else (-8, 0, 212, 182)
    vb = f'{x0-pad} {y0-pad} {x1-x0+2*pad} {y1-y0+2*pad}'
    rect = f'<rect x="{x0-pad}" y="{y0-pad}" width="{x1-x0+2*pad}" height="{y1-y0+2*pad}" fill="{background}"/>' if background else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{rect}{group(mode, ink, bg, word)}</svg>'


# --- stacked lockup: symbol on top, wordmark below, same visual width ---
# visual bounds of symbol2 (strokes included) in logo units, measured in the browser
SYM_X0, SYM_X1, SYM_Y0, SYM_Y1 = 0.5, 208.6, 2.5, 172.0
_W100 = (3.8, 384.8, 50.3)  # wordmark at size 100: left bearing, ink width, height above baseline


def stacked(cx, top, sym_w, mode='kraft2', ink=TEAL, bg=KO, gap=0.075):
    """Symbol `sym_w` wide centred on cx, its top at `top`; 'опашко' under it, exactly as wide.
    Returns (svg, height) in the caller's units (mm)."""
    sw = SYM_X1 - SYM_X0
    s = sym_w / sw
    size = 100 * sw / _W100[1]
    wx = SYM_X0 - _W100[0] * size / 100
    base = SYM_Y1 + gap * sw + _W100[2] * size / 100
    d, _ = tp.path('опашко', 'nunito900', size, wx, base)
    c = palette(mode, ink, bg)
    word_fill = ink if mode == 'mono' else TEAL
    g = (f'<g transform="translate({cx - (SYM_X0 + sw / 2) * s:.3f} {top - SYM_Y0 * s:.3f}) scale({s:.5f})">'
         f'{symbol2(c)}<path d="{d}" fill="{word_fill}"/></g>')
    return g, (base - SYM_Y0) * s


STACK_H = (SYM_Y1 + 0.075 * (SYM_X1 - SYM_X0) + _W100[2] * (100 * (SYM_X1 - SYM_X0) / _W100[1]) / 100 - SYM_Y0) / (SYM_X1 - SYM_X0)
