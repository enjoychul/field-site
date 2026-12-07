---
title: 32-bit and float converter (word swap)
short: Float converter
slug: tool-modbus-float
path: /tools/modbus-float/
cat: t
date: 2026-12-07
summary: Enter two register values and see them decoded in all four byte orders — ABCD, CDAB, BADC, DCBA — as integers and floats, so you can spot the right one.
links: [word-swap]
---

<div class="tool" id="flt">
  <div class="row2">
    <div><label for="f-r1">First register</label><input id="f-r1" value="34464" autocomplete="off"></div>
    <div><label for="f-r2">Second register</label><input id="f-r2" value="1" autocomplete="off"></div>
  </div>
  <div class="row">
    <span class="muted">Examples</span>
    <button type="button" data-ex="34464,1">Totalizer 100,000 (reversed)</button>
    <button type="button" data-ex="16712,0">Float 12.5</button>
    <button type="button" data-ex="0x4120,0x0000">Float 10.0 (hex)</button>
  </div>
  <p class="hint">Decimal (34464) or hex (0x86A0) both work.</p>
  <p class="err" id="f-err"></p>
  <div class="tbl"><table>
    <thead><tr><th>Order</th><th>Unsigned int</th><th>Signed int</th><th>Float</th></tr></thead>
    <tbody id="f-out"></tbody>
  </table></div>
  <p class="hint">The row that matches the real value on site (flow, temperature, pH) is the right order. Set that order in your device (word swap / byte swap).</p>
</div>

<script>
(()=>{
const $=id=>document.getElementById(id);
const P=s=>{s=String(s).trim().toLowerCase(); if(/^0x[0-9a-f]{1,4}$/.test(s))return parseInt(s,16); if(/^\d{1,5}$/.test(s)){const n=+s;return n<=65535?n:NaN;} return NaN;};
const fmtF=f=>{if(!isFinite(f))return String(f);const a=Math.abs(f);if(a!==0&&(a<1e-4||a>=1e9))return f.toExponential(4);return (+f.toFixed(4)).toLocaleString('en-US',{maximumFractionDigits:4});};
function run(){
  const a=P($('f-r1').value), b=P($('f-r2').value); $('f-err').textContent=''; const tb=$('f-out'); tb.textContent='';
  if(isNaN(a)||isNaN(b)){ $('f-err').textContent='Enter 0–65535 or 0x0000–0xFFFF in each box.'; return; }
  const A=a>>8,B=a&255,C=b>>8,D=b&255;
  const orders=[['ABCD','As sent (big-endian)',[A,B,C,D]],['CDAB','Word swap',[C,D,A,B]],['BADC','Byte swap',[B,A,D,C]],['DCBA','Both swapped',[D,C,B,A]]];
  orders.forEach(([k,n,by])=>{
    const dv=new DataView(new ArrayBuffer(4)); by.forEach((x,i)=>dv.setUint8(i,x));
    const tr=document.createElement('tr');
    const td=t=>{const e=document.createElement('td');e.textContent=t;tr.appendChild(e);};
    const th=document.createElement('th'); th.textContent=k; const sm=document.createElement('small'); sm.textContent=n; th.appendChild(sm); tr.appendChild(th);
    td(dv.getUint32(0).toLocaleString('en-US')); td(dv.getInt32(0).toLocaleString('en-US')); td(fmtF(dv.getFloat32(0)));
    tb.appendChild(tr);
  });
}
['f-r1','f-r2'].forEach(id=>$(id).addEventListener('input',run));
document.querySelectorAll('#flt [data-ex]').forEach(b=>b.onclick=()=>{const [x,y]=b.dataset.ex.split(',');$('f-r1').value=x;$('f-r2').value=y;run();});
run();
})();
</script>

## Reading the table

- **A B C D** are the four bytes across the two registers: first register = A B, second = C D.
- If the device sends one order and your software reads another, the value comes out wrong. The row that **matches reality** is the right one.
- Example: first register 34464, second 1 → ABCD gives 2.26 billion; **CDAB (word swap) gives 100,000**.
- Everything is calculated in your browser; nothing you type is sent anywhere.
