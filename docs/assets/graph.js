/* 연결 지도: 첫 화면 전체(#graph) + 노트 오른쪽 작은 지도(.lgraph) */
(()=>{
const css=document.querySelector('link[href$="assets/site.css"]');
const ROOT=css?css.getAttribute('href').replace('assets/site.css',''):'/';
const EN=document.documentElement.lang==='en', LOCAL=document.documentElement.dataset.local==='1';
const url=u=>!u?null:/^(https?:|#)/.test(u)?u:ROOT+u+(LOCAL&&u.endsWith('/')?'index.html':'');
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
let data=null;
async function load(){ if(!data) data=await (await fetch(ROOT+(EN?'en/':'')+'assets/graph.json')).json(); return data; }

function draw(box,G,opt){
  const W=box.clientWidth,H=box.clientHeight,small=opt.local||W<600;
  const svg=d3.select(box).append('svg').attr('width',W).attr('height',H);
  const defs=svg.append('defs');
  const f=defs.append('filter').attr('id','glow'+opt.k).attr('x','-80%').attr('y','-80%').attr('width','260%').attr('height','260%');
  f.append('feGaussianBlur').attr('stdDeviation',small?2:3.2).attr('result','b');
  const m=f.append('feMerge'); m.append('feMergeNode').attr('in','b'); m.append('feMergeNode').attr('in','SourceGraphic');
  const C=G.cats;
  const mob=small&&!opt.local;
  if(mob){const rs=G.nodes.map(n=>n.r).sort((a,b)=>b-a);const cut=rs[Math.min(9,rs.length-1)];G.nodes.forEach(n=>n.lab=n.r>=cut);}else G.nodes.forEach(n=>n.lab=true);
  const sim=d3.forceSimulation(G.nodes)
    .force('link',d3.forceLink(G.links).id(d=>d.id).distance(opt.local?40:small?58:70).strength(.6))
    .force('charge',d3.forceManyBody().strength(opt.local?-120:small?-210:-300))
    .force('x',d3.forceX(W/2).strength(opt.local?.12:small?.05:.05)).force('y',d3.forceY(H/2).strength(opt.local?.12:small?.07:.09))
    .force('col',d3.forceCollide(d=>d.r+(opt.local?20:mob?(d.lab?10+Math.min(d.t.length,14)*2.4:9):16+Math.min(d.t.length,20)*1.9)).iterations(3));
  const lk=svg.append('g').selectAll('line').data(G.links).join('line').attr('stroke','#2b4366').attr('stroke-width',1.1).attr('stroke-opacity',.9);
  const pulseG=svg.append('g');
  const nd=svg.append('g').selectAll('g').data(G.nodes).join('g').style('cursor',d=>d.u?'pointer':'default');
  nd.append('circle').attr('r',d=>d.g?d.r*.8:d.r).attr('fill',d=>d.g?'none':C[d.c]).attr('fill-opacity',.92)
    .attr('stroke',d=>C[d.c]).attr('stroke-width',d=>d.g?1.3:1.5).attr('stroke-dasharray',d=>d.g?'3 3':null).attr('stroke-opacity',d=>d.g?.6:1)
    .attr('filter',d=>d.g?null:`url(#glow${opt.k})`);
  if(opt.focus) nd.filter(d=>d.id===opt.focus).append('circle').attr('r',d=>d.r+6).attr('fill','none').attr('stroke','#3fd2ea').attr('stroke-width',1.5).attr('stroke-dasharray','2 3');
  nd.append('text').attr('class',d=>'nl'+(d.g?' gh':'')).text(d=>d.t).attr('x',d=>d.r+6).attr('y',4).style('display',d=>(small&&d.g&&!opt.local)||!d.lab?'none':null).style('font-size',opt.local?'11px':mob?'11px':null);
  nd.append('title').text(d=>d.t);
  const nb=id=>{const s=new Set([id]);G.links.forEach(l=>{if(l.source.id===id)s.add(l.target.id);if(l.target.id===id)s.add(l.source.id)});return s;};
  const hi=id=>{const s=id?nb(id):null;nd.style('opacity',n=>!s||s.has(n.id)?1:.18);
    if(mob) nd.select('text').style('display',n=>(s?s.has(n.id):n.lab)?null:'none');
    lk.attr('stroke',l=>s&&(l.source.id===id||l.target.id===id)?'#3fd2ea':'#2b4366').attr('stroke-opacity',l=>!s?.9:(l.source.id===id||l.target.id===id?1:.15));};
  nd.on('mouseenter',(e,d)=>hi(d.id)).on('mouseleave',()=>hi(null)).on('click',(e,d)=>{if(d.u)location.href=url(d.u);});
  if(!opt.local) nd.call(d3.drag().on('start',(e,d)=>{if(!e.active)sim.alphaTarget(.3).restart();d.fx=d.x;d.fy=d.y}).on('drag',(e,d)=>{d.fx=e.x;d.fy=e.y}).on('end',(e,d)=>{if(!e.active)sim.alphaTarget(0);d.fx=null;d.fy=null}));
  const pad=opt.local?28:20;
  const tick=()=>{G.nodes.forEach(d=>{d.x=Math.max(d.r+6,Math.min(W-(opt.local?40:small?84:110),d.x));d.y=Math.max(d.r+pad,Math.min(H-d.r-(opt.local?8:small?66:34),d.y))});
    lk.attr('x1',d=>d.source.x).attr('y1',d=>d.source.y).attr('x2',d=>d.target.x).attr('y2',d=>d.target.y);nd.attr('transform',d=>`translate(${d.x},${d.y})`);};
  if(still){sim.stop();for(let i=0;i<300;i++)sim.tick();tick();return;}
  sim.on('tick',tick);
  // 신호 펄스: 실제 페이지끼리 연결된 선 위로 몇 개만
  const live=G.links.filter(l=>!l.source.g&&!l.target.g);
  if(!live.length||opt.local) return;
  const P=d3.range(Math.min(7,live.length)).map(i=>({l:live[(i*5)%live.length],t:Math.random(),v:.004+Math.random()*.004,dir:Math.random()<.5}));
  const dots=pulseG.selectAll('circle').data(P).join('circle').attr('r',2.2).attr('fill','#3fd2ea').attr('filter',`url(#glow${opt.k})`);
  d3.timer(()=>{P.forEach(p=>{p.t+=p.v;if(p.t>1){p.t=0;p.l=live[Math.floor(Math.random()*live.length)];p.dir=Math.random()<.5;}});
    dots.attr('cx',p=>{const a=p.dir?p.l.source:p.l.target,b=p.dir?p.l.target:p.l.source;return a.x+(b.x-a.x)*p.t;})
        .attr('cy',p=>{const a=p.dir?p.l.source:p.l.target,b=p.dir?p.l.target:p.l.source;return a.y+(b.y-a.y)*p.t;})
        .attr('opacity',p=>Math.sin(p.t*Math.PI));});
}

async function init(){
  if(!window.d3) return;
  const g=document.getElementById('graph');
  if(g){ const G=await load(); draw(g,JSON.parse(JSON.stringify(G)),{k:'g'}); }
  for(const box of document.querySelectorAll('.lgraph')){
    const G0=JSON.parse(JSON.stringify(await load())), f=box.dataset.focus;
    const HUB=new Set(['book','contact']); const keep=new Set([f]); let front=[f];
    for(let d=0;d<2;d++){ const nx=[]; G0.links.forEach(l=>{for(const [a,b] of [[l.source,l.target],[l.target,l.source]]) if(front.includes(a)&&!keep.has(b)){keep.add(b); if(!HUB.has(b)) nx.push(b);} }); front=nx; }
    const G={cats:G0.cats,nodes:G0.nodes.filter(n=>keep.has(n.id)).map(n=>({...n,r:Math.max(4,n.r*.7)})),links:G0.links.filter(l=>keep.has(l.source)&&keep.has(l.target))};
    draw(box,G,{k:'l',local:true,focus:f});
  }
}
init();
})();
