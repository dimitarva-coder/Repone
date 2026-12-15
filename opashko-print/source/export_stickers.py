import os, json, stickers
OUT = '/home/user/Repone/opashko-print/04-lepenki-stickers'
PV = '/home/user/Repone/opashko-print/previews'
os.makedirs(OUT, exist_ok=True)
jobs = []
for name, fn, desc in stickers.STICKERS:
    s, (w, h) = stickers.sticker_svg(fn, title=desc)
    p = os.path.join(OUT, 'lepenka-' + name); open(p + '.svg', 'w').write(s)
    jobs.append((p + '.svg', p + '.pdf', None, w, h))
    s2, _ = stickers.sticker_svg(fn, with_cut=False, title=desc)
    pp = os.path.join(PV, 'lepenka-' + name); open(pp + '.svg', 'w').write(s2)
    jobs.append((pp + '.svg', None, pp + '.png', w, h))
for name, fn in stickers.STAMPS:
    s, (w, h) = stickers.sticker_svg(fn, bleed=1, with_cut=False, title='Печат Ø30 мм, 1 цвят')
    p = os.path.join(OUT, name); open(p + '.svg', 'w').write(s)
    jobs.append((p + '.svg', p + '.pdf', p + '.png', w, h))
for pet in ('cat', 'dog'):
    s, (w, h) = stickers.placement(pet, 'M')
    p = os.path.join(OUT, f'razpolozhenie-M-{"kotka" if pet=="cat" else "kuche"}'); open(p + '.svg', 'w').write(s)
    jobs.append((p + '.svg', p + '.pdf', p + '.png', w, h))
json.dump(jobs, open('/tmp/claude-0/-home-user-Repone/13b07cc7-08b3-5f9a-a40b-488bceaf092a/scratchpad/sjobs.json', 'w'))
print(len(jobs))
