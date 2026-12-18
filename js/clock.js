/* Barcelona local time in the footer */
(function(){
  var els=document.querySelectorAll('[data-bcn]');if(!els.length||!window.Intl)return;
  var f;try{f=new Intl.DateTimeFormat(document.documentElement.lang||'en',{weekday:'short',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23',timeZone:'Europe/Madrid'})}catch(e){return}
  function tick(){var p={};f.formatToParts(new Date()).forEach(function(x){p[x.type]=x.value});
    var s=p.weekday.replace('.','')+' '+p.hour+':'+p.minute+':'+p.second;
    els.forEach(function(e){e.textContent=s;e.hidden=false});
    setTimeout(tick,1000-Date.now()%1000)}
  tick();
})();
