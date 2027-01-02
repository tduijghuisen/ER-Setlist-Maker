/* ============ inloggen ============ */
var setup=false;
function api(doe,body,query){
  var o={credentials:'same-origin',cache:'no-store',headers:{'X-Fow':'1'}};
  if(body){ o.method='POST'; o.headers['Content-Type']='application/json'; o.body=JSON.stringify(body); }
  return fetch('api.php?do='+doe+(query||''),o).then(function(r){
    return r.json().catch(function(){ return {ok:false,error:'geen antwoord van de server ('+r.status+')'}; }).then(function(j){ j._status=r.status; return j; });
  });
}
function showLogin(err){
  $('#app').hidden=true; $('#login').hidden=false;
  $('#codeRow').hidden=$('#pw2Row').hidden=!setup;
  $('#loginIntro').innerHTML=setup
    ? 'Welkom! Dit is de eerste keer. Vul de <b>installatiecode</b> in en kies zelf een wachtwoord van minstens 10 tekens.'
    : 'Hier pas je de teksten en foto\'s van de <b>Festival op Wielen</b>-website aan.';
  $('#lPwLabel').textContent=setup?'Kies een wachtwoord':'Wachtwoord';
  $('#lPw').autocomplete=setup?'new-password':'current-password';
  $('#loginBtn').textContent=setup?'Wachtwoord instellen':'Inloggen';
  $('#loginFine').textContent=setup?'De code werkt maar één keer. Bewaar je wachtwoord goed.':'Wachtwoord vergeten? Neem contact op met Teun.';
  var e=$('#loginErr'); e.hidden=!err; e.textContent=err||'';
}
function loginMelding(j){
  return {'code onjuist':'De installatiecode klopt niet. Kijk hem nog eens na.',
    'wachtwoord onjuist':'Het wachtwoord klopt niet. Probeer het nog een keer.',
    'wachtwoord te kort':'Kies een wachtwoord van minstens 10 tekens.',
    'wachtwoord te lang':'Dit wachtwoord is te lang. Kies een korter wachtwoord.',
    'te vaak':'Te veel pogingen. Wacht een kwartier en probeer het opnieuw.',
    'al ingesteld':'Er is al een wachtwoord gekozen. Ververs de pagina en log in.'}[j.error]
    || 'Dat is niet gelukt. Probeer het nog een keer; blijft het misgaan, laat het Teun weten. ('+(j.error||'onbekend')+')';
}
$('#lToon').onchange=function(){ var t=this.checked?'text':'password'; $('#lPw').type=t; $('#lPw2').type=t; };
$('#loginForm').onsubmit=function(e){
  e.preventDefault();
  var pw=$('#lPw').value;
  if(setup && pw!==$('#lPw2').value) return showLogin('De twee wachtwoorden zijn niet hetzelfde.');
  var b=$('#loginBtn'); b.disabled=true;
  api(setup?'instellen':'inloggen',setup?{code:$('#lCode').value,wachtwoord:pw}:{wachtwoord:pw}).then(function(j){
    b.disabled=false;
    if(!j.ok) return showLogin(loginMelding(j));
    $('#lPw').value=$('#lPw2').value=$('#lCode').value=''; boot();
  }).catch(function(){ b.disabled=false; showLogin('Geen verbinding. Controleer je internet en probeer het opnieuw.'); });
};
$('#logoutBtn').onclick=$('#logoutBtn2').onclick=function(e){
  e.preventDefault();
  if(totalChanges() && !confirm('Je hebt nog wijzigingen die niet gepubliceerd zijn. Die blijven op dit apparaat bewaard. Toch uitloggen?')) return;
  api('uitloggen',{}).then(function(){ location.reload(); });
};

/* ============ wachtwoord wijzigen ============ */
$('#pwBtn').onclick=function(){
  modal('<h2>Wachtwoord wijzigen</h2><div class="err" id="pErr" hidden></div><form class="pwform" id="pForm">'+
    '<label for="pOud">Je huidige wachtwoord</label><input type="password" id="pOud" autocomplete="current-password">'+
    '<label for="pNw">Nieuw wachtwoord (minstens 10 tekens)</label><input type="password" id="pNw" autocomplete="new-password">'+
    '<label for="pNw2">Nog een keer het nieuwe wachtwoord</label><input type="password" id="pNw2" autocomplete="new-password">'+
    '<div class="row"><button type="button" class="btn" id="mNo">Annuleren</button><button type="submit" class="btn primary">Wijzigen</button></div></form>');
  $('#mNo').onclick=closeModal;
  function err(t){ var e=$('#pErr'); e.hidden=false; e.textContent=t; }
  $('#pForm').onsubmit=function(ev){
    ev.preventDefault();
    if($('#pNw').value!==$('#pNw2').value) return err('De twee nieuwe wachtwoorden zijn niet hetzelfde.');
    api('wachtwoord',{oud:$('#pOud').value,nieuw:$('#pNw').value}).then(function(j){
      if(!j.ok) return err(j.error==='wachtwoord onjuist'?'Je huidige wachtwoord klopt niet.':loginMelding(j));
      closeModal(); toast('Je wachtwoord is gewijzigd.');
    }).catch(function(){ err('Geen verbinding. Probeer het opnieuw.'); });
  };
};

/* ============ vorige versies ============ */
$('#versiesBtn').onclick=function(){
  api('versies').then(check).then(function(j){
    modal('<h2>Vorige versies</h2><p>Kies een versie om hem klaar te zetten. Je ziet hem dan in het voorbeeld. Pas als je op <b>Publiceren</b> klikt, komt hij op de website.</p>'+
      (j.versies.length?'<div class="versies">'+j.versies.map(function(v,i){
        return '<div><span>Versie van '+esc(fmtDate(v.van)||'onbekende datum')+'</span><button type="button" class="btn small" data-v="'+i+'">Klaarzetten</button></div>'; }).join('')+'</div>'
        :'<p class="fine">Er zijn nog geen vorige versies. Die ontstaan zodra je iets publiceert.</p>')+
      '<div class="row"><button type="button" class="btn" id="mNo">Sluiten</button></div>');
    $('#mNo').onclick=closeModal;
    $$('[data-v]').forEach(function(b){ b.onclick=function(){
      if(totalChanges() && !confirm('Je hebt wijzigingen die nog niet gepubliceerd zijn. Die raak je kwijt als je deze versie klaarzet. Doorgaan?')) return;
      api('versie',null,'&id='+encodeURIComponent(j.versies[+b.dataset.v].id)).then(check).then(function(r){
        draft=JSON.parse(r.content); draft._bijgewerkt=base._bijgewerkt; draft._door=base._door;
        closeModal(); touched(); renderSections(); renderPreview(); updateStatus();
        toast(totalChanges()?'De oude versie staat klaar. Bekijk hem en klik op Publiceren.':'Deze versie is gelijk aan wat nu online staat.');
      }).catch(function(){ toast('Die versie kon niet worden opgehaald.'); });
    }; });
  }).catch(function(e){ if(e&&e.status===401) return showLogin('Je bent uitgelogd. Log opnieuw in.'); toast('De versies konden niet worden opgehaald.'); });
};

/* ============ starten ============ */
function loadContent(){
  return api('lezen').then(function(j){
    if(j._status===401) throw {login:true};
    return JSON.parse(check(j).content);
  });
}
function start(){
  /* een wachtwoord nooit onversleuteld versturen */
  if(location.protocol!=='https:' && !/^(localhost|127\.0\.0\.1)$/.test(location.hostname)){
    location.replace('https://'+location.host+location.pathname); return;
  }
  api('status').then(function(j){
    if(!j.ok) return showLogin('Het beheer werkt nog niet. Draait PHP op deze webspace? ('+(j.error||'onbekend')+')');
    setup=!j.ingesteld;
    if(j.mist.length) return showLogin('Het beheer kan niet opslaan in: '+j.mist.join(', ')+'. Laat het Teun weten.');
    if(j.ingelogd) return boot();
    showLogin();
  }).catch(function(){ showLogin('Geen verbinding. Controleer je internet en probeer het opnieuw.'); });
}
