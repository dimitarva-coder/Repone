import sys
sys.argv=[sys.argv[0], '/dev/null'] + sys.argv[1:]
sys.path.insert(0, sys.path[0])
from tails import symbol2, BASE
out = sys.argv[2]

c, s = 0.866, 0.5
W, D, H = 210, 150, 140
T='#1D5C63'; CO='#F4895F'; GO='#F2B14C'; BU='#FFD166'; DK='#1F3F44'
KT='#E9C9A0'; KL='#DDB98A'; KR='#CFA676'; ED='#B48E62'; IN='#BE9565'
VE='vector-effect="non-scaling-stroke"'

class Box:
    def __init__(self, ox, oy): self.ox, self.oy = ox, oy
    def P(self, x, y, z): return (self.ox + c*(x-y), self.oy + s*(x+y) - z)
    def poly(self, pts, fill, stroke=ED, sw=1.5):
        d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in (self.P(*p) for p in pts)) + ' Z'
        return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
    def top(self, inner, z=H):
        return f'<g transform="matrix({c} {s} {-c} {s} {self.ox} {self.oy-z})">{inner}</g>'
    def left(self, inner):   # front-left face y=D, u=x, v=H-z
        return f'<g transform="matrix({c} {s} 0 1 {self.ox-c*D:.2f} {self.oy+s*D-H:.2f})">{inner}</g>'
    def right(self, inner):  # front-right face x=W, u=D-y, v=H-z
        return f'<g transform="matrix({c} {-s} 0 1 {self.ox+c*W-c*D:.2f} {self.oy+s*W+s*D-H:.2f})">{inner}</g>'
    def shadow(self):
        x, y = self.P(W/2, D/2, 0)
        return f'<ellipse cx="{x:.1f}" cy="{y+18:.1f}" rx="{c*(W+D)/2+30:.1f}" ry="{s*(W+D)/2:.1f}" fill="#1F3F44" opacity=".10"/>'
    def body(self, top_fill=KT):
        return (self.poly([(0,D,0),(W,D,0),(W,D,H),(0,D,H)], KL) +
                self.poly([(W,0,0),(W,D,0),(W,D,H),(W,0,H)], KR) +
                (self.poly([(0,0,H),(W,0,H),(W,D,H),(0,D,H)], top_fill) if top_fill else ''))

def callout(n, tx, ty, px, py):
    return (f'<line x1="{tx}" y1="{ty}" x2="{px:.1f}" y2="{py:.1f}" stroke="{DK}" stroke-width="1.5"/>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.5" fill="{DK}"/>'
            f'<circle cx="{tx}" cy="{ty}" r="13" fill="{T}" stroke="#fff" stroke-width="2.5"/>'
            f'<text x="{tx}" y="{ty+5}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="14" fill="#fff">{n}</text>')

KPAL = dict(BASE, bg=KT, muzzle=KT)
def logo_top(b, u, v, w):
    sc = w / 216
    return b.top(f'<g transform="translate({u} {v}) scale({sc:.3f})">{symbol2(KPAL)}</g>')
def word(u, v, size, fill=T):
    return f'<text x="{u}" y="{v}" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="{size}" fill="{fill}">опашко</text>'
dash = f'fill="none" stroke="{T}" stroke-width="2" stroke-dasharray="5 4" {VE}'
door = f'M{D/2-34},{H} V78 A34,34 0 0 1 {D/2+34},78 V{H}'

# ---------- 1: closed box ----------
b = Box(220, 200)
g = b.shadow() + b.body()
g += b.top(f'<rect x="{W/2-14}" y="0" width="28" height="{D}" fill="{BU}"/>')
g += b.left(f'<rect x="{W/2-14}" y="0" width="28" height="38" fill="{BU}"/>')
g += logo_top(b, 8, 18, 80)
g += b.top(f'<path d="M30,{D-4} L44,{D-48} L78,{D-4} Z M132,{D-4} L166,{D-48} L180,{D-4} Z" {dash}/>')
g += b.left(f'<line x1="0" y1="22" x2="{W}" y2="22" stroke="#2E8B57" stroke-width="2" stroke-dasharray="2 4" {VE}/>' + word(W/2, 92, 34) +
            f'<text x="{W/2}" y="114" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="800" font-size="12" fill="{T}">кутии за кучета и котки</text>')
g += b.left(f'<path d="M2,22 C-14,22 -26,12 -30,-6" fill="none" stroke="{ED}" stroke-width="13" stroke-linecap="round"/><path d="M2,22 C-14,22 -26,12 -30,-6" fill="none" stroke="{CO}" stroke-width="9" stroke-linecap="round"/>')
g += b.right(f'<path d="{door}" {dash}/>')
x, y = b.P(40, 70, H); g += callout(1, 70, 70, x, y)
x, y = b.P(W/2, 30, H); g += callout(2, 330, 58, x, y)
x, y = b.P(0, D, H-30); g += callout(3, 60, 250, x-14, y-6)
x, y = b.P(W, 70, 50); g += callout(4, 470, 250, x, y)
x, y = b.P(160, D-24, H); g += callout(5, 380, 150, x, y)
closed = (g, '40 30 460 380')

# ---------- 2: cat house (exploded) ----------
b = Box(215, 235)
g = b.shadow()
tx, ty = b.P(W-30, 20, H)
tail = f'M{tx:.1f},{ty:.1f} C{tx+30:.1f},{ty-30:.1f} {tx-10:.1f},{ty-80:.1f} {tx+18:.1f},{ty-110:.1f} C{tx+30:.1f},{ty-126:.1f} {tx+50:.1f},{ty-112:.1f} {tx+40:.1f},{ty-100:.1f}'
g += f'<path d="{tail}" fill="none" stroke="{ED}" stroke-width="16" stroke-linecap="round"/><path d="{tail}" fill="none" stroke="{CO}" stroke-width="11" stroke-linecap="round"/><path d="{tail}" fill="none" stroke="{BU}" stroke-width="11" stroke-dasharray="5 10"/>'
g += b.body()
g += b.top(f'<path d="M30,{D-4} L44,{D-48} L78,{D-4} Z M132,{D-4} L166,{D-48} L180,{D-4} Z" fill="none" stroke="{ED}" stroke-width="1.5" stroke-dasharray="4 4" {VE}/>')
ears = f'<path d="M30,0 L44,-46 L78,0 Z M132,0 L166,-46 L180,0 Z" fill="{KL}" stroke="{T}" stroke-width="2.5" stroke-linejoin="round" {VE}/><path d="M44,-6 L48,-30 L64,-6 Z M146,-6 L162,-30 L166,-6 Z" fill="{CO}"/>'
g += b.left(ears + f'<circle cx="{W/2}" cy="62" r="22" fill="{DK}"/><circle cx="{W/2}" cy="62" r="22" fill="none" stroke="{T}" stroke-width="2.5" {VE}/>'
            f'<rect x="{W/2-52}" y="98" width="104" height="26" rx="8" fill="#FFF7EC" stroke="{T}" stroke-width="2" {VE}/>'
            f'<text x="{W/2}" y="116" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="14" fill="{T}">вила Мърка</text>')
cat_in = (f'<g transform="translate({D/2} 116)"><path d="M-17,-6 L-15,-30 L-3,-18 Z M17,-6 L15,-30 L3,-18 Z" fill="{CO}"/>'
          f'<circle r="18" fill="{CO}"/><circle cx="-7" cy="-2" r="2.6" fill="{DK}"/><circle cx="7" cy="-2" r="2.6" fill="{DK}"/></g>')
g += b.right(f'<path d="{door} Z" fill="{DK}"/>' + cat_in + f'<path d="{door}" fill="none" stroke="{T}" stroke-width="2.5" {VE}/>')
# exploded door piece pushed out along +x
off = 70
piece = f'<path d="{door} Z" fill="{KR}" stroke="{T}" stroke-width="2" stroke-dasharray="5 4" {VE}/>'
g += f'<g transform="translate({c*off:.1f} {s*off:.1f})" opacity=".9">' + b.right(piece) + '</g>'
ax, ay = b.P(W+8, D/2, 40); g += f'<path d="M{ax:.1f},{ay:.1f} l{c*off-18:.1f},{s*off-10:.1f}" stroke="{DK}" stroke-width="2" marker-end="url(#arr)"/>'
ex, ey = b.P(150, D-30, H); fx, fy = b.P(158, D, H+40)
g += f'<path d="M{ex:.1f},{ey:.1f} Q{ex+30:.1f},{ey-40:.1f} {fx+8:.1f},{fy:.1f}" fill="none" stroke="{DK}" stroke-width="2" marker-end="url(#arr)"/>'
x, y = b.P(30, 40, H); g += callout(1, 70, 120, x, y)
x, y = b.P(W, D/2, 60); g += callout(2, 470, 330, x+c*off, y+s*off+10)
x, y = b.P(55, D, H+30); g += callout(3, 70, 200, x, y)
g += callout(4, tx+80, ty-90, tx+34, ty-104)
x, y = b.P(W/2-44, D, H-124); g += callout(5, 140, 420, x, y)
cat = (g, '40 0 460 440')

# ---------- 3: dog toy box + sniff game (exploded) ----------
b = Box(220, 290)
g = b.shadow() + b.body(top_fill=None)
g += b.poly([(0,0,H),(W,0,H),(W,D,H),(0,D,H)], IN)
g += b.poly([(8,8,H),(W-8,8,H),(W-8,D-8,H),(8,D-8,H)], '#A87F50', stroke='none')
bx, by = b.P(60, 50, H+10); g += f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="20" fill="{CO}" stroke="{ED}" stroke-width="1.5"/><path d="M{bx-18:.1f},{by-6:.1f} q18,12 36,0" fill="none" stroke="#fff" stroke-width="2.5" opacity=".7"/>'
rx, ry = b.P(140, 60, H+6); g += f'<g transform="translate({rx:.1f} {ry:.1f}) rotate(-25)"><rect x="-34" y="-7" width="68" height="14" rx="7" fill="{GO}"/><circle cx="-34" cy="-6" r="9" fill="{GO}"/><circle cx="-34" cy="6" r="9" fill="{GO}"/><circle cx="34" cy="-6" r="9" fill="{GO}"/><circle cx="34" cy="6" r="9" fill="{GO}"/></g>'
handle = f'<rect x="{{x}}" y="16" width="56" height="16" rx="8" fill="{DK}"/>'
g += b.left(handle.format(x=W/2-28) + f'<rect x="{W/2-62}" y="62" width="124" height="44" rx="10" fill="#FFF7EC" stroke="{T}" stroke-width="2" {VE}/>'
            f'<text x="{W/2}" y="81" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="14" fill="{T}">играчките на</text>'
            f'<text x="{W/2}" y="100" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="16" fill="{CO}">Рекс</text>')
g += b.right(handle.format(x=D/2-28) + f'<g transform="translate({D/2-34} 70) scale(.32)">{symbol2(dict(BASE, bg=KR, muzzle=KR))}</g>')
Z = H + 120
board = b.poly([(14,14,Z-7),(W-14,14,Z-7),(W-14,D-14,Z-7),(14,D-14,Z-7)], '#B48E62', stroke='none')
board += b.poly([(14,14,Z),(W-14,14,Z),(W-14,D-14,Z),(14,D-14,Z)], KT)
holes = ''
for i in range(5):
    for j in range(3):
        u, v = 40 + i*33, 40 + j*35
        holes += f'<circle cx="{u}" cy="{v}" r="11" fill="#8A6A44"/>'
        if (i + j) % 2 == 0: holes += f'<circle cx="{u-2}" cy="{v+2}" r="5" fill="{GO}"/>'
board += b.top(holes, z=Z)
g += board
ax, ay = b.P(W/2, D/2, Z-14); bx2, by2 = b.P(W/2, D/2, H+40)
g += f'<path d="M{ax:.1f},{ay+10:.1f} L{bx2:.1f},{by2-10:.1f}" stroke="{DK}" stroke-width="2" stroke-dasharray="6 5" marker-end="url(#arr)"/>'
x, y = b.P(160, 40, Z); g += callout(1, 460, 50, x, y)
x, y = b.P(W/2, D, H-24); g += callout(2, 60, 300, x-10, y)
x, y = b.P(W/2+40, D, H-84); g += callout(3, 140, 470, x, y)
x, y = b.P(100, 60, H+14); g += callout(4, 470, 200, x+20, y)
dog = (g, '40 20 460 470')

defs = f'<defs><marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 Z" fill="{DK}"/></marker></defs>'
def svg(view, label):
    inner, vb = view
    return f'<svg viewBox="{vb}" role="img" aria-label="{label}">{defs}{inner}</svg>'

panels = [
 ('box', 'Кутията', svg(closed, 'Затворена крафт кутия Опашко с лого, жълто тиксо, опашка за отваряне и перфорации'), [
   ('Лого отгоре', 'Едноцветен печат върху крафт — изглежда подредено още на прага.'),
   ('Жълто тиксо', 'Брандирано тиксо с опашки. Разпознава се веднага.'),
   ('Дръпни опашката', 'Картонена опашка отваря кутията по перфорирана лента — без ножица.'),
   ('Вратичка', 'Перфорирана отстрани. Стои здраво при доставка и се изважда лесно.'),
   ('Ушички', 'Перфорирани в капака — за котешката къща.')]),
 ('cat', 'Котешка къща', svg(cat, 'Кутията като котешка къща: вратичка, прозорче, ушички, опашка и табелка с името'), [
   ('Извади храната', 'Махни хартията и храната. Кутията остава здрава.'),
   ('Натисни вратичката', 'Изважда се по перфорацията. Отворът е за котка с нормален размер.'),
   ('Сгъни ушите нагоре', 'Изрязват се от капака и се пъхат в процепите отпред.'),
   ('Извади опашката', 'Раираната опашка стърчи отзад — снимката за Instagram е готова.'),
   ('Табелка с името', 'Лепенка „вила …“ с името на котката. Сложи вътре мека кърпа.')]),
 ('dog', 'За кучето', svg(dog, 'Кучешката кутия: вложка за игра с душене над кутия за играчки с дръжки и надпис играчките на Рекс'), [
   ('Игра за душене', 'Вложката с дупки е игра: скрий лакомства и кучето ги търси с нос.'),
   ('Дръжки', 'Отвори ги по перфорацията — кутията се носи лесно.'),
   ('Стикер с името', '„Играчките на …“ с името на кучето.'),
   ('Кутия за играчки', 'Топки и въжета вече имат място, а не са из целия хол.')]),
]
html = ['<div class="boxtabs" role="tablist" aria-label="Изгледи на кутията">']
for i, (k, t, _, _) in enumerate(panels):
    html.append(f'<button type="button" role="tab" id="tab-{k}" aria-controls="panel-{k}" aria-selected="{"true" if i == 0 else "false"}"{"" if i == 0 else " tabindex=\"-1\""}>{t}</button>')
html.append('</div>')
for i, (k, t, art, steps) in enumerate(panels):
    li = ''.join(f'<li><b>{a}</b><span>{d}</span></li>' for a, d in steps)
    html.append(f'<div class="boxpanel" role="tabpanel" id="panel-{k}" aria-labelledby="tab-{k}"{"" if i == 0 else " hidden"}><div class="boxart">{art}</div><ol class="boxsteps">{li}</ol></div>')
open(out, 'w').write('\n'.join(html))
