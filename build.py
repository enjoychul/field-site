#!/usr/bin/env python3
"""현장맨 김폭기 / Field Fix Notes 사이트 빌더 (한국어 + 영어)

content/ko/{notes,tools}/*.md  → dist/        (한국어, 기본)
content/en/{notes,tools}/*.md  → dist/en/     (영어)
같은 slug끼리 서로 짝(hreflang)으로 연결됩니다.

사용:  python build.py          → dist/        (GitHub에 올릴 결과)
       python build.py --local  → dist_local/  (index.html 더블클릭 미리보기용)
"""
import os, re, json, shutil, html, datetime, sys
from pathlib import Path
import yaml, markdown

LOCAL = "--local" in sys.argv
# 도메인 연결 전 github.io/저장소명 주소로 볼 때: python build.py --prefix /field-site
PREFIX = sys.argv[sys.argv.index("--prefix") + 1].rstrip("/") if "--prefix" in sys.argv else ""
ROOT = Path(__file__).parent
DIST = ROOT / ("dist_local" if LOCAL else "dist")
CFG = yaml.safe_load((ROOT / "site.yaml").read_text(encoding="utf-8"))
BOARD_API = os.environ.get("BOARD_API") or CFG.get("board_api", "")
import hashlib
ASSET_V = hashlib.md5(((ROOT / "assets" / "board.js").read_bytes() + (ROOT / "assets" / "board-admin.js").read_bytes())).hexdigest()[:8]
LANGS = ["ko", "en"]
BASE = CFG["base_url"]
E = html.escape
TODAY = datetime.date.today().isoformat()
VERIFY = "".join(f'<meta name="{n}" content="{html.escape(str(CFG[k]))}">' for k, n in
                 (("google_verify", "google-site-verification"), ("naver_verify", "naver-site-verification")) if CFG.get(k))
BEACON = (f'<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{{"token": "{CFG["cf_beacon"]}"}}\'></script>'
          if CFG.get("cf_beacon") and not LOCAL else "")

def tab_title(p):
    """탭 제목: 핵심어(short)가 앞에 오도록"""
    if p.get("tab"): return p["tab"]
    t, sh = p["title"], str(p.get("short", ""))
    head = t.split(" — ")[0]
    if not sh or all(w in head for w in re.split(r"[\s·/]+", sh) if w): return t
    if " — " in t:
        a, b = t.split(" — ", 1); return f"{b[:1].upper()}{b[1:]} — {a}"
    return f"{sh} — {t}"

def L(lang, key):
    return CFG["lang"][lang][key]

def pre(lang):
    return "" if lang == "ko" else "/en"

def load(lang):
    out = []
    for kind in ("notes", "tools"):
        d = ROOT / "content" / lang / kind
        for p in sorted(d.glob("*.md")) if d.exists() else []:
            m = re.match(r"^---\n(.*?)\n---\n(.*)$", p.read_text(encoding="utf-8"), re.S)
            meta, body = yaml.safe_load(m.group(1)), m.group(2)
            meta["kind"], meta["lang"] = kind, lang
            path = meta.get("path") or (f"/notes/{meta['slug']}/" if kind == "notes" else f"/tools/{meta['slug']}/")
            meta["path"] = path
            meta["url"] = pre(lang) + path
            body = re.sub(r'\]\(/(?!/)', f"]({pre(lang)}/", body) if lang != "ko" else body  # 본문 내부 링크
            body = body.replace(f"]({pre(lang)}/assets/", "](/assets/")                      # 이미지는 공용
            meta["html"] = markdown.markdown(body, extensions=["tables", "fenced_code"])
            meta["date"] = str(meta.get("date", ""))
            out.append(meta)
    return out

PAGES = {lg: load(lg) for lg in LANGS}
BY = {lg: {p["slug"]: p for p in PAGES[lg]} for lg in LANGS}

# ---------- 경로 처리 (로컬 미리보기는 상대경로 + index.html) ----------
def rel(htmltext, url):
    if not LOCAL:
        return re.sub(r'(href|src)="/(?!/)', lambda m: f'{m.group(1)}="{PREFIX}/', htmltext) if PREFIX else htmltext
    depth = len([x for x in url.strip("/").split("/") if x])
    up = "../" * depth
    def fix(m):
        attr, path = m.group(1), m.group(2)
        path, _, frag = path.partition("#")
        if path == "" or path.endswith("/"): path += "index.html"
        return f'{attr}="{up}{path}{"#" + frag if frag else ""}"'
    return re.sub(r'(href|src)="/(?!/)([^"]*)"', fix, htmltext)

def localurl(u):
    if not u or not u.startswith("/"): return u
    if not LOCAL: return PREFIX + u
    return u.lstrip("/") + ("index.html" if u.endswith("/") else "")

# ---------- 광고 ----------
ADS = (CFG.get("adsense_client") or "").strip()
def ad(lang, slot_key, size):
    slot = CFG.get(slot_key, "")
    if ADS and slot:
        return (f'<div class="ad"><span class="adl">{L(lang,"ad")}</span><ins class="adsbygoogle" style="display:block" '
                f'data-ad-client="{ADS}" data-ad-slot="{slot}" data-ad-format="auto" data-full-width-responsive="true"></ins>'
                '<script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></div>')
    if LOCAL:
        return f'<div class="ad ph"><span class="adl">{L(lang,"ad_ph")}</span><span>{size}</span></div>'
    return ""

def with_ad(lang, h):
    parts = h.split("<h2>")
    if len(parts) < 3: return h
    return "<h2>".join(parts[:2]) + ad(lang, "ad_slot_article", "in-article") + "<h2>" + "<h2>".join(parts[2:])

# ---------- 공통 조각 ----------
def cat_name(lang, c): return CFG["categories"][c]["name_" + lang]
def color(c): return CFG["categories"][c]["color"]
CAT_ORDER = list(CFG["categories"])

ICONS = {  # 분류 아이콘 (선 아이콘, 16px)
 "w": '<rect x="2.5" y="3" width="11" height="7.5" rx="1"/><path d="M5 13.5h6M8 10.5v3M4.5 8l2-2 1.5 1.5 3-3"/>',
 "m": '<path d="M2 8h3l2-4 2 8 2-4h3"/>',
 "g": '<rect x="2" y="4" width="12" height="9" rx="1.5"/><rect x="6" y="6.5" width="4" height="4" rx=".5"/><path d="M4 2v2M6.5 2v2M9 2v2M11.5 2v2"/>',
 "s": '<circle cx="8" cy="8" r="2.5"/><path d="M3.5 3.5a6.4 6.4 0 0 0 0 9M12.5 3.5a6.4 6.4 0 0 1 0 9"/>',
 "p": '<rect x="4" y="4" width="8" height="8" rx="1"/><path d="M6 2v2M10 2v2M6 12v2M10 12v2M2 6h2M2 10h2M12 6h2M12 10h2"/>',
 "t": '<path d="M10.5 2.5a3 3 0 0 0-3.8 3.8L2.5 10.5l3 3 4.2-4.2a3 3 0 0 0 3.8-3.8l-2 2-1.5-.5-.5-1.5z"/>',
 "b": '<path d="M3 3h4a2 2 0 0 1 2 2v8a1.5 1.5 0 0 0-1.5-1.5H3zM13 3H9.5"/><path d="M13 3v8.5H9"/>',
}
def icon(c):
    return f'<svg class="ic" viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[c]}</svg>'

def explorer(lang, cur=None):
    out = []
    soon = L(lang, "soon")
    for c in CAT_ORDER:
        if c == "b":
            lis = (f'<li><a href="{E(L(lang,"book_url"))}"><span class="nd"></span>{E(L(lang,"book_h"))}</a></li>'
                   f'<li><a href="{pre(lang)}/contact/"{" class=cur" if cur=="contact" else ""}><span class="nd"></span>{E(L(lang,"contact_btn"))}</a></li>')
            n, tot = 2, 2
        else:
            items = [p for p in PAGES[lang] if p["cat"] == c]
            ghosts = [q for q in CFG.get("planned", []) if q["cat"] == c and q["slug"] not in BY[lang]]
            lis = "".join(f'<li><a href="{p["url"]}"{" class=cur" if p["slug"]==cur else ""}><span class="nd"></span>{E(p.get("short", p["title"]))}</a></li>' for p in items)
            lis += "".join(f'<li class="gh"><span class="nd"></span>{E(q["title_"+lang])}<em>{soon}</em></li>' for q in ghosts)
            n, tot = len(items), len(items) + len(ghosts)
        pct = int(100 * n / tot) if tot else 0
        has_cur = cur and (cur == "contact" and c == "b" or any(p["slug"] == cur and p["cat"] == c for p in PAGES[lang]))
        out.append(f'<details open class="cat{" here" if has_cur else ""}" style="--c:{color(c)}"><summary>{icon(c)}<span class="cn">{E(cat_name(lang,c))}</span>'
                   f'<span class="n">{n}<small>/{tot}</small></span></summary><div class="bar"><i style="width:{pct}%"></i></div><ul>{lis}</ul></details>')
    return "".join(out)

def left(lang, path, cur=None):
    other = "en" if lang == "ko" else "ko"
    _, pair = alternates(path)
    sw = pair.get(other) or pre(other) + "/"
    return f"""<aside class="left">
<div class="ts"><label for="ts" class="sr">{L(lang,'search')}</label><input id="ts" type="search" placeholder="{E(L(lang,'search_ph'))}" autocomplete="off"><div id="tsr" class="tsr" hidden></div></div>
<nav class="exp">{explorer(lang, cur)}
</nav>
</aside>"""

def topbar(lang, path):
    other = "en" if lang == "ko" else "ko"
    _, pair = alternates(path)
    sw = pair.get(other) or pre(other) + "/"
    return f"""<header class="top"><div class="topin">
<a class="brand" href="{pre(lang)}/"><span class="led"></span>{E(L(lang,'title'))}</a>
<nav class="tabs"><a href="{pre(lang)}/#notes">{L(lang,'nav_notes')}</a><a href="{pre(lang)}/#tools">{L(lang,'nav_tools')}</a><a href="{E(CFG['youtube'])}">YouTube</a><a href="{E(L(lang,'book_url'))}">{L(lang,'book_h')}</a><a class="lang" href="{sw}" hreflang="{other}">{L(other,'lang_name')}</a><a class="cta" href="{pre(lang)}/contact/">{L(lang,'contact_btn')}</a></nav>
<button class="menu" type="button" aria-label="menu" aria-expanded="false">☰</button></div></header>"""

def promo(lang):
    eps = sorted([p for p in PAGES[lang] if p.get("episode")], key=lambda p: (not p.get("video"), -p["episode"]))[:3]  # 영상 링크 있는 편 우선
    def card(p):
        th = ROOT / "assets" / "img" / "shorts" / f"ep{p['episode']}.jpg"
        img = f'<span class="th"><img src="/assets/img/shorts/ep{p["episode"]}.jpg" alt="" loading="lazy" width="72" height="128"><i class="pl"></i></span>' if th.exists() else '<span class="th none"><i class="pl"></i></span>'
        return (f'<li><a href="{E(p.get("video") or CFG["youtube"])}">{img}<span class="tx">'
                f'<span class="hd"><b>{L(lang,"ep").format(n=p["episode"])}</b>{E(p.get("short", p["title"]))}</span>'
                f'<span class="ti">{E(p["title"])}</span></span></a></li>')
    vids = "".join(card(p) for p in eps)
    return f"""<section class="panel yt"><h3>{YT_SVG}<span>{L(lang,'yt_h')}</span></h3><ul>{vids}</ul><a class="more" href="{E(CFG['youtube'])}">{L(lang,'yt_all')} →</a></section>
{ad(lang, "ad_slot_side", "300 × 600")}
<section class="panel book"><h3>{L(lang,'book_h')}</h3><p class="bt">{E(L(lang,'book_title'))}</p><p class="sm">{E(L(lang,'book_sub'))}</p><a class="btn" href="{E(L(lang,'book_url'))}">{L(lang,'book_btn')}</a></section>
<section class="panel"><h3>{L(lang,'contact_h')}</h3><p class="sm">{E(L(lang,'contact_sub'))}</p><a class="btn line" href="{pre(lang)}/contact/">{L(lang,'contact_btn')}</a></section>"""

def cta(lang):
    return f"""<section class="band"><div><h2>{L(lang,'band_h')}</h2><p>{E(L(lang,'band_p'))}</p></div>
<div class="bandbtn"><a class="btn" href="{pre(lang)}/contact/">{L(lang,'contact_btn')}</a><a class="btn line" href="{E(L(lang,'book_url'))}">{L(lang,'book_btn')}</a></div></section>"""

def alternates(path):
    have = {lg: any(p["path"] == path for p in PAGES[lg]) or path in ("/", "/contact/", "/about/", "/privacy/") for lg in LANGS}
    if not all(have.values()): return "", {}
    tags = "".join(f'<link rel="alternate" hreflang="{lg}" href="{BASE}{pre(lg)}{path}">' for lg in LANGS)
    tags += f'<link rel="alternate" hreflang="x-default" href="{BASE}/en{path}">'
    return tags, {lg: pre(lg) + path for lg in LANGS}

ORG = {"@type": "Organization", "name": "Naturewide", "url": "https://naturewide.co.kr"}

def shell(lang, path, title, body, desc="", ld=None, image=None, ogtype="website", right="", cur=None, wide=False, right2="", tab=None):
    site = L(lang, "title")
    full = f"{tab or title} · {site}" if title != site else f"{site} · {L(lang,'home_tab')}"
    desc = desc or L(lang, "tagline")
    canon = BASE + pre(lang) + path
    alt, _ = alternates(path)
    if not image:
        slug = (cur if cur and (ROOT / "assets" / "og" / f"{lang}-{cur}.jpg").exists() else "home")
        image = f"/assets/og/{lang}-{slug}.jpg" if (ROOT / "assets" / "og" / f"{lang}-{slug}.jpg").exists() else None
    img = (f'<meta property="og:image" content="{BASE}{image}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
           f'<meta name="twitter:image" content="{BASE}{image}">') if image else ""
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    adsrc = f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADS}" crossorigin="anonymous"></script>' if ADS else ""
    return f"""<!doctype html>
<html lang="{lang}"{' data-local="1"' if LOCAL else ''}><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(full)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">{alt}
<meta property="og:type" content="{ogtype}"><meta property="og:site_name" content="{E(site)}"><meta property="og:locale" content="{'ko_KR' if lang=='ko' else 'en_US'}">
<meta property="og:title" content="{E(full)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{canon}">{img}
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#0a111d">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fontsource/jetbrains-mono@5.0.20/400.css">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="icon" href="/assets/favicon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">{VERIFY}
<link rel="stylesheet" href="/assets/site.css">{lds}{adsrc}
</head><body>
{topbar(lang, path)}
<div class="page{' wide' if wide else ''}">
{left(lang, path, cur)}
<main class="center">{body}</main>
<aside class="right">{right}{promo(lang)}{right2}</aside>
</div>
<footer class="foot"><span>{E(site)} · Naturewide</span><span><a href="{pre(lang)}/about/">{L(lang,'about_h')}</a> · <a href="{pre(lang)}/privacy/">{L(lang,'privacy_h')}</a> · <a href="mailto:{CFG['email']}">{CFG['email']}</a></span></footer>
<script src="https://cdn.jsdelivr.net/npm/d3@7.8.5/dist/d3.min.js"></script>
<script src="/assets/graph.js"></script>
<script src="/assets/search.js"></script>{BEACON}
</body></html>"""

def row(lang, p):
    ep = f"<span class='ep'>{L(lang,'ep').format(n=p['episode'])}</span>" if p.get("episode") else ""
    return (f'<li><a href="{p["url"]}"><i style="--c:{color(p["cat"])}"></i><span class="rt">{E(p["title"])}</span>{ep}'
            f'<span class="rs">{E(p.get("summary",""))}</span><span class="rd">{p["date"]}</span></a></li>')

YT_SVG = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><rect x="1" y="4" width="22" height="16" rx="5" fill="#ff0033"/><path d="M10 8.5v7l6-3.5z" fill="#fff"/></svg>'
def shorts_link(lang, p):
    src = p if p.get("episode") else next((BY[lang][l] for l in p.get("links", []) if l in BY[lang] and BY[lang][l].get("episode")), None)
    if not src: return ""
    href = src.get("video") or CFG["youtube"]
    return (f'<a class="shorts" href="{E(href)}">{YT_SVG}<span class="sl">{L(lang,"shorts_watch")}</span>'
            f'<span class="se">{L(lang,"ep").format(n=src["episode"])}</span><span class="st">{E(src["title"])}</span></a>')

def add_ids(h):
    toc, n = [], [0]
    def f(m):
        n[0] += 1; toc.append((f"s{n[0]}", re.sub(r"<[^>]+>", "", m.group(1))))
        return f'<h2 id="s{n[0]}">{m.group(1)}</h2>'
    return re.sub(r"<h2>(.*?)</h2>", f, h), toc

def gurl(u):
    """그래프·검색용: 사이트 루트 기준 상대경로 (외부 링크는 그대로)"""
    return u if (not u or u.startswith("http") or u == "#") else u.lstrip("/")

def planned_title(lang, slug):
    q = next((x for x in CFG.get("planned", []) if x["slug"] == slug), None)
    return q and q.get("title_" + lang)

def related(lang, p):
    items = []
    for l in p.get("links", []):
        if l in BY[lang]:
            q = BY[lang][l]
            items.append('<a class="chip" href="' + q['url'] + '">' + f"<span class='dot' style='background:{color(q['cat'])}'></span>{E(q['title'])}</a>")
        elif planned_title(lang, l):
            items.append(f"<span class='chip ghost'>{E(planned_title(lang, l))} · {L(lang,'soon')}</span>")
    return "".join(items)

def crumbs(lang, p):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": L(lang, "title"), "item": BASE + pre(lang) + "/"},
        {"@type": "ListItem", "position": 2, "name": cat_name(lang, p["cat"]), "item": BASE + pre(lang) + ("/#tools" if p["kind"] == "tools" else "/#notes")},
        {"@type": "ListItem", "position": 3, "name": p["title"], "item": BASE + p["url"]}]}

def ld_for(lang, p):
    if p["kind"] == "tools":
        main = {"@context": "https://schema.org", "@type": "WebApplication", "name": p["title"], "description": p.get("summary", ""),
                "url": BASE + p["url"], "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "inLanguage": lang,
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW" if lang == "ko" else "USD"}, "publisher": ORG}
    else:
        main = {"@context": "https://schema.org", "@type": "TechArticle", "headline": p["title"], "description": p.get("summary", ""),
                "datePublished": p["date"], "dateModified": str(p.get("updated", p["date"])), "inLanguage": lang,
                "author": {"@type": "Person", "name": L(lang, "author")}, "publisher": ORG, "mainEntityOfPage": BASE + p["url"]}
        im = re.search(r'src="(/assets/img/[^"]+)"', p["html"])
        if im: main["image"] = BASE + im.group(1)
    return [main, crumbs(lang, p)]

# ---------- 그래프 ----------
def nurl(lang, path):
    return gurl(pre(lang) + path)
def graph(lang):
    pages = PAGES[lang]
    nodes, links, seen = [], set(), set()
    for p in pages:
        nodes.append({"id": p["slug"], "t": p.get("short", p["title"]), "c": p["cat"], "u": nurl(lang, p["path"]), "g": 0}); seen.add(p["slug"])
    for q in CFG.get("planned", []):
        if q["slug"] not in seen:
            nodes.append({"id": q["slug"], "t": q["title_" + lang], "c": q["cat"], "u": None, "g": 1}); seen.add(q["slug"])
    nodes += [{"id": "book", "t": L(lang, "book_h"), "c": "b", "u": gurl(L(lang, "book_url")), "g": 0},
              {"id": "contact", "t": L(lang, "contact_btn"), "c": "b", "u": nurl(lang, "/contact/"), "g": 0}]
    seen |= {"book", "contact"}
    def add(a, b):
        if a in seen and b in seen and a != b: links.add(tuple(sorted((a, b))))
    for p in pages:
        for l in p.get("links", []): add(p["slug"], l)
        if p["cat"] == "p": add("book", p["slug"])
        if p["kind"] == "notes": add("contact", p["slug"])
    for q in CFG.get("planned", []):
        for l in q.get("links", []): add(q["slug"], l)
    add("book", "pcb-cheap-diode"); add("contact", "rs485-basics")
    deg = {n["id"]: 0 for n in nodes}
    for a, b in links: deg[a] += 1; deg[b] += 1
    for n in nodes: n["r"] = 6 + min(deg[n["id"]], 6) * 1.4 + (4 if n["id"] in ("book", "contact") else 0)
    return {"nodes": nodes, "links": [{"source": a, "target": b} for a, b in sorted(links)],
            "cats": {k: v["color"] for k, v in CFG["categories"].items()}}

# ---------- 출력 ----------
if DIST.exists(): shutil.rmtree(DIST)
shutil.copytree(ROOT / "assets", DIST / "assets")

def write(lang, path, text):
    out = DIST / (pre(lang).strip("/")) / path.strip("/") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(rel(text, pre(lang) + path), encoding="utf-8")

sitemap = []
for lang in LANGS:
    pages = PAGES[lang]
    adir = DIST / pre(lang).strip("/") / "assets"; adir.mkdir(parents=True, exist_ok=True)
    g = graph(lang)
    (adir / "graph.json").write_text(json.dumps(g, ensure_ascii=False), encoding="utf-8")
    (adir / "search.json").write_text(json.dumps([{"t": p["title"], "s": p.get("summary", ""), "c": cat_name(lang, p["cat"]),
        "u": gurl(p["url"]), "x": re.sub(r"<[^>]+>", " ", p["html"])[:2000]} for p in pages], ensure_ascii=False), encoding="utf-8")

    notes = sorted([p for p in pages if p["kind"] == "notes"], key=lambda p: p["date"], reverse=True)
    tools = [p for p in pages if p["kind"] == "tools"]
    ghost_leg = f"<span><i class='gh'></i>{L(lang,'soon')}</span>" if any(q["slug"] not in BY[lang] for q in CFG.get("planned", [])) else ""
    legend = "".join(f"<span><i style='--c:{color(k)}'></i>{E(cat_name(lang,k))}</span>" for k in CFG["categories"])
    home = f"""<header class="phead"><p class="crumbs mono">~/{'ko' if lang=='ko' else 'en'}/index</p>
<h1 class="kicker">{E(L(lang,'tagline'))}</h1>
<p class="meta mono"><span class="ok">●</span> {len(pages)} pages · {len(g['nodes'])} nodes · {len(g['links'])} links · {TODAY}</p></header>
<section class="gpanel hud"><div id="graph" data-mode="global" aria-label="{E(L(lang,'graph_label'))}"></div>
<div class="legend">{legend}{ghost_leg}</div></section>
<p class="hint">{E(L(lang,'graph_hint'))}</p>
<section id="tools"><h2>{L(lang,'nav_tools')}</h2><ul class="rows">{''.join(row(lang,p) for p in tools)}</ul></section>
{ad(lang, "ad_slot_infeed", "in-feed")}
<section id="notes"><h2>{L(lang,'nav_notes')}</h2><ul class="rows">{''.join(row(lang,p) for p in notes)}</ul></section>
{cta(lang)}"""
    site_ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": L(lang, "title"), "url": BASE + pre(lang) + "/",
                "inLanguage": lang, "description": L(lang, "tagline"), "publisher": ORG}]
    write(lang, "/", shell(lang, "/", L(lang, "title"), home, ld=site_ld, wide=True))
    sitemap.append((pre(lang) + "/", TODAY))

    for p in pages:
        html_, toc = add_ids(p["html"])
        mins = max(1, round(len(re.sub(r"<[^>]+>", "", re.sub(r"<script.*?</script>", "", html_, flags=re.S))) / (500 if lang == "ko" else 1000)))
        ep = (" · " + L(lang, "ep_long").format(n=p["episode"])) if p.get("episode") else ""
        back = [q for q in pages if p["slug"] in q.get("links", [])]
        body = f"""<article class="doc">
<p class="crumbs"><a href="{pre(lang)}/">{E(L(lang,'title'))}</a> › <span>{E(cat_name(lang,p['cat']))}</span></p>
<h1>{E(p['title'])}</h1>
{shorts_link(lang, p)}
<p class="lede">{E(p.get('summary',''))}</p>
{with_ad(lang, html_)}
<aside class="rel"><h2>{L(lang,'related')}</h2><div>{related(lang,p)}</div></aside>
</article>{cta(lang)}"""
        tocs = "".join(f'<li><a href="#{i}">{E(t)}</a></li>' for i, t in toc)
        backs = "".join(f'<li><a href="{q["url"]}">{E(q["title"])}</a></li>' for q in back) or f'<li class="gh">—</li>'
        right = f"""<section class="panel hud lg"><h3>{L(lang,'graph_h')}</h3><div class="lgraph" data-focus="{p['slug']}"></div></section>"""
        right2 = f"""<section class="panel"><h3>{L(lang,'back_h')}</h3><ul class="back">{backs}</ul></section>"""
        im = re.search(r'src="(/assets/img/[^"]+)"', p["html"])
        write(lang, p["path"], shell(lang, p["path"], p["title"], body, tab=tab_title(p), desc=p.get("summary", ""), ld=ld_for(lang, p),
              ogtype="article" if p["kind"] == "notes" else "website", right=right, right2=right2, cur=p["slug"]))
        sitemap.append((p["url"], str(p.get("updated", p["date"]))))

    svc = "".join(f"<li>{E(x)}</li>" for x in L(lang, "services"))
    board = (f"""<div id="board" data-api="{E(BOARD_API)}" data-lang="{lang}" data-sitekey="{E(CFG.get('turnstile_sitekey',''))}"></div>"""
             f"""<noscript><p class="hint">{'게시판은 자바스크립트가 켜져 있어야 보입니다.' if lang=='ko' else 'The question board needs JavaScript.'}</p></noscript><script src="/assets/board.js?v={ASSET_V}" defer></script>""") if BOARD_API else ""
    contact = f"""<article class="doc"><p class="crumbs"><a href="{pre(lang)}/">{E(L(lang,'title'))}</a> › <span>{L(lang,'contact_btn')}</span></p>
<h1>{L(lang,'contact_btn')}</h1>
<p class="lede">{E(L(lang,'contact_lede'))}</p><h2>{L(lang,'contact_what')}</h2><ul>{svc}</ul>
<h2>{L(lang,'contact_how')}</h2><p>Email <a href="mailto:{CFG['email']}">{CFG['email']}</a></p>
<p class="hint">{E(L(lang,'contact_hint'))}</p>{board}</article>"""
    write(lang, "/contact/", shell(lang, "/contact/", L(lang, "contact_btn"), contact, L(lang, "contact_sub"), cur="contact"))
    if BOARD_API and lang == "ko":  # 관리자 화면 (검색 제외)
        adm = f"""<article class="doc"><h1>현장 문의 관리</h1><div id="board-admin" data-api="{E(BOARD_API)}"></div></article><script src="/assets/board-admin.js?v={ASSET_V}" defer></script>"""
        page = shell(lang, "/contact/admin/", "현장 문의 관리", adm, "", cur="contact").replace("<head>", '<head>\n<meta name="robots" content="noindex,nofollow">', 1)
        write(lang, "/contact/admin/", page)
    sitemap.append((pre(lang) + "/contact/", TODAY))

    for slug in ("about", "privacy"):
        f = ROOT / "content" / lang / "pages" / f"{slug}.md"
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", f.read_text(encoding="utf-8"), re.S)
        meta, md = yaml.safe_load(m.group(1)), m.group(2)
        if lang != "ko": md = re.sub(r'\]\(/(?!/)', "](/en/", md)
        doc = (f'<article class="doc"><p class="crumbs"><a href="{pre(lang)}/">{E(L(lang,"title"))}</a> › <span>{E(meta["title"])}</span></p>'
               f'<h1>{E(meta["title"])}</h1><p class="lede">{E(meta["summary"])}</p>'
               + markdown.markdown(md, extensions=["tables"]) + "</article>")
        write(lang, f"/{slug}/", shell(lang, f"/{slug}/", meta["title"], doc, meta["summary"], cur=slug))
        sitemap.append((pre(lang) + f"/{slug}/", TODAY))

if not LOCAL:
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{BASE}{u}</loc><lastmod>{d}</lastmod></url>" for u, d in sitemap) + "</urlset>", encoding="utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    if not PREFIX: (DIST / "CNAME").write_text(BASE.split("//")[1] + "\n")
    (DIST / ".nojekyll").write_text("")
    shutil.copy(ROOT / "assets" / "favicon.ico", DIST / "favicon.ico")
    llm = []
    for lang in LANGS:
        llm.append(f"## {L(lang,'title')} ({lang})\n> {L(lang,'tagline')}\n")
        llm += [f"- [{p['title']}]({BASE}{p['url']}): {p.get('summary','')}" for p in PAGES[lang]]
        llm.append("")
    (DIST / "llms.txt").write_text(f"# {CFG['lang']['en']['title']} / {CFG['lang']['ko']['title']}\n\n" + "\n".join(llm) + f"\nContact: {CFG['email']}\n", encoding="utf-8")

print("built:", {lg: len(PAGES[lg]) for lg in LANGS}, "→", DIST.name)
