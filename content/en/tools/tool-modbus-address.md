---
title: Modbus address converter
short: Address converter
slug: tool-modbus-address
path: /tools/modbus-address/
cat: t
date: 2026-12-07
summary: Enter an address like 40001 or 30010 and get the register type, function code and zero-based protocol address.
links: [modbus-40001]
---

<div class="tool" id="addr">
  <label for="a-in">Address from the manual</label>
  <div class="row">
    <input id="a-in" inputmode="numeric" value="40001" autocomplete="off">
    <button type="button" data-ex="40001">40001</button>
    <button type="button" data-ex="30010">30010</button>
    <button type="button" data-ex="400123">400123</button>
  </div>
  <p class="err" id="a-err"></p>
  <dl class="out">
    <div><dt>Type</dt><dd id="a-type">—</dd></div>
    <div><dt>Function code</dt><dd id="a-fc">—</dd></div>
    <div><dt>Protocol address (0-based)</dt><dd id="a-addr">—</dd></div>
    <div><dt>Hex</dt><dd id="a-hex">—</dd></div>
  </dl>
  <p class="hint" id="a-hint"></p>
</div>

<script>
(()=>{
const T={'0':['Coil','1 read · 5/15 write'],'1':['Discrete input','2 read-only'],'3':['Input register','4 read-only'],'4':['Holding register','3 read · 6/16 write']};
const $=id=>document.getElementById(id);
function run(){
  const v=$('a-in').value.trim(); $('a-err').textContent='';
  const set=(t,f,a,h,hint)=>{$('a-type').textContent=t;$('a-fc').textContent=f;$('a-addr').textContent=a;$('a-hex').textContent=h;$('a-hint').textContent=hint||'';};
  if(!/^\d{5,6}$/.test(v)){ if(v) $('a-err').textContent='Enter a 5-digit (40001) or 6-digit (400001) address.'; set('—','—','—','—'); return; }
  const k=v[0], n=parseInt(v.slice(1),10);
  if(!T[k]){ $('a-err').textContent='The first digit must be 0, 1, 3 or 4 ('+k+' is not a standard Modbus type).'; set('—','—','—','—'); return; }
  if(n<1){ $('a-err').textContent='Addresses start at 1 (e.g. 40001).'; set('—','—','—','—'); return; }
  const a=n-1; if(a>65535){ $('a-err').textContent='The address is above 65535.'; set('—','—','—','—'); return; }
  set(T[k][0],'FC '+T[k][1],a.toLocaleString(),'0x'+a.toString(16).toUpperCase().padStart(4,'0'),
   'If the value looks wrong, also try '+(a>0?(a-1)+' or ':'')+(a+1)+'. Some devices count from 1.');
}
$('a-in').addEventListener('input',run);
document.querySelectorAll('#addr [data-ex]').forEach(b=>b.onclick=()=>{$('a-in').value=b.dataset.ex;run();});
run();
})();
</script>

## How to use it

- Enter the 5-digit (40001) or 6-digit (400001) address exactly as the manual lists it.
- Put the **protocol address** into your PLC, HMI or gateway and match the **function code**.
- Everything is calculated in your browser; nothing you type is sent anywhere.
