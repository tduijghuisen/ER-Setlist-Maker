// Vult de HTML met content.json en schrijft het resultaat als gewone tekst terug.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{
  const out=process.argv[2],f=path.join(out,'index.html');
  const src=fs.readFileSync(f,'utf8'),json=fs.readFileSync(path.join(out,'content.json'),'utf8');
  const a=src.indexOf('<div id="site">'),b=src.indexOf('</div><!-- /site -->');
  if(a<0||b<0) throw Error('site-blok niet gevonden');
  const br=await chromium.launch(),p=await br.newPage();
  // boot() uit: alleen vullen, niets animeren
  const page=src.replace('\n  boot();\n})();','\n  window.__render=render;\n})();').replace("fetch(LIVE+","fetch('http://fow.test/x'+");
  await p.route('**/*',r=>r.request().url()==='http://fow.test/'?r.fulfill({contentType:'text/html',body:page}):r.abort());
  await p.goto('http://fow.test/');
  const html=await p.evaluate(c=>{
    window.__render(c);
    document.querySelectorAll('h2.sec').forEach(h=>{const t=h.dataset.raw;h.textContent=t;h.removeAttribute('data-raw');});
    document.querySelectorAll('.stack li').forEach(l=>l.removeAttribute('class'));
    // foto's die via het beheer zijn geplaatst staan ook lokaal in het pakket
    document.querySelectorAll('[data-ci]').forEach(i=>i.setAttribute('src',i.getAttribute('src').replace(/^https:\/\/explosionrockets\.com\/concept\/fow\//,'')));
    document.querySelectorAll('[style=""]').forEach(e=>e.removeAttribute('style'));
    return document.getElementById('site').innerHTML;
  },JSON.parse(json));
  await br.close();
  fs.writeFileSync(f,src.slice(0,a)+'<div id="site">'+html+src.slice(b));
})().catch(e=>{console.error(e);process.exit(1)});
