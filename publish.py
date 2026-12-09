#!/usr/bin/env python3
"""사이트 올리기 한 번에 — python3 publish.py "커밋 메시지"

순서
  1. 점검   : 노트 frontmatter(제목·slug·분류·요약), 영어판 짝, 영상 링크, 썸네일, 본문 길이
  2. 생성   : 공유 썸네일(og.py) · 그림(figs.py) · 빌드(build.py / --local)
  3. 올리기 : field-site 저장소에 복사 → 커밋 → GitHub push (1~2분 뒤 사이트 반영)
  4. 목록   : PC(C:\\claude\\field-site)에 반영할 파일 목록을 pc_sync.json으로 출력

옵션
  --check   점검만 하고 끝
  --no-push 빌드까지만 (미리보기 확인용)
"""
import sys, re, json, subprocess, shutil
from pathlib import Path
import yaml

ROOT = Path(__file__).parent
REPO = Path("/home/claude/field-site")
OUT = Path("/mnt/user-data/outputs/pc_sync")
ATTR = ("\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\n"
        "Claude-Session: https://claude.ai/code/session_01FGrjFrULwHSy9in6P5x33e")
MIN_CHARS = 1500   # 공백 뺀 본문 글자 수 목표 (경고만)

def sh(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, shell=isinstance(cmd, str), capture_output=True, text=True)
    if r.returncode: print(r.stdout, r.stderr); raise SystemExit(f"실패: {cmd}")
    return r.stdout

def front(p):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", p.read_text(encoding="utf-8"), re.S)
    return yaml.safe_load(m.group(1)), m.group(2)

def check():
    errs, warns, rows = [], [], []
    for kind in ("notes", "tools"):
        for p in sorted((ROOT / "content" / "ko" / kind).glob("*.md")):
            m, body = front(p)
            for k in ("title", "slug", "cat", "summary"):
                if not m.get(k): errs.append(f"{p.name}: '{k}' 없음")
            en = ROOT / "content" / "en" / kind / p.name
            if not en.exists(): errs.append(f"{p.name}: 영어판 없음")
            if kind == "notes":
                txt = re.sub(r"<[^>]+>|!\[.*?\]\(.*?\)|\[|\]\(.*?\)|[#|*`>\-\s]", "", body)
                n = len(txt); ep = m.get("episode")
                fig = "img/fig/" in body or "assets/img/" in body
                if ep and not m.get("video"): warns.append(f"{p.name}: {ep}편 영상 링크 없음")
                if ep and not (ROOT / "assets/img/shorts" / f"ep{ep}.jpg").exists(): warns.append(f"{p.name}: ep{ep}.jpg 썸네일 없음")
                if n < MIN_CHARS: warns.append(f"{p.name}: 본문 {n}자 (목표 {MIN_CHARS}자)")
                if "현장 사례" not in body: warns.append(f"{p.name}: '현장 사례' 칸 없음")
                rows.append((m["slug"], ep or "-", n, "O" if fig else "-", "O" if m.get("video") else "-"))
    print(f"{'노트':22}{'편':>4}{'글자':>7}{'그림':>5}{'영상':>5}")
    for r in sorted(rows, key=lambda r: r[2]): print(f"{r[0]:22}{str(r[1]):>4}{r[2]:>7}{r[3]:>5}{r[4]:>5}")
    for w in warns: print("  주의 ·", w)
    for e in errs: print("  오류 ·", e)
    return not errs

def build():
    sh([sys.executable, "og.py"], ROOT)
    sh([sys.executable, "figs.py"], ROOT)
    print(sh([sys.executable, "build.py"], ROOT).strip())
    print(sh([sys.executable, "build.py", "--local"], ROOT).strip())

def push(msg):
    sh("git fetch --depth=1 -q && git reset -q --hard origin/main", REPO)
    for f in ("build.py", "site.yaml", "og.py", "figs.py", "publish.py"):
        if (ROOT / f).exists(): shutil.copy(ROOT / f, REPO / f)
    for d in ("assets", "content", "docs", "board"):
        if (REPO / d).exists(): shutil.rmtree(REPO / d)
    shutil.copytree(ROOT / "assets", REPO / "assets")
    shutil.copytree(ROOT / "board", REPO / "board")
    shutil.copytree(ROOT / "content", REPO / "content")
    shutil.copytree(ROOT / "dist", REPO / "docs")
    sh("git add -A", REPO)
    if not sh("git status --porcelain", REPO).strip(): print("바뀐 것 없음"); return []
    sh(["git", "commit", "-q", "-m", msg + ATTR], REPO)
    sh("git -c push.negotiate=true push -q origin main", REPO)
    print(sh("git log --oneline -1", REPO).strip())
    return [f for f in sh("git show --name-only --format= HEAD", REPO).split() if not f.startswith("docs/")]

def pc_list(files):
    if OUT.exists(): shutil.rmtree(OUT)
    L = []
    for f in files:
        src = REPO / f
        if not src.exists(): continue
        dst = OUT / f; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy(src, dst)
        L.append({"stagedPath": str(dst), "devicePath": "C:\\claude\\field-site\\" + f.replace("/", "\\")})
    (ROOT / "pc_sync.json").write_text(json.dumps(L, ensure_ascii=False), encoding="utf-8")
    print(f"PC 반영할 파일 {len(L)}개 → pc_sync.json")

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    ok = check()
    if "--check" in sys.argv: raise SystemExit(0 if ok else 1)
    if not ok: raise SystemExit("오류부터 고치세요")
    build()
    if "--no-push" in sys.argv: raise SystemExit(0)
    pc_list(push(args[0] if args else "사이트 갱신"))
