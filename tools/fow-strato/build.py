#!/usr/bin/env python3
"""Bouwt het zelfstandige pakket voor festivalopwielen.nl uit concept/fow (origin/main).

Gebruik:  python3 build.py <repo> <uitvoermap>
Resultaat: website + beheer voor gewone webhosting met PHP 7.4 of hoger. Geen GitHub,
Cloudflare, Google-login of database nodig. De installatiecode wordt op het scherm
getoond en staat alleen versleuteld in het pakket.
"""
import io, json, os, re, secrets, shutil, subprocess, sys, tarfile
REPO, OUT = sys.argv[1], sys.argv[2].rstrip('/')
HIER = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://festivalopwielen.nl/'
SLOT = '<?php exit; ?>\n'
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT + '/beheer/prive/versies')
tmp = OUT + '.src'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
tar = subprocess.check_output(['git', '-C', REPO, 'archive', 'origin/main', 'concept/fow'])
tarfile.open(fileobj=io.BytesIO(tar)).extractall(tmp, filter='data')
src = tmp + '/concept/fow'
shutil.copytree(src + '/img', OUT + '/img'); shutil.copytree(HIER + '/fonts', OUT + '/fonts')
c = json.load(open(src + '/content.json', encoding='utf-8')); c['_door'] = 'beheer'
open(OUT + '/content.json', 'w', encoding='utf-8').write(json.dumps(c, ensure_ascii=False, indent=2) + '\n')

class Tekst:
    def __init__(s, t): s.t = t
    def sub(s, pat, rep, n=1):
        s.t, k = re.subn(pat, lambda m: rep, s.t, flags=re.S); assert k == n, (k, pat)
    def rep(s, a, b, n=1):
        assert s.t.count(a) == n, (s.t.count(a), a); s.t = s.t.replace(a, b)
GF = r'<link rel="preconnect" href="https://fonts.googleapis.com">\n.*?<link href="https://fonts.googleapis.com[^>]*>'

# ---------------------------------------------------------------- website
h = Tekst(open(src + '/index.html', encoding='utf-8').read())
h.sub(r'<meta name="robots"[^>]*>\n', '')
h.sub(r'<title>.*?</title>', '<title>@@TITEL@@</title>')
h.sub(r'<meta name="description"[^>]*>', f'''<meta name="description" content="@@OMSCHRIJVING@@" />
<link rel="canonical" href="{SITE}" />
<link rel="icon" type="image/png" href="img/logo-mark.png" />
<meta property="og:type" content="website" />
<meta property="og:locale" content="nl_NL" />
<meta property="og:url" content="{SITE}" />
<meta property="og:title" content="@@TITEL@@" />
<meta property="og:description" content="@@OMSCHRIJVING@@" />
<meta property="og:image" content="{SITE}img/hero.jpg" />''')
h.sub(GF, '<link href="fonts/fonts.css" rel="stylesheet">')
h.sub(r'<body class="locked">.*?<div id="site" class="hidden">', '<body>\n<div id="site">')
h.sub(r'<div class="conceptbar">.*?</div>\n', '')
h.sub(r'/\* -+ concept ribbon -+ \*/.*?(?=/\* -+ nav)', '')
h.sub(r'/\* -+ gate -+ \*/.*?(?=\.hidden\{)', '')
h.sub(r'<p class="disclaim">.*?</p>', '<p class="disclaim">Sfeerbeelden kunnen met AI gemaakt zijn.</p>')
h.sub(r"  var CODE='vanessa'.*?\n.*?\n", "  var INHOUD=@@INHOUD@@;\n")
# na PREVIEW: render ophangen aan het beheer, of meteen de inhoud tonen
h.sub(r"  function open_\(\)\{.*?\n  \}\n", "")
h.rep("    open_();\n  } else {", "  } else {")
h.sub(r"(?<=  \} else \{\n).*?\n  \}\n  document\.getElementById\('gform'\).*?\n  \}\);\n", "    render(INHOUD);\n  }\n")
h.sub(r'/\* =+ toegang =+ \*/', '/* ================= tonen ================= */')
h.rep("  }\n})();\n</script>", "  }\n  boot();\n})();\n</script>")
h.sub(r"(?<=    if\(!rendered\)\{\n).*?(?=      startStack\(\);)", '')
# lege onderdelen niet tonen
h.rep("function setText(el,v){\n    if(v==null) return;",
      "function setText(el,v){\n    if(v==null) return;\n    if(el.matches('.nav li a')) el.parentNode.style.display=String(v).trim()?'':'none';")
h.rep("if(v!=null) setMulti(el,v); });",
      "if(v!=null){ setMulti(el,v); var st=el.closest('.sticker'); if(st) st.style.display=String(v).trim()?'':'none'; } });")
h.rep("s.appendChild(mk('span','time',a.tijd||''));", "if(a.tijd) s.appendChild(mk('span','time',a.tijd));")
open(OUT + '/index.php', 'w', encoding='utf-8').write(h.t)
subprocess.check_call(['node', HIER + '/bake.js', OUT])
h = open(OUT + '/index.php', encoding='utf-8').read()
assert '<?' not in h
h = h.replace('@@TITEL@@', '<?= $titel ?>').replace('@@OMSCHRIJVING@@', '<?= $omschrijving ?>').replace('@@INHOUD@@', '<?= $inhoud ?>')
open(OUT + '/index.php', 'w', encoding='utf-8').write('''<?php
// De teksten en foto's staan in content.json; het beheer (/beheer/) past die aan.
$c = json_decode((string)@file_get_contents(__DIR__ . '/content.json'), true);
$t = function ($k, $anders) use ($c) {
    $v = trim((string)($c['algemeen'][$k] ?? ''));
    return htmlspecialchars($v !== '' ? $v : $anders, ENT_QUOTES, 'UTF-8');
};
$titel = $t('tabbladtitel', 'Festival op Wielen');
$omschrijving = $t('beschrijving', 'Festival op Wielen');
unset($c['_bijgewerkt'], $c['_door'], $c['_versie']);
$inhoud = json_encode($c, JSON_HEX_TAG | JSON_HEX_AMP | JSON_UNESCAPED_UNICODE) ?: 'null';
header('Content-Type: text/html; charset=utf-8');
header('Cache-Control: no-cache');
?>
''' + h)

# ---------------------------------------------------------------- beheer
b = Tekst(open(src + '/beheer/index.html', encoding='utf-8').read())
b.sub(GF, '<link href="../fonts/fonts.css" rel="stylesheet">')
b.sub(r'    <p>Hier pas je de teksten.*?<p class="fine"><a href="handleiding.html"', '''    <p id="loginIntro"></p>
    <div class="err" id="loginErr" hidden></div>
    <form id="loginForm">
      <div id="codeRow" hidden><label for="lCode">Installatiecode</label><input type="text" id="lCode" autocomplete="off" autocapitalize="characters" spellcheck="false"></div>
      <label for="lPw" id="lPwLabel">Wachtwoord</label><input type="password" id="lPw" autocomplete="current-password">
      <div id="pw2Row" hidden><label for="lPw2">Nog een keer hetzelfde wachtwoord</label><input type="password" id="lPw2" autocomplete="new-password"></div>
      <label class="toon"><input type="checkbox" id="lToon"> Laat zien wat ik typ</label>
      <button class="btn primary gbtn" id="loginBtn" type="submit">Inloggen</button>
    </form>
    <p class="fine" id="loginFine" style="margin-top:16px"></p>
    <p class="fine"><a href="handleiding.html"''')
b.rep('</style>\n</head>', '''#loginForm{text-align:left}
#loginForm label,.pwform label{display:block;font-weight:800;margin:12px 0 4px}
#loginForm input[type=text],#loginForm input[type=password],.pwform input{width:100%;font:inherit;font-size:18px;padding:12px 14px;border:3px solid var(--brown);border-radius:12px;background:#fff;color:var(--brown)}
#loginForm .toon{font-weight:600;font-size:15px;margin:10px 0 16px;cursor:pointer}
#loginForm .gbtn{width:100%;justify-content:center}
.edfoot{display:flex;flex-wrap:wrap;gap:8px;padding:18px 0 90px}
.versies{max-height:46vh;overflow:auto;margin:12px 0}
.versies>div{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:10px 2px;border-bottom:2px dashed rgba(75,42,24,.25)}
</style>
</head>''')
b.sub(r'  <div class="testmode".*?</div>\n', '')
b.rep("Website-inhoud ophalen…</div></div>\n", '''Website-inhoud ophalen…</div></div>
      <div class="edfoot">
        <button class="btn small" type="button" id="versiesBtn">🕘 Vorige versies</button>
        <button class="btn small" type="button" id="pwBtn">🔑 Wachtwoord wijzigen</button>
        <a class="btn small" href="handleiding.html" target="_blank" rel="noopener">📖 Handleiding</a>
        <button class="btn small" type="button" id="logoutBtn2">Uitloggen</button>
      </div>
''')
b.sub(r"var WORKER=.*?var LS_SESSION='fow_session', ", "var ")
b.sub(r"var TEST=.*?\n", "")
b.rep("f.src='../index.html?beheer='+Date.now();", "f.src='../?beheer='+Date.now();")
b.sub(r"/\* =+ inloggen =+ \*/.*?(?=function boot\(\)\{)", open(HIER + '/beheer-login.js', encoding='utf-8').read() + '\n')
b.rep("try{ localStorage.removeItem(LS_SESSION); }catch(x){} return showLogin(", "return showLogin(")
b.sub(r"function checkRemote\(\)\{.*?\n\}\n", '''function checkRemote(){
  return loadContent().catch(function(){ return null; });
}
''')
b.sub(r"function utf8b64\(s\)\{.*?\n", "")
b.sub(r"return blobToB64\(rec\.blob\)\.then\(function\(b64\)\{.*?\}\);\n", "files.push({naam:name,blob:rec.blob});\n")
b.sub(r"    setProgress\(45,'Opslaan op de website…'\);.*?(?=  \}\)\.then\(function\(j\)\{\n    if\(!j\|\|!j\.ok\))", '''    out._bijgewerkt=new Date().toISOString(); out._door=user;
    /* foto's één voor één, zodat een grote foto de rest niet tegenhoudt */
    return files.reduce(function(p,f,i){ return p.then(function(){
      setProgress(10+Math.round(75*i/files.length),'Foto '+(i+1)+' van '+files.length+' opslaan…');
      return blobToB64(f.blob).then(function(b64){ return api('foto',{naam:f.naam,base64:b64}); }).then(check);
    }); },Promise.resolve());
  }).then(function(){
    setProgress(90,'Teksten opslaan…');
    return api('publiceren',{content:JSON.stringify(out,null,2)+'\\n'});
''')
b.rep('''    if(!j||!j.ok){
      var e=new Error(j&&j.error||'opslaan mislukt'); e.status=j&&j._status; throw e;
    }
''', "    check(j);\n")
b.rep("$('#whoEmail').textContent=user;", "user='beheer'; $('#whoEmail').textContent='Ingelogd';")
b.rep("function watchLive(st){", '''function check(j){
  if(!j||!j.ok){ var e=new Error(j&&j.error||'opslaan mislukt'); e.status=j&&j._status; throw e; }
  return j;
}
function watchLive(st){''')
b.sub(r"<p>Je wijzigingen zijn opgeslagen\. Ze staan over.*?<div class=\"row\">", '''<p>Je wijzigingen staan nu op de website. Had je de website al open? Ververs dan even de pagina.</p>'+
      '<div class="row">''')
b.rep("    watchLive(out._bijgewerkt);\n", "")
b.sub(r"function watchLive\(st\)\{.*?\n\}\n", "")
b.rep("saveDraft(); $('#loginBtn').click();", "saveDraft(); location.reload();")
b.rep("Na 1 à 2 minuten staat het op de echte website.", "Het staat dan meteen op de echte website.")
b.rep("<p>Na het publiceren staat alles binnen <b>1 à 2 minuten</b> online.</p>", "<p>Na het publiceren staat alles <b>meteen</b> online.</p>")
b.rep("komt het op de echte website (na 1 à 2 minuten).", "komt het op de echte website.")
b.rep("'<h3>Waar wordt mijn werk bewaard?</h3>", "'<h3>Iets verkeerds gepubliceerd?</h3><p>Klik onder de onderdelen op <b>🕘 Vorige versies</b>. Je zet een eerdere versie klaar, bekijkt hem in het voorbeeld en publiceert hem opnieuw.</p>'+\n    '<h3>Waar wordt mijn werk bewaard?</h3>")
for w in ('explosionrockets', 'WORKER', 'TEST', 'LS_SESSION', 'googleapis', 'à 2 min', 'UPLOAD_DIR', 'CONTENT_PATH', 'liveState'):
    assert w not in b.t, w
open(OUT + '/beheer/index.html', 'w', encoding='utf-8').write(b.t)
shutil.copy(HIER + '/api.php', OUT + '/beheer/api.php')

# ---------------------------------------------------------------- handleiding
g = Tekst(open(src + '/beheer/handleiding.html', encoding='utf-8').read())
if 'fonts.googleapis.com' in g.t: g.sub(GF, '<link href="../fonts/fonts.css" rel="stylesheet">')
g.rep('en klik op <span class="k red">Inloggen met Google</span>.', 'en log in met je wachtwoord.')
g.rep('Na 1 à 2 minuten staat het online.', 'Het staat meteen online.')
g.sub(r'(?<=<h2 id="inloggen">1\. Inloggen</h2>\n).*?(?=  <h2 id="scherm">)', '''  <p>Ga naar het beheer. Bewaar dit adres als bladwijzer:</p>
  <p class="card" style="font-weight:900;font-size:18px;word-break:break-all">https://festivalopwielen.nl/beheer/</p>
  <p><b>De eerste keer</b> vul je de installatiecode in die je hebt gekregen en kies je zelf een wachtwoord van minstens 10 tekens. De code werkt daarna niet meer. Bewaar je wachtwoord goed, bijvoorbeeld in je telefoon of browser.</p>
  <p><b>Daarna</b> log je in met alleen je wachtwoord.</p>
  <figure><img src="img/01-inloggen.jpg" alt="Het inlogscherm met een vak voor het wachtwoord" loading="lazy" width="1200" height="724"><figcaption>Het inlogscherm.</figcaption></figure>
  <ul>
    <li>Je blijft 30 dagen ingelogd op hetzelfde apparaat. Uitloggen doe je rechtsboven, of onder de onderdelen.</li>
    <li>Een ander wachtwoord kies je onder de onderdelen met <span class="k">🔑 Wachtwoord wijzigen</span>. Andere apparaten worden dan uitgelogd.</li>
    <li>Na een paar foute pogingen moet je een kwartier wachten.</li>
    <li><b>Wachtwoord vergeten?</b> Teun kan het beheer opnieuw instellen. Je teksten en foto's blijven gewoon staan.</li>
  </ul>

''')
g.rep('Gelukt! Na 1 à 2 minuten verschijnt <b>✅ Staat online</b>.', 'Gelukt! Je wijzigingen staan online.')
g.sub(r'    <li>Het duurt <b>1 à 2 minuten</b>.*?</li>\n', '    <li>Je wijzigingen staan <b>meteen</b> op de website.</li>\n')
g.rep('<td>Geen paniek: pas het aan en publiceer opnieuw.</td>', '<td>Klik onder de onderdelen op <span class="k">🕘 Vorige versies</span>. Zet een eerdere versie klaar, bekijk hem in het voorbeeld en publiceer. De laatste 40 versies worden bewaard.</td>')
g.rep(', de achtergrondvideo, en zolang dit een conceptpagina is ook de toegangscode, de balk "Conceptpresentatie" en de kleine lettertjes onderaan.', ', de achtergrondvideo en de kleine lettertjes onderaan.')
g.rep('<p>Wacht 1 à 2 minuten en <b>ververs de pagina</b>.', '<p><b>Ververs de pagina</b>.')
for w in ('explosionrockets', 'à 2 min', 'Google</span>', 'Conceptpres', 'googleapis'): assert w not in g.t, w
open(OUT + '/beheer/handleiding.html', 'w', encoding='utf-8').write(g.t)
shutil.copytree(HIER + '/handleiding-img' if os.path.isdir(HIER + '/handleiding-img') else src + '/beheer/img', OUT + '/beheer/img')

# ---------------------------------------------------------------- installatiecode
ABC = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'
code = os.environ.get('FOW_CODE') or ''.join(secrets.choice(ABC) for _ in range(12))
hsh = subprocess.check_output(['php', '-r', 'echo password_hash(trim(fgets(STDIN)), PASSWORD_BCRYPT);'], input=code.encode()).decode()
open(OUT + '/beheer/prive/instellingen.php', 'w').write(SLOT + json.dumps({'code': hsh}))
open(OUT + '/beheer/prive/index.html', 'w').write(''); open(OUT + '/beheer/prive/versies/index.html', 'w').write('')
# ongebruikte beelden weglaten
used = json.dumps(c) + open(OUT + '/index.php', encoding='utf-8').read() + b.t
for root, _, fs in os.walk(OUT + '/img'):
    for f in fs:
        p = os.path.relpath(os.path.join(root, f), OUT)
        if p not in used: os.remove(os.path.join(OUT, p))
shutil.rmtree(tmp)
print('installatiecode:', '-'.join(code[i:i+4] for i in (0, 4, 8)))
