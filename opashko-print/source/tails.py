import sys
sys.path.insert(0, sys.path[0])
from pro import symbol, gf, word, T, CR, BU, CO, GO, RU, DK, KR

def symbol2(c, big=True, flaps=True, tape=False):
    bg=c['bg']; o=''
    if big:
        cd='M50,104 C22,94 6,62 18,34 C26,14 50,10 56,26 C60,36 50,42 44,36'
        o+=f'<path d="{cd}" fill="none" stroke="{c["cat"]}" stroke-width="15" stroke-linecap="round"/>'
        o+=f'<path d="{cd}" fill="none" stroke="{bg}" stroke-width="17" stroke-dasharray="3 12" stroke-dashoffset="-6"/>'
        dd='M150,104 C178,92 192,62 184,28 C182,18 176,12 170,10'
        o+=f'<path d="{dd}" fill="none" stroke="{c["dog"]}" stroke-width="15" stroke-linecap="round"/>'
        o+=f'<path d="M184,30 C182,18 176,12 170,10" fill="none" stroke="{c["ear"]}" stroke-width="15" stroke-linecap="round"/>'
        o+=f'<path d="M197,52 Q205,61 201,72 M202,30 Q209,37 206,46" fill="none" stroke="{c["ear"]}" stroke-width="3.5" stroke-linecap="round"/>'
    else:
        o+=f'<path d="M52,104 C30,96 16,74 24,54 C28,44 40,46 38,56" fill="none" stroke="{c["cat"]}" stroke-width="10" stroke-linecap="round"/>'
        o+=f'<path d="M150,104 C170,94 180,72 182,46" fill="none" stroke="{c["dog"]}" stroke-width="10" stroke-linecap="round"/>'
    if flaps:
        o+=gf('<path d="M30,104 L8,84 L44,80 L60,104 Z"/><path d="M170,104 L192,84 L156,80 L140,104 Z"/>', c['flap'], bg, 7, 4)
    full=symbol(c)
    # reuse heads/box/paws from the base symbol: drop its two small tails (first two paths)
    parts=full.split('/>',2)
    o+=parts[2]
    if tape:
        o+=f'<rect x="91" y="105" width="18" height="66" fill="{c.get("tape",BU)}"/>'
        o+=gf('<ellipse cx="56" cy="104" rx="8.5" ry="6"/><ellipse cx="80" cy="104" rx="8.5" ry="6"/>', c['cat'], bg, 5)
        o+=gf('<ellipse cx="122" cy="104" rx="8.5" ry="6"/><ellipse cx="146" cy="104" rx="8.5" ry="6"/>', c['dog'], bg, 5)
    return o

def svg2(c, w, label, **kw):
    return (f'<svg width="{w}" height="{w*180/216:.1f}" viewBox="-6 0 216 180" role="img" aria-label="{label}" style="display:block;flex:none">'
            f'{symbol2(c,**kw)}</svg>')

BASE=dict(bg=CR, box=T, flap='#2F7B83', cat=CO, dog=GO, ear=RU, face=DK, muzzle=CR, dnose=DK, cm=DK, dm=DK, tape=BU)
PAL=[
 ('Петролено (сегашна)', 'Спокойна и надеждна. Хубава, но често срещана в зоомагазините.', BASE),
 ('Слива и манго', 'Най-различна от конкуренцията. Топла, сочна и малко премиум.',
  dict(bg='#FBF1E6', box='#4A2545', flap='#6E3D66', cat='#FF8577', dog='#FFB238', ear='#D8602A', face='#2A1328', muzzle='#FBF1E6', dnose='#2A1328', cm='#2A1328', dm='#2A1328', tape='#FFB238')),
 ('Индиго и праскова', 'Дълбоко синьо и праскова. Изглежда скъпо и модерно, като дизайнерски бранд.',
  dict(bg='#F7F1EC', box='#28307A', flap='#3E4898', cat='#FF9C7A', dog='#FFC74A', ear='#E0663A', face='#1A1D4A', muzzle='#F7F1EC', dnose='#1A1D4A', cm='#1A1D4A', dm='#1A1D4A', tape='#FFC74A')),
 ('Горско и малина', 'Природно зелено с ярка малина. Свежо и естествено, подхожда на храна.',
  dict(bg='#F4EFE6', box='#1E4D3B', flap='#2F6851', cat='#F0668A', dog='#F2A93B', ear='#C2602A', face='#14301F', muzzle='#F4EFE6', dnose='#14301F', cm='#14301F', dm='#14301F', tape='#F2A93B')),
 ('Маслина и мандарина', 'Земни, топли тонове. Спокойно, естествено, „ретро-модерно“.',
  dict(bg='#F5F0E1', box='#4E5D2B', flap='#6A7A3D', cat='#FF7A33', dog='#E9C24E', ear='#B4531C', face='#272B14', muzzle='#F5F0E1', dnose='#272B14', cm='#272B14', dm='#272B14', tape='#E9C24E')),
]

def card(title, desc, art, bg, h=300):
    return (f'<div style="background:#fff;border-radius:26px;overflow:hidden;display:flex;flex-direction:column">'
            f'<div style="background:{bg};height:{h}px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px">{art}</div>'
            f'<div style="padding:14px 20px;display:flex;flex-direction:column;gap:4px"><strong style="font-weight:900;font-size:18px">{title}</strong>'
            f'<span style="font-size:14px;line-height:1.45;color:{DK}">{desc}</span></div></div>')

L='Котка и куче надничат от кутия, отзад стърчат опашките им'
row1=''.join([
 card('1 · Преди','Малки опашки, а кутията прилича на кофа или саксия.', svg2(BASE,250,L,big=False,flaps=False), CR),
 card('2 · Опашките водят','Котешката опашка се извива като въпросителна, кучешката маха. Те са най-високата част на знака.', svg2(BASE,250,L,flaps=False), CR),
 card('3 · + капаци = кашон','Два отворени капака и веднага се чете като картонена кутия от куриер. Препоръчвам тази.', svg2(BASE,250,L), '#E7F1EC'),
 card('4 · + тиксо','Ивица тиксо подсказва доставка още повече, но добавя детайл. Добра за тиксото и стикерите.', svg2(BASE,250,L,tape=True), CR),
])

def palcard(name, desc, c):
    sw=''.join(f'<span style="width:34px;height:34px;border-radius:50%;background:{c[k]};border:1px solid rgba(0,0,0,.08)"></span>' for k in ('box','cat','dog','ear','bg'))
    art=(svg2(c,230,L)+word(58,c['box'])+
         f'<div style="display:flex;gap:6px;margin-top:4px">{sw}</div>')
    rev=dict(c, bg=c['box'], box=c['bg'], flap=c['bg'], muzzle=c['bg'])
    mini=(f'<div style="display:flex;align-items:center;gap:10px;background:{c["box"]};border-radius:14px;padding:8px 14px;align-self:flex-start">'
          f'{svg2(rev,54,L)}{word(26,c["bg"])}</div>')
    return (f'<div style="background:#fff;border-radius:26px;overflow:hidden;display:flex;flex-direction:column">'
            f'<div style="background:{c["bg"]};height:380px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px">{art}</div>'
            f'<div style="padding:14px 20px 18px;display:flex;flex-direction:column;gap:8px"><strong style="font-weight:900;font-size:19px">{name}</strong>'
            f'<span style="font-size:14px;line-height:1.45;color:{DK}">{desc}</span>{mini}</div></div>')

pals=''.join(palcard(*p) for p in PAL)
advice=(f'<div style="background:{T};color:{CR};border-radius:26px;padding:30px;display:flex;flex-direction:column;gap:14px">'
        f'<strong style="font-weight:900;font-size:24px">Как да избереш цвят</strong>'
        f'<span style="font-size:15px;line-height:1.55">Тъмният цвят е кутията и името — той носи доверие и се печата на крафт и тиксо. Двата топли цвята са котката и кучето — те носят емоцията.</span>'
        f'<span style="font-size:15px;line-height:1.55">В зоомагазините в България преобладават синьо, зелено и оранжево. <b>Слива и манго</b> и <b>Индиго и праскова</b> са най-различни от тях и изглеждат най-премиум.</span>'
        f'<span style="font-size:15px;line-height:1.55">Моят избор: <b>Слива и манго</b> — запомня се, топло е и не прилича на никой друг.</span></div>')

def label(t, sub):
    return f'<div style="display:flex;align-items:baseline;gap:16px"><span style="font-weight:900;font-size:26px">{t}</span><span style="font-size:15px;font-weight:600;color:{DK}">{sub}</span></div>'

html=f'''<!doctype html>
<html lang="bg">
<head>
<meta charset="utf-8">
<title>Опашко — опашки и цветове</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@600;700;800;900&amp;display=swap" rel="stylesheet">
<style>body{{margin:0}}</style>
</helmet>
<div style="width:1440px;height:1960px;box-sizing:border-box;padding:56px 64px;background:#F6EEE3;color:{T};font-family:'Nunito',system-ui,sans-serif;display:flex;flex-direction:column;gap:26px">
<header style="display:flex;flex-direction:column;gap:6px"><span style="font-weight:900;font-size:44px;line-height:1">По-големи опашки, по-ясна кутия, по-смели цветове</span>
<span style="font-size:18px;font-weight:600;color:{DK}">Логото не трябва да казва „доставка“ — сайтът и тиксото го казват. Трябва да казва: кутия + котка + куче + опашки.</span></header>
{label('Стъпка по стъпка','от предишната версия към новата')}
<div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:24px">{row1}</div>
{label('Цветове','същата форма в 5 палитри — тъмният цвят е кутията и името')}
<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px">{pals}{advice}</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1440,"height":1960}}}}'>
class Component extends DCLogic {{
  renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
if __name__ == '__main__': open(sys.argv[1],'w').write(html)
