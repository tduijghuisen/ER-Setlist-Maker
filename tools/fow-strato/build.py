#!/usr/bin/env python3
"""Bouwt het live-pakket voor festivalopwielen.nl uit concept/fow (origin/main).

Gebruik:  python3 build.py <repo> <uitvoermap>
- haalt toegangscode, conceptbalk en noindex weg
- bakt de actuele content.json in de HTML (werkt zonder verbinding, leesbaar voor zoekmachines)
- leest daarna live de inhoud die via het beheer is gepubliceerd
"""
import io, json, os, re, shutil, subprocess, sys, tarfile
REPO, OUT = sys.argv[1], sys.argv[2]
LIVE = 'https://explosionrockets.com/concept/fow/'
SITE = 'https://festivalopwielen.nl/'
CMS = LIVE + 'beheer/'
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
tmp = OUT.rstrip('/') + '.src'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
tar = subprocess.check_output(['git', '-C', REPO, 'archive', 'origin/main', 'concept/fow'])
tarfile.open(fileobj=io.BytesIO(tar)).extractall(tmp, filter='data')
src = tmp + '/concept/fow'
shutil.copytree(src + '/img', OUT + '/img')
shutil.copy(src + '/content.json', OUT)
h = open(src + '/index.html', encoding='utf-8').read()
c = json.load(open(src + '/content.json', encoding='utf-8'))

def sub(pat, rep, flags=re.S):
    global h
    h, n = re.subn(pat, lambda m: rep, h, flags=flags)
    assert n == 1, (n, pat)
def rep(a, b):
    global h
    assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, b)
esc = lambda s: s.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')
t, d = esc(c['algemeen']['tabbladtitel'].strip()), esc(c['algemeen']['beschrijving'].strip())

sub(r'<meta name="robots"[^>]*>\n', '')
sub(r'<title>.*?</title>', f'<title>{t}</title>')
sub(r'<meta name="description"[^>]*>', f'''<meta name="description" content="{d}" />
<link rel="canonical" href="{SITE}" />
<link rel="icon" type="image/png" href="img/logo-mark.png" />
<meta property="og:type" content="website" />
<meta property="og:locale" content="nl_NL" />
<meta property="og:url" content="{SITE}" />
<meta property="og:title" content="{t}" />
<meta property="og:description" content="{d}" />
<meta property="og:image" content="{SITE}img/hero.jpg" />''')
sub(r'<body class="locked">.*?<div id="site" class="hidden">', '<body>\n<div id="site">')
sub(r'<div class="conceptbar">.*?</div>\n', '')
sub(r'/\* -+ concept ribbon -+ \*/.*?(?=/\* -+ nav)', '')
sub(r'<p class="disclaim">.*?</p>', '<p class="disclaim">Sfeerbeelden kunnen met AI gemaakt zijn.</p>')
# --- script: geen toegangscode, geen voorbeeldmodus, wel live inhoud
sub(r"  var CODE='vanessa'.*?\n.*?\n", f"  var LIVE='{LIVE}';   /* hier publiceert het beheer naartoe */\n")
sub(r'  /\* Voorbeeldmodus:.*?\}\)\(\);\n', '  var PREVIEW=false;\n')
rep("if(el.getAttribute('src')!==v.src) el.src=v.src;",
    "if(el.getAttribute('src')!==v.src) el.src=LIVE+v.src;")
sub(r"  function open_\(\)\{.*?\n  /\* =+ animaties",
"""  fetch(LIVE+'content.json?t='+Math.floor(Date.now()/60000),{cache:'no-store'})
    .then(function(r){ return r.ok?r.json():null; })
    .then(function(c){ if(c) render(c); })
    .catch(function(){ /* geen verbinding? dan blijft de ingebouwde tekst staan */ });

  /* ================= animaties""")
sub(r'/\* =+ toegang =+ \*/', '/* ================= actuele inhoud ================= */')
rep("  }\n})();\n</script>", "  }\n  boot();\n})();\n</script>")
sub(r"/\* -+ gate -+ \*/.*?(?=\.hidden\{)", '')
sub(r"(?<=    if\(!rendered\)\{\n).*?(?=      startStack\(\);)", '')
# lege menu-items niet tonen
rep("function setText(el,v){\n    if(v==null) return;",
    "function setText(el,v){\n    if(v==null) return;\n    if(el.matches('.nav li a')) el.parentNode.style.display=String(v).trim()?'':'none';")
# lege sticker en lege tijd in de line-up niet tonen
rep("if(v!=null) setMulti(el,v); });", "if(v!=null){ setMulti(el,v); var st=el.closest('.sticker'); if(st) st.style.display=String(v).trim()?'':'none'; } });")
rep("s.appendChild(mk('span','time',a.tijd||''));", "if(a.tijd) s.appendChild(mk('span','time',a.tijd));")
open(OUT + '/index.html', 'w', encoding='utf-8').write(h)
subprocess.check_call(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bake.js'), OUT])
os.makedirs(OUT + '/beheer')
open(OUT + '/beheer/index.html', 'w', encoding='utf-8').write(f'''<!doctype html>
<html lang="nl"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="0; url={CMS}"><title>Beheer</title></head>
<body><p><a href="{CMS}">Naar het beheer</a></p></body></html>
''')
# ongebruikte beelden weglaten
used = open(OUT + '/index.html', encoding='utf-8').read()
for root, _, files in os.walk(OUT + '/img'):
    for f in files:
        p = os.path.relpath(os.path.join(root, f), OUT)
        if p not in used: os.remove(os.path.join(OUT, p)); print('niet nodig:', p)
shutil.rmtree(tmp)
