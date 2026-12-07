---
title: 4-20mA scaler
slug: tool-4-20ma
path: /tools/4-20ma/
short: 4-20mA scaler
cat: t
date: 2026-12-07
summary: Enter the sensor range and a current in mA to get the real value, or enter a value to get the current it should produce. Flags broken-wire and out-of-range readings.
links: [sensor-output, shield-ground, do-sensor]
---

<div class="tool" id="ma">
  <div class="row2">
    <div><label for="m-lo">Range min (at 4 mA)</label><input id="m-lo" inputmode="decimal" value="0" autocomplete="off"></div>
    <div><label for="m-hi">Range max (at 20 mA)</label><input id="m-hi" inputmode="decimal" value="20" autocomplete="off"></div>
  </div>
  <div class="row2" style="margin-top:12px">
    <div><label for="m-in">Measured current (mA)</label><input id="m-in" inputmode="decimal" value="12" autocomplete="off"></div>
    <div><label for="m-val">Or value → current</label><input id="m-val" inputmode="decimal" placeholder="value" autocomplete="off"></div>
  </div>
  <div class="row">
    <button type="button" data-r="0,20">0–20 mg/L (DO)</button>
    <button type="button" data-r="0,1000">0–1000 Pa (diff. pressure)</button>
    <button type="button" data-r="-20,80">−20–80 °C</button>
  </div>
  <p class="err" id="m-err"></p>
  <dl class="out">
    <div><dt>Value</dt><dd id="m-o1">—</dd></div>
    <div><dt>% of range</dt><dd id="m-o2">—</dd></div>
    <div><dt>Value → current</dt><dd id="m-o3">—</dd></div>
    <div><dt>Status</dt><dd id="m-o4">—</dd></div>
  </dl>
  <p class="hint">Formula: value = min + (mA − 4) ÷ 16 × (max − min)</p>
</div>

<script>
(()=>{
const $=id=>document.getElementById(id);
const f=x=>Number.isFinite(x)?(Math.round(x*1000)/1000).toLocaleString():'—';
function run(){
  const lo=parseFloat($('m-lo').value), hi=parseFloat($('m-hi').value), ma=parseFloat($('m-in').value), v=parseFloat($('m-val').value);
  $('m-err').textContent='';
  if(!Number.isFinite(lo)||!Number.isFinite(hi)||lo===hi){ $('m-err').textContent='Enter two different numbers for range min and max.'; ['m-o1','m-o2','m-o3','m-o4'].forEach(i=>$(i).textContent='—'); return; }
  if(Number.isFinite(ma)){
    $('m-o1').textContent=f(lo+(ma-4)/16*(hi-lo));
    $('m-o2').textContent=f((ma-4)/16*100)+' %';
    let s='Normal';
    if(ma<0.5) s='Broken wire? (0 mA)'; else if(ma<3.6) s='Below 4 mA: sensor fault'; else if(ma<4) s='Just under 4 mA'; else if(ma>21) s='Above 21 mA: sensor fault'; else if(ma>20) s='Just over 20 mA';
    $('m-o4').textContent=s;
  } else { $('m-o1').textContent='—'; $('m-o2').textContent='—'; $('m-o4').textContent='—'; }
  $('m-o3').textContent=Number.isFinite(v)?f(4+(v-lo)/(hi-lo)*16)+' mA':'—';
}
['m-lo','m-hi','m-in','m-val'].forEach(i=>$(i).addEventListener('input',run));
document.querySelectorAll('#ma [data-r]').forEach(b=>b.onclick=()=>{const[a,c]=b.dataset.r.split(',');$('m-lo').value=a;$('m-hi').value=c;run();});
run();
})();
</script>

## How to use

- Enter the sensor's **measuring range** from its nameplate or manual. 4 mA is the minimum, 20 mA the maximum.
- Enter the current you measured with a multimeter to see **what the sensor is saying right now**. Compare it with the PLC screen.
- If they differ, look at the PLC scaling; if they match, look at the sensor or wiring.
- 0 mA always means a broken wire. Why it starts at 4 → [Sensor output types](/notes/sensor-output/)
- All calculation happens in this page; nothing you type is sent anywhere.
