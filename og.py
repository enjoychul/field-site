#!/usr/bin/env python3
"""공유 썸네일(og:image) 1200x630 생성 → assets/og/{lang}-{slug}.jpg
글꼴(Noto Sans CJK)이 있는 곳에서만 실행. 결과 이미지는 저장소에 같이 올라가므로 build.py는 글꼴 없이도 됩니다."""
import re, yaml
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).parent
CFG = yaml.safe_load((ROOT / "site.yaml").read_text(encoding="utf-8"))
OUT = ROOT / "assets" / "og"; OUT.mkdir(exist_ok=True)
FB = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"; FR = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
def F(path, n): return ImageFont.truetype(path, n, index=1)
W, H = 1200, 630
def wrap(d, text, font, maxw, maxl):
    words = text.split(" "); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
            while d.textlength(cur, font=font) > maxw:  # 아주 긴 단어
                k = len(cur)
                while d.textlength(cur[:k], font=font) > maxw: k -= 1
                lines.append(cur[:k]); cur = cur[k:]
    if cur: lines.append(cur)
    if len(lines) > maxl:
        lines = lines[:maxl]; lines[-1] = lines[-1].rstrip() + "…"
    return lines
def card(lang, slug, title, sub, cat, ep=None):
    im = Image.new("RGB", (W, H), "#0b1422"); d = ImageDraw.Draw(im)
    col = CFG["categories"].get(cat, {}).get("color", "#3fd2ea")
    for x in range(0, W, 40): d.line([(x, 0), (x, H)], fill="#0f1b2d")
    for y in range(0, H, 40): d.line([(0, y), (W, y)], fill="#0f1b2d")
    d.rectangle([0, 0, 14, H], fill=col)
    th = ROOT / "assets" / "img" / "shorts" / f"ep{ep}.jpg"
    text_w = 1040
    if ep and th.exists():
        t = Image.open(th).convert("RGB").resize((270, 480), Image.LANCZOS)
        im.paste(t, (W - 270 - 60, (H - 480) // 2)); d.rectangle([W - 330 - 1, 74, W - 59, 555], outline="#1f2d45", width=2)
        text_w = 720
    d.ellipse([60, 58, 80, 78], fill="#3ee08f")
    d.text((94, 50), CFG["lang"][lang]["title"], font=F(FB, 30), fill="#e6eef7")
    cn = CFG["categories"].get(cat, {}).get("name_" + lang, "")
    tag = "" if slug == "home" else ((f"{ep}편 · " if lang == "ko" else f"Ep.{ep} · ") + cn if ep else cn)
    d.text((62, 112), tag, font=F(FB, 26), fill=col if cat != "m" else "#6f93ff")
    fz = 64
    while True:
        ft = F(FB, fz); lines = wrap(d, title, ft, text_w - 62, 4)
        if len(lines) <= 3 or fz <= 46: break
        fz -= 4
    y = 170
    for ln in lines: d.text((60, y), ln, font=ft, fill="#ffffff"); y += int(fz * 1.28)
    if sub:
        fs = F(FR, 28); y += 14
        for ln in wrap(d, sub, fs, text_w - 62, 2): d.text((62, y), ln, font=fs, fill="#8fa3bb"); y += 40
    d.text((60, H - 70), "field.naturewide.co.kr", font=F(FR, 26), fill="#3fd2ea")
    im.save(OUT / f"{lang}-{slug}.jpg", quality=86)
n = 0
for lang in ("ko", "en"):
    L = CFG["lang"][lang]
    card(lang, "home", L["tagline"], L.get("home_tab", ""), "b")
    for kind in ("notes", "tools"):
        for p in sorted((ROOT / "content" / lang / kind).glob("*.md")):
            m = yaml.safe_load(re.match(r"^---\n(.*?)\n---\n", p.read_text(encoding="utf-8"), re.S).group(1))
            card(lang, m["slug"], m["title"], m.get("short", "") if m.get("short") not in m["title"] else "", m["cat"], m.get("episode")); n += 1
print("og images:", n + 2)
