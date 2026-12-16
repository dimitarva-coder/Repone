"""Colour study: the same M box (kraft + white underprint) in different 2-ink palettes."""
import os, json
import mockup

PALETTES = [
    ('Петролено + кайсия', 'сегашната: свежа, приятелска', '#1D5C63', '#F4895F'),
    ('Горско зелено + горчица', 'природна, топла, „еко-премиум“', '#24452F', '#E0A526'),
    ('Тъмносиньо + корал', 'класическа, чиста, весела', '#1F2F4E', '#F26B5B'),
    ('Еспресо + крем', 'тонална, най-луксозна, тиха', '#3B2418', '#F4E6CF'),
    ('Черно + кайсия', 'смела, модерна, висок контраст', '#1C1C1C', '#F4895F'),
    ('Бордо + розова пудра', 'нежна, подаръчна, бутикова', '#6E1F33', '#F2B8B5'),
]


def main():
    out = mockup.OUT; os.makedirs(out, exist_ok=True)
    jobs = []
    for pet in ('cat', 'dog'):
        mockup.SCALE = 0.78
        cells = []
        for name, sub, d, a in PALETTES:
            mockup.PALETTE = (d, a)
            html, _ = mockup.box_html('M', pet, 'white')
            sw = (f'<span class="sw" style="background:{d}"></span><span class="sw" style="background:{a}"></span>')
            cells.append((html, name, sub, sw))
        mockup.PALETTE = None
        cw, ch = 620, 560
        css = mockup.CSS.replace('VW px', f'{cw*3}px').replace('VH px', f'{ch*2}px').replace('SAT', '1').replace('TEXO', '0.5')
        body = []
        for i, (html, name, sub, sw) in enumerate(cells):
            x, y = (i % 3) * cw, (i // 3) * ch
            body.append(f'<div class="stage" style="left:{x}px;top:{y}px;width:{cw}px;height:{ch}px">{html}'
                        f'<div class="cap" style="bottom:70px"><b>{sw} {name}</b><span>{sub}</span></div></div>')
        extra = ('.box{top:44%!important}.cap b{font-size:23px;display:flex;align-items:center;justify-content:center;gap:6px}'
                 '.sw{display:inline-block;width:20px;height:20px;border-radius:50%;box-shadow:0 0 0 1.5px rgba(0,0,0,.15)}'
                 '.sw:nth-of-type(2){margin-right:8px}')
        f = os.path.join(out, f'palitri-M-{pet}.html')
        open(f, 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{css}{extra}</style></head><body>{"".join(body)}</body></html>')
        jobs.append(dict(html=os.path.abspath(f), png=os.path.abspath(f[:-5] + '.png'), w=cw * 3, h=ch * 2))
    json.dump(jobs, open(os.path.join(out, 'jobs.json'), 'w'))


if __name__ == '__main__':
    main()
