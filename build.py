#!/usr/bin/env python3
"""현장맨 김폭기 / Field Fix Notes 사이트 빌더 (한국어 + 영어)

content/ko/{notes,tools}/*.md  → dist/        (한국어, 기본)
content/en/{notes,tools}/*.md  → dist/en/     (영어)
같은 slug끼리 서로 짝(hreflang)으로 연결됩니다.

사용:  python build.py          → dist/        (GitHub에 올릴 결과)
       python build.py --local  → dist_local/  (index.html 더블클릭 미리보기용)
"""
import re, json, shutil, html, datetime, sys
from pathlib import Path
import yaml, markdown

LOCAL = "--local" in sys.argv
# 도메인 연결 전 github.io/저장소명 주소로 볼 때: python build.py --prefix /field-site
PREFIX = sys.argv[sys.argv.index("--prefix") + 1].rstrip("/") if "--prefix" in sys.argv else ""
ROOT = Path(__file__).parent
DIST = ROOT / ("dist_local" if LOCAL else "dist")
CFG = yaml.safe_load((ROOT / "site.yaml").read_text(encoding="utf-8"))
LANGS = ["ko", "en"]
BASE = CFG["base_url"]
E = html.escape
TODAY = datetime.date.today().isoformat()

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

def sidebar(lang):
    eps = sorted([p for p in PAGES[lang] if p.get("episode")], key=lambda p: -p["episode"])[:8]
    ep = L(lang, "ep")
    vids = "".join(f'<li><a href="{E(p.get("video") or CFG["youtube"])}"><b>{ep.format(n=p["episode"])}</b> {E(p.get("short", p["title"]))}</a></li>' for p in eps)
    return f"""<aside class="side">
<section class="sbox yt"><h2>{L(lang,'yt_h')}</h2><ul>{vids}</ul><a class="sall" href="{E(CFG['youtube'])}">{L(lang,'yt_all')}</a></section>
{ad(lang, "ad_slot_side", "300 × 600")}
<section class="sbox book"><h2>{L(lang,'book_h')}</h2><p>{E(L(lang,'book_title'))}</p><p class="sm">{E(L(lang,'book_sub'))}</p><a class="btn" href="{E(L(lang,'book_url'))}">{L(lang,'book_btn')}</a></section>
<section class="sbox"><h2>{L(lang,'contact_h')}</h2><p class="sm">{E(L(lang,'contact_sub'))}</p><a class="btn ghost2" href="{pre(lang)}/contact/">{L(lang,'contact_btn')}</a></section>
</aside>"""

def cta(lang):
    return f"""<section class="band">
<div><h2>{L(lang,'band_h')}</h2><p>{E(L(lang,'band_p'))}</p></div>
<div class="bandbtn"><a class="btn" href="{pre(lang)}/contact/">{L(lang,'contact_btn')}</a><a class="btn ghost" href="{E(L(lang,'book_url'))}">{L(lang,'book_btn')}</a></div></section>"""

def alternates(path):
    """같은 path가 ko/en 모두 있으면 hreflang 링크"""
    have = {lg: any(p["path"] == path for p in PAGES[lg]) or path in ("/", "/contact/") for lg in LANGS}
    if not all(have.values()): return "", {}
    tags = "".join(f'<link rel="alternate" hreflang="{lg}" href="{BASE}{pre(lg)}{path}">' for lg in LANGS)
    tags += f'<link rel="alternate" hreflang="x-default" href="{BASE}/en{path}">'
    return tags, {lg: pre(lg) + path for lg in LANGS}

ORG = {"@type": "Organization", "name": "Naturewide", "url": "https://naturewide.co.kr"}

def shell(lang, path, title, body, desc="", hero="", ld=None, image=None, ogtype="website"):
    site = L(lang, "title")
    full = f"{title} · {site}" if title != site else f"{site} — {L(lang,'tagline')}"
    desc = desc or L(lang, "tagline")
    canon = BASE + pre(lang) + path
    alt, pair = alternates(path)
    other = "en" if lang == "ko" else "ko"
    sw = f'<a class="lang" href="{pair[other]}" hreflang="{other}">{L(other,"lang_name")}</a>' if pair else \
         f'<a class="lang" href="{pre(other)}/" hreflang="{other}">{L(other,"lang_name")}</a>'
    img = f'<meta property="og:image" content="{BASE}{image}">' if image else ""
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    adsrc = f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADS}" crossorigin="anonymous"></script>' if ADS else ""
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(full)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">{alt}
<meta property="og:type" content="{ogtype}"><meta property="og:site_name" content="{E(site)}"><meta property="og:locale" content="{'ko_KR' if lang=='ko' else 'en_US'}">
<meta property="og:title" content="{E(full)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{canon}">{img}
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="/assets/site.css">{lds}{adsrc}
</head><body>
<header class="top"><a class="brand" href="{pre(lang)}/">{E(site)}</a>
<div class="ts"><label for="ts" class="sr">{L(lang,'search')}</label><input id="ts" type="search" placeholder="{E(L(lang,'search_ph'))}" autocomplete="off"><div id="tsr" class="tsr" hidden></div></div>
<nav><a href="{pre(lang)}/#notes">{L(lang,'nav_notes')}</a><a href="{pre(lang)}/#tools">{L(lang,'nav_tools')}</a><a href="{E(CFG['youtube'])}">YouTube</a>{sw}<a class="cta" href="{pre(lang)}/contact/">{L(lang,'contact_btn')}</a></nav></header>
{hero}
<div class="wrap"><main>{body}</main>{sidebar(lang)}</div>
<footer class="foot"><div>{E(site)} · Naturewide</div>
<div><a href="mailto:{CFG['email']}">{CFG['email']}</a> · <a href="{E(CFG['youtube'])}">YouTube</a></div></footer>
<script src="/assets/search.js" defer></script>
</body></html>"""

def card(lang, p):
    ep = f"<span class='ep'>{L(lang,'ep').format(n=p['episode'])}</span>" if p.get("episode") else ""
    q = E(p['title'] + ' ' + p.get('summary', '') + ' ' + re.sub(r'<[^>]+>', ' ', p['html'])[:1500])
    return ('<a class="card" href="' + p['url'] + '" data-q="' + q + '">'
            f"<span class='dot' style='background:{color(p['cat'])}'></span>"
            f"<span class='ct'>{E(p['title'])}</span>{ep}<span class='cs'>{E(p.get('summary',''))}</span></a>")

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
    """그래프는 각 언어 첫 화면에서 열리므로, 로컬에선 그 위치 기준 상대경로"""
    return localurl(path) if LOCAL else PREFIX + pre(lang) + path
def graph(lang):
    pages = PAGES[lang]
    nodes, links, seen = [], set(), set()
    for p in pages:
        nodes.append({"id": p["slug"], "t": p.get("short", p["title"]), "c": p["cat"], "u": nurl(lang, p["path"]), "g": 0}); seen.add(p["slug"])
    for q in CFG.get("planned", []):
        if q["slug"] not in seen:
            nodes.append({"id": q["slug"], "t": q["title_" + lang], "c": q["cat"], "u": None, "g": 1}); seen.add(q["slug"])
    nodes += [{"id": "book", "t": L(lang, "book_h"), "c": "b", "u": L(lang, "book_url"), "g": 0},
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
        "u": localurl(p["url"]), "x": re.sub(r"<[^>]+>", " ", p["html"])[:2000]} for p in pages], ensure_ascii=False), encoding="utf-8")

    notes = sorted([p for p in pages if p["kind"] == "notes"], key=lambda p: p["date"], reverse=True)
    tools = [p for p in pages if p["kind"] == "tools"]
    legend = "".join(f"<span><i style='background:{color(k)}'></i>{E(cat_name(lang,k))}</span>" for k in CFG["categories"])
    hero = f"""<section class="hero">
  <p class="kicker">{E(L(lang,'tagline'))}</p>
  <div class="sheet">
    <div id="graph" aria-label="{E(L(lang,'graph_label'))}"></div>
    <div class="legend">{legend}<span><i class="g"></i>{L(lang,'soon')}</span></div>
    <table class="titleblock" aria-hidden="true">
      <tr><td>Sheet</td><td>{E(L(lang,'sheet'))}</td></tr><tr><td>Items</td><td>{len(pages)} / {len(g['nodes'])}</td></tr><tr><td>Update</td><td>{TODAY}</td></tr>
    </table>
  </div>
  <p class="gh">{E(L(lang,'graph_hint'))}</p>
</section>"""
    index = f"""<section id="tools"><h2>{L(lang,'nav_tools')}</h2><div class="grid">{''.join(card(lang,p) for p in tools)}</div></section>
{ad(lang, "ad_slot_infeed", "in-feed")}
<section id="notes"><h2>{L(lang,'nav_notes')}</h2><div class="grid">{''.join(card(lang,p) for p in notes)}</div></section>
{cta(lang)}
<script src="https://cdn.jsdelivr.net/npm/d3@7.8.5/dist/d3.min.js"></script>
<script src="/assets/graph.js"></script>"""
    site_ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": L(lang, "title"), "url": BASE + pre(lang) + "/",
                "inLanguage": lang, "description": L(lang, "tagline"), "publisher": ORG}]
    write(lang, "/", shell(lang, "/", L(lang, "title"), index, hero=hero, ld=site_ld))
    sitemap.append((pre(lang) + "/", TODAY))

    for p in pages:
        ep = (" · " + L(lang, "ep_long").format(n=p["episode"])) if p.get("episode") else ""
        body = f"""<article class="doc">
<p class="crumb"><span class="dot" style="background:{color(p['cat'])}"></span>{E(cat_name(lang,p['cat']))}{ep}</p>
<h1>{E(p['title'])}</h1>
<p class="lede">{E(p.get('summary',''))}</p>
{with_ad(lang, p['html'])}
<aside class="rel"><h2>{L(lang,'related')}</h2><div>{related(lang,p)}</div></aside>
</article>{cta(lang)}"""
        im = re.search(r'src="(/assets/img/[^"]+)"', p["html"])
        write(lang, p["path"], shell(lang, p["path"], p["title"], body, p.get("summary", ""), ld=ld_for(lang, p),
              image=im.group(1) if im else None, ogtype="article" if p["kind"] == "notes" else "website"))
        sitemap.append((p["url"], str(p.get("updated", p["date"]))))

    svc = "".join(f"<li>{E(x)}</li>" for x in L(lang, "services"))
    contact = f"""<article class="doc"><h1>{L(lang,'contact_btn')}</h1>
<p class="lede">{E(L(lang,'contact_lede'))}</p><h2>{L(lang,'contact_what')}</h2><ul>{svc}</ul>
<h2>{L(lang,'contact_how')}</h2><p>Email <a href="mailto:{CFG['email']}">{CFG['email']}</a></p>
<p class="hint">{E(L(lang,'contact_hint'))}</p></article>"""
    write(lang, "/contact/", shell(lang, "/contact/", L(lang, "contact_btn"), contact, L(lang, "contact_sub")))
    sitemap.append((pre(lang) + "/contact/", TODAY))

if not LOCAL:
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{BASE}{u}</loc><lastmod>{d}</lastmod></url>" for u, d in sitemap) + "</urlset>", encoding="utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    if not PREFIX: (DIST / "CNAME").write_text(BASE.split("//")[1] + "\n")
    (DIST / ".nojekyll").write_text("")
    llm = []
    for lang in LANGS:
        llm.append(f"## {L(lang,'title')} ({lang})\n> {L(lang,'tagline')}\n")
        llm += [f"- [{p['title']}]({BASE}{p['url']}): {p.get('summary','')}" for p in PAGES[lang]]
        llm.append("")
    (DIST / "llms.txt").write_text(f"# {CFG['lang']['en']['title']} / {CFG['lang']['ko']['title']}\n\n" + "\n".join(llm) + f"\nContact: {CFG['email']}\n", encoding="utf-8")

print("built:", {lg: len(PAGES[lg]) for lg in LANGS}, "→", DIST.name)
