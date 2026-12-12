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
    const ok=n.value.trim()&&em.value&&em.checkValidity();
    msg.hidden=true;
    if(!ok){show(err,T().fErr,'err');n.setAttribute('aria-invalid',!n.value.trim());em.setAttribute('aria-invalid',!(em.value&&em.checkValidity()));(n.value.trim()?em:n).focus();return}
    err.hidden=true;n.removeAttribute('aria-invalid');em.removeAttribute('aria-invalid');
    if(f.elements._gotcha&&f.elements._gotcha.value)return;
    if(!cfg.endpoint){show(msg,T().fNC+mailLink(),'warn');return}
    const fd=new FormData(f);const helps=[...f.querySelectorAll('input[name=w][type=checkbox]:checked')].map(c=>c.nextElementSibling.textContent.trim());
    if(helps.length){fd.delete('w');fd.append('help',helps.join(', '))}
    fd.append('language',document.documentElement.lang);fd.append('page',location.href);
    const label=btn.innerHTML;btn.disabled=true;btn.innerHTML=T().fSending;
    try{
      const r=await fetch(cfg.endpoint,{method:'POST',body:fd,headers:{Accept:'application/json'}});
      if(!r.ok)throw new Error(r.status);
      f.querySelectorAll('input:not([type=checkbox]):not([type=hidden]),textarea').forEach(i=>i.value='');
      f.querySelectorAll('input[type=checkbox]').forEach(i=>i.checked=false);
      show(msg,T().fOk,'ok');btn.hidden=true;opt.onDone&&opt.onDone();
    }catch(e){show(msg,T().fFail+mailLink(),'err')}
    finally{btn.disabled=false;btn.innerHTML=label}
  });
};
