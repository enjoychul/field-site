---
title: RS-485 통신 안 될 때 점검표
slug: tool-485-check
path: /tools/rs485-check/
short: 485 점검표
cat: t
date: 2026-12-07
summary: 485 통신이 안 될 때 현장에서 보는 순서대로 정리한 체크리스트. 하나씩 체크하면 남은 항목과 다음에 볼 것을 알려 줍니다.
links: [rs485-basics, termination, ab-swap, baud-8n1, daisy-chain, modbus-40001]
---

<div class="tool" id="chk">
  <p class="muted">증상에 맞는 항목부터 위에서 아래로 체크하세요. 체크 상태는 이 브라우저 안에서만 쓰입니다.</p>
  <ol class="chk"></ol>
  <div class="row"><button type="button" id="c-reset">처음부터 다시</button></div>
  <dl class="out">
    <div><dt>확인 완료</dt><dd id="c-n">0</dd></div>
    <div><dt>다음에 볼 것</dt><dd id="c-next" style="font-size:15px">—</dd></div>
  </dl>
</div>

<script>
(()=>{
const L=[
 ['전원과 통신 LED','장비 전원이 들어와 있고, 질문을 보낼 때 TX/RX LED가 깜빡이는지',''],
 ['주소','장비 주소가 설정값과 같고, 같은 버스에 겹치는 주소가 없는지','notes/termination/'],
 ['속도 + 8N1','속도·데이터 비트·패리티·정지 비트 네 개가 양쪽 모두 같은지','notes/baud-8n1/'],
 ['A/B 극성','A·B를 바꿔 꽂아 봤는지 (안 탄다)','notes/ab-swap/'],
 ['GND 연결','A·B만이 아니라 GND(신호 공통)까지 이어져 있는지','notes/rs485-basics/'],
 ['종단저항','맨 끝 두 곳만 켜져 있는지 · 전원 끄고 A–B 약 60Ω','notes/termination-120/'],
 ['배선 모양','별 모양이 아니라 한 줄(데이지체인)인지 · 가지는 짧게','notes/daisy-chain/'],
 ['번지 한 칸','40001을 0번으로 읽는지 · 한 칸 앞뒤로 읽어 봤는지','notes/modbus-40001/'],
 ['거리와 노이즈','길면 속도를 9600으로 · 동력선과 떨어져 있는지','notes/rs485-distance/']
];
const R=(document.querySelector('link[href*="site.css"]').getAttribute('href')||'/assets/site.css').replace(/assets\/site\.css.*$/,''), LC=document.documentElement.dataset.local==='1';
const ol=document.querySelector('#chk ol'), $=id=>document.getElementById(id);
ol.innerHTML=L.map((x,i)=>'<li><label><input type="checkbox" data-i="'+i+'"> <b>'+x[0]+'</b> — '+x[1]+'</label>'+(x[2]?' <a href="'+R+x[2]+(LC?'index.html':'')+'">설명</a>':'')+'</li>').join('');
const box=[...ol.querySelectorAll('input')];
function run(){
  const n=box.filter(b=>b.checked).length; $('c-n').textContent=n+' / '+L.length;
  const i=box.findIndex(b=>!b.checked);
  $('c-next').textContent=i<0?'다 봤는데도 안 되면 다른 장비(PC 컨버터)로 1:1 연결해 장비 자체를 확인':L[i][0];
}
box.forEach(b=>b.addEventListener('change',run));
$('c-reset').onclick=()=>{box.forEach(b=>b.checked=false);run();};
run();
})();
</script>

## 순서의 이유

- **전원·LED → 설정(주소·속도·8N1) → 배선(A/B·GND·종단·모양) → 데이터(번지)** 순서입니다. 손 안 대고 볼 수 있는 것부터 봅니다.
- 특정 장비만 안 되면 **주소·설정**, 버스 전체가 흔들리면 **종단저항·배선** 쪽을 먼저 봅니다.
- 링크가 걸린 항목은 각각의 노트에서 이유를 설명합니다.
