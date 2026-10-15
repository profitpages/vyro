"""Vyro step 1 (idempotent): rebrand the forked Volta backbone (store-builder themes/volta/src) as Vyro, and bring back
Luna's activewear sections that Volta pruned (shop-the-look, size-guide, fit-chart, community-wall, movement-tabs),
with their CSS pulled from Luna's section-luna.css into assets/section-vyro-fit.css.
Usage: python rebrand.py [<luna-src-dir>]"""
import os, re, glob, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
os.chdir(ROOT)
LUNA = sys.argv[1] if len(sys.argv) > 1 else os.path.join('..', 'store-builder', 'themes', 'luna', 'src')

ren = {'assets/volta.css': 'assets/vyro.css', 'assets/section-volta-more.css': 'assets/section-vyro-more.css',
       'assets/section-volta.css': 'assets/section-vyro.css', 'assets/volta-harmony.css': 'assets/vyro-harmony.css',
       'assets/volta-sections.js': 'assets/vyro-sections.js', 'sections/volta-hero.liquid': 'sections/vyro-hero.liquid'}
for a, b in ren.items():
    if os.path.exists(a): os.replace(a, b)

files = [f for d in ('assets', 'sections', 'snippets', 'config', 'locales', 'layout', 'templates', 'blocks')
         for f in glob.glob(f'{d}/**/*', recursive=True) if os.path.isfile(f)]
subs = [('section-volta-more.css', 'section-vyro-more.css'), ('section-volta.css', 'section-vyro.css'),
        ('volta-harmony.css', 'vyro-harmony.css'), ('volta-sections.js', 'vyro-sections.js'), ("'volta.css'", "'vyro.css'"),
        ('VoltaCart', 'VyroCart'), ('VoltaFormatMoney', 'VyroFormatMoney'), ('VoltaBlocks', 'VyroBlocks'),
        ('volta-hero', 'vyro-hero'), ('Volta', 'Vyro'), ('VOLTA', 'VYRO'), ('volta', 'vyro')]
n = 0
for f in files:
    try: t = open(f, encoding='utf-8').read()
    except UnicodeDecodeError: continue
    o = t
    for a, b in subs: t = t.replace(a, b)
    if t != o:
        open(f, 'w', encoding='utf-8', newline='\n').write(t); n += 1
print('rebranded', n, 'files')

# Luna's activewear sections: their rules lived in section-luna.css.
def rules_for(css, prefixes):
    """Top-level rules and @media blocks whose selectors use one of the class prefixes."""
    out, i, pat = [], 0, re.compile(r'\.(' + '|'.join(prefixes) + r')(?![a-z0-9])')
    while i < len(css):
        j = css.find('{', i)
        if j < 0: break
        head = css[i:j].strip()
        depth, k = 1, j + 1
        while depth and k < len(css):
            depth += {'{': 1, '}': -1}.get(css[k], 0); k += 1
        body = css[j + 1:k - 1]
        if head.startswith('@media') or head.startswith('@supports'):
            inner = rules_for(body, prefixes)
            if inner: out.append(head + ' {\n' + '\n'.join('  ' + r for r in inner) + '\n}')
        elif pat.search(head):
            out.append(re.sub(r'\s+', ' ', head) + ' { ' + re.sub(r'\s*\n\s*', ' ', body.strip()) + ' }')
        i = k
    return out

if not os.path.exists('assets/section-vyro-fit.css'):
    src = open(os.path.join(LUNA, 'assets', 'section-luna.css'), encoding='utf-8').read()
    src = re.sub(r'/\*.*?\*/', '', src, flags=re.S)
    rules = rules_for(src, ['fchart', 'cwall', 'mtabs'])
    head = ('/* Vyro: fit chart, community wall and movement tabs (Luna\'s activewear sections, brought back for Vyro;\n'
            '   the Vyro look for them lives in section-vyro-more.css). */\n')
    open('assets/section-vyro-fit.css', 'w', encoding='utf-8', newline='\n').write(head + '\n'.join(rules) + '\n')
    print('section-vyro-fit.css:', len(rules), 'rules')
for s in ('fit-chart', 'community-wall', 'movement-tabs'):
    p = f'sections/{s}.liquid'
    t = open(p, encoding='utf-8').read()
    t2 = t.replace("'section-luna.css'", "'section-vyro-fit.css'")
    if t2 != t: open(p, 'w', encoding='utf-8', newline='\n').write(t2)
left = [f for f in files + glob.glob('sections/*.liquid') if os.path.isfile(f) and re.search(r'luna|volta', open(f, encoding='utf-8', errors='ignore').read(), re.I)]
print('still mentions luna/volta:', sorted(set(left)))
