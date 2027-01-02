// Zet de actuele inhoud ook als gewone tekst in de HTML (voor bezoekers zonder JavaScript).
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{
  const out=process.argv[2],f=path.join(out,'index.php');
  const src=fs.readFileSync(f,'utf8'),json=fs.readFileSync(path.join(out,'content.json'),'utf8');
  const a=src.indexOf('<div id="site">'),b=src.indexOf('</div><!-- /site -->');
  if(a<0||b<0) throw Error('site-blok niet gevonden');
  const br=await chromium.launch(),p=await br.newPage();
  const page=src.replace('\n  boot();\n})();','\n})();').replace('@@INHOUD@@',()=>json.replace(/</g,'\\u003c'));
  await p.route('**/*',r=>r.request().url()==='http://fow.test/'?r.fulfill({contentType:'text/html',body:page}):r.abort());
  await p.goto('http://fow.test/');
  const html=await p.evaluate(()=>{
    document.querySelectorAll('h2.sec').forEach(h=>{h.textContent=h.dataset.raw;h.removeAttribute('data-raw');});
    document.querySelectorAll('.stack li').forEach(l=>l.removeAttribute('class'));
    document.querySelectorAll('[style=""]').forEach(e=>e.removeAttribute('style'));
    return document.getElementById('site').innerHTML;
  });
  await br.close();
  if(html.includes('Drukwerk')) throw Error('inhoud niet gevuld');
  fs.writeFileSync(f,src.slice(0,a)+'<div id="site">'+html+src.slice(b));
})().catch(e=>{console.error(e);process.exit(1)});
