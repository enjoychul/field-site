// 현장 문의 게시판 — 목록 · 글쓰기 · 비밀글 보기 · 관리자
(() => {
  const root = document.getElementById("board"); if (!root) return;
  const API = root.dataset.api.replace(/\/$/, ""), LANG = root.dataset.lang || "ko", SITEKEY = root.dataset.sitekey || "";
  const T = {
    ko: { list: "문의 목록", write: "문의 글쓰기", none: "아직 글이 없습니다. 첫 문의를 남겨 주세요.", secret: "비밀글입니다", done: "답변 완료", wait: "답변 대기",
      name: "이름", contact: "연락처 (전화 또는 이메일)", contactHint: "관리자만 봅니다. 개별 답변이 필요하면 적어 주세요.", cat: "장비 종류", title: "제목", body: "내용",
      bodyPh: "장비 모델명, 증상, 언제부터 그런지 적어 주시면 빨리 답할 수 있습니다.", pw: "비밀번호 (4자 이상)", pwHint: "글을 다시 볼 때 필요합니다.",
      isSecret: "비밀글로 쓰기 (나와 관리자만 봄)", agree: "개인정보 수집·이용에 동의합니다", agreeDetail: "수집 항목: 이름, 연락처 · 목적: 문의 답변 · 보관: 답변 후 1년, 요청 시 즉시 삭제",
      submit: "문의 올리기", sending: "올리는 중…", ok: "문의가 올라갔습니다. 확인 후 답변드리겠습니다.", open: "열기", pwAsk: "글 비밀번호", view: "보기",
      badpw: "비밀번호가 맞지 않습니다.", answer: "답변", noAnswer: "아직 답변 전입니다.", err: { agree: "개인정보 수집에 동의해 주세요.", required: "이름, 제목, 내용을 채워 주세요.", pw: "비밀번호를 4자 이상 넣어 주세요.", bot: "아래 '사람인지 확인' 칸에 체크해 주세요.", rate: "잠시 후 다시 올려 주세요.", server: "잠시 후 다시 시도해 주세요." },
      prev: "이전", next: "다음", close: "닫기" },
    en: { list: "Questions", write: "Ask a question", none: "No posts yet. Be the first to ask.", secret: "Private post", done: "Answered", wait: "Waiting",
      name: "Name", contact: "Contact (phone or email)", contactHint: "Only the admin sees this. Add it if you want a direct reply.", cat: "Equipment", title: "Title", body: "Message",
      bodyPh: "Device model, symptom and since when — the more detail, the faster the answer.", pw: "Password (4+ characters)", pwHint: "Needed to read your post again.",
      isSecret: "Private (only you and the admin can read it)", agree: "I agree to the collection and use of my personal data", agreeDetail: "Collected: name, contact · Purpose: replying to you · Kept: 1 year after the answer, deleted on request",
      submit: "Post question", sending: "Posting…", ok: "Posted. I will reply after checking.", open: "Open", pwAsk: "Post password", view: "View",
      badpw: "Wrong password.", answer: "Answer", noAnswer: "No answer yet.", err: { agree: "Please agree to the personal data notice.", required: "Fill in name, title and message.", pw: "Use a password of 4+ characters.", bot: "Please tick the 'verify you are human' box below.", rate: "Please try again later.", server: "Please try again later." },
      prev: "Prev", next: "Next", close: "Close" } }[LANG];
  const CATS = ["RS-485·Modbus", "PLC", "센서", "라즈베리파이·게이트웨이", "보드·PCB", "기타"];
  const CAT_EN = { "RS-485·Modbus": "RS-485·Modbus", "PLC": "PLC", "센서": "Sensors", "라즈베리파이·게이트웨이": "Raspberry Pi·Gateway", "보드·PCB": "Board·PCB", "기타": "Other" };
  const cat = (c) => (LANG === "en" ? CAT_EN[c] || c : c);
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const day = (iso) => new Date(iso).toLocaleDateString(LANG === "en" ? "en-CA" : "ko-KR", { timeZone: "Asia/Seoul", year: "numeric", month: "2-digit", day: "2-digit" });
  const api = (path, opt = {}) => fetch(API + path, { ...opt, headers: { "content-type": "application/json", ...(opt.headers || {}) } }).then(async (r) => ({ status: r.status, data: await r.json().catch(() => ({})) }));
  let page = 1;

  root.innerHTML = `
  <div class="bd-head"><h2 id="bd-list-h">${T.list}</h2><button class="btn" type="button" id="bd-write-btn">${T.write}</button></div>
  <form id="bd-form" class="bd-form" hidden novalidate>
    <div class="bd-row"><label>${T.name}<input name="name" maxlength="30" required autocomplete="name"></label>
      <label>${T.cat}<select name="category">${CATS.map((c) => `<option value="${esc(c)}">${esc(cat(c))}</option>`).join("")}</select></label></div>
    <label>${T.contact}<input name="contact" maxlength="60" autocomplete="tel"><small>${T.contactHint}</small></label>
    <label>${T.title}<input name="title" maxlength="80" required></label>
    <label>${T.body}<textarea name="body" rows="7" maxlength="4000" required placeholder="${esc(T.bodyPh)}"></textarea></label>
    <div class="bd-row"><label>${T.pw}<input name="pw" type="password" minlength="4" maxlength="40" required autocomplete="new-password"><small>${T.pwHint}</small></label>
      <label class="bd-check"><input name="secret" type="checkbox" checked> ${T.isSecret}</label></div>
    <input name="bd_zq7" class="bd-hp" tabindex="-1" autocomplete="off" aria-hidden="true" value="">
    <label class="bd-check bd-agree"><input name="agree" type="checkbox" required> ${T.agree}<small>${T.agreeDetail}</small></label>
    ${SITEKEY ? `<div class="cf-turnstile" data-sitekey="${esc(SITEKEY)}" data-language="${LANG}"></div>` : ""}
    <p class="bd-msg" id="bd-msg" role="status" aria-live="polite"></p>
    <div class="bd-actions"><button class="btn" type="submit">${T.submit}</button><button class="btn line" type="button" id="bd-cancel">${T.close}</button></div>
  </form>
  <ul class="bd-list" id="bd-list" aria-labelledby="bd-list-h"></ul>
  <nav class="bd-pager" id="bd-pager"></nav>`;
  if (SITEKEY) { const s = document.createElement("script"); s.src = "https://challenges.cloudflare.com/turnstile/v0/api.js"; s.async = true; s.defer = true; document.head.appendChild(s); }

  const form = root.querySelector("#bd-form"), msg = root.querySelector("#bd-msg");
  root.querySelector("#bd-write-btn").onclick = () => { form.hidden = false; form.querySelector("[name=name]").focus(); };
  root.querySelector("#bd-cancel").onclick = () => { form.hidden = true; };
  form.onsubmit = async (e) => {
    e.preventDefault(); const f = new FormData(form); const btn = form.querySelector("[type=submit]");
    const body = { name: f.get("name"), contact: f.get("contact"), category: f.get("category"), title: f.get("title"), body: f.get("body"), pw: f.get("pw"),
      secret: !!f.get("secret"), agree: !!f.get("agree"), website: f.get("bd_zq7"), lang: LANG, turnstile: f.get("cf-turnstile-response") || "" };
    if (!body.agree) { msg.textContent = T.err.agree; msg.className = "bd-msg bad"; return; }
    if (SITEKEY && !body.turnstile) { msg.textContent = T.err.bot; msg.className = "bd-msg bad"; return; }
    btn.disabled = true; btn.textContent = T.sending; msg.textContent = "";
    const r = await api("/api/posts", { method: "POST", body: JSON.stringify(body) }).catch(() => ({ status: 0, data: {} }));
    btn.disabled = false; btn.textContent = T.submit;
    if (r.data.ok) { form.reset(); form.hidden = true; msg.textContent = ""; page = 1; await load(); flash(T.ok); if (window.turnstile) turnstile.reset(); }
    else { msg.textContent = (T.err[r.data.error] || T.err.server) + ` [${r.status} ${r.data.error || "-"}${r.data.code ? " / " + r.data.code : ""}]`; msg.className = "bd-msg bad"; if (window.turnstile) turnstile.reset(); }
  };
  function flash(t) { const p = document.createElement("p"); p.className = "bd-flash"; p.textContent = t; root.querySelector("#bd-list").before(p); setTimeout(() => p.remove(), 6000); }

  async function load() {
    const ul = root.querySelector("#bd-list");
    const r = await api(`/api/posts?page=${page}`).catch(() => ({ data: {} }));
    const items = r.data.items || [];
    ul.innerHTML = items.length ? items.map((it) => `
      <li class="bd-item" data-id="${it.id}" data-secret="${it.secret ? 1 : 0}">
        <button type="button" class="bd-open" aria-expanded="false">
          <span class="bd-cat">${esc(cat(it.category))}</span>
          <span class="bd-title">${it.secret ? `🔒 ${T.secret}` : esc(it.title)}</span>
          <span class="bd-meta">${esc(it.name)} · ${day(it.created)}</span>
          <span class="bd-st ${it.answered ? "ok" : ""}">${it.answered ? T.done : T.wait}</span>
        </button><div class="bd-body" hidden></div></li>`).join("") : `<li class="bd-none">${T.none}</li>`;
    ul.querySelectorAll(".bd-open").forEach((b) => (b.onclick = () => toggle(b.closest(".bd-item"))));
    const pages = Math.ceil((r.data.total || 0) / (r.data.per || 15)), pg = root.querySelector("#bd-pager");
    pg.innerHTML = pages > 1 ? `<button class="btn line" ${page <= 1 ? "disabled" : ""} data-p="${page - 1}">${T.prev}</button><span>${page} / ${pages}</span><button class="btn line" ${page >= pages ? "disabled" : ""} data-p="${page + 1}">${T.next}</button>` : "";
    pg.querySelectorAll("button").forEach((b) => (b.onclick = () => { page = +b.dataset.p; load(); }));
  }
  async function toggle(li) {
    const box = li.querySelector(".bd-body"), btn = li.querySelector(".bd-open");
    if (!box.hidden) { box.hidden = true; btn.setAttribute("aria-expanded", "false"); return; }
    box.hidden = false; btn.setAttribute("aria-expanded", "true");
    if (li.dataset.secret === "1") {
      box.innerHTML = `<form class="bd-pwform"><label>${T.pwAsk}<input type="password" name="pw" autocomplete="current-password"></label><button class="btn" type="submit">${T.view}</button><p class="bd-msg bad" role="status"></p></form>`;
      const f = box.querySelector("form"); f.pw.focus();
      f.onsubmit = async (e) => { e.preventDefault(); const r = await api(`/api/posts/${li.dataset.id}/view`, { method: "POST", body: JSON.stringify({ pw: f.pw.value }) });
        if (r.status === 200) show(box, r.data); else f.querySelector(".bd-msg").textContent = T.badpw; };
    } else { const r = await api(`/api/posts/${li.dataset.id}/view`, { method: "POST", body: "{}" }); if (r.status === 200) show(box, r.data); }
  }
  function show(box, d) {
    box.innerHTML = `<h3>${esc(d.title)}</h3><div class="bd-text">${esc(d.body)}</div>
      <div class="bd-ans"><b>${T.answer}</b>${d.answer ? `<div class="bd-text">${esc(d.answer)}</div><small>${day(d.answered_at)}</small>` : `<p class="hint">${T.noAnswer}</p>`}</div>`;
  }
  load();
})();
