/* Undone booking. Same logic as Sol de Mar, with its own look.
 * Small template engine: renders the [data-live] blocks of the page from renderVals().
 * Simulated booking: nothing is reserved or sent. Dates stay in this browser (localStorage). */
(function () {
'use strict';
class DCLogic {
  constructor(p) { this.props = p || {}; }
  setState(u, cb) { const n = typeof u === 'function' ? u(this.state) : u; if (n) this.state = Object.assign({}, this.state, n); this.paint && this.paint(); cb && cb(); }
}
class Component extends DCLogic {
constructor(p){super(p);const t=new Date();t.setHours(0,0,0,0);this.today=t;const a=this.add(t,24),b=this.add(a,3);let s={};
 try{s=JSON.parse(localStorage.getItem('undone-booking')||'{}')||{}}catch(e){}
 const ok=s.i&&s.o&&this.par(s.i)>=t&&this.par(s.o)>this.par(s.i);
 const i=ok?s.i:this.iso(a),o=ok?s.o:this.iso(b),d=this.par(i);
 this.state={i,o,y:d.getFullYear(),m:d.getMonth(),step:0,g:s.g||2,k:s.k||0,dog:Number(s.dog)||0,room:(window.UNDONE_ROOM||''),xs:{},name:'',name2:'',email:'',req:'',err:'',tip:'',info:'',pane:''};
 this.calRef=e=>{this.cal=e};this.dlgRef=e=>{this.dlg=e}}
add(d,n){const x=new Date(d);x.setDate(x.getDate()+n);return x}
iso(d){const p=n=>String(n).padStart(2,'0');return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())}
par(s){const q=s.split('-').map(Number);return new Date(q[0],q[1]-1,q[2])}
fmt(s){return s?this.par(s).toLocaleDateString('en-GB',{day:'numeric',month:'short'}):'Choose'}
long(s){return s?this.par(s).toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long'}).replace(',',''):'Choose'}
gbp(n){return '\u00a3'+n.toLocaleString('en-GB')}
nights(){const s=this.state;return s.i&&s.o?Math.round((this.par(s.o)-this.par(s.i))/864e5):0}
rooms(){return [['Button',160,2,'Rooms 1 to 4. Double bed, 18 m\u00b2','img/smallbed.webp'],['Ribbon',210,2,'Rooms 5 to 8. King-size bed, 26 m\u00b2','img/wide.webp'],['Bow',290,4,'Room 9, upstairs. King-size bed and sofa bed, 38 m\u00b2','img/top.webp']]}
about(k){const z={"room": "img/room.webp", "bow": "img/bow.webp", "smallbed": "img/smallbed.webp", "smallbath": "img/smallbath.webp", "lakebath": "img/lakebath-blue.webp", "lamp": "img/lamp.webp", "wide": "img/wide.webp", "view": "img/view.webp", "top": "img/top.webp", "topsofa": "img/topsofa.webp", "topbed": "img/topbed.webp"},F={
 Button:['On the ground floor, with the reeds just outside the window. Dogs are welcome.',[[z.room,'The Button room with a window over the lake'],[z.smallbed,'Bed under the window'],[z.smallbath,'Stone bathroom with a round mirror']],[['Size','18 m\u00b2'],['Sleeps','2'],['Bed','Double'],['View','The lake'],['Bathroom','Walk-in shower']]],
 Ribbon:['On the ground floor, with the widest view of the water and a desk by the window.',[[z.wide,'The Ribbon room with a wide window'],[z.view,'The lake from the bed'],[z.lakebath,'Stone bathroom with a walk-in shower']],[['Size','26 m\u00b2'],['Sleeps','2'],['Bed','King-size'],['View','The lake, from the bed'],['Bathroom','Walk-in shower']]],
 Bow:['Upstairs, with two windows full of lake. The sofa turns into a bed for two more.',[[z.top,'The Bow room with two windows over the lake'],[z.topsofa,'Sofa and a low round table'],[z.topbed,'Bed and reading lamp']],[['Size','38 m\u00b2'],['Sleeps','4'],['Bed','King-size and sofa bed'],['View','The lake, from two windows'],['Bathroom','Walk-in shower']]]}[k];
 return {x:F[0],ph:F[1].map(p=>({s:p[0],a:p[1]})),fa:F[2].map(f=>({a:f[0],b:f[1]}))}}
extras(){return [['tray','Champagne and cheese',55,'On a silver tray, in your room','img/tray.webp'],['supper','Supper for two',70,'In the restaurant, Thursday to Sunday','img/food.webp'],['picnic','Picnic for the boat',38,'Sandwiches, soup in a flask and something sweet','img/row.webp'],['late','Late check-out',30,'Keep the room until 2 pm','img/bow.webp']]}
fits(r){const s=this.state;return s.g+s.k<=r[2]&&(!s.dog||r[0]==='Button')}
save(){const s=this.state,j=JSON.stringify({i:s.i,o:s.o,g:s.g,k:s.k,dog:s.dog});if(!s.o||j===this.last)return;if(this.last)try{localStorage.setItem('undone-booking',j)}catch(e){}this.last=j}
top(){setTimeout(()=>{if(!this.dlg||!this.dlg.open)return;const h=this.dlg.querySelector('h2');if(h)h.focus({preventScroll:true});this.dlg.scrollTop=0},40)}
open(step,room){this.setState(s=>({step,err:'',...(room?{room}:{})}),()=>{if(step===1)this.settle();if(this.dlg&&!this.dlg.open){this.dlg.showModal();this.top();if(this.phone())try{history.pushState({bk:1},'')}catch(e){}}})}
phone(){return matchMedia('(max-width:760px)').matches}
settle(){const c=this.rooms().find(x=>x[0]===this.state.room);if(c&&!this.fits(c))this.setState({room:''})}
none(){const s=this.state;return !this.rooms().some(r=>this.fits(r))?(s.dog?'Dogs stay in the Button rooms, which sleep two.':'Our biggest room sleeps four.'):''}
pick(v){this.setState(s=>!s.i||s.o||v<=s.i?{i:v,o:'',err:''}:{o:v,err:'',pane:''})}
next(){const s=this.state;
 if(s.step===0){if(!(this.nights()>0))return this.setState({err:'Choose a departure after your arrival.'});const n=this.none();if(n)return this.setState({err:n});this.settle()}
 if(s.step===1){const n=this.none();if(n)return this.setState({err:n});if(!s.room)return this.setState({err:'Please choose a room.'})}
 if(s.step===3){const v=s.email.trim().toLowerCase();if(!s.name.trim())return this.setState({err:'Please add your name.'});
  if(!/^[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}$/.test(v)||v.includes('..'))return this.setState({err:'Check your email: it needs to look like name@domain.com.'});
  const q=v.split('@'),f={'gmial.com':'gmail.com','gmai.com':'gmail.com','gmail.co':'gmail.com','gmail.es':'gmail.com','gamil.com':'gmail.com','hotmial.com':'hotmail.com','hotmail.co':'hotmail.com','hotmai.com':'hotmail.com','yahoo.co':'yahoo.com','outlok.com':'outlook.com','icloud.co':'icloud.com'}[q[1]];
  if(f&&s.tip!==v)return this.setState({tip:v,email:q[0]+'@'+f,err:'Did you mean '+q[0]+'@'+f+'?'})}

 if(s.step===3)try{localStorage.setItem('undone-stay',JSON.stringify({i:s.i,o:s.o,g:s.g,k:s.k,dog:s.dog,room:s.room,xs:s.xs,name:s.name.trim(),name2:s.name2.trim()}))}catch(e){}
 this.setState({step:s.step+1,err:''});this.top()}
renderVals(){this.save();const s=this.state,n=this.nights();
 const mon=o=>{const f=new Date(s.y,s.m+o,1),y=f.getFullYear(),m=f.getMonth(),l=(f.getDay()+6)%7,c=new Date(y,m+1,0).getDate(),days=[];
  for(let j=0;j<l;j++)days.push({n:'',cls:'dy bl',off:true,lab:'',on:false,pick:()=>{}});
  for(let j=1;j<=c;j++){const d=new Date(y,m,j),v=this.iso(d),e=v===s.i||v===s.o;days.push({n:String(j),cls:'dy'+(e?' end':s.o&&v>s.i&&v<s.o?' mid':''),off:d<this.today,on:e,lab:d.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric'}),pick:()=>this.pick(v)})}
  return {name:f.toLocaleDateString('en-GB',{month:'long',year:'numeric'}),days}};
 const mv=k=>()=>this.setState(q=>{const f=new Date(q.y,q.m+k,1);return {y:f.getFullYear(),m:f.getMonth()}});
 const R=this.rooms(),cur=R.find(r=>r[0]===s.room),X=this.extras(),xs=X.filter(x=>s.xs[x[0]]),dog=s.dog*15*n;
 const nt=n===1?'1 night':n+' nights',set=k=>e=>this.setState({[k]:e.target.value,err:''});
 const ppl=s.g+(s.g===1?' adult':' adults')+(s.k?', '+s.k+(s.k===1?' child':' children'):'');
 const lines=[{a:this.fmt(s.i)+' to '+(s.o?this.fmt(s.o):'...'),b:n?nt:''},...(cur?[{a:s.room,b:this.gbp(cur[1]*n)}]:[]),...xs.map(x=>({a:x[1],b:this.gbp(x[2])})),...(s.dog?[{a:s.dog===1?'1 dog':s.dog+' dogs',b:this.gbp(dog)}]:[]),{a:ppl,b:''}];
 const showCal=()=>{const d=this.par(s.i);this.setState({y:d.getFullYear(),m:d.getMonth()});if(this.cal&&!this.cal.open){this.cal.showModal();const h=this.cal.querySelector('.ct');if(h)h.focus({preventScroll:true})}};
 /* Phone, first screen: the calendar opens under the dates. Changing only the departure keeps the arrival, and closing half-way brings the old dates back. */
 const undo=()=>{const p=this.old;this.old=null;return p&&p.o&&!s.o?p:{}};
 const askDate=out=>()=>{const back=undo(),i=back.i||s.i,o=back.o||s.o,d=this.par(i),shut=s.pane===(out?'out':'in');
  if(shut)return this.setState({...back,pane:''});
  this.old={i,o};this.setState({i,o:out?'':o,y:d.getFullYear(),m:d.getMonth(),pane:out?'out':'in',err:''},()=>{const c=this.dlg&&this.dlg.querySelector('.mons');if(c&&c.scrollIntoView)c.scrollIntoView({block:'nearest',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'})})};
 const heads=s.g+s.k;
 const who=s.name.trim()||'Katie',two=s.name2.trim(),lab=['Dates','Room','Extras','Your details'];
 return {calRef:this.calRef,dlgRef:this.dlgRef,months:[mon(0),mon(1)],prevM:mv(-1),nextM:mv(1),noPrev:s.y===this.today.getFullYear()&&s.m===this.today.getMonth(),
 inTxt:this.fmt(s.i),outTxt:this.fmt(s.o),openIn:showCal,openOut:showCal,calLab:s.i&&!s.o?'Now choose when you leave':'Choose when you arrive',range:n?this.fmt(s.i)+' to '+this.fmt(s.o)+', '+nt:'From '+this.fmt(s.i),
 ask:s.step===0?'ask'+(s.pane==='in'||s.pane==='out'?' dates':''):'',inLong:this.long(s.i),outLong:this.long(s.o),askIn:askDate(false),askOut:askDate(true),inCls:s.pane&&s.o||s.pane==='in'&&!s.o&&!s.i?'now':'',outCls:s.pane&&!s.o?'now':'',inOpen:String(s.pane==='in'),outOpen:String(s.pane==='out'),
 goBack:()=>s.step>0&&s.step<4?(this.setState({step:s.step-1,err:''}),this.top()):this.dlg.close(),
 whoTxt:heads+(heads===1?' guest':' guests')+(s.dog?', '+s.dog+(s.dog===1?' dog':' dogs'):''),whoOpen:String(s.pane==='who'),whoCls:'who'+(s.pane==='who'?' on':''),askWho:()=>this.setState({pane:s.pane==='who'?'':'who'}),
 closeCal:()=>this.cal.close(),closeDlg:()=>this.dlg.close(),closed:()=>{const p=undo();this.setState({...p,pane:''});try{if(history.state&&history.state.bk)history.back()}catch(e){}if(this.state.step===4)this.setState({step:0,xs:{},req:''})},shade:e=>{if(e.target===e.currentTarget)e.currentTarget.close()},
 gStr:String(s.g),setG:e=>this.setState({g:Number(e.target.value)}),book:()=>this.open(n>0?1:0,(window.UNDONE_ROOM||'')),bookStart:()=>this.open(0),
 s0:s.step===0,s1:s.step===1,s2:s.step===2,s3:s.step===3,s4:s.step===4,b1:s.step>0?'on':'',b2:s.step>1?'on':'',b3:s.step>2?'on':'',stepLab:s.step<4?(s.step+1)+' / 4  '+lab[s.step]:'Your stay is booked',
 g:s.g,k:s.k,gDn:()=>this.setState({g:s.g-1,err:''}),gUp:()=>this.setState({g:s.g+1,err:''}),kDn:()=>this.setState({k:s.k-1,err:''}),kUp:()=>this.setState({k:s.k+1,err:''}),gMin:s.g<=1,gMax:s.g+s.k>=4,kMin:s.k<=0,kMax:s.g+s.k>=4,
 dn:s.dog,dDn:()=>this.setState({dog:s.dog-1,err:''}),dUp:()=>this.setState({dog:s.dog+1,err:''}),dMin:s.dog<=0,dMax:s.dog>=2,
 rooms:R.map(r=>{const ok=this.fits(r);return {n:r[0],p:this.gbp(r[1]),t:ok?r[3]:s.dog&&r[0]!=='Button'?'Dogs stay in the Button rooms':'Sleeps '+r[2],img:r[4],off:!ok,on:r[0]===s.room,cls:'opw'+(r[0]===s.room?' on':''),pick:()=>this.setState({room:r[0],err:''}),open:s.info===r[0],il:s.info===r[0]?'Close':'About this room',ila:(s.info===r[0]?'Close: ':'About this room: ')+r[0],info:()=>this.setState({info:s.info===r[0]?'':r[0]}),...this.about(r[0])}}),
 extras:X.map(x=>({n:x[1],p:'+ '+this.gbp(x[2]),t:x[3],img:x[4],on:!!s.xs[x[0]],cls:'op'+(s.xs[x[0]]?' on':''),pick:()=>this.setState(q=>({xs:{...q.xs,[x[0]]:!q.xs[x[0]]}}))})),
 name:s.name,name2:s.name2,email:s.email,req:s.req,setName:set('name'),setName2:set('name2'),setEmail:set('email'),setReq:set('req'),err:s.err,
 back:()=>{this.setState({step:s.step-1,err:''});this.top()},next:()=>this.next(),lines,total:cur?this.gbp(cur[1]*n+xs.reduce((a,x)=>a+x[2],0)+dog):'',hasRoom:!!cur,guest:two?who+' and '+two:who,okText:s.room+', '+this.fmt(s.i)+' to '+this.fmt(s.o)+', '+nt+'. Breakfast is in the restaurant from 8, and the lake is at the end of the garden. This is a demo: nothing has been booked and no email has been sent.'}}
}
const HOLE = /\{\{\s*([\w.]+)\s*\}\}/g, ONE = /^\s*\{\{\s*([\w.]+)\s*\}\}\s*$/;
const get = (s, p) => p.split('.').reduce((o, k) => o == null ? o : o[k], s);
const fill = (t, s) => t.replace(HOLE, (_, p) => { const v = get(s, p); return v == null ? '' : v; });
function build(n, s, out) {
  if (n.nodeType === 3) { out.push(document.createTextNode(fill(n.nodeValue, s))); return; }
  if (n.nodeType !== 1) return;
  if (n.localName === 'sc-if') { if (get(s, ONE.exec(n.getAttribute('value'))[1])) n.childNodes.forEach(c => build(c, s, out)); return; }
  if (n.localName === 'sc-for') { const a = n.getAttribute('as'); (get(s, ONE.exec(n.getAttribute('list'))[1]) || []).forEach(x => { const q = Object.create(s); q[a] = x; n.childNodes.forEach(c => build(c, q, out)); }); return; }
  const e = n.cloneNode(false); e._h = {};
  for (const at of [...n.attributes]) {
    const m = ONE.exec(at.value), k = at.name;
    if (k.startsWith('data-on-')) { e._h[k.slice(8)] = get(s, m[1]); e.removeAttribute(k); }
    else if (k === 'data-ref') { e._r = get(s, m[1]); e.removeAttribute(k); }
    else if (k === 'data-v') { e._v = String(get(s, m[1]) ?? ''); e.removeAttribute(k); }
    else if (k === 'data-off') { e.removeAttribute(k); if (get(s, m[1])) e.setAttribute('disabled', ''); }
    else if (k === 'data-img') { e.removeAttribute(k); e.setAttribute('src', get(s, m[1])); }
    else if (at.value.includes('{{')) e.setAttribute(k, m ? String(get(s, m[1])) : fill(at.value, s));
  }
  const kids = []; n.childNodes.forEach(c => build(c, s, kids)); e.append(...kids); out.push(e);
}
function wire(e) {
  if (e.nodeType !== 1) return;
  if (e._h) for (const t in e._h) on(e, t);
  if (e._r) e._r(e);
  if (e._v != null && e.value !== e._v) e.value = e._v;
  e.childNodes.forEach(wire);
}
function on(e, t) { e._l = e._l || {}; if (e._l[t]) return; e._l[t] = 1; e.addEventListener(t, v => { const f = e._h && e._h[t]; f && f(v); }); }
function kids(o, list) {
  const old = [...o.childNodes];
  list.forEach((n, i) => {
    const c = old[i];
    if (!c) { o.append(n); wire(n); }
    else if (c.nodeType !== n.nodeType || c.nodeName !== n.nodeName) { c.replaceWith(n); wire(n); }
    else if (c.nodeType === 3) { if (c.nodeValue !== n.nodeValue) c.nodeValue = n.nodeValue; }
    else same(c, n);
  });
  old.slice(list.length).forEach(x => x.remove());
}
function same(c, n) {
  for (const a of [...c.attributes]) if (!n.hasAttribute(a.name) && a.name !== 'open') c.removeAttribute(a.name);
  for (const a of [...n.attributes]) if (c.getAttribute(a.name) !== a.value) c.setAttribute(a.name, a.value);
  c._h = n._h; for (const t in n._h || {}) on(c, t);
  kids(c, [...n.childNodes]);
  if (n._v != null && c.value !== n._v) c.value = n._v;
}
const app = new Component({}), blocks = [...document.querySelectorAll('[data-live]')].map(el => ({ el, tpl: el.querySelector('template').content }));
app.paint = () => { const s = app.renderVals(); blocks.forEach(b => { const out = []; b.tpl.childNodes.forEach(c => build(c, s, out)); b.first ? kids(b.el, out) : (b.el.replaceChildren(...out), b.el.childNodes.forEach(wire), b.first = 1); }); };
app.paint();
addEventListener('popstate',()=>{if(app.dlg&&app.dlg.open&&!(history.state&&history.state.bk))app.dlg.close()});
if (location.hash === '#book') setTimeout(() => app.open(app.nights() > 0 ? 1 : 0), 300);
})();
