// 현장 문의 게시판 API — Cloudflare Worker + D1
// 비밀글: 비밀번호는 PBKDF2 해시로만 저장. 연락처는 관리자만 본다.
const PBKDF2_ITER = 100000;
const MAX = { name: 30, contact: 60, category: 30, title: 80, body: 4000, pw: 40, answer: 4000 };
const CATS = ["RS-485·Modbus", "PLC", "센서", "라즈베리파이·게이트웨이", "보드·PCB", "기타"];

// 기본값 (Cloudflare 화면에서 변수로 바꿀 수 있음)
const DEF = { ALLOW_ORIGINS: "https://field.naturewide.co.kr", TG_USERNAME: "everrichfa", SITE_URL: "https://field.naturewide.co.kr" };
const V = (env, k) => env[k] || DEF[k];
const enc = new TextEncoder();
const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
const now = () => new Date().toISOString();

async function hashPw(pw, saltHex) {
  const salt = saltHex ? Uint8Array.from(saltHex.match(/../g).map((h) => parseInt(h, 16))) : crypto.getRandomValues(new Uint8Array(16));
  const key = await crypto.subtle.importKey("raw", enc.encode(pw), "PBKDF2", false, ["deriveBits"]);
  const bits = await crypto.subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", salt, iterations: PBKDF2_ITER }, key, 256);
  return { hash: hex(bits), salt: hex(salt) };
}
function sameStr(a, b) { // 길이 같은 문자열 비교 (시간 차이로 새지 않게)
  if (a.length !== b.length) return false;
  let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}
async function sha(s) { return hex(await crypto.subtle.digest("SHA-256", enc.encode(s))); }
const clip = (v, n) => String(v ?? "").trim().slice(0, n);
const maskName = (n) => (n.length <= 1 ? n : n[0] + "*".repeat(Math.min(n.length - 1, 3)));

function cors(req, env) {
  const o = req.headers.get("Origin") || "";
  const ok = V(env, "ALLOW_ORIGINS").split(",").map((s) => s.trim()).includes(o);
  return ok ? { "Access-Control-Allow-Origin": o, "Access-Control-Allow-Headers": "content-type,authorization", "Access-Control-Allow-Methods": "GET,POST,OPTIONS", "Vary": "Origin" } : {};
}
const J = (req, env, data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", ...cors(req, env) } });

function isAdmin(req, env) {
  const h = req.headers.get("authorization") || "";
  const k = h.startsWith("Bearer ") ? h.slice(7) : "";
  return !!env.ADMIN_KEY && k.length > 0 && sameStr(k, env.ADMIN_KEY);
}

async function turnstileOk(env, token, ip) {
  if (!env.TURNSTILE_SECRET) return true; // 아직 설정 전이면 통과 (로컬 시험용)
  const f = new FormData(); f.append("secret", env.TURNSTILE_SECRET); f.append("response", token || ""); if (ip) f.append("remoteip", ip);
  const r = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", { method: "POST", body: f });
  const d = await r.json().catch(() => ({})); return d.success ? true : (d["error-codes"] || ["unknown"]).join(",");
}

async function tgChatId(env) {
  const row = await env.DB.prepare("SELECT v FROM settings WHERE k='tg_chat'").first();
  return row ? row.v : null;
}
async function notify(env, text) {
  if (!env.TELEGRAM_TOKEN) return;
  const chat = await tgChatId(env); if (!chat) return;
  await fetch(`https://api.telegram.org/bot${env.TELEGRAM_TOKEN}/sendMessage`, {
    method: "POST", headers: { "content-type": "application/json" },
    body: JSON.stringify({ chat_id: chat, text, disable_web_page_preview: true }),
  }).catch(() => {});
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url); const p = url.pathname.replace(/\/+$/, "");
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(req, env) });
    const ip = req.headers.get("cf-connecting-ip") || "";
    try {
      // 상태 점검 (값은 안 보여 주고, 들어가 있는지만)
      if (req.method === "GET" && p === "/api/health") {
        let db = false; try { await env.DB.prepare("SELECT 1 FROM posts LIMIT 1").all(); db = true; } catch (_) {}
        return J(req, env, { db, admin_key: !!env.ADMIN_KEY, telegram_token: !!env.TELEGRAM_TOKEN, turnstile_secret: !!env.TURNSTILE_SECRET, telegram_linked: db ? !!(await tgChatId(env)) : false });
      }
      // 목록 (비밀글은 제목·내용 숨김)
      if (req.method === "GET" && p === "/api/posts") {
        const page = Math.max(1, parseInt(url.searchParams.get("page") || "1", 10)); const per = 15;
        const { results } = await env.DB.prepare(
          "SELECT id,created,name,category,title,secret,answered_at FROM posts WHERE hidden=0 ORDER BY id DESC LIMIT ? OFFSET ?"
        ).bind(per, (page - 1) * per).all();
        const total = (await env.DB.prepare("SELECT COUNT(*) c FROM posts WHERE hidden=0").first()).c;
        return J(req, env, { total, page, per, cats: CATS, items: results.map((r) => ({
          id: r.id, created: r.created, name: maskName(r.name), category: r.category,
          title: r.secret ? null : r.title, secret: !!r.secret, answered: !!r.answered_at })) });
      }
      // 글쓰기
      if (req.method === "POST" && p === "/api/posts") {
        const b = await req.json().catch(() => ({}));
        const d = { name: clip(b.name, MAX.name), contact: clip(b.contact, MAX.contact), category: CATS.includes(b.category) ? b.category : "기타",
          title: clip(b.title, MAX.title), body: clip(b.body, MAX.body), pw: String(b.pw ?? "").slice(0, MAX.pw), secret: b.secret === false ? 0 : 1,
          lang: b.lang === "en" ? "en" : "ko" };
        if (!b.agree) return J(req, env, { error: "agree" }, 400);
        if (!d.name || !d.title || !d.body) return J(req, env, { error: "required" }, 400);
        if (d.pw.length < 4) return J(req, env, { error: "pw" }, 400);
        if (b.website) return J(req, env, { ok: true }); // 숨은 칸 채운 봇 → 조용히 버림
        const ts = await turnstileOk(env, b.turnstile, ip);
        if (ts !== true) return J(req, env, { error: "bot", code: ts }, 400);
        const ipHash = await sha(ip + "|field-ask");
        const recent = (await env.DB.prepare("SELECT COUNT(*) c FROM posts WHERE ip_hash=? AND created > ?")
          .bind(ipHash, new Date(Date.now() - 3600e3).toISOString()).first()).c;
        if (recent >= 5) return J(req, env, { error: "rate" }, 429);
        const h = await hashPw(d.pw);
        const r = await env.DB.prepare("INSERT INTO posts (created,lang,name,contact,category,title,body,secret,pw_hash,pw_salt,ip_hash) VALUES (?,?,?,?,?,?,?,?,?,?,?)")
          .bind(now(), d.lang, d.name, d.contact, d.category, d.title, d.body, d.secret, h.hash, h.salt, ipHash).run();
        const id = r.meta.last_row_id;
        ctx.waitUntil(notify(env, `📮 새 현장 문의 #${id}${d.secret ? " 🔒" : ""}\n[${d.category}] ${d.title}\n${d.name} · ${d.contact || "연락처 없음"}\n\n${d.body.slice(0, 500)}\n\n${V(env, "SITE_URL")}/contact/admin/`));
        return J(req, env, { ok: true, id });
      }
      // 글 보기 (비밀글은 비밀번호 필요)
      let m = p.match(/^\/api\/posts\/(\d+)\/view$/);
      if (req.method === "POST" && m) {
        const b = await req.json().catch(() => ({}));
        const r = await env.DB.prepare("SELECT * FROM posts WHERE id=? AND hidden=0").bind(+m[1]).first();
        if (!r) return J(req, env, { error: "notfound" }, 404);
        if (r.secret && !isAdmin(req, env)) {
          const h = await hashPw(String(b.pw ?? "").slice(0, MAX.pw), r.pw_salt);
          if (!sameStr(h.hash, r.pw_hash)) return J(req, env, { error: "pw" }, 403);
        }
        return J(req, env, { id: r.id, created: r.created, name: maskName(r.name), category: r.category, title: r.title, body: r.body,
          secret: !!r.secret, answer: r.answer, answered_at: r.answered_at });
      }
      // ---- 관리자 ----
      if (p.startsWith("/api/admin")) {
        if (!isAdmin(req, env)) return J(req, env, { error: "auth" }, 401);
        if (req.method === "GET" && p === "/api/admin/posts") {
          const { results } = await env.DB.prepare("SELECT id,created,lang,name,contact,category,title,body,secret,answer,answered_at,hidden FROM posts ORDER BY id DESC LIMIT 200").all();
          return J(req, env, { items: results, tg: !!(await tgChatId(env)) });
        }
        m = p.match(/^\/api\/admin\/posts\/(\d+)\/answer$/);
        if (req.method === "POST" && m) {
          const b = await req.json().catch(() => ({}));
          const a = clip(b.answer, MAX.answer);
          await env.DB.prepare("UPDATE posts SET answer=?, answered_at=? WHERE id=?").bind(a || null, a ? now() : null, +m[1]).run();
          return J(req, env, { ok: true });
        }
        m = p.match(/^\/api\/admin\/posts\/(\d+)\/hide$/);
        if (req.method === "POST" && m) {
          const b = await req.json().catch(() => ({}));
          await env.DB.prepare("UPDATE posts SET hidden=? WHERE id=?").bind(b.hidden ? 1 : 0, +m[1]).run();
          return J(req, env, { ok: true });
        }
        // 텔레그램 연결: 봇에 /start 누른 사장님 계정을 찾아 저장
        if (req.method === "POST" && p === "/api/admin/telegram-link") {
          if (!env.TELEGRAM_TOKEN) return J(req, env, { error: "no_token" }, 400);
          const r = await fetch(`https://api.telegram.org/bot${env.TELEGRAM_TOKEN}/getUpdates`).then((x) => x.json());
          const want = V(env, "TG_USERNAME").toLowerCase();
          const hit = (r.result || []).map((u) => u.message?.chat).filter(Boolean).find((c) => (c.username || "").toLowerCase() === want);
          if (!hit) return J(req, env, { error: "not_found", hint: "봇에게 /start 를 먼저 보내 주세요" }, 404);
          await env.DB.prepare("INSERT OR REPLACE INTO settings (k,v) VALUES ('tg_chat',?)").bind(String(hit.id)).run();
          await notify(env, "✅ 현장 문의 알림이 연결됐습니다. 새 글이 올라오면 여기로 알려 드립니다.");
          return J(req, env, { ok: true });
        }
      }
      return J(req, env, { error: "notfound" }, 404);
    } catch (e) {
      return J(req, env, { error: "server", code: String(e && e.message || e).slice(0, 120) }, 500);
    }
  },
};
