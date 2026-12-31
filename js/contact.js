/* Shared contact logic for index.html and 2027/index.html.
   Usage: enforaForm(formEl, {t:()=>dict, onDone}) */
window.enforaForm=function(f,opt){
  const cfg=window.ENFORA_FORM||{endpoint:'',email:''};
  const $=id=>f.querySelector('[data-role="'+id+'"]');
  const btn=f.querySelector('button[type=submit]'),err=$('err'),msg=$('msg');
  const T=()=>opt.t();
  const show=(el,text,kind)=>{el.innerHTML=text;el.hidden=false;el.dataset.kind=kind||''};
  const mailLink=()=>cfg.email?` <a href="mailto:${cfg.email}">${cfg.email}</a>`:' <a href="https://www.instagram.com/enforastudio/" rel="noopener">Instagram @enforastudio</a>';
  f.addEventListener('submit',async ev=>{
    ev.preventDefault();
    const n=f.elements.name,em=f.elements.email;
    em.value=em.value.trim().toLowerCase();
    const lang=(document.documentElement.lang||'en').slice(0,2);
    const L={en:{web:'Please add your website, so we know what to look at.',bad:'Please check your email address.',did:d=>`Did you mean <b>${d}</b>? We've corrected it; send again if it's right.`},
             es:{web:'Escribe la dirección de tu web, para saber qué mirar.',bad:'Revisa tu email, parece que no es correcto.',did:d=>`¿Querías decir <b>${d}</b>? Lo hemos corregido; vuelve a enviar si es correcto.`},
             ca:{web:'Escriu l’adreça del teu web, per saber què mirar.',bad:'Revisa el teu correu, sembla que no és correcte.',did:d=>`Volies dir <b>${d}</b>? L'hem corregit; torna a enviar si és correcte.`}}[lang]||null;
    const w=f.elements.website;
    if(w&&w.required){w.value=w.value.trim();const bad=!/^\S+\.\S{2,}$/.test(w.value);w.setAttribute('aria-invalid',bad);if(bad){msg.hidden=true;show(err,(L||{web:T().fErr}).web,'err');w.focus();return}}
    const re=/^[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}$/;
    const TYPO={'gmial.com':'gmail.com','gmai.com':'gmail.com','gmal.com':'gmail.com','gmail.co':'gmail.com','gmail.es':'gmail.com','gamil.com':'gmail.com','hotmial.com':'hotmail.com','hotmal.com':'hotmail.com','hotmail.co':'hotmail.com','outlok.com':'outlook.com','yahooo.com':'yahoo.com','yaho.com':'yahoo.com','icloud.co':'icloud.com','iclod.com':'icloud.com'};
    const dom=em.value.split('@')[1]||'';
    if(TYPO[dom]&&!f.dataset.fixed){em.value=em.value.replace(/@.*/,'@'+TYPO[dom]);f.dataset.fixed='1';show(err,L?L.did(em.value):T().fErr,'err');em.focus();return}
    const ok=n.value.trim()&&em.value&&re.test(em.value);
    if(n.value.trim()&&em.value&&!re.test(em.value)&&L){msg.hidden=true;show(err,L.bad,'err');em.setAttribute('aria-invalid','true');em.focus();return}
    msg.hidden=true;
    if(!ok){show(err,T().fErr,'err');n.setAttribute('aria-invalid',!n.value.trim());em.setAttribute('aria-invalid',!(em.value&&re.test(em.value)));(n.value.trim()?em:n).focus();return}
    err.hidden=true;n.removeAttribute('aria-invalid');em.removeAttribute('aria-invalid');
    if(f.elements._gotcha&&f.elements._gotcha.value)return;
    if(!cfg.endpoint){show(msg,T().fNC+mailLink(),'warn');return}
    const fd=new FormData(f);const helps=[...f.querySelectorAll('input[name=w][type=checkbox]:checked')].map(c=>c.nextElementSibling.textContent.trim());
    if(helps.length){fd.delete('w');fd.append('help',helps.join(', '))}
    fd.append('language',document.documentElement.lang);fd.append('page',location.href);
    const label=btn.innerHTML;btn.disabled=true;btn.innerHTML=T().fSending;
    try{
      const r=await fetch(cfg.endpoint,{method:'POST',body:new URLSearchParams(fd),headers:{Accept:'application/json'}});
      if(!r.ok)throw new Error(r.status);
      f.querySelectorAll('input:not([type=checkbox]):not([type=hidden]),textarea').forEach(i=>i.value='');
      f.querySelectorAll('input[type=checkbox]').forEach(i=>i.checked=false);
      show(msg,T().fOk,'ok');btn.hidden=true;f.classList.add('sent');msg.scrollIntoView({block:'center'});opt.onDone&&opt.onDone();
    }catch(e){show(msg,T().fFail+mailLink(),'err')}
    finally{btn.disabled=false;btn.innerHTML=label}
  });
};
