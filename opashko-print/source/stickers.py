"""Interim stickers (лепенки) + rubber stamps for plain kraft mailer boxes, until the die-cut boxes are ready.

All units are mm. Each sticker has:
  - ПЕЧАТ_ARTWORK: full-colour print (digital, on white or kraft sticker paper)
  - КОНТУР_CUT: red outline = sticker cut contour (die/plotter), NOT printed
Dashed lines inside the artwork ARE printed: they show the customer where to cut the box.
"""
import math
import logo, geom
from box import T, TW, fit, paw_art, TEAL

CORAL = '#F4895F'; CREAM = '#FFF7EC'; BUTTER = '#FFD166'; INK = TEAL
CUT = '#E4002B'


def rrect(x, y, w, h, r):
    return f'M{x+r},{y} H{x+w-r} A{r},{r} 0 0 1 {x+w},{y+r} V{y+h-r} A{r},{r} 0 0 1 {x+w-r},{y+h} H{x+r} A{r},{r} 0 0 1 {x},{y+h-r} V{y+r} A{r},{r} 0 0 1 {x+r},{y} Z'


def circle(cx, cy, r):
    return f'M{cx-r},{cy} A{r},{r} 0 1 0 {cx+r},{cy} A{r},{r} 0 1 0 {cx-r},{cy} Z'


def dashed(d, w=0.9, color=INK, dash='3.2 2.2'):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-dasharray="{dash}" stroke-linecap="round"/>'


def scissors(x, y, s=1.0, color=INK, rot=0):
    """Small scissors icon centred at (x, y), ~10*s mm long, blades pointing right."""
    g = (f'<circle cx="-3.2" cy="-1.9" r="1.5" fill="none" stroke="{color}" stroke-width="0.7"/>'
         f'<circle cx="-3.2" cy="1.9" r="1.5" fill="none" stroke="{color}" stroke-width="0.7"/>'
         f'<path d="M-2,-1.2 L5,1.6 M-2,1.2 L5,-1.6" stroke="{color}" stroke-width="0.8" stroke-linecap="round"/>')
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{g}</g>'


def arch(x, y, w, h, closed=True):
    r = w / 2
    return f'M{x},{y+h} V{y+r} A{r},{r} 0 0 1 {x+w},{y+r} V{y+h}' + (' Z' if closed else '')


def write_line(x1, x2, y, color=INK):
    return f'<path d="M{x1},{y} H{x2}" stroke="{color}" stroke-width="0.4"/>'


def bone(cx, cy, L, r, color, rot=0):
    """Little bone shape (decoration)."""
    a = L / 2 - r
    d = (f'M{-a},{-r*0.55} H{a} A{r},{r} 0 1 1 {a+r*0.6},{0} A{r},{r} 0 1 1 {a},{r*0.55} H{-a} '
         f'A{r},{r} 0 1 1 {-a-r*0.6},{0} A{r},{r} 0 1 1 {-a},{-r*0.55} Z')
    return f'<path transform="translate({cx} {cy}) rotate({rot})" d="{d}" fill="{color}"/>'


# ---------------------------------------------------------------- stickers

def lid_main():
    """Main sticker on the lid: logo, stamp field, name + size to fill in by hand."""
    w, h = 140, 90
    o = [f'<path d="{rrect(0, 0, w, h, 7)}" fill="{CREAM}"/>']
    g, lh = logo.place(8, 7, 84, 'color', bg=CREAM)
    o.append(g)
    # stamp field
    cx, cy, r = 116, 25, 16
    o.append(dashed(circle(cx, cy, r), 0.7, CORAL, '1.6 1.6'))
    o.append(T('печат', 5.2, cx, cy + 1.8, 'middle', 'nunito700', CORAL))
    o.append(T('куче / котка', 3.4, cx, cy + r + 5, 'middle', 'nunito700', INK))
    # name line
    o.append(T('За:', 9, 8, 62, 'start', 'nunito900', INK))
    o.append(write_line(24, 132, 63))
    o.append(T('име на любимеца', 3.2, 24, 67.5, 'start', 'nunito700', INK))
    # size tick boxes
    o.append(T('Размер:', 6.4, 8, 80.5, 'start', 'nunito900', INK))
    x = 37
    for s in ('S', 'M', 'L'):
        o.append(f'<rect x="{x}" y="75.5" width="6" height="6" rx="1" fill="none" stroke="{INK}" stroke-width="0.6"/>')
        o.append(T(s, 6.4, x + 8, 81, 'start', 'nunito900', INK))
        x += 18
    o.append(T('месец:', 5, 93, 80.5, 'start', 'nunito700', INK))
    o.append(write_line(110, 132, 81))
    o.append(paw_art(129, 9, 3.2, CORAL))
    return w, h, ''.join(o), rrect(0, 0, w, h, 7)


def cat_door():
    """Front of the box: door template. Customer cuts along the dashed arch → cat house."""
    w, h = 110, 140
    o = [f'<path d="{rrect(0, 0, w, h, 7)}" fill="{CREAM}"/>']
    o.append(T('Котешка къща', fit('Котешка къща', 96, 10.5), w / 2, 14, 'middle', 'nunito900', INK))
    dw, dh, dx, dy = 70, 86, (w - 70) / 2, 22
    o.append(f'<path d="{arch(dx, dy, dw, dh)}" fill="{BUTTER}" opacity="0.55"/>')
    o.append(dashed(arch(dx, dy, dw, dh, closed=False), 1.1))
    o.append(f'<path d="M{dx},{dy+dh} H{dx+dw}" stroke="{CORAL}" stroke-width="0.7" stroke-dasharray="0.6 1.6" stroke-linecap="round"/>')
    o.append(T('огъни тук, не режи', 3.4, w / 2, dy + dh + 5, 'middle', 'nunito700', CORAL))
    o.append(scissors(dx - 1, dy + 50, 1.1, INK, 90))
    # villa sign inside the door
    o.append(f'<path d="{rrect(w/2-24, 50, 48, 19, 4)}" fill="#FFFFFF" stroke="{CORAL}" stroke-width="0.8"/>')
    o.append(T('вила', 5.8, w / 2, 58, 'middle', 'nunito900', CORAL))
    o.append(write_line(w / 2 - 18, w / 2 + 18, 65.5, CORAL))
    o.append(paw_art(w / 2 - 9, 84, 4, CORAL)); o.append(paw_art(w / 2 + 8, 96, 4, CORAL))
    o.append(T('Режи по пунктира', 5.8, w / 2, 126, 'middle', 'nunito900', INK))
    o.append(T('с макетно ножче · само възрастен', 3.8, w / 2, 133, 'middle', 'nunito700', INK))
    return w, h, ''.join(o), rrect(0, 0, w, h, 7)


def cat_window():
    d = 80; r = d / 2
    o = [f'<path d="{circle(r, r, r)}" fill="{CREAM}"/>']
    o.append(f'<path d="{circle(r, r, 27)}" fill="{BUTTER}" opacity="0.55"/>')
    o.append(dashed(circle(r, r, 27), 1.1))
    o.append(scissors(r, r - 27, 1, INK, 0))
    o.append(T('прозорче', 6.4, r, r + 2, 'middle', 'nunito900', INK))
    o.append(T('режи по пунктира', 3.6, r, r + 36, 'middle', 'nunito700', INK))
    o.append(paw_art(r + 20, 10, 2.4, CORAL))
    return d, d, ''.join(o), circle(r, r, r)


def dog_toys():
    """Front label for the dog box after it becomes a toy box."""
    w, h = 140, 80
    o = [f'<path d="{rrect(0, 0, w, h, 7)}" fill="{CREAM}"/>']
    o.append(bone(22, 22, 26, 4.6, BUTTER, -12))
    o.append(T('Играчките на', fit('Играчките на', 72, 12), 42, 26, 'start', 'nunito900', INK))
    o.append(write_line(12, 128, 52))
    o.append(T('име на кучето', 3.4, 12, 57, 'start', 'nunito700', INK))
    o.append(T('Не пипай! (освен ако си аз)', 5.6, w / 2, 70, 'middle', 'caveat700', CORAL))
    o.append(paw_art(130, 12, 3.2, CORAL))
    return w, h, ''.join(o), rrect(0, 0, w, h, 7)


def dog_handle():
    """Goes on each short side: cut the oval → carrying handle."""
    w, h = 110, 50
    o = [f'<path d="{rrect(0, 0, w, h, 6)}" fill="{CREAM}"/>']
    hx, hy, hw, hh = 15, 10, 80, 24
    o.append(f'<path d="{rrect(hx, hy, hw, hh, hh/2)}" fill="{BUTTER}" opacity="0.55"/>')
    o.append(dashed(rrect(hx, hy, hw, hh, hh / 2), 1.1))
    o.append(scissors(hx + 3, hy, 1, INK, 0))
    o.append(T('дръжка', 7, w / 2, hy + hh / 2 + 2.5, 'middle', 'nunito900', INK))
    o.append(T('режи по пунктира · само възрастен', 3.6, w / 2, 43, 'middle', 'nunito700', INK))
    return w, h, ''.join(o), rrect(0, 0, w, h, 6)


def steps(pet):
    """Inside the lid: how to turn the box into a cat house / dog toy box."""
    w, h = 100, 100
    title = 'Стани къща!' if pet == 'cat' else 'Стани кутия за играчки!'
    lines = (['Изпразни кутията и махни тиксото.',
              'Изрежи вратата и прозорчето по пунктира.',
              'От парчето на вратата изрежи 2 уши',
              'и ги залепи на капака.',
              'Напиши името на котката на табелката.',
              'Сложи одеялце вътре. Готово!']
             if pet == 'cat' else
             ['Изпразни кутията и махни тиксото.',
              'Изрежи двете дръжки по пунктира.',
              'Напиши името на кучето отпред.',
              'Прибери играчките вътре.',
              'Бонус: скрий лакомство в хартията',
              'и остави кучето да го надуши.'])
    nums = [1, 2, 3, None, 4, 5] if pet == 'cat' else [1, 2, 3, 4, 5, None]
    o = [f'<path d="{rrect(0, 0, w, h, 6)}" fill="{CREAM}"/>']
    o.append(T(title, fit(title, 86, 9.5), w / 2, 14, 'middle', 'nunito900', INK))
    y = 27
    for i, (n, t) in enumerate(zip(nums, lines)):
        if n:
            o.append(f'<circle cx="11" cy="{y-1.4}" r="3.6" fill="{CORAL}"/>')
            o.append(T(str(n), 4.6, 11, y + 0.2, 'middle', 'nunito900', '#FFFFFF'))
        o.append(T(t, fit(t, 78, 4.4, 'nunito700'), 18, y, 'start', 'nunito700', INK))
        nxt = nums[i + 1] if i + 1 < len(nums) else 1
        y += 5.6 if nxt is None else 10.5
    o.append(T('Режи само възрастен. Играй под наблюдение.', 3.3, w / 2, 93, 'middle', 'nunito700', CORAL))
    return w, h, ''.join(o), rrect(0, 0, w, h, 6)


def seal():
    """Round sticker next to the tape: stop people cutting the box itself."""
    d = 60; r = d / 2
    o = [f'<path d="{circle(r, r, r)}" fill="{CORAL}"/>']
    o.append(T('Режи тиксото,', 6.6, r, 22, 'middle', 'nunito900', '#FFFFFF'))
    o.append(T('не мен!', 10, r, 34, 'middle', 'nunito900', '#FFFFFF'))
    o.append(T('Ще ставам къща', 4.4, r, 43, 'middle', 'nunito700', CREAM))
    o.append(T('или кутия за играчки', 4.4, r, 48.5, 'middle', 'nunito700', CREAM))
    o.append(scissors(r, 9, 1, '#FFFFFF', 0))
    return d, d, ''.join(o), circle(r, r, r)


# ---------------------------------------------------------------- rubber stamps (1 ink)

def stamp(pet):
    """Round self-inking stamp Ø30 mm (e.g. Trodat 4630). Mirror is done by the stamp maker."""
    d = 30; r = d / 2
    word = 'КУЧЕ' if pet == 'dog' else 'КОТКА'
    o = [f'<circle cx="{r}" cy="{r}" r="{r-0.6}" fill="none" stroke="#000" stroke-width="1"/>',
         f'<circle cx="{r}" cy="{r}" r="{r-2.4}" fill="none" stroke="#000" stroke-width="0.4"/>']
    o.append(paw_art(r, 10.5, 3.4, '#000'))
    o.append(T(word, fit(word, 20, 6.6), r, 20.5, 'middle', 'nunito900', '#000'))
    o.append(T('опашко', 3.4, r, 25, 'middle', 'nunito900', '#000'))
    return d, d, ''.join(o), None


STICKERS = [
    ('01-kapak-glavna-140x90', lid_main, 'Капак: лого, печат, име, размер. 1 на кутия.'),
    ('02-kotka-vrata-110x140', cat_door, 'Котка: отпред, шаблон за врата (M и L).'),
    ('03-kotka-prozorche-80', cat_window, 'Котка: отстрани, шаблон за кръгло прозорче.'),
    ('04-kuche-igrachki-140x80', dog_toys, 'Куче: отпред, „Играчките на ___“.'),
    ('05-kuche-drazhka-110x50', dog_handle, 'Куче: на двете тесни страни, шаблон за дръжка (2 на кутия).'),
    ('06-kotka-stapki-100x100', lambda: steps('cat'), 'Котка: от вътрешната страна на капака, инструкции.'),
    ('07-kuche-stapki-100x100', lambda: steps('dog'), 'Куче: от вътрешната страна на капака, инструкции.'),
    ('08-ne-me-rezhi-60', seal, 'До тиксото: „Режи тиксото, не мен!“ 1 на кутия.'),
]
STAMPS = [('pechat-kuche-30', lambda: stamp('dog')), ('pechat-kotka-30', lambda: stamp('cat'))]


def sticker_svg(fn, bleed=2.0, with_cut=True, title=''):
    w, h, art, contour = fn()
    pad = bleed
    vb = f'{-pad} {-pad} {w+2*pad} {h+2*pad}'
    cut = (f'<g id="КОНТУР_CUT"><path d="{contour}" fill="none" stroke="{CUT}" stroke-width="0.25"/></g>'
           if with_cut and contour else '')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w+2*pad}mm" height="{h+2*pad}mm" viewBox="{vb}">'
            f'<title>{title}</title><g id="ПЕЧАТ_ARTWORK">{art}</g>{cut}</svg>'), (w + 2 * pad, h + 2 * pad)


# ---------------------------------------------------------------- placement map (preview only)

KRAFT = '#D9B98E'; KRAFT_D = '#B8925F'


def placement(pet, size='M'):
    """Top view of the lid + front view, M box, showing where things go. Preview only."""
    L, W, H = {'S': (300, 200, 110), 'M': (450, 300, 160), 'L': (450, 350, 300)}[size]
    s = 0.55  # scale for the drawing
    pad = 20
    lidw, lidh = L * s, W * s
    frw, frh = L * s, H * s
    tw = max(lidw, frw) + 2 * pad
    th = pad + 14 + lidh + 26 + frh + 40
    o = [f'<rect width="{tw}" height="{th}" fill="#FFFFFF"/>']
    x0 = pad
    y = pad + 6
    o.append(T(f'Капак отгоре · кутия {size} ({L}×{W} мм)', 6, x0, y, 'start', 'nunito900', INK))
    y += 6
    o.append(f'<rect x="{x0}" y="{y}" width="{lidw}" height="{lidh}" rx="2" fill="{KRAFT}" stroke="{KRAFT_D}" stroke-width="0.6"/>')
    # tape over the front edge (bottom of lid in top view)
    o.append(f'<rect x="{x0 + lidw/2 - 48*s/2}" y="{y + lidh - 30*s}" width="{48*s}" height="{30*s + 6}" fill="{BUTTER}" opacity="0.9"/>')
    o.append(T('тиксо', 3.2, x0 + lidw / 2, y + lidh - 2, 'middle', 'nunito700', INK))
    # courier label zone 100x150
    lx, ly = x0 + 18 * s, y + 18 * s
    o.append(f'<rect x="{lx}" y="{ly}" width="{150*s}" height="{100*s}" fill="#FFFFFF" stroke="{INK}" stroke-width="0.5" stroke-dasharray="2 1.5"/>')
    o.append(T('етикет Еконт / Спиди', 3.6, lx + 75 * s, ly + 50 * s - 1, 'middle', 'nunito900', INK))
    o.append(T('10 × 15 см · без лепенки тук', 2.8, lx + 75 * s, ly + 50 * s + 4, 'middle', 'nunito700', INK))
    # main sticker
    w_, h_, art, _ = lid_main()
    sx = x0 + lidw - (w_ + 18) * s; sy = y + 18 * s
    o.append(f'<g transform="translate({sx} {sy}) scale({s})">{art}</g>')
    # seal next to tape
    w_, h_, art, _ = seal()
    o.append(f'<g transform="translate({x0 + lidw/2 + 30*s} {y + lidh - 75*s}) scale({s})">{art}</g>')
    y += lidh + 18
    o.append(T('Отпред', 6, x0, y, 'start', 'nunito900', INK))
    y += 6
    o.append(f'<rect x="{x0}" y="{y}" width="{frw}" height="{frh}" rx="2" fill="{KRAFT}" stroke="{KRAFT_D}" stroke-width="0.6"/>')
    o.append(f'<rect x="{x0 + frw/2 - 48*s/2}" y="{y}" width="{48*s}" height="{30*s}" fill="{BUTTER}" opacity="0.9"/>')
    fn = cat_door if pet == 'cat' else dog_toys
    w_, h_, art, _ = fn()
    if h_ > H - 20:
        k = (H - 20) / h_
    else:
        k = 1
    fx = x0 + frw / 2 - w_ * s * k / 2
    fy = y + frh - (h_ * k + 6) * s
    o.append(f'<g transform="translate({fx} {fy}) scale({s*k})">{art}</g>')
    note = ('Отстрани: прозорче Ø80. Отвътре на капака: инструкции.' if pet == 'cat'
            else 'На двете тесни страни: дръжки. Отвътре на капака: инструкции.')
    o.append(T(note, 3.6, x0, y + frh + 9, 'start', 'nunito700', INK))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{tw}mm" height="{th}mm" viewBox="0 0 {tw} {th}">{"".join(o)}</svg>', (tw, th)
