---
title: 4-20mA 환산기
slug: tool-4-20ma
path: /tools/4-20ma/
short: 4-20mA 환산기
cat: t
date: 2026-12-07
summary: 센서 범위와 전류(mA)를 넣으면 실제 값을, 반대로 값을 넣으면 나와야 할 전류를 계산합니다. 단선·센서 이상 범위도 같이 표시합니다.
links: [sensor-output, shield-ground, do-sensor]
---

<div class="tool" id="ma">
  <div class="row2">
    <div><label for="m-lo">범위 최소 (4mA일 때)</label><input id="m-lo" inputmode="decimal" value="0" autocomplete="off"></div>
    <div><label for="m-hi">범위 최대 (20mA일 때)</label><input id="m-hi" inputmode="decimal" value="20" autocomplete="off"></div>
  </div>
  <div class="row2" style="margin-top:12px">
    <div><label for="m-in">측정 전류 (mA)</label><input id="m-in" inputmode="decimal" value="12" autocomplete="off"></div>
    <div><label for="m-val">또는 값 → 전류</label><input id="m-val" inputmode="decimal" placeholder="값 입력" autocomplete="off"></div>
  </div>
  <div class="row">
    <button type="button" data-r="0,20">0~20 mg/L (DO)</button>
    <button type="button" data-r="0,1000">0~1000 Pa (차압)</button>
    <button type="button" data-r="-20,80">-20~80 ℃</button>
  </div>
  <p class="err" id="m-err"></p>
  <dl class="out">
    <div><dt>환산 값</dt><dd id="m-o1">—</dd></div>
    <div><dt>범위의 %</dt><dd id="m-o2">—</dd></div>
    <div><dt>값 → 전류</dt><dd id="m-o3">—</dd></div>
    <div><dt>상태</dt><dd id="m-o4">—</dd></div>
  </dl>
  <p class="hint">공식: 값 = 최소 + (mA − 4) ÷ 16 × (최대 − 최소)</p>
</div>

<script>
(()=>{
const $=id=>document.getElementById(id);
const f=x=>Number.isFinite(x)?(Math.round(x*1000)/1000).toLocaleString():'—';
function run(){
  const lo=parseFloat($('m-lo').value), hi=parseFloat($('m-hi').value), ma=parseFloat($('m-in').value), v=parseFloat($('m-val').value);
  $('m-err').textContent='';
  if(!Number.isFinite(lo)||!Number.isFinite(hi)||lo===hi){ $('m-err').textContent='범위 최소와 최대를 서로 다른 숫자로 넣어 주세요.'; ['m-o1','m-o2','m-o3','m-o4'].forEach(i=>$(i).textContent='—'); return; }
  if(Number.isFinite(ma)){
    $('m-o1').textContent=f(lo+(ma-4)/16*(hi-lo));
    $('m-o2').textContent=f((ma-4)/16*100)+' %';
    let s='정상';
    if(ma<0.5) s='단선 의심 (0mA)'; else if(ma<3.6) s='4mA 미만 · 센서 이상'; else if(ma<4) s='4mA 살짝 아래'; else if(ma>21) s='21mA 초과 · 센서 이상'; else if(ma>20) s='20mA 살짝 위';
    $('m-o4').textContent=s;
  } else { $('m-o1').textContent='—'; $('m-o2').textContent='—'; $('m-o4').textContent='—'; }
  $('m-o3').textContent=Number.isFinite(v)?f(4+(v-lo)/(hi-lo)*16)+' mA':'—';
}
['m-lo','m-hi','m-in','m-val'].forEach(i=>$(i).addEventListener('input',run));
document.querySelectorAll('#ma [data-r]').forEach(b=>b.onclick=()=>{const[a,c]=b.dataset.r.split(',');$('m-lo').value=a;$('m-hi').value=c;run();});
run();
})();
</script>

## 사용법

- 센서 명판이나 매뉴얼의 **측정 범위**를 최소·최대에 넣습니다. 4mA가 최소, 20mA가 최대입니다.
- 멀티미터로 잰 전류를 넣으면 **지금 센서가 말하는 값**이 나옵니다. PLC 화면 값과 비교해 보세요.
- 값이 다르면 PLC 쪽 스케일 설정, 같으면 센서·배선 쪽입니다.
- 0mA는 무조건 단선입니다. 왜 4부터인지는 → [센서 출력 타입](/notes/sensor-output/)
- 계산은 이 페이지 안에서만 하고, 입력값은 어디에도 전송되지 않습니다.
