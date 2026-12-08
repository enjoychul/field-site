// 현장 문의 관리자 화면 — 관리자 비밀번호는 이 브라우저 세션에만 보관
(() => {
  const root = document.getElementById("board-admin"); if (!root) return;
  const API = root.dataset.api.replace(/\/$/, "");
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const day = (iso) => iso ? new Date(iso).toLocaleString("ko-KR", { timeZone: "Asia/Seoul" }) : "";
  let key = sessionStorage.getItem("bdk") || "";
  const call = (path, opt = {}) => fetch(API + path, { ...opt, headers: { "content-type": "application/json", authorization: "Bearer " + key } }).then(async (r) => ({ status: r.status, data: await r.json().catch(() => ({})) }));
  function login() {
    root.innerHTML = `<form class="bd-pwform" id="ak"><label>관리자 비밀번호<input type="password" name="k" autocomplete="current-password"></label><button class="btn">들어가기</button><p class="bd-msg bad" role="status"></p></form>`;
    const f = root.querySelector("#ak"); f.k.focus();
    f.onsubmit = async (e) => { e.preventDefault(); key = f.k.value; const r = await call("/api/admin/posts");
      if (r.status === 200) { try { sessionStorage.setItem("bdk", key); } catch (_) {} render(r.data); } else f.querySelector(".bd-msg").textContent = "비밀번호가 맞지 않습니다."; };
  }
  async function refresh() { const r = await call("/api/admin/posts"); if (r.status === 200) render(r.data); else { key = ""; try { sessionStorage.removeItem("bdk"); } catch (_) {} login(); } }
  function render(d) {
    const wait = d.items.filter((x) => !x.answered_at && !x.hidden).length;
    root.innerHTML = `<div class="bd-head"><h2>문의 ${d.items.length}건 · 답변 대기 ${wait}건</h2>
      <div>${d.tg ? `<span class="bd-st ok">텔레그램 알림 연결됨</span>` : `<button class="btn line" id="tg">텔레그램 알림 연결</button>`} <button class="btn line" id="out">나가기</button></div></div>
      <p class="bd-msg" id="am" role="status"></p>
      <ul class="bd-list">${d.items.map((x) => `<li class="bd-item${x.hidden ? " bd-hidden" : ""}"><div class="bd-adm">
        <div class="bd-open"><span class="bd-cat">${esc(x.category)}</span><span class="bd-title">${x.secret ? "🔒 " : ""}#${x.id} ${esc(x.title)}</span>
        <span class="bd-meta">${esc(x.name)} · ${esc(x.contact || "연락처 없음")} · ${day(x.created)}${x.lang === "en" ? " · EN" : ""}</span><span class="bd-st ${x.answered_at ? "ok" : ""}">${x.answered_at ? "답변 완료" : "답변 대기"}</span></div>
        <div class="bd-text">${esc(x.body)}</div>
        <form data-id="${x.id}"><label>답변<textarea name="a" rows="4">${esc(x.answer || "")}</textarea></label>
        <div class="bd-actions"><button class="btn">답변 저장</button><button type="button" class="btn line" data-hide="${x.hidden ? 0 : 1}">${x.hidden ? "다시 보이기" : "숨기기(스팸)"}</button></div></form></div></li>`).join("")}</ul>`;
    root.querySelectorAll("form[data-id]").forEach((f) => {
      f.onsubmit = async (e) => { e.preventDefault(); await call(`/api/admin/posts/${f.dataset.id}/answer`, { method: "POST", body: JSON.stringify({ answer: f.a.value }) }); refresh(); };
      f.querySelector("[data-hide]").onclick = async (e) => { await call(`/api/admin/posts/${f.dataset.id}/hide`, { method: "POST", body: JSON.stringify({ hidden: e.target.dataset.hide === "1" }) }); refresh(); };
    });
    const tg = root.querySelector("#tg"); if (tg) tg.onclick = async () => { const r = await call("/api/admin/telegram-link", { method: "POST" });
      root.querySelector("#am").textContent = r.data.ok ? "연결됐습니다. 텔레그램을 확인해 보세요." : (r.data.hint || "연결 실패 — 봇에게 /start 를 보낸 뒤 다시 눌러 주세요."); if (r.data.ok) refresh(); };
    root.querySelector("#out").onclick = () => { key = ""; try { sessionStorage.removeItem("bdk"); } catch (_) {} login(); };
  }
  key ? refresh() : login();
})();
