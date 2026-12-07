---
title: RS-485 not talking — field checklist
slug: tool-485-check
path: /tools/rs485-check/
short: RS-485 checklist
cat: t
date: 2026-12-07
summary: A checklist in the order you check things on site when RS-485 won't talk. Tick items off and it shows what to look at next.
links: [rs485-basics, termination, ab-swap, baud-8n1, daisy-chain, modbus-40001]
---

<div class="tool" id="chk">
  <p class="muted">Work top to bottom. Ticks stay in this page only.</p>
  <ol class="chk"></ol>
  <div class="row"><button type="button" id="c-reset">Reset</button></div>
  <dl class="out">
    <div><dt>Checked</dt><dd id="c-n">0</dd></div>
    <div><dt>Next</dt><dd id="c-next" style="font-size:15px">—</dd></div>
  </dl>
</div>

<script>
(()=>{
const L=[
 ['Power and comm LEDs','Device is powered and TX/RX LEDs blink when you poll',''],
 ['Address','Device address matches the setting and no address is duplicated on the bus','en/notes/termination/'],
 ['Speed + 8N1','Speed, data bits, parity and stop bits all match on both sides','en/notes/baud-8n1/'],
 ['A/B polarity','Tried swapping A and B (nothing burns)','en/notes/ab-swap/'],
 ['GND','Signal ground wired, not just A and B','en/notes/rs485-basics/'],
 ['Termination','Only the two ends terminated; power off, A–B ≈ 60 Ω','en/notes/termination-120/'],
 ['Topology','One line (daisy chain), not a star; short stubs','en/notes/daisy-chain/'],
 ['Off by one','40001 read as address 0; tried one up and one down','en/notes/modbus-40001/'],
 ['Distance and noise','Long run → drop to 9600; away from power cables','en/notes/rs485-distance/']
];
const R=(document.querySelector('link[href*="site.css"]').getAttribute('href')||'/assets/site.css').replace(/assets\/site\.css.*$/,''), LC=document.documentElement.dataset.local==='1';
const ol=document.querySelector('#chk ol'), $=id=>document.getElementById(id);
ol.innerHTML=L.map((x,i)=>'<li><label><input type="checkbox" data-i="'+i+'"> <b>'+x[0]+'</b> — '+x[1]+'</label>'+(x[2]?' <a href="'+R+x[2]+(LC?'index.html':'')+'">why</a>':'')+'</li>').join('');
const box=[...ol.querySelectorAll('input')];
function run(){
  const n=box.filter(b=>b.checked).length; $('c-n').textContent=n+' / '+L.length;
  const i=box.findIndex(b=>!b.checked);
  $('c-next').textContent=i<0?'All checked and still dead? Connect 1:1 with a PC converter to test the device itself':L[i][0];
}
box.forEach(b=>b.addEventListener('change',run));
$('c-reset').onclick=()=>{box.forEach(b=>b.checked=false);run();};
run();
})();
</script>

## Why this order

- **Power and LEDs → settings (address, speed, 8N1) → wiring (A/B, GND, termination, topology) → data (register address).** Check what you can see without touching anything first.
- If only one device fails, start with **address and settings**. If the whole bus is flaky, start with **termination and wiring**.
- Linked items explain the reason in their own note.
