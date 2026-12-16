"""Realistic 3D mockups of the assembled box (HTML/CSS 3D, rendered with Playwright).

Three board/print options, all matte (no gloss):
  kraft   - brown kraft board, 2 flexo inks printed straight on it (ink sinks in, colours get darker)
  white   - brown kraft board with an opaque white underprint under the inks (colours stay bright)
  whitetop- white-top corrugated board (white outside, brown inside), 2 inks
Usage: python3 mockup.py  -> writes ../previews/mockups/*.html, then render them with Playwright.
"""
import os, json
import box, logo

OUT = os.path.join(os.path.dirname(__file__), '..', 'previews', 'mockups')
SCALE = 1.55  # px per mm
PALETTE = None  # (dark ink, accent ink) to try other colours

VARIANTS = {
    'kraft': dict(title='Крафт + 2 цвята (най-евтино)', base='#C59D6E', blend='multiply', ko=None),
    'white': dict(title='Крафт + бяла подложка + 2 цвята', base='#C59D6E', blend='normal', ko='#C59D6E'),
    'whitetop': dict(title='Бял картон отвън + 2 цвята', base='#F3EEE6', blend='normal', ko='#F3EEE6'),
}


class P:
    def __init__(self):
        self.art = []; self.perf = []; self.crease = []; self.cut = []


def face_svg(kind, size, pet, ko):
    S = box.SIZES[size]; L, W, H, kg = S['L'], S['W'], S['H'], S['kg']
    p = P()
    if kind == 'lid':
        box.lid(p, L, W, size, pet); w, h = L, W
    elif kind == 'front':
        box.front(p, L, H, size, pet, kg); w, h = L, H
    else:
        box.side_label(p, W, H, size, pet, kg); w, h = W, H
    art = ''.join(p.art)
    if ko:
        art = art.replace(logo.KO, ko)
    if PALETTE:  # swap the two inks (dark, accent) for a colour study
        for old, tag in ((box.TEAL, '@@D'), (box.APRICOT, '@@A')):
            art = art.replace(old, tag).replace(old.lower(), tag)
        art = art.replace('@@D', PALETTE[0]).replace('@@A', PALETTE[1])
    # perforations are real knife cuts: they show as fine dark dashes
    perf = ''.join(p.perf)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w*SCALE:.0f}" height="{h*SCALE:.0f}">'
            f'<g>{art}</g><g fill="none" stroke="#3a2a18" stroke-opacity="0.55" stroke-width="0.7" stroke-dasharray="3 2.2">{perf}</g></svg>')


NOISE = ('<svg xmlns="http://www.w3.org/2000/svg" width="300" height="300">'
         '<filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="3" stitchTiles="stitch"/>'
         '<feColorMatrix type="saturate" values="0"/></filter>'
         '<filter id="f"><feTurbulence type="fractalNoise" baseFrequency="0.02 0.9" numOctaves="2" seed="4" stitchTiles="stitch"/>'
         '<feColorMatrix type="saturate" values="0"/></filter>'
         '<rect width="300" height="300" filter="url(#n)" opacity="0.55"/>'
         '<rect width="300" height="300" filter="url(#f)" opacity="0.18"/></svg>')


def data_uri(svg):
    import base64
    return 'data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode()


def box_html(size, pet, var):
    v = VARIANTS[var]; S = box.SIZES[size]
    L, W, H = (S['L'] * SCALE, S['W'] * SCALE, S['H'] * SCALE)
    faces = {k: data_uri(face_svg(k, size, pet, v['ko'])) for k in ('lid', 'front', 'side')}
    tex = data_uri(NOISE)
    inner = '#B98F60'
    tape_top = tape_front = tape_side = ''
    if box.CLOSURE == 'tape':
        import re, tape
        inner = re.sub(r'^<svg[^>]*>|</svg>$', '', tape.svg(2, background='#FFD166').strip())
        tv = data_uri(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 600" preserveAspectRatio="xMidYMin slice">'
                      f'<g transform="translate(48 0) rotate(90)">{inner}</g></svg>')
        half = box.TAPE_W / 2 * SCALE
        th = data_uri(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 48" preserveAspectRatio="xMinYMid slice">{inner}</svg>')
        gloss = '<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(255,255,255,.22),rgba(255,255,255,0) 45%,rgba(0,0,0,.05))"></div>'
        st = (f'position:absolute;background:url({th}) 0 0/auto {2*half:.1f}px repeat-x;'
              f'box-shadow:0 0 1.5px rgba(0,0,0,.35);opacity:.97')
        # top half of the tape on the lid's front band, bottom half on the front wall, wrap onto the right side
        tape_top = f'<div style="{st};left:0;right:0;bottom:0;height:{half:.1f}px">{gloss}</div>'
        tape_front = f'<div style="{st};left:0;right:0;top:0;height:{half:.1f}px;background-position:0 {-half:.1f}px">{gloss}</div>'
        wrap = box.TAPE_WRAP * SCALE
        tape_side = (f'<div style="{st};left:0;width:{wrap:.1f}px;top:{-half:.1f}px;height:{2*half:.1f}px;'
                     f'clip-path:inset({half:.1f}px 0 0 0)">{gloss}</div>')

    def face(cls, w, h, transform, img, shade, extra=''):
        art = f'<img src="{img}" style="mix-blend-mode:{v["blend"]}">' if img else ''
        return (f'<div class="f {cls}" style="width:{w:.1f}px;height:{h:.1f}px;margin:{-h/2:.1f}px 0 0 {-w/2:.1f}px;'
                f'transform:{transform};background-color:{v["base"]}">'
                f'<div class="tex" style="background-image:url({tex})"></div>{art}'
                f'{extra}<div class="shade" style="background:{shade}"></div></div>')
    parts = [
        face('top', L, W, f'rotateX(90deg) translateZ({H/2:.1f}px)', faces['lid'],
             'linear-gradient(160deg, rgba(255,250,240,.10), rgba(0,0,0,.02) 60%, rgba(0,0,0,.06))', tape_top),
        face('front', L, H, f'translateZ({W/2:.1f}px)', faces['front'],
             'linear-gradient(180deg, rgba(0,0,0,.10), rgba(0,0,0,.16))', tape_front),
        face('right', W, H, f'rotateY(90deg) translateZ({L/2:.1f}px)', faces['side'],
             'linear-gradient(90deg, rgba(0,0,0,.26), rgba(0,0,0,.34))', tape_side),
        face('left', W, H, f'rotateY(-90deg) translateZ({L/2:.1f}px)', None, 'rgba(0,0,0,.4)'),
        face('back', L, H, f'rotateY(180deg) translateZ({W/2:.1f}px)', None, 'rgba(0,0,0,.4)'),
        face('bottom', L, W, f'rotateX(-90deg) translateZ({H/2:.1f}px)', None, 'rgba(0,0,0,.5)'),
    ]
    # lid overhang edge (tuck lid lip, shows the corrugated board edge)
    lip = (f'<div class="f lip" style="width:{L:.1f}px;height:5px;margin:-2.5px 0 0 {-L/2:.1f}px;'
           f'transform:translateY({-H/2+2.5:.1f}px) translateZ({W/2+1.2:.1f}px);'
           f'background:repeating-linear-gradient(90deg,{inner} 0 2px,#9c7448 2px 3px)"></div>')
    shadow = (f'<div class="shadow" style="width:{L*1.45:.0f}px;height:{W*0.62:.0f}px;'
              f'margin-left:{-L*0.42:.0f}px;top:calc(47% + {H*0.1:.0f}px)"></div>')
    return f'{shadow}<div class="box">{"".join(parts)}{lip}</div>', v['title']


CSS = '''
*{box-sizing:border-box;margin:0}
body{font-family:Nunito,system-ui,sans-serif;background:radial-gradient(ellipse at 50% 35%,#F7F2EA 0%,#E9E1D5 70%,#DDD3C4 100%);
 color:#1D5C63;width:VW px;height:VH px;overflow:hidden}
.stage{position:absolute;perspective:2600px;perspective-origin:50% 30%}
.box{position:absolute;left:50%;top:47%;transform-style:preserve-3d;transform:rotateX(-24deg) rotateY(-33deg)}
.f{position:absolute;left:0;top:0;backface-visibility:hidden;overflow:hidden;
 box-shadow:inset 0 0 0 0.6px rgba(70,45,20,.35)}
.f img{position:absolute;inset:0;width:100%;height:100%;filter:saturate(SAT) contrast(1.02)}
.tex{position:absolute;inset:0;mix-blend-mode:multiply;opacity:TEXO;background-size:300px 300px}
.shade{position:absolute;inset:0;pointer-events:none}
.shadow{position:absolute;left:50%;border-radius:50%;background:radial-gradient(closest-side,rgba(60,40,20,.55),rgba(60,40,20,.25) 60%,transparent);
 filter:blur(18px);transform:rotate(-20deg)}
.cap{position:absolute;left:0;right:0;text-align:center;font-weight:800}
.cap b{display:block;font-size:26px}
.cap span{display:block;font-size:15px;font-weight:600;color:#5b4a37;margin-top:6px}
'''


def page(cells, vw, vh, caption=None):
    body = []
    n = len(cells); cw = vw / n
    for i, (html, title, sub, var) in enumerate(cells):
        v = VARIANTS[var]
        sat = '0.82' if var == 'kraft' else '1'
        texo = '0.30' if var == 'whitetop' else '0.55'
        css_local = f'.c{i} .f img{{filter:saturate({sat})}} .c{i} .tex{{opacity:{texo}}}'
        body.append(f'<style>{css_local}</style><div class="stage c{i}" style="left:{i*cw:.0f}px;top:0;width:{cw:.0f}px;height:{vh}px">'
                    f'{html}<div class="cap" style="bottom:46px"><b>{title}</b><span>{sub}</span></div></div>')
    css = CSS.replace('VW px', f'{vw}px').replace('VH px', f'{vh}px').replace('SAT', '1').replace('TEXO', '0.5')
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>'
            + ''.join(body) + '</body></html>')


SUBS = {
    'kraft': 'Мастилото попива в кафявия картон: петроленото е тъмно, кайсията е по-приглушена.',
    'white': 'Под цветовете има бял слой: кайсията и петроленото стоят ярко, фонът остава крафт.',
    'whitetop': 'Най-ярко и чисто, но губиш „еко“ вида на кафявия картон.',
}


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = []
    # one big picture per variant (M, cat) and a side-by-side comparison per pet
    for pet in ('cat', 'dog'):
        cells = []
        for var in VARIANTS:
            html, title = box_html('M', pet, var)
            cells.append((html, title, '', var))
            name = f'mockup-M-{pet}-{var}'
            f = os.path.join(OUT, name + '.html')
            open(f, 'w').write(page([(html, title, SUBS[var], var)], 1400, 1000))
            jobs.append(dict(html=os.path.abspath(f), png=os.path.abspath(os.path.join(OUT, name + '.png')), w=1400, h=1000))
        name = f'mockup-M-{pet}-sravnenie'
        f = os.path.join(OUT, name + '.html')
        # smaller boxes for the comparison
        global SCALE
        old = SCALE; SCALE = 0.85
        cells = [(box_html('M', pet, var)[0], VARIANTS[var]['title'], '', var) for var in VARIANTS]
        SCALE = old
        open(f, 'w').write(page(cells, 1800, 760))
        jobs.append(dict(html=os.path.abspath(f), png=os.path.abspath(os.path.join(OUT, name + '.png')), w=1800, h=760))
    box.CLOSURE = 'tape'
    for pet in ('cat', 'dog'):
        html, title = box_html('M', pet, 'white')
        name = f'mockup-M-{pet}-tikso'
        f = os.path.join(OUT, name + '.html')
        open(f, 'w').write(page([(html, 'Вариант с тиксо', 'Брандирано тиксо по целия преден ръб, загънато ~5 см отстрани. Логото остава свободно.', 'white')], 1400, 1000))
        jobs.append(dict(html=os.path.abspath(f), png=os.path.abspath(os.path.join(OUT, name + '.png')), w=1400, h=1000))
    box.CLOSURE = 'tear'
    json.dump(jobs, open(os.path.join(OUT, 'jobs.json'), 'w'), indent=1)
    print(len(jobs), 'mockups')


if __name__ == '__main__':
    main()
