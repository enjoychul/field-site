---
title: Modbus 번지 변환기
slug: tool-modbus-address
path: /tools/modbus-address/
short: 번지 변환기
cat: t
date: 2026-12-07
summary: 40001·30010 같은 번지를 넣으면 종류, 펑션코드, 실제 주소(0부터)를 바로 알려줍니다.
links: [modbus-40001]
---

<div class="tool" id="addr">
  <label for="a-in">매뉴얼에 적힌 번지</label>
  <div class="row">
    <input id="a-in" inputmode="numeric" value="40001" autocomplete="off">
    <button type="button" data-ex="40001">40001</button>
    <button type="button" data-ex="30010">30010</button>
    <button type="button" data-ex="400123">400123</button>
  </div>
  <p class="err" id="a-err"></p>
  <dl class="out">
    <div><dt>종류</dt><dd id="a-type">—</dd></div>
    <div><dt>읽기 펑션코드</dt><dd id="a-fc">—</dd></div>
    <div><dt>실제 주소 (0부터)</dt><dd id="a-addr">—</dd></div>
    <div><dt>16진수</dt><dd id="a-hex">—</dd></div>
  </dl>
  <p class="hint" id="a-hint"></p>
</div>

<script>
(()=>{
const T={'0':['코일 (Coil)','1 읽기 · 5/15 쓰기'],'1':['입력 상태 (Discrete Input)','2 읽기 전용'],'3':['입력 레지스터 (Input Register)','4 읽기 전용'],'4':['홀딩 레지스터 (Holding Register)','3 읽기 · 6/16 쓰기']};
const $=id=>document.getElementById(id);
function run(){
  const v=$('a-in').value.trim(); $('a-err').textContent='';
  const set=(t,f,a,h,hint)=>{$('a-type').textContent=t;$('a-fc').textContent=f;$('a-addr').textContent=a;$('a-hex').textContent=h;$('a-hint').textContent=hint||'';};
  if(!/^\d{5,6}$/.test(v)){ if(v) $('a-err').textContent='5자리(40001) 또는 6자리(400001) 번지를 숫자로 넣어 주세요.'; set('—','—','—','—'); return; }
  const k=v[0], n=parseInt(v.slice(1),10);
  if(!T[k]){ $('a-err').textContent='앞자리는 0, 1, 3, 4 중 하나여야 합니다. ('+k+'은 Modbus 표준 종류가 아님)'; set('—','—','—','—'); return; }
  if(n<1){ $('a-err').textContent='번지는 1부터 시작합니다. (예: 40001)'; set('—','—','—','—'); return; }
  const a=n-1; if(a>65535){ $('a-err').textContent='주소가 65535를 넘습니다.'; set('—','—','—','—'); return; }
  set(T[k][0],'FC '+T[k][1],a.toLocaleString(),'0x'+a.toString(16).toUpperCase().padStart(4,'0'),
   '값이 엉뚱하면 '+(a>0?(a-1)+' 또는 ':'')+(a+1)+' 번으로도 읽어 보세요. 장비에 따라 1부터 세는 경우가 있습니다.');
}
$('a-in').addEventListener('input',run);
document.querySelectorAll('#addr [data-ex]').forEach(b=>b.onclick=()=>{$('a-in').value=b.dataset.ex;run();});
run();
})();
</script>

## 사용법

- 매뉴얼에 적힌 5자리(40001) 또는 6자리(400001) 번지를 그대로 넣습니다.
- **실제 주소**를 PLC·HMI·게이트웨이 설정에 넣고, **펑션코드**를 맞춥니다.
- 계산은 이 페이지 안에서만 하고, 입력값은 어디에도 전송되지 않습니다.
