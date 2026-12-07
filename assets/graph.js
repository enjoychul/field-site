(async()=>{
const box=document.getElementById('graph'); if(!box||!window.d3)return;
const G=await (await fetch('assets/graph.json')).json();
const W=box.clientWidth,H=box.clientHeight;
const svg=d3.select(box).append('svg').attr('width',W).attr('height',H);
const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
const sim=d3.forceSimulation(G.nodes)
 .force('link',d3.forceLink(G.links).id(d=>d.id).distance(W<600?50:64).strength(.6))
 .force('charge',d3.forceManyBody().strength(W<600?-190:-320))
 .force('x',d3.forceX(W/2-30).strength(W<600?.1:.05)).force('y',d3.forceY(H/2+15).strength(W<600?.03:.1)).force('col',d3.forceCollide(d=>d.r+(W<600?16:18+Math.min(d.t.length,22)*2.2)).iterations(2));
const lk=svg.append('g').selectAll('line').data(G.links).join('line').attr('stroke','#9b2318').attr('stroke-opacity',.35).attr('stroke-width',1.2);
const nd=svg.append('g').selectAll('g').data(G.nodes).join('g').style('cursor',d=>d.u?'pointer':'default');
nd.append('circle').attr('r',d=>d.r).attr('fill',d=>d.g?'#fbfcfa':G.cats[d.c]).attr('stroke',d=>G.cats[d.c]).attr('stroke-width',d=>d.g?1.5:0).attr('stroke-dasharray',d=>d.g?'3 3':null);
nd.append('text').text(d=>d.t).attr('x',d=>d.r+5).attr('y',4).style('opacity',d=>d.g?.6:1).style('display',d=>W<600&&d.g?'none':null);
nd.append('title').text(d=>d.g?d.t+' (준비 중)':d.t);
let sel=null;
const nb=id=>{const s=new Set([id]);G.links.forEach(l=>{if(l.source.id===id)s.add(l.target.id);if(l.target.id===id)s.add(l.source.id)});return s;};
function hi(id){const s=id?nb(id):null;nd.style('opacity',n=>!s||s.has(n.id)?1:.15);lk.attr('stroke-opacity',l=>!s?.35:(l.source.id===id||l.target.id===id?.9:.05));}
nd.on('click',(e,d)=>{ if(sel===d.id&&d.u){location.href=d.u;return;} sel=sel===d.id?null:d.id; hi(sel); });
svg.on('click',e=>{if(e.target.tagName==='svg'){sel=null;hi(null);}});
nd.call(d3.drag().on('start',(e,d)=>{if(!e.active)sim.alphaTarget(.3).restart();d.fx=d.x;d.fy=d.y}).on('drag',(e,d)=>{d.fx=e.x;d.fy=e.y}).on('end',(e,d)=>{if(!e.active)sim.alphaTarget(0);d.fx=null;d.fy=null}));
const tick=()=>{G.nodes.forEach(d=>{d.x=Math.max(d.r+6,Math.min(W-(W<600?70:100),d.x));d.y=Math.max(d.r+62,Math.min(H-d.r-8,d.y))});
 lk.attr('x1',d=>d.source.x).attr('y1',d=>d.source.y).attr('x2',d=>d.target.x).attr('y2',d=>d.target.y);nd.attr('transform',d=>`translate(${d.x},${d.y})`);};
if(still){sim.stop();for(let i=0;i<300;i++)sim.tick();tick();} else sim.on('tick',tick);
})();
(()=>{const q=document.getElementById('q');if(!q)return;const cards=[...document.querySelectorAll('.card')],empty=document.getElementById('empty');
q.addEventListener('input',()=>{const v=q.value.trim().toLowerCase();let n=0;cards.forEach(c=>{const ok=!v||c.dataset.q.toLowerCase().includes(v);c.hidden=!ok;if(ok)n++;});empty.hidden=n>0;});})();
