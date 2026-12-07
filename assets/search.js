(()=>{
const css=document.querySelector('link[href$="assets/site.css"]');
const root=css?css.getAttribute('href').replace('assets/site.css',''):'/';
const en=document.documentElement.lang==='en', LOCAL=document.documentElement.dataset.local==='1';
const url=u=>/^(https?:|#)/.test(u)?u:root+u+(LOCAL&&u.endsWith('/')?'index.html':'');
// 모바일 메뉴
const mb=document.querySelector('.menu');
if(mb) mb.addEventListener('click',()=>{const o=document.body.classList.toggle('navopen');mb.setAttribute('aria-expanded',o);});
// 검색
const inp=document.getElementById('ts'),box=document.getElementById('tsr'); if(!inp)return;
let data=null;
async function load(){ if(data)return data; try{ data=await (await fetch(root+(en?'en/':'')+'assets/search.json')).json(); }catch(e){ data=[]; } return data; }
const esc=t=>String(t).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function run(){
  const v=inp.value.trim().toLowerCase(); if(!v){box.hidden=true;return;}
  const d=await load(), words=v.split(/\s+/);
  const hit=d.map(p=>{const t=(p.t+' '+p.s).toLowerCase(),x=p.x.toLowerCase();let sc=0;for(const w of words){if(t.includes(w))sc+=3;else if(x.includes(w))sc+=1;else return null;}return [sc,p];}).filter(Boolean).sort((a,b)=>b[0]-a[0]).slice(0,6);
  const contact=url((en?'en/':'')+'contact/');
  box.innerHTML=hit.length?hit.map(([,p])=>`<a href="${esc(url(p.u))}"><b>${esc(p.t)}</b><span>${esc(p.c)} · ${esc(p.s)}</span></a>`).join('')
    :(en?`<p>Can't find it? <a href="${esc(contact)}">Ask about your site</a>.</p>`:`<p>찾는 내용이 없나요? <a href="${esc(contact)}">현장 문의</a>로 물어봐 주세요.</p>`);
  box.hidden=false;
}
inp.addEventListener('input',run); inp.addEventListener('focus',()=>{load(); if(inp.value)run();});
document.addEventListener('click',e=>{if(!e.target.closest('.ts'))box.hidden=true;});
inp.addEventListener('keydown',e=>{if(e.key==='Escape'){box.hidden=true;inp.blur();} if(e.key==='Enter'){const a=box.querySelector('a');if(a)location.href=a.href;}});
})();
