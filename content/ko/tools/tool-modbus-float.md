---
title: 32비트·Float 변환기 (워드 스왑)
slug: tool-modbus-float
path: /tools/modbus-float/
short: Float 변환기
cat: t
date: 2026-12-07
summary: 레지스터 두 칸 값을 넣으면 순서 4가지(ABCD·CDAB·BADC·DCBA)로 정수·실수를 전부 풀어서 맞는 순서를 찾아 줍니다.
links: [word-swap]
---

<div class="tool" id="flt">
  <div class="row2">
    <div><label for="f-r1">첫 번째 레지스터</label><input id="f-r1" value="34464" autocomplete="off"></div>
    <div><label for="f-r2">두 번째 레지스터</label><input id="f-r2" value="1" autocomplete="off"></div>
  </div>
  <div class="row">
    <span class="muted">예시</span>
    <button type="button" data-ex="34464,1">적산 10만 (거꾸로)</button>
    <button type="button" data-ex="16712,0">Float 12.5</button>
    <button type="button" data-ex="0x4120,0x0000">Float 10.0 (16진)</button>
  </div>
  <p class="hint">10진수(34464) 또는 16진수(0x86A0) 모두 됩니다.</p>
  <p class="err" id="f-err"></p>
  <div class="tbl"><table>
    <thead><tr><th>순서</th><th>부호 없는 정수</th><th>부호 있는 정수</th><th>실수 (Float)</th></tr></thead>
    <tbody id="f-out"></tbody>
  </table></div>
  <p class="hint">현장 값(유량·온도·pH)과 비슷한 줄이 정답 순서입니다. 그 순서를 장비 설정(Word swap / Byte swap)에 넣으세요.</p>
</div>

<script>
(()=>{
const $=id=>document.getElementById(id);
const P=s=>{s=String(s).trim().toLowerCase(); if(/^0x[0-9a-f]{1,4}$/.test(s))return parseInt(s,16); if(/^\d{1,5}$/.test(s)){const n=+s;return n<=65535?n:NaN;} return NaN;};
const fmtF=f=>{if(!isFinite(f))return String(f);const a=Math.abs(f);if(a!==0&&(a<1e-4||a>=1e9))return f.toExponential(4);return (+f.toFixed(4)).toLocaleString(undefined,{maximumFractionDigits:4});};
function run(){
  const a=P($('f-r1').value), b=P($('f-r2').value); $('f-err').textContent=''; const tb=$('f-out'); tb.textContent='';
  if(isNaN(a)||isNaN(b)){ $('f-err').textContent='각 칸에 0~65535 사이 숫자 또는 0x0000~0xFFFF 16진수를 넣어 주세요.'; return; }
  const A=a>>8,B=a&255,C=b>>8,D=b&255;
  const orders=[['ABCD','그대로 (Big-endian)',[A,B,C,D]],['CDAB','워드 스왑',[C,D,A,B]],['BADC','바이트 스왑',[B,A,D,C]],['DCBA','둘 다 스왑',[D,C,B,A]]];
  orders.forEach(([k,n,by])=>{
    const dv=new DataView(new ArrayBuffer(4)); by.forEach((x,i)=>dv.setUint8(i,x));
    const tr=document.createElement('tr');
    const td=t=>{const e=document.createElement('td');e.textContent=t;tr.appendChild(e);};
    const th=document.createElement('th'); th.textContent=k; const sm=document.createElement('small'); sm.textContent=n; th.appendChild(sm); tr.appendChild(th);
    td(dv.getUint32(0).toLocaleString()); td(dv.getInt32(0).toLocaleString()); td(fmtF(dv.getFloat32(0)));
    tb.appendChild(tr);
  });
}
['f-r1','f-r2'].forEach(id=>$(id).addEventListener('input',run));
document.querySelectorAll('#flt [data-ex]').forEach(b=>b.onclick=()=>{const [x,y]=b.dataset.ex.split(',');$('f-r1').value=x;$('f-r2').value=y;run();});
run();
})();
</script>

## 읽는 법

- **A B C D**는 두 레지스터를 이루는 바이트 4개입니다. 첫 레지스터 = A B, 두 번째 = C D.
- 장비가 보낸 순서와 프로그램이 읽는 순서가 다르면 값이 엉뚱해집니다. 4줄 중 **현장 값과 맞는 줄**이 정답입니다.
- 예: 첫 칸 34464, 둘째 칸 1 → ABCD로 읽으면 22억, **CDAB(워드 스왑)로 읽으면 100,000**.
- 계산은 이 페이지 안에서만 하고, 입력값은 어디에도 전송되지 않습니다.
