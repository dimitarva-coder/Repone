import sys
T='#1D5C63'; CR='#FFF7EC'; BU='#FFD166'; CO='#F4895F'; GO='#F2B14C'; RU='#C46A2F'; DK='#1F3F44'; KR='#E9C9A0'
COL=dict(bg=CR, box=T, cat=CO, dog=GO, ear=RU, face=DK, muzzle=CR, dnose=DK, cm=DK, dm=DK)
REV=dict(COL, bg=T, box=CR)
def MONO(bg, ink=T): return dict(bg=bg, box=ink, cat=ink, dog=ink, ear=ink, face=bg, muzzle=bg, dnose=ink, cm=bg, dm=ink)

def gf(s, fill, bg, gw=7, r=0):
    return (f'<g fill="{bg}" stroke="{bg}" stroke-width="{gw}" stroke-linejoin="round">{s}</g>'
            f'<g fill="{fill}" stroke="{fill}" stroke-width="{r}" stroke-linejoin="round">{s}</g>')

def symbol(c):
    bg=c['bg']; o=''
    o+=f'<path d="M52,104 C30,96 16,74 24,54 C28,44 40,46 38,56" fill="none" stroke="{c["cat"]}" stroke-width="10" stroke-linecap="round"/>'
    o+=f'<path d="M150,104 C170,94 180,72 182,46" fill="none" stroke="{c["dog"]}" stroke-width="10" stroke-linecap="round"/>'
    o+=gf('<path d="M44,78 L47,44 L70,60 Z"/><path d="M92,78 L89,44 L66,60 Z"/><circle cx="68" cy="82" r="27"/>', c['cat'], bg, 8, 5)
    o+=f'<circle cx="58" cy="80" r="3.4" fill="{c["face"]}"/><circle cx="78" cy="80" r="3.4" fill="{c["face"]}"/>'
    o+=f'<path d="M64.5,88 H71.5 L68,92 Z" fill="{c["cm"]}" stroke="{c["cm"]}" stroke-width="1.5" stroke-linejoin="round"/>'
    o+=f'<path d="M68,92 V94 M63,95 Q65.5,98.5 68,94 Q70.5,98.5 73,95" fill="none" stroke="{c["cm"]}" stroke-width="1.8" stroke-linecap="round"/>'
    o+=gf('<path d="M116,66 C104,64 99,78 101,96 C102,106 111,107 114,99 Z"/><path d="M152,66 C164,64 169,78 167,96 C166,106 157,107 154,99 Z"/>', c['ear'], bg, 7, 3)
    o+=gf('<circle cx="134" cy="80" r="26"/>', c['dog'], bg, 7)
    o+=f'<ellipse cx="134" cy="92" rx="12" ry="9" fill="{c["muzzle"]}"/>'
    o+=f'<circle cx="124" cy="77" r="3.4" fill="{c["face"]}"/><circle cx="144" cy="77" r="3.4" fill="{c["face"]}"/>'
    o+=f'<ellipse cx="134" cy="87.5" rx="5" ry="3.6" fill="{c["dnose"]}"/>'
    o+=f'<path d="M134,90.5 V93 M129,94.5 Q131.5,98 134,93 Q136.5,98 139,94.5" fill="none" stroke="{c["dm"]}" stroke-width="1.8" stroke-linecap="round"/>'
    o+=gf('<path d="M28,104 H172 L164,166 Q163,172 157,172 H43 Q37,172 36,166 Z"/>', c['box'], bg, 8, 6)
    o+=gf('<ellipse cx="56" cy="104" rx="8.5" ry="6"/><ellipse cx="80" cy="104" rx="8.5" ry="6"/>', c['cat'], bg, 5)
    o+=gf('<ellipse cx="122" cy="104" rx="8.5" ry="6"/><ellipse cx="146" cy="104" rx="8.5" ry="6"/>', c['dog'], bg, 5)
    return o

def sym(c, w, label='Знак Опашко: котка и куче надничат от кутия'):
    return f'<svg width="{w}" height="{w*0.86:.1f}" viewBox="12 30 180 155" role="img" aria-label="{label}" style="display:block;flex:none">{symbol(c)}</svg>'
def word(size, color, ls='-0.02em'):
    return f'<span style="font-family:Nunito,sans-serif;font-weight:900;font-size:{size}px;line-height:.9;letter-spacing:{ls};color:{color}">опашко</span>'
def horiz(c, w, fs, color):
    return f'<div style="display:flex;align-items:center;gap:{fs*0.22:.0f}px">{sym(c,w)}{word(fs,color)}</div>'

def tile(title, desc, art, bg, h=230):
    return (f'<div style="background:#fff;border-radius:24px;overflow:hidden;display:flex;flex-direction:column">'
            f'<div style="background:{bg};height:{h}px;display:flex;align-items:center;justify-content:center;gap:14px;overflow:hidden">{art}</div>'
            f'<div style="padding:14px 18px;display:flex;flex-direction:column;gap:4px"><strong style="font-weight:900;font-size:17px">{title}</strong>'
            f'<span style="font-size:13.5px;line-height:1.45;color:{DK}">{desc}</span></div></div>')

changes=[('По-малко детайли','Махнах мустаци, език, ивици, тиксо и капаци. Остават кръг, триъгълник и капка — чете се и на 16 px.'),
 ('Плоски форми без контури','Вместо дебели контури — тънка „въздушна“ линия между формите. Изглежда модерно и се печата чисто.'),
 ('Ясни роли на цветовете','Котка — корал, куче — злато, кутия — петролено. 4 цвята вместо 8.'),
 ('Един шрифт','Nunito Black за името, Nunito за текстовете. Закръглен като формите в знака.'),
 ('Система, не една картинка','Знак, хоризонтално и вертикално лого, иконка и едноцветна версия за всяка употреба.'),
 ('Кутията повтаря логото','Ушите от знака стават ушички на кутията, опашката — лента за отваряне. Логото и продуктът са едно.')]
chg=''.join(f'<div style="display:flex;gap:14px"><span style="flex:none;width:32px;height:32px;border-radius:50%;background:{T};color:{CR};font-weight:900;display:flex;align-items:center;justify-content:center;font-size:15px">{i+1}</span>'
            f'<div style="display:flex;flex-direction:column;gap:3px"><strong style="font-size:17px;font-weight:900">{a}</strong><span style="font-size:14.5px;line-height:1.45;color:{DK}">{b}</span></div></div>' for i,(a,b) in enumerate(changes))

hero=(f'<div style="display:flex;flex-direction:column;align-items:center;gap:14px">{sym(COL,380)}{word(128,T)}'
      f'<span style="font-size:19px;font-weight:700;letter-spacing:.18em;text-transform:uppercase;color:{DK}">кутии за кучета и котки</span></div>')

def icon(sz):
    return (f'<div style="display:flex;flex-direction:column;align-items:center;gap:8px"><div style="width:{sz}px;height:{sz}px;border-radius:{sz*0.24:.0f}px;background:{CR};box-shadow:0 1px 6px rgba(29,92,99,.25);display:flex;align-items:center;justify-content:center">{sym(COL,sz*0.86)}</div>'
            f'<span style="font-size:12px;font-weight:800;color:{DK}">{sz} px</span></div>')
sizes='<div style="display:flex;align-items:flex-end;gap:22px">'+''.join(icon(s) for s in (96,64,40,24,16))+'</div>'

sw=[('Петролено',T,'кутия, текст'),('Корал',CO,'котка, бутони'),('Злато',GO,'куче'),('Масло',BU,'тиксо, акцент'),('Крем',CR,'фон')]
swatch='<div style="display:flex;gap:10px">'+''.join(f'<div style="display:flex;flex-direction:column;gap:5px;width:78px"><div style="height:70px;border-radius:14px;background:{h};border:1px solid rgba(29,92,99,.15)"></div><strong style="font-size:13px">{n}</strong><span style="font-size:11px;color:{DK}">{h}<br>{u}</span></div>' for n,h,u in sw)+'</div>'
font=(f'<div style="display:flex;flex-direction:column;gap:6px;align-items:flex-start;padding:0 18px">{word(54,T)}'
      f'<span style="font-size:13px;font-weight:700;color:{DK}">Nunito Black — името и заглавия</span>'
      f'<span style="font-size:20px;font-weight:600;color:{DK};margin-top:6px">Здравей, Луна!</span><span style="font-size:13px;font-weight:700;color:{DK}">Nunito — текстове</span></div>')

tape=(f'<div style="width:300px;height:62px;background:{BU};display:flex;align-items:center;justify-content:space-around">'
      +horiz(MONO(BU),52,30,T)+horiz(MONO(BU),52,30,T)+'</div>')

# unboxing arts
def ubox_out():
    return (f'<svg width="290" height="200" viewBox="0 0 290 200" role="img" aria-label="Крафт кутия отгоре с малко лого и жълто тиксо">'
            f'<rect x="20" y="20" width="250" height="160" rx="8" fill="{KR}" stroke="#C9A57A" stroke-width="2"/>'
            f'<rect x="20" y="86" width="250" height="28" fill="{BU}"/>'
            + ''.join(f'<g transform="translate({x} 88) scale(.15)">{symbol(MONO(BU))}</g>' for x in (34,94,154,214))
            + f'<g transform="translate(196 124) scale(.3)">{symbol(MONO(KR))}</g></svg>')
def ubox_in():
    return (f'<div style="width:270px;height:190px;background:{T};border-radius:12px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;position:relative;overflow:hidden">'
            + sym(REV,86) + f'<span style="font-weight:900;font-size:26px;color:{CR}">Здравей, Луна!</span>'
            f'<span style="font-size:13px;font-weight:600;color:{CR};opacity:.85">Тази кутия е подбрана специално за теб.</span></div>')
def ubox_cat():
    return (f'<svg width="270" height="200" viewBox="0 0 270 200" role="img" aria-label="Котешка къща: кутия с триъгълни ушички и кръгла вратичка">'
            f'<path d="M62,62 L70,20 L104,48 Z M208,62 L200,20 L166,48 Z" fill="{KR}" stroke="{T}" stroke-width="4" stroke-linejoin="round"/>'
            f'<rect x="50" y="48" width="170" height="140" rx="10" fill="{KR}" stroke="{T}" stroke-width="4"/>'
            f'<path d="M100,188 V140 A35,35 0 0,1 170,140 V188 Z" fill="{DK}"/>'
            f'<circle cx="122" cy="150" r="3.4" fill="{BU}"/><circle cx="146" cy="150" r="3.4" fill="{BU}"/>'
            f'<g transform="translate(66 60) scale(.3)">{symbol(MONO(KR))}</g>'
            f'<path d="M220,150 C250,146 258,118 246,96" fill="none" stroke="{CO}" stroke-width="9" stroke-linecap="round"/></svg>')
def ubox_dog():
    return (f'<svg width="270" height="200" viewBox="0 0 270 200" role="img" aria-label="Кутия за играчки с дръжки и надпис играчките на Рекс">'
            f'<path d="M44,60 C26,62 22,96 30,122 C34,132 46,130 48,118 Z M226,60 C244,62 248,96 240,122 C236,132 224,130 222,118 Z" fill="{RU}"/>'
            f'<rect x="44" y="50" width="182" height="138" rx="10" fill="{KR}" stroke="{T}" stroke-width="4"/>'
            f'<rect x="108" y="66" width="54" height="16" rx="8" fill="{DK}"/>'
            f'<text x="135" y="132" text-anchor="middle" font-family="Nunito, sans-serif" font-weight="900" font-size="22" fill="{T}">играчките</text>'
            f'<text x="135" y="160" text-anchor="middle" font-family="Nunito, sans-serif" font-weight="900" font-size="22" fill="{CO}">на Рекс</text>'
            f'<path d="M226,170 C246,160 254,140 254,114" fill="none" stroke="{GO}" stroke-width="9" stroke-linecap="round"/></svg>')

def label(t, sub):
    return f'<div style="display:flex;align-items:baseline;gap:16px"><span style="font-weight:900;font-size:26px">{t}</span><span style="font-size:15px;font-weight:600;color:{DK}">{sub}</span></div>'

html=f'''<!doctype html>
<html lang="bg">
<head>
<meta charset="utf-8">
<title>Опашко — професионално лого</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@600;700;800;900&amp;display=swap" rel="stylesheet">
<style>body{{margin:0}}</style>
</helmet>
<div style="width:1440px;height:2060px;box-sizing:border-box;padding:56px 64px;background:#F6EEE3;color:{T};font-family:'Nunito',system-ui,sans-serif;display:flex;flex-direction:column;gap:26px">
<header style="display:flex;justify-content:space-between;align-items:flex-end;gap:32px">
<div style="display:flex;flex-direction:column;gap:6px"><span style="font-weight:900;font-size:44px;line-height:1">Лого система — доработка като от дизайнер</span>
<span style="font-size:18px;font-weight:600;color:{DK}">Същата идея (котка и куче надничат от кутия), изчистена, за да се разпознава веднага и да изглежда скъпо</span></div>
</header>
<div style="display:grid;grid-template-columns:1.45fr 1fr;gap:26px;height:620px">
<div style="background:{CR};border-radius:28px;display:flex;align-items:center;justify-content:center">{hero}</div>
<div style="background:#fff;border-radius:28px;padding:30px 30px;display:flex;flex-direction:column;gap:18px"><span style="font-weight:900;font-size:24px">Какво промених и защо</span>{chg}</div>
</div>
{label('Версии на логото','една и съща форма навсякъде')}
<div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:24px">
{tile('Хоризонтално','За хедъра на сайта, имейли и фактури.',horiz(COL,104,60,T),CR)}
{tile('Обратно','Върху петролено: вътрешния капак, Instagram, банери.',horiz(REV,104,60,CR),T)}
{tile('Едноцветно на крафт','1 цвят флексо — най-евтиният печат за кутията.',horiz(MONO(KR),104,60,T),KR)}
{tile('Тиксо 48 мм','Петролено върху жълто. Кутията се разпознава още на прага.',tape,'#EFE6DA')}
</div>
<div style="display:grid;grid-template-columns:1.5fr 1.25fr 1fr;gap:24px">
{tile('Тест за малки размери','Знакът се разпознава и като иконка в браузъра (16 px).',sizes,CR,200)}
{tile('Цветове','Петроленото носи доверие, коралът и златото — топлина.',swatch,'#fff',200)}
{tile('Шрифт','Един закръглен шрифт, приятелски и четим.',font,'#fff',200)}
</div>
{label('Опаковката разказва същата история','за да е приятно още при отварянето')}
<div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:24px">
{tile('1 · На прага','Отвън: крафт, малко лого, жълто тиксо. Изглежда подреден, не крещи.',ubox_out(),'#EFE6DA',250)}
{tile('2 · Отваряш','Цветът е вътре: петролен капак с името на любимеца. Това е „уау“ моментът.',ubox_in(),'#EFE6DA',250)}
{tile('3 · Котешка къща','Ушите от логото са истински ушички, вратичката се изрязва по перфорация.',ubox_cat(),'#EFE6DA',250)}
{tile('4 · Кутия за играчки','Кучешката кутия става кутия за играчки — с дръжка и място за име.',ubox_dog(),'#EFE6DA',250)}
</div>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":1440,"height":2060}}}}'>
class Component extends DCLogic {{
  renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''
if __name__=="__main__": open(sys.argv[1],"w").write(html)
