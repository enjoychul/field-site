#!/usr/bin/env python3
"""노트용 그림(SVG) 생성 → assets/img/fig/{slug}.svg (한국어), {slug}-en.svg (영어)"""
from pathlib import Path
OUT = Path(__file__).parent / "assets" / "img" / "fig"; OUT.mkdir(parents=True, exist_ok=True)
CY, INK, SUB, LINE, BG = "#0b8fab", "#14202e", "#5b6b7c", "#d5dee8", "#ffffff"
RED, GRN, BLU, AMB = "#c0392b", "#17805a", "#1f47b8", "#b07a00"
FONT = "Pretendard, 'Noto Sans KR', 'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif"
def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}">'
            f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="10" fill="{BG}" stroke="{LINE}"/>{body}</svg>')
def T(x, y, s, size=15, fill=INK, w=400, anchor="start"):
    s = str(s).replace("&", "&amp;").replace("<", "&lt;")
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{anchor}">{s}</text>'
def Ln(x1, y1, x2, y2, c=INK, sw=2, dash=None, arrow=False):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    a = ' marker-end="url(#ar)"' if arrow else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{sw}"{d}{a} stroke-linecap="round"/>'
def P(d, c=INK, sw=2, fill="none", dash=None):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" stroke="{c}" stroke-width="{sw}" fill="{fill}"{ds} stroke-linejoin="round" stroke-linecap="round"/>'
def R(x, y, w, h, fill="#eef3f8", stroke=LINE, rx=6, sw=1.5):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def C(x, y, r, fill=CY, stroke="none"):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}"/>'
ARROW = lambda c=INK: f'<defs><marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker></defs>'
def dev(x, y, label, w=74, h=40, fill="#eef3f8", stroke="#9fb1c4"):
    return R(x, y, w, h, fill, stroke) + T(x + w / 2, y + h / 2 + 5, label, 13, INK, 600, "middle")
def res(x, y, label="120Ω", c=AMB, vertical=True):
    if vertical:
        return R(x - 7, y, 14, 30, "#fff7e6", c, 3) + T(x + 12, y + 20, label, 12, c, 700)
    return R(x, y - 7, 30, 14, "#fff7e6", c, 3) + T(x + 15, y - 12, label, 12, c, 700, "middle")
def wave(x0, y0, bits, bw, hgt, c, sw=2.5):
    d = f"M{x0} {y0 + (0 if bits[0] else hgt)}"; x = x0; prev = bits[0]
    for b in bits:
        yy = y0 + (0 if b else hgt)
        if b != prev: d += f" L{x} {yy}"
        x += bw; d += f" L{x} {yy}"; prev = b
    return P(d, c, sw)
F = {}
# 1. rs485-basics — 차동 신호와 노이즈 상쇄
def f_basics(L):
    b = [1, 0, 1, 1, 0, 1, 0, 0]; inv = [1 - x for x in b]
    o = T(24, 34, L["t"], 17, INK, 700)
    o += T(24, 70, "A", 15, BLU, 700) + wave(50, 56, b, 36, 26, BLU)
    o += T(24, 132, "B", 15, RED, 700) + wave(50, 118, inv, 36, 26, RED)
    o += R(160, 44, 30, 120, "rgba(176,122,0,.12)", AMB, 4) + T(175, 186, L["noise"], 12, AMB, 700, "middle")
    o += P("M175 50 l-8 14 h10 l-8 16", AMB, 2) + P("M175 112 l-8 14 h10 l-8 16", AMB, 2)
    o += Ln(352, 100, 392, 100, SUB, 2, arrow=True)
    o += T(410, 70, "A − B", 15, CY, 700) + wave(410, 84, b, 22, 30, CY, 3)
    o += T(410, 146, L["clean"], 13, GRN, 700)
    o += T(24, 222, L["gnd"], 13, SUB)
    return svg(600, 240, ARROW(SUB) + o)
F["rs485-basics"] = (f_basics, {"ko": dict(t="두 선이 반대로 움직이고, 받는 쪽은 차이만 본다", noise="노이즈", clean="노이즈는 빼면 사라짐", gnd="단, 두 선 전체가 바닥(GND) 기준으로 너무 뜨면 칩 허용 범위를 넘는다 → GND도 같이 잇는다"),
                                 "en": dict(t="A and B move opposite; the receiver reads only the difference", noise="noise", clean="noise cancels out", gnd="But if both wires float too far from GND, the transceiver's range is exceeded → wire GND too")})
# 2. termination-120 — 반사
def f_t120(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    for i, (y, ok) in enumerate([(100, False), (200, True)]):
        o += dev(24, y - 20, L["m"]) + Ln(98, y - 6, 470, y - 6, BLU, 3) + Ln(98, y + 6, 470, y + 6, RED, 3)
        o += T(24, y + 46, L["bad"] if not ok else L["good"], 13, RED if not ok else GRN, 700)
        if ok:
            o += res(485, y - 15) + Ln(470, y - 6, 485, y - 6, BLU, 3) + Ln(470, y + 6, 485, y + 6, RED, 3)
            o += P(f"M300 {y-22} q60 0 120 0", CY, 2.5) + Ln(400, y - 22, 430, y - 22, CY, 2.5, arrow=True)
        else:
            o += P(f"M260 {y-22} q60 0 120 0", CY, 2.5) + Ln(360, y - 22, 455, y - 22, CY, 2.5, arrow=True)
            o += P(f"M455 {y-28} q-40 -14 -110 -4", AMB, 2.5) + Ln(360, y - 31, 330, y - 30, AMB, 2.5, arrow=True)
            o += T(300, y - 26, L["refl"], 12, AMB, 700, "end")
    return svg(600, 270, ARROW(CY) + o)
F["termination-120"] = (f_t120, {"ko": dict(t="선 끝에 120Ω이 없으면 신호가 튕겨 돌아온다", m="마스터", bad="✗ 끝이 열려 있음 → 반사파가 다음 비트와 겹침", good="✓ 끝에 120Ω → 신호가 저항에서 흡수됨", refl="반사"),
                                 "en": dict(t="Without 120 Ω at the end, the signal bounces back", m="Master", bad="✗ open end → reflection overlaps the next bit", good="✓ 120 Ω at the end → the signal is absorbed", refl="reflection")})
# 3. termination — 양 끝만
def f_term(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    xs = [40, 180, 320, 460]
    for row, (y, mid_on) in enumerate([(70, False), (190, True)]):
        o += Ln(60, y + 52, 540, y + 52, BLU, 3) + Ln(60, y + 60, 540, y + 60, RED, 3)
        for i, x in enumerate(xs):
            lab = L["m"] if i == 0 else f"#{i}"
            o += dev(x, y, lab, 80, 34) + Ln(x + 40, y + 34, x + 40, y + 52, SUB, 1.5)
            on = i in (0, 3) or (mid_on and i == 2)
            if on: o += R(x + 2, y - 18, 76, 16, "#fff7e6" if (i in (0, 3)) else "#fdecea", AMB if i in (0, 3) else RED, 3) + T(x + 40, y - 6, "TERM ON", 11, AMB if i in (0, 3) else RED, 700, "middle")
        o += T(540, y + 84, ("A–B ≈ 60Ω ✓" if not mid_on else "A–B ≈ 40Ω ✗"), 14, GRN if not mid_on else RED, 700, "end")
    o += T(24, 300, L["note"], 13, SUB)
    return svg(600, 318, o)
F["termination"] = (f_term, {"ko": dict(t="종단저항은 맨 끝 두 개만 — 전원 끄고 A–B 사이를 재 본다", m="마스터", note="120Ω 두 개 병렬 ≈ 60Ω · 세 개가 켜지면 ≈ 40Ω, 버스 전체가 간헐적으로 끊긴다"),
                             "en": dict(t="Terminate only the two ends — measure A–B with power off", m="Master", note="Two 120 Ω in parallel ≈ 60 Ω · three ON ≈ 40 Ω and the whole bus drops out")})
# 4. ab-swap
def f_ab(L):
    b = [1, 0, 1, 1, 0, 0, 1, 0]
    o = T(24, 34, L["t"], 17, INK, 700)
    o += T(24, 78, L["ok"], 14, GRN, 700) + wave(200, 58, b, 40, 26, CY, 3)
    for i, v in enumerate(b): o += T(220 + i * 40, 104, v, 14, INK, 700, "middle")
    o += T(24, 158, L["sw"], 14, RED, 700) + wave(200, 138, [1 - x for x in b], 40, 26, RED, 3)
    for i, v in enumerate(b): o += T(220 + i * 40, 184, 1 - v, 14, RED, 700, "middle")
    o += T(24, 222, L["note"], 13, SUB)
    return svg(560, 240, o)
F["ab-swap"] = (f_ab, {"ko": dict(t="A, B를 바꾸면 0과 1이 통째로 뒤집힌다", ok="바르게 꽂음", sw="A, B 반대", note="칩은 안 탄다. 데이터만 깨져서 응답이 없다 → 바꿔 꽂아 본다"),
                       "en": dict(t="Swap A and B and every bit flips", ok="Correct", sw="A/B swapped", note="Nothing burns — data is garbled, so no reply → swap and try")})
# 5. daisy-chain
def f_daisy(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    o += T(150, 66, L["star"], 15, RED, 700, "middle")
    for (x, y) in [(30, 86), (220, 86), (30, 210), (220, 210)]:
        o += Ln(150, 158, x + 37, y + 17, RED, 2.5) + dev(x, y, L["dev"], 74, 34)
    o += dev(110, 140, L["panel"], 80, 36, "#ffffff")
    o += T(150, 280, L["star_n"], 12, SUB, 400, "middle")
    o += T(450, 66, L["daisy"], 15, GRN, 700, "middle")
    xs = [330, 395, 460, 525]
    o += Ln(345, 175, 560, 175, GRN, 3)
    for i, x in enumerate(xs):
        o += dev(x - 25, 110, L["panel"] if i == 0 else L["dev"], 56, 34) + Ln(x + 3, 144, x + 3, 175, SUB, 1.5)
    o += res(345, 185) + res(553, 185)
    o += T(450, 248, L["daisy_n"], 12, SUB, 400, "middle")
    return svg(600, 300, o)
F["daisy-chain"] = (f_daisy, {"ko": dict(t="485는 별 모양이 아니라 한 줄", star="✗ 스타", daisy="✓ 데이지체인", panel="판넬", dev="장비", star_n="가지마다 반사 · 끝이 여러 개", daisy_n="단자에서 단자로 · 종단은 양 끝"),
                              "en": dict(t="RS-485 is one line, not a star", star="✗ Star", daisy="✓ Daisy chain", panel="Panel", dev="Device", star_n="reflections on every branch · many ends", daisy_n="terminal to terminal · terminate both ends")})
# 6. baud-8n1 frame
def f_8n1(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    cells = [("S", L["start"], "#fdecea", RED)] + [(f"D{i}", "", "#e8f4f8", CY) for i in range(8)] + [("P", L["par"], "#f3f3f3", SUB), ("E", L["stop"], "#e8f5ee", GRN)]
    x = 24
    for i, (k, lab, fill, c) in enumerate(cells):
        w = 44
        dash = ' stroke-dasharray="4 3"' if k == "P" else ""
        o += f'<rect x="{x}" y="70" width="{w}" height="44" rx="4" fill="{fill}" stroke="{c}" stroke-width="1.5"{dash}/>' + T(x + w / 2, 98, k if k != "E" else "1", 14, c, 700, "middle")
        if lab: o += T(x + w / 2, 134, lab, 12, c, 700, "middle")
        x += w + 2
    o += T(24 + 46 + 4 * 46, 160, L["data"], 13, CY, 700, "middle")
    o += T(24, 200, L["rule"], 14, INK, 700) + T(24, 226, L["ex"], 13, SUB)
    return svg(560, 244, o)
F["baud-8n1"] = (f_8n1, {"ko": dict(t="한 글자가 선을 타는 모양 — 8N1", start="시작", par="패리티", stop="정지", data="데이터 8비트", rule="속도 + 데이터 비트 + 패리티(N/E/O) + 정지 비트, 네 개가 양쪽에서 같아야 한다", ex="8N1 = 데이터 8 · 패리티 없음(점선 칸이 빠짐) · 정지 1"),
                         "en": dict(t="One character on the wire — 8N1", start="start", par="parity", stop="stop", data="8 data bits", rule="Speed + data bits + parity (N/E/O) + stop bits must all match", ex="8N1 = 8 data · no parity (dashed cell dropped) · 1 stop")})
# 7. rs485-distance
def f_dist(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    X0, Y0, Wd, Hd = 80, 60, 460, 170
    import math
    xs = lambda b: X0 + (math.log10(b) - math.log10(9600)) / (math.log10(1e6) - math.log10(9600)) * Wd
    ys = lambda m: Y0 + Hd - m / 1300 * Hd
    o += Ln(X0, Y0 + Hd, X0 + Wd, Y0 + Hd, SUB, 1.5) + Ln(X0, Y0, X0, Y0 + Hd, SUB, 1.5)
    for m in (0, 400, 800, 1200): o += Ln(X0, ys(m), X0 + Wd, ys(m), LINE, 1, "3 4") + T(X0 - 8, ys(m) + 4, f"{m}", 12, SUB, 400, "end")
    for b, lab in [(9600, "9600"), (38400, "38.4k"), (115200, "115.2k"), (500000, "500k"), (1e6, "1M")]:
        o += T(xs(b), Y0 + Hd + 20, lab, 12, SUB, 400, "middle")
    pts = []
    for i in range(61):
        b = 10 ** (math.log10(9600) + i / 60 * (6 - math.log10(9600))); m = min(1200, 1e8 / b); pts.append(f"{xs(b):.1f} {ys(m):.1f}")
    o += P("M" + " L".join(pts), CY, 3)
    o += C(xs(9600), ys(1200), 5, GRN) + C(xs(115200), ys(868), 5, RED) + T(xs(115200) + 10, ys(868) - 8, "115200bps ≈ 870m", 12, RED, 700)
    o += T(X0 + Wd / 2, Y0 + Hd + 42, L["x"], 12, SUB, 400, "middle") + T(24, Y0 - 10 + 4, L["y"], 12, SUB)
    o += T(24, 290, L["note"], 13, SUB)
    return svg(600, 304, o)
F["rs485-distance"] = (f_dist, {"ko": dict(t="속도를 올릴수록 갈 수 있는 거리가 짧아진다", x="통신 속도 (bps, 로그 눈금)", y="거리(m)", note="경험칙: bps × m ≲ 10⁸, 최대 약 1,200m · 케이블·종단·접지에 따라 실제는 더 짧을 수 있다"),
                                "en": dict(t="Faster speed, shorter reach", x="speed (bps, log scale)", y="metres", note="Rule of thumb: bps × m ≲ 10⁸, max ~1,200 m · real runs can be shorter")})
# 8. rs232-422-485
def f_rs(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    cols = [(110, "RS-232", L["a"], SUB), (300, "RS-422", L["b"], AMB), (490, "RS-485", L["c"], CY)]
    for cx, name, note, c in cols:
        o += T(cx, 68, name, 16, c, 700, "middle")
    o += dev(30, 100, "PC", 56, 32) + dev(134, 100, L["d"], 56, 32) + Ln(86, 116, 134, 116, SUB, 2.5)
    o += T(110, 170, "1 : 1", 13, SUB, 700, "middle")
    o += dev(220, 92, L["m"], 64, 32) + Ln(284, 108, 340, 108, AMB, 2.5, arrow=True)
    for i, y in enumerate([84, 124, 164]): o += dev(340, y, L["d"], 56, 28) + Ln(312, 108, 340, y + 14, AMB, 1.5)
    o += T(300, 214, L["one"], 12, AMB, 700, "middle")
    o += Ln(420, 160, 568, 160, CY, 3)
    for i, x in enumerate([420, 470, 520]):
        o += dev(x, 96, L["d"] if i else L["m"], 46, 28) + Ln(x + 23, 124, x + 23, 160, SUB, 1.5)
    o += T(490, 190, L["turn"], 12, CY, 700, "middle")
    for cx, name, note, c in cols: o += T(cx, 248, note, 12, SUB, 400, "middle")
    return svg(600, 266, ARROW(AMB) + o)
F["rs232-422-485"] = (f_rs, {"ko": dict(t="232 · 422 · 485 — 누가 말하고 누가 듣나", a="GND 기준 · 약 15m", b="차동 4선 · 약 1.2km", c="차동 2선 · 약 1.2km", d="장비", m="마스터", one="한 명만 말함", turn="돌아가며 말함"),
                             "en": dict(t="232 · 422 · 485 — who talks, who listens", a="vs GND · ~15 m", b="differential, 4 wires · ~1.2 km", c="differential, 2 wires · ~1.2 km", d="Dev", m="Master", one="one talker", turn="take turns")})
# 9. night-noise
def f_night(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    o += T(150, 66, L["bad"], 15, RED, 700, "middle") + R(40, 80, 220, 110, "#f6f8fb", "#9fb1c4")
    for x in (70, 110, 150): o += C(x, 150, 16, "#3a4656") + T(x, 155, "⚡", 13, "#ffd24d", 400, "middle")
    o += C(205, 150, 9, CY) + C(225, 150, 9, BLU)
    o += P("M175 120 l-6 10 h8 l-6 12", AMB, 2) + T(150, 212, L["bad_n"], 12, RED, 700, "middle")
    o += T(450, 66, L["good"], 15, GRN, 700, "middle")
    o += R(330, 80, 120, 110, "#f6f8fb", "#9fb1c4") + R(470, 80, 100, 110, "#f6f8fb", "#9fb1c4")
    for x in (360, 400): o += C(x, 150, 16, "#3a4656") + T(x, 155, "⚡", 13, "#ffd24d", 400, "middle")
    o += C(505, 150, 11, CY, "#0b1422") + C(535, 150, 11, BLU, "#0b1422")
    o += T(390, 212, L["pw"], 12, SUB, 400, "middle") + T(520, 212, L["sig"], 12, SUB, 400, "middle")
    o += T(24, 250, L["note"], 13, SUB)
    return svg(600, 268, o)
F["night-noise"] = (f_night, {"ko": dict(t="밤에 도는 인버터 노이즈가 통신선을 탄다", bad="✗ 한 트레이에 같이", good="✓ 따로 깔기", bad_n="동력선 옆에 통신선", pw="동력선", sig="꼬임선 + 실드", note="실드는 한쪽(보통 판넬 쪽)만 접지 · 끊기는 시각을 설비 가동 시간과 맞춰 본다"),
                              "en": dict(t="Night-shift VFD noise rides into the comm cable", bad="✗ same tray", good="✓ separate runs", bad_n="comm cable beside power", pw="power", sig="shielded twisted pair", note="Ground the shield at one end (usually the panel) · match drop times to equipment run times")})
# 10. rs485-module — DE 타이밍
def f_de(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    o += T(24, 86, "TX", 14, INK, 700)
    for i in range(3): o += R(120 + i * 70, 66, 62, 30, "#e8f4f8", CY, 4) + T(151 + i * 70, 86, f"byte{i+1}", 12, CY, 700, "middle")
    o += T(24, 146, "DE/RE", 14, INK, 700)
    o += P("M90 156 L110 156 L110 124 L340 124 L340 156 L540 156", GRN, 3)
    o += T(225, 116, L["hi"], 12, GRN, 700, "middle") + T(440, 176, L["lo"], 12, SUB, 700, "middle")
    o += Ln(330, 60, 330, 190, RED, 1.5, "4 4") + T(334, 206, L["last"], 12, RED, 700)
    o += T(24, 240, L["note"], 13, SUB)
    return svg(580, 258, o)
F["rs485-module"] = (f_de, {"ko": dict(t="DE·RE 모듈: 보낼 때만 High, 마지막 바이트가 다 나간 뒤 Low", hi="High = 송신", lo="Low = 수신 (평소)", last="마지막 비트가 나간 뒤에 내린다", note="핀이 떠 있으면 송신 상태로 붙어 버스를 점유 → 풀다운 저항 · STM32는 하드웨어 DE 사용"),
                            "en": dict(t="DE/RE module: High only while sending, Low after the last byte", hi="High = transmit", lo="Low = receive (idle)", last="drop it after the last bit", note="A floating pin can hog the bus → pull-down · on STM32 use hardware DE")})
# 11. shield-ground — 접지 루프
def f_gnd(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    o += T(150, 66, L["bad"], 15, RED, 700, "middle")
    o += dev(30, 84, L["sensor"], 72, 34) + dev(196, 84, "PLC", 72, 34) + Ln(102, 101, 196, 101, CY, 2.5)
    for x, n in ((66, "A"), (232, "B")):
        o += Ln(x, 118, x, 170, SUB, 2) + P(f"M{x-14} 170 h28 M{x-9} 176 h18 M{x-4} 182 h8", SUB, 2) + T(x + 16, 168, f"{L['rod']} {n}", 12, SUB)
    o += P("M66 186 q83 30 166 0", RED, 2, dash="5 4") + T(149, 222, L["dv"], 12, RED, 700, "middle")
    o += T(450, 66, L["good"], 15, GRN, 700, "middle")
    o += dev(330, 84, L["sensor"], 72, 34) + dev(496, 84, "PLC", 72, 34) + Ln(402, 101, 496, 101, CY, 2.5)
    o += Ln(366, 118, 366, 150, SUB, 2) + Ln(532, 118, 532, 150, SUB, 2) + Ln(366, 150, 532, 150, GRN, 3)
    o += Ln(449, 150, 449, 172, GRN, 2) + P("M435 172 h28 M440 178 h18 M445 184 h8", GRN, 2) + T(449, 210, L["bar"], 12, GRN, 700, "middle")
    o += T(24, 252, L["note"], 13, SUB)
    return svg(600, 270, o)
F["shield-ground"] = (f_gnd, {"ko": dict(t="접지가 두 곳이면 땅 사이 전압 차이가 값으로 튄다", bad="✗ 접지 따로", good="✓ 한 점에 모으기", sensor="센서", rod="접지봉", dv="땅 사이 전압 차 → 접지 루프", bar="공통 접지 바", note="실드는 판넬 쪽 한쪽만 접지 · 접지선이 실제로 어디 물렸는지 끝까지 따라가 본다"),
                              "en": dict(t="Two ground points: the voltage between them shows up as jumps", bad="✗ separate grounds", good="✓ one common point", sensor="Sensor", rod="rod", dv="ground difference → ground loop", bar="common ground bar", note="Shield grounded at the panel end only · trace every ground wire to where it really lands")})
# 12. sensor-output — 4-20mA
def f_420(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    X0, Y0, Wd, Hd = 70, 56, 300, 170
    xs = lambda ma: X0 + ma / 24 * Wd; ys = lambda p: Y0 + Hd - p / 100 * Hd
    o += R(xs(0), Y0, xs(3.6) - xs(0), Hd, "#fdecea", "none", 0) + R(xs(21), Y0, xs(24) - xs(21), Hd, "#fdecea", "none", 0)
    o += Ln(X0, Y0 + Hd, X0 + Wd, Y0 + Hd, SUB, 1.5) + Ln(X0, Y0, X0, Y0 + Hd, SUB, 1.5)
    for m in (0, 4, 12, 20): o += T(xs(m), Y0 + Hd + 18, f"{m}", 12, SUB, 400, "middle")
    for p in (0, 50, 100): o += T(X0 - 8, ys(p) + 4, f"{p}%", 12, SUB, 400, "end")
    o += Ln(xs(4), ys(0), xs(20), ys(100), CY, 3) + C(xs(4), ys(0), 5, CY) + C(xs(20), ys(100), 5, CY) + C(xs(12), ys(50), 4, CY)
    o += T(xs(1.8), Y0 + 20, L["fault"], 11, RED, 700, "middle") + T(X0 + Wd / 2, Y0 + Hd + 38, "mA", 12, SUB, 400, "middle")
    o += T(400, 80, L["a"], 14, INK, 700) + T(400, 104, L["a2"], 13, SUB)
    o += T(400, 140, L["b"], 14, RED, 700) + T(400, 164, L["b2"], 13, SUB)
    o += T(400, 200, L["c"], 14, CY, 700) + T(400, 224, L["c2"], 13, SUB)
    return svg(600, 270, o)
F["sensor-output"] = (f_420, {"ko": dict(t="4-20mA: 4가 0%, 20이 100%", fault="이상", a="12mA = 50%", a2="한가운데", b="0mA = 단선", b2="4부터 시작하는 이유", c="값 = 최소 + (mA−4)/16 × 범위", c2="4-20mA 환산기로 바로 계산"),
                              "en": dict(t="4-20 mA: 4 is 0 %, 20 is 100 %", fault="fault", a="12 mA = 50 %", a2="midpoint", b="0 mA = broken wire", b2="why it starts at 4", c="value = min + (mA−4)/16 × span", c2="try the 4-20 mA scaler")})
# 13. pcb-tvs-rating — 전압 높이
def f_tvs(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    X0, B = 90, 240
    ys = lambda v: B - v / 70 * 190
    o += Ln(X0, B, X0, ys(70), SUB, 1.5)
    for v in (0, 24, 50, 63): o += Ln(X0 - 4, ys(v), X0, ys(v), SUB, 1.5) + T(X0 - 8, ys(v) + 4, f"{v}V", 12, SUB, 400, "end")
    bars = [(L["n"], 24, CY), (L["c"], 53, AMB), (L["cap50"], 50, RED), (L["cap63"], 63, GRN)]
    for i, (lab, v, c) in enumerate(bars):
        x = 120 + i * 110
        o += R(x, ys(v), 70, B - ys(v), c + "22", c, 3) + T(x + 35, ys(v) - 8, f"{v}V", 14, c, 700, "middle") + T(x + 35, B + 20, lab, 12, INK, 600, "middle")
    o += Ln(110, ys(53), 560, ys(53), AMB, 1.5, "5 4")
    o += T(24, 290, L["rule"], 13, INK, 700)
    return svg(600, 306, o)
F["pcb-tvs-rating"] = (f_tvs, {"ko": dict(t="TVS가 서지를 잡아도 그 순간 약 53V까지 오른다", n="평상시 24V", c="TVS 클램프", cap50="커패시터 50V ✗", cap63="커패시터 63V ✓", rule="원칙: 보호 소자 뒤 부품의 정격 > 클램프 전압"),
                               "en": dict(t="Even while clamping, the TVS lets the rail reach ~53 V", n="normal 24 V", c="TVS clamp", cap50="50 V cap ✗", cap63="63 V cap ✓", rule="Rule: parts behind the protector must be rated above its clamp voltage")})
# 14. pcb-dc-bias
def f_dc(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    B = 210; ys = lambda c: B - c / 24 * 150
    for i, (lab, cval, c) in enumerate([(L["nom"], 22, SUB), (L["real"], 12, RED)]):
        x = 110 + i * 150
        o += R(x, ys(cval), 90, B - ys(cval), c + "22", c, 3) + T(x + 45, ys(cval) - 8, f"{cval}µF", 16, c, 700, "middle") + T(x + 45, B + 22, lab, 12, INK, 600, "middle")
    o += Ln(90, B, 380, B, SUB, 1.5)
    o += T(410, 90, L["a"], 14, INK, 700) + T(410, 114, L["a2"], 13, SUB) + T(410, 150, L["b"], 14, INK, 700) + T(410, 174, L["b2"], 13, SUB) + T(410, 196, L["b3"], 13, SUB)
    return svg(600, 252, o)
F["pcb-dc-bias"] = (f_dc, {"ko": dict(t="세라믹 커패시터는 전압이 걸리면 용량이 줄어든다", nom="적힌 값", real="5V를 걸면", a="X5R·X7R MLCC", a2="작고 정격 낮을수록 더 줄어듦", b="대책", b2="DC 바이어스 곡선 확인", b3="정격↑ · 크기↑ · 개수↑"),
                           "en": dict(t="Ceramic capacitors lose capacitance under DC voltage", nom="marked", real="at 5 V", a="X5R / X7R MLCC", a2="smaller, lower-rated parts lose more", b="Fix", b2="check the DC-bias curve", b3="higher rating · bigger · more parts")})
# 15. pcb-cheap-diode
def f_dio(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    def diode(x, y, flip, lab, c):
        s = ""
        if not flip:
            s += P(f"M{x} {y} h40 M{x+40} {y-16} v32 l30 -16 z", c, 2.5) + Ln(x + 70, y - 16, x + 70, y + 16, c, 3) + Ln(x + 70, y, x + 110, y, c, 2.5)
            s += T(x - 6, y + 5, "1", 14, c, 700, "end") + T(x + 116, y + 5, "2", 14, c, 700)
        else:
            s += P(f"M{x} {y} h40 M{x+70} {y-16} v32 l-30 -16 z", c, 2.5) + Ln(x + 40, y - 16, x + 40, y + 16, c, 3) + Ln(x + 70, y, x + 110, y, c, 2.5)
            s += T(x - 6, y + 5, "1", 14, c, 700, "end") + T(x + 116, y + 5, "2", 14, c, 700)
        return s + T(x + 55, y + 44, lab, 13, c, 700, "middle")
    o += diode(70, 100, True, L["a"], BLU) + diode(350, 100, False, L["b"], RED)
    o += T(300, 104, "≠", 26, INK, 700, "middle")
    o += T(24, 190, L["note"], 14, INK, 700) + T(24, 216, L["note2"], 13, SUB)
    return svg(560, 236, o)
F["pcb-cheap-diode"] = (f_dio, {"ko": dict(t="라이브러리마다 다이오드 1번 핀 방향이 다르다 (예시)", a="심볼 ①: 1번 = 캐소드 쪽", b="심볼 ②: 1번 = 애노드 쪽", note="부품만 바꿔 끼우면 방향이 뒤집혀 전원 단락", note2="극성 부품은 바꿀 때마다 심볼과 풋프린트 둘 다 다시 대조"),
                                "en": dict(t="Libraries number diode pins differently (example)", a="symbol ①: pin 1 = cathode", b="symbol ②: pin 1 = anode", note="Swap the part as-is and the diode is reversed — a short", note2="Re-check symbol and footprint polarity on every part change")})
# 18. ground-separate — 동력 접지와 신호 접지
def f_gsep(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    def side(x0, ok):
        s = T(x0 + 120, 66, L["good"] if ok else L["bad"], 15, GRN if ok else RED, 700, "middle")
        s += dev(x0 + 10, 84, L["board"], 90, 40, "#eaf1fb", "#7d9cc8") + dev(x0 + 140, 84, L["motor"], 90, 40, "#fff4e0", "#d9a441")
        if ok:
            s += Ln(x0 + 55, 124, x0 + 55, 176, BLU, 3) + Ln(x0 + 185, 124, x0 + 185, 176, AMB, 3)
            s += R(x0 + 20, 176, 70, 10, BLU, BLU, 3) + R(x0 + 150, 176, 70, 10, AMB, AMB, 3)
            s += T(x0 + 55, 206, L["sig"], 12, BLU, 700, "middle") + T(x0 + 185, 206, L["pw"], 12, AMB, 700, "middle")
        else:
            s += Ln(x0 + 55, 124, x0 + 55, 176, RED, 3) + Ln(x0 + 185, 124, x0 + 185, 176, RED, 3) + R(x0 + 20, 176, 200, 10, "#e7a9a2", RED, 3)
            s += P(f"M{x0+175} 150 q6 -8 12 0 t12 0 M{x0+95} 165 q6 -8 12 0 t12 0", AMB, 2)
            s += T(x0 + 120, 206, L["noise"], 12, RED, 700, "middle")
        return s
    o += side(20, False) + side(300, True) + Ln(290, 60, 290, 210, LINE, 1.5, "4 4")
    o += T(24, 240, L["note"], 13, SUB)
    return svg(560, 256, o)
F["ground-separate"] = (f_gsep, {"ko": dict(t="힘쓰는 놈 접지와 신호 보는 놈 접지는 섞지 않는다", bad="✗ 한 바에 같이 물림", good="✓ 따로 분리", board="제어 보드", motor="펌프·모터", noise="모터 노이즈 → 보드 0V로", sig="신호 접지", pw="동력 접지", note="신호 쪽은 다시 한 점으로 모은다 (→ 센서 값 튐 노트) · 실제 배선은 접지선을 끝까지 따라가 확인"),
                                 "en": dict(t="Keep power grounds and signal grounds apart", bad="✗ tied to one bar", good="✓ separated", board="control board", motor="pump / motor", noise="motor noise → board 0 V", sig="signal ground", pw="power ground", note="Then bring the signal side to one point (see the jumping-values note) · trace each ground wire to its end")})
# 19. rpi-vs-plc
def f_rpi(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    o += R(30, 60, 120, 110, "#eef3f8", "#7f8c99", 8, 2) + T(90, 122, "PLC", 18, INK, 700, "middle")
    for i, k in enumerate(L["adds"]):
        y = 62 + i * 40
        o += Ln(150, 115, 200, y + 16, SUB, 1.5, "4 4") + R(200, y, 110, 32, "#f3f6fa", LINE, 6) + T(255, y + 21, k, 13, INK, 600, "middle") + C(326, y + 16, 11, "#f4c430") + T(326, y + 21, "₩", 12, "#6b4e00", 700, "middle")
    o += Ln(360, 55, 360, 200, LINE, 1.5, "4 4")
    o += R(390, 60, 150, 110, "#e3f3e8", GRN, 8, 2) + R(440, 85, 50, 40, "#1f2a24", GRN, 4, 1) + T(465, 150, L["pi"], 13, GRN, 700, "middle")
    o += T(465, 192, L["all"], 13, GRN, 700, "middle")
    o += T(24, 228, L["note"], 13, SUB)
    return svg(560, 246, o)
F["rpi-vs-plc"] = (f_rpi, {"ko": dict(t="PLC는 붙일 때마다 돈, 라즈베리파이는 한 장에서 다", adds=["이더넷 모듈", "화면(HMI)", "JSON 변환"], pi="라즈베리파이 CM4", all="이더넷 · 화면 · JSON ✓", note="대신 오래 돌리면 메모리 · 로그 · GPIO가 숙제 → 현장에선 PLC가 받고 파이가 모아서 올리는 조합"),
                           "en": dict(t="A PLC costs more with every add-on; a Pi does it on one board", adds=["Ethernet module", "Screen (HMI)", "JSON gateway"], pi="Raspberry Pi CM4", all="Ethernet · screens · JSON ✓", note="But long runs bring storage, log and GPIO issues → let the PLC take signals and the Pi collect and send")})
def f_rstor(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    o += T(24, 70, L["bar"], 13, SUB)
    o += R(24, 80, 512, 44, "#f3f6fa", LINE, 8) + R(26, 82, 508 * 0.53, 40, "#f2c6c0", RED, 7, 1.5) + T(26 + 254 * 0.53, 108, L["os"], 13, RED, 700, "middle")
    o += T(26 + 508 * 0.53 + 120, 108, L["free"], 13, SUB, 600, "middle")
    o += T(24, 158, L["need"], 13, INK, 700)
    xs = [24, 200, 376]
    for i, k in enumerate(L["f"]):
        o += R(xs[i], 170, 160, 40, ["#e3f3e8", "#e6edfa", "#fbf1d6"][i], [GRN, BLU, AMB][i], 8, 1.5) + T(xs[i] + 80, 196, k, 13, INK, 700, "middle")
    o += T(188, 196, "÷", 16, INK, 700, "middle") + T(364, 196, "=", 16, INK, 700, "middle")
    o += T(24, 236, L["note"], 13, SUB)
    return svg(560, 250, o)
F["rpi-storage"] = (f_rstor, {"ko": dict(t="OS만 깔아도 반 — 로그는 몇 년치가 들어가야 한다", bar="내 CM4 저장공간 6.9G (df -h)", os="OS 3.5G (53%)", free="남은 3.2G", need="처음에 이 계산부터", f=["남은 공간", "하루 로그 양", "버티는 날"], note="프로그램·파이썬·DB를 더 깔면 남은 칸은 더 줄어든다 → 로그는 따로 붙인 저장장치로"),
                              "en": dict(t="Half gone after the OS alone — logs need years of room", bar="My CM4 storage: 6.9G (df -h)", os="OS 3.5G (53%)", free="3.2G left", need="Do this math first", f=["Free space", "Log per day", "Days it lasts"], note="Programs, Python and a database shrink the free space further → put logs on separate storage")})
def f_rlog(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    rows = [("1초", 86400, RED), ("10초", 8640, AMB), ("1분", 1440, GRN)] if L["ko"] else [("1 s", 86400, RED), ("10 s", 8640, AMB), ("1 min", 1440, GRN)]
    for i, (k, v, c) in enumerate(rows):
        y = 58 + i * 46; w = 380 * v / 86400
        o += T(24, y + 24, k, 14, INK, 700) + R(90, y + 6, max(w, 6), 26, c, c, 5, 1) + T(100 + max(w, 6), y + 25, f"{v:,}" + L["row"], 13, INK, 700)
    o += T(24, 214, L["note"], 13, SUB)
    o += T(24, 236, L["note2"], 13, SUB)
    return svg(560, 250, o)
F["rpi-log-full"] = (f_rlog, {"ko": dict(ko=True, t="저장 간격별, 센서 1개가 하루에 쌓는 줄 수", row="줄", note="다들 1초를 원한다 → 1년이면 센서 1개에 3,153만 6천 줄", note2="여기에 시스템 로그까지 따로 쌓인다"),
                               "en": dict(ko=False, t="Rows per sensor per day, by logging interval", row=" rows", note="Everyone wants 1 s → 31,536,000 rows per sensor per year", note2="System logs pile up separately on top of that")})
# 23. rpi-gpio-weak
def f_gpio(L):
    o = T(24, 34, L["t"], 17, INK, 700)
    X = 70
    o += T(X, 64, "3.3V", 13, RED, 700, "middle") + Ln(X, 70, X, 80, RED, 2)
    o += res(X, 80, L["pu"], GRN) + Ln(X, 110, X, 150, INK, 2) + C(X, 130, 4, INK)
    o += Ln(X, 130, 150, 130, INK, 2) + R(150, 114, 96, 32, "#e3f3e8", GRN, 6, 1.5) + T(198, 135, "GPIO 21", 13, GRN, 700, "middle")
    o += C(X, 150, 3.5, INK) + Ln(X, 150, X, 178, AMB, 3) + C(X, 178, 3.5, INK) + T(X + 10, 170, L["sw"], 12, AMB, 700)
    o += Ln(X, 178, X, 192, INK, 2) + Ln(X - 16, 192, X + 16, 192, SUB, 2.5) + Ln(X - 10, 198, X + 10, 198, SUB, 2) + Ln(X - 4, 204, X + 4, 204, SUB, 2)
    o += T(X, 222, "GND", 12, SUB, 700, "middle")
    o += R(150, 160, 96, 46, "#e6edfa", BLU, 6, 1.5) + T(198, 180, L["zero"], 12, BLU, 700, "middle") + T(198, 198, "→ 0", 13, BLU, 700, "middle")
    o += Ln(278, 52, 278, 230, LINE, 1.5, "4 4")
    o += P("M318 70 L304 96 L314 96 L306 118 L326 88 L315 88 L322 70 Z", AMB, 1.5, "#f4c430") + T(334, 100, L["shock"], 14, INK, 700)
    o += R(300, 128, 116, 82, "#fbe9e7", RED, 8, 1.5) + T(358, 152, L["mal"], 14, RED, 700, "middle") + T(358, 176, "1 0 0 1 1", 13, INK, 700, "middle") + T(358, 198, L["mal2"], 11, SUB, 400, "middle")
    o += R(424, 128, 116, 82, "#eef1f4", SUB, 8, 1.5) + T(482, 152, L["dead"], 14, SUB, 700, "middle") + T(482, 176, "0 0 0 0 0", 13, INK, 700, "middle") + T(482, 198, L["dead2"], 11, SUB, 400, "middle")
    o += T(300, 234, L["note"], 12, RED, 700)
    return svg(560, 250, o)
F["rpi-gpio-weak"] = (f_gpio, {"ko": dict(t="풀업: 그라운드에 붙으면 0 — 그런데 쇼크를 먹으면", pu="풀업", sw="접점", zero="GND에 붙으면", shock="쇼크 조금만 먹어도", mal="오동작", mal2="안 눌렀는데 1", dead="안 먹힘", dead2="눌러도 0 그대로", note="→ 현장 선을 핀에 그대로 물리면 ✕"),
                               "en": dict(t="Pull-up: tied to ground reads 0 — until a shock hits", pu="pull-up", sw="contact", zero="tied to GND", shock="a small shock", mal="Misbehaves", mal2="1, not pressed", dead="No response", dead2="pressed, still 0", note="→ never wire field cables straight to pins")})
for slug, (fn, langs) in F.items():
    for lang, L in langs.items():
        (OUT / (slug + ("" if lang == "ko" else "-en") + ".svg")).write_text(fn(L), encoding="utf-8")
print("figs:", len(F) * 2)
