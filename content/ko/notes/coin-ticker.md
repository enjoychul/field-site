---
title: 서랍 속 NodeMCU로 코인 시세판 만들기 — 배선표와 전체 코드
short: NodeMCU 코인 시세판
slug: coin-ticker
cat: w
episode: 12
date: 2026-12-04
updated: 2026-12-07
summary: NodeMCU(ESP8266)에 2인치 ST7789 LCD를 붙여 Gate 선물 공개 API로 현재가·24시간 등락률·펀딩비·5분봉 캔들 45개를 띄운다. 배선표, 전체 코드, 실제로 막혔던 오류 6가지를 정리했다.
links: [rs485-module]
video: https://www.youtube.com/shorts/kWV-zUOqzqA
---

![완성된 코인 시세판 — SOL_USDT 5분봉](/assets/img/ticker-candles.jpg)

## 부품

| 부품 | 실제 쓴 것 | 메모 |
|---|---|---|
| MCU | NodeMCU V3 | **ESP8266**(ESP-12E), USB 칩 CH340. "V3"라도 ESP32가 아니다 |
| LCD | 2인치 SPI 빨간 기판 | 칩은 **ST7789**(240×320). 핀 이름에 **LED**(백라이트)가 있다 |
| 부저 | 선택 | 알람용 |

## 배선표

![배선 전체](/assets/img/ticker-wiring.jpg)

| LCD 핀 | NodeMCU | GPIO | 메모 |
|---|---|---|---|
| VCC | 3V3 | — | |
| GND | G | — | |
| SCK | D5 | 14 | 하드웨어 SPI 고정 |
| SDI (MOSI) | D7 | 13 | 하드웨어 SPI 고정 |
| CS | D8 | 15 | |
| DC | D1 | 5 | |
| RESET | D2 | 4 | |
| **LED** | **3V3** | — | 백라이트. **빼먹으면 화면이 안 켜진다** |
| 부저 + | D6 | 12 | 선택 |

- D3·D4는 부팅에 쓰는 핀이라 LCD에 쓰지 않았다.
- 알람 끄기는 보드의 **FLASH 버튼**(GPIO0)을 쓴다.

## 개발 환경

1. Arduino IDE → 보드 매니저에 ESP8266 패키지 설치 → 보드 **NodeMCU 1.0 (ESP-12E Module)** 선택
2. 라이브러리 설치: **Adafruit GFX**, **Adafruit ST7735 and ST7789**, **ArduinoJson (v7)**
3. 코드 맨 위 `WIFI_SSID`, `WIFI_PASS`에 와이파이 입력 (**2.4GHz만** 된다)
4. 종목은 `CONTRACT`(기본 `SOL_USDT`), 봉 간격은 `INTERVAL`(기본 `5m`)

## 데이터 — API 키 필요 없음

Gate 선물 **공개 API**를 쓴다. 거래소 키는 보드에 넣지 않는다.

| 데이터 | 주소 | 주기 |
|---|---|---|
| 현재가 | `/api/v4/futures/usdt/tickers?contract=SOL_USDT` | 2초 |
| 5분봉 45개 | `/api/v4/futures/usdt/candlesticks?contract=SOL_USDT&interval=5m&limit=45` | 30초 (사이엔 현재가로 마지막 봉 갱신) |

## 화면 구성

- 맨 위: 종목 · 봉 간격
- 큰 숫자: 현재가. **직전 가격보다 오르면 초록▲, 내리면 빨강▼**(거래소와 같은 방식)
- 오른쪽: 24시간 등락률 (플러스 초록 / 마이너스 빨강)
- 둘째 줄: 24시간 고가·저가, 펀딩비
- 가운데: 5분봉 캔들 45개(약 3시간 45분), 오른쪽에 가격 눈금
- 맨 아래 상태줄: 캔들 수, 남은 메모리(heap), 와이파이 세기(RSSI), 오류 원인

## 전체 코드

<a class="dl" href="/assets/files/coin_ticker_v2.ino" download>coin_ticker_v2.ino 내려받기</a>

<details class="code"><summary>코드 펼쳐 보기 (약 380줄)</summary><pre><code>/*
 * coin_ticker_v2 — SOL 현재가 + 5분봉 캔들 차트 + 알람
 * 보드 : NodeMCU 1.0 (ESP-12E, ESP8266)
 * LCD  : 2&quot; SPI ST7789 240x320 (ILI9341 패널이면 #define LCD_ST7789 줄을 지우기)
 * 데이터: Gate 선물 공개 API (키 필요 없음)
 *   - 현재가 : /futures/usdt/tickers       (2초마다)
 *   - 5분봉  : /futures/usdt/candlesticks  (30초마다, 사이에는 현재가로 마지막 봉 갱신)
 *
 * 라이브러리: Adafruit GFX, Adafruit ST7735 and ST7789, ArduinoJson(v7)
 * 출처: 현장맨 김폭기 https://field.naturewide.co.kr/notes/coin-ticker/
 * 배선: LCD VCC→3V3 GND→G CS→D8 RESET→D2 DC→D1 SDI→D7 SCK→D5 LED→3V3 / 부저+→D6
 */

#include &lt;ESP8266WiFi.h&gt;
#include &lt;ESP8266HTTPClient.h&gt;
#include &lt;WiFiClientSecureBearSSL.h&gt;
#include &lt;ArduinoJson.h&gt;
#include &lt;Adafruit_GFX.h&gt;

#define LCD_ST7789          // 이 화면은 ST7789
#ifdef LCD_ST7789
  #include &lt;Adafruit_ST7789.h&gt;
#else
  #include &lt;Adafruit_ILI9341.h&gt;
#endif

// ================== 사용자 설정 ==================
const char* WIFI_SSID   = &quot;YOUR_WIFI&quot;;     // 2.4GHz 와이파이 이름
const char* WIFI_PASS   = &quot;YOUR_PASSWORD&quot;; // 와이파이 비밀번호

const char* CONTRACT    = &quot;SOL_USDT&quot;;     // Gate 선물 종목
const char* INTERVAL    = &quot;5m&quot;;           // 1m 5m 15m 30m 1h 4h ...
const float ALARM_HIGH  = 0;              // 0 = 끔. 예) 200.0
const float ALARM_LOW   = 0;              // 0 = 끔. 예) 120.0
const uint32_t TICK_MS   = 2000;          // 현재가 갱신 2초 (5초→2초: 거래소와 색 변화 맞추기)
const uint32_t CANDLE_MS = 30000;         // 캔들 다시 받기 30초
// =================================================

#define TFT_CS   15
#define TFT_DC    5
#define TFT_RST   4
#define BUZZER   12
#define BTN_ACK   0

#ifdef LCD_ST7789
  Adafruit_ST7789 tft(TFT_CS, TFT_DC, TFT_RST);
  #define C_BLACK ST77XX_BLACK
  #define C_WHITE ST77XX_WHITE
  #define C_RED   ST77XX_RED
  #define C_GREEN ST77XX_GREEN
  #define C_YELLOW ST77XX_YELLOW
#else
  Adafruit_ILI9341 tft(TFT_CS, TFT_DC, TFT_RST);
  #define C_BLACK ILI9341_BLACK
  #define C_WHITE ILI9341_WHITE
  #define C_RED   ILI9341_RED
  #define C_GREEN ILI9341_GREEN
  #define C_YELLOW ILI9341_YELLOW
#endif
#define C_GRAY  0x7BEF
#define C_DGRAY 0x31A6
#define C_UP    0x07E8      // 양봉 초록
#define C_DN    0xF8A2      // 음봉 빨강

// ---------- 데이터 ----------
struct Ticker { float last = 0, changePct = 0, high24 = 0, low24 = 0, funding = 0; };
Ticker tk;

const int NC = 45;                 // 캔들 45개 = 5분봉 3시간 45분
struct Candle { float o, h, l, c; };
Candle cd[NC];
int nCandle = 0;

bool alarmActive = false, alarmMuted = false;
uint32_t lastTick = 0, lastCandle = 0, lastBeep = 0;
int failCount = 0;
float prevLast = 0;        // 직전 현재가
int8_t lastDir = 0;        // +1 올랐음, -1 내렸음, 0 아직 모름
char lastErr[40] = &quot;&quot;;     // 마지막 통신 오류 (상태줄 표시용)

// ---------- 레이아웃 320x240 ----------
const int W = 320;
const int Y_PRICE = 32, Y_INFO = 76, Y_CH = 100, CH_H = 118, Y_STAT = 224;
const int CH_X = 2, CW = 6;              // 캔들 폭 6px (몸통 4 + 간격 2)
const int CH_W = NC * CW;                // 270px
const int AX_X = CH_X + CH_W + 4;        // 오른쪽 가격 눈금 시작

// ================================================================
const char* fmtPrice(float p, char* buf, size_t n) {
  if (p &gt;= 1000)      snprintf(buf, n, &quot;%.1f&quot;, p);
  else if (p &gt;= 10)   snprintf(buf, n, &quot;%.2f&quot;, p);
  else if (p &gt;= 1)    snprintf(buf, n, &quot;%.3f&quot;, p);
  else                snprintf(buf, n, &quot;%.5f&quot;, p);
  return buf;
}

void drawStatic() {
  tft.fillScreen(C_BLACK);
  tft.setTextSize(2);
  tft.setTextColor(C_WHITE, C_BLACK);
  tft.setCursor(6, 8);
  tft.print(CONTRACT);
  tft.setTextColor(C_GRAY, C_BLACK);
  tft.setCursor(150, 8);
  tft.print(INTERVAL);
  tft.setTextSize(1);
  tft.setCursor(196, 13);
  tft.print(&quot;Gate Futures&quot;);
  tft.drawFastHLine(0, 28, W, C_DGRAY);
}

void drawStatus(const char* msg, uint16_t color) {
  tft.fillRect(0, Y_STAT, W, 16, C_BLACK);
  tft.setTextSize(1);
  tft.setTextColor(color, C_BLACK);
  tft.setCursor(6, Y_STAT + 4);
  tft.print(msg);
}

void drawPrice() {
  // 큰 숫자: 거래소처럼 &quot;직전 가격 대비&quot; 올랐으면 초록, 내렸으면 빨강, 같으면 직전 색 유지
  uint16_t priceCol = (lastDir &gt; 0) ? C_GREEN : (lastDir &lt; 0) ? C_RED : C_WHITE;
  // 변동률: 24시간 기준 플러스 초록 / 마이너스 빨강
  uint16_t pctCol   = (tk.changePct &gt;= 0) ? C_GREEN : C_RED;
  char buf[16];
  fmtPrice(tk.last, buf, sizeof(buf));

  tft.fillRect(0, Y_PRICE, W, 42, alarmActive ? 0x3800 : C_BLACK);
  tft.setTextSize(4);
  tft.setTextColor(priceCol);
  tft.setCursor(6, Y_PRICE + 6);
  tft.print(buf);
  // 방향 표시 화살표 (▲/▼)
  if (lastDir != 0) {
    int ax = 6 + strlen(buf) * 24 + 6, ay = Y_PRICE + 10;
    if (lastDir &gt; 0) tft.fillTriangle(ax, ay + 20, ax + 14, ay + 20, ax + 7, ay + 6, C_GREEN);
    else             tft.fillTriangle(ax, ay + 6,  ax + 14, ay + 6,  ax + 7, ay + 20, C_RED);
  }

  tft.setTextSize(2);
  tft.setTextColor(pctCol);
  tft.setCursor(200, Y_PRICE + 14);
  tft.printf(&quot;%+.2f%%&quot;, tk.changePct);

  tft.fillRect(0, Y_INFO, W, 20, C_BLACK);
  tft.setTextSize(1);
  tft.setTextColor(C_GRAY, C_BLACK);
  char h[16], l[16];
  tft.setCursor(6, Y_INFO + 4);
  tft.printf(&quot;24h H %s  L %s   Fund %.4f%%&quot;,
             fmtPrice(tk.high24, h, sizeof(h)), fmtPrice(tk.low24, l, sizeof(l)),
             tk.funding * 100);
}

int yOf(float p, float mn, float mx) {
  return Y_CH + CH_H - 4 - (int)((p - mn) / (mx - mn) * (CH_H - 8));
}

void drawCandles() {
  tft.fillRect(0, Y_CH, W, CH_H, C_BLACK);
  tft.drawRect(0, Y_CH, CH_W + 4, CH_H, C_DGRAY);
  if (nCandle &lt; 1) return;

  float mn = cd[0].l, mx = cd[0].h;
  for (int i = 1; i &lt; nCandle; i++) { mn = min(mn, cd[i].l); mx = max(mx, cd[i].h); }
  float pad = (mx - mn) * 0.05f; if (pad &lt;= 0) pad = 0.01f;
  mn -= pad; mx += pad;

  // 가로 눈금 3줄 + 오른쪽 가격 표시
  tft.setTextSize(1);
  tft.setTextColor(C_GRAY, C_BLACK);
  char b[16];
  for (int k = 0; k &lt;= 2; k++) {
    float p = mn + (mx - mn) * (k / 2.0f);
    int y = yOf(p, mn, mx);
    for (int x = CH_X; x &lt; CH_X + CH_W; x += 4) tft.drawPixel(x, y, C_DGRAY);
    tft.setCursor(AX_X, y - 3);
    tft.print(fmtPrice(p, b, sizeof(b)));
  }

  // 알람 기준선
  if (ALARM_HIGH &gt; 0 &amp;&amp; ALARM_HIGH &gt; mn &amp;&amp; ALARM_HIGH &lt; mx)
    tft.drawFastHLine(CH_X, yOf(ALARM_HIGH, mn, mx), CH_W, C_YELLOW);
  if (ALARM_LOW &gt; 0 &amp;&amp; ALARM_LOW &gt; mn &amp;&amp; ALARM_LOW &lt; mx)
    tft.drawFastHLine(CH_X, yOf(ALARM_LOW, mn, mx), CH_W, C_YELLOW);

  // 캔들 (오른쪽 끝이 최신)
  int start = NC - nCandle;
  for (int i = 0; i &lt; nCandle; i++) {
    const Candle&amp; c = cd[i];
    int x = CH_X + (start + i) * CW;
    uint16_t col = (c.c &gt;= c.o) ? C_UP : C_DN;
    int yh = yOf(c.h, mn, mx), yl = yOf(c.l, mn, mx);
    int yo = yOf(c.o, mn, mx), yc = yOf(c.c, mn, mx);
    tft.drawFastVLine(x + 2, yh, yl - yh + 1, col);                 // 꼬리
    int top = min(yo, yc), hh = max(1, abs(yo - yc));
    tft.fillRect(x, top, 5, hh, col);                               // 몸통
  }

  // 현재가 가로선 + 표시
  int yc = yOf(cd[nCandle - 1].c, mn, mx);
  tft.drawFastHLine(CH_X + CH_W - 30, yc, 30, C_WHITE);
}

// ---------- HTTP 공통 ----------
bool httpGetJson(const String&amp; url, JsonDocument&amp; doc, JsonDocument&amp; filter) {
  std::unique_ptr&lt;BearSSL::WiFiClientSecure&gt; client(new BearSSL::WiFiClientSecure);
  client-&gt;setInsecure();
  client-&gt;setBufferSizes(16384, 512);  // 수신 버퍼 16KB: 응답이 4KB를 넘는 캔들 데이터도 받기 위해
  HTTPClient http;
  http.useHTTP10(true);   // 응답을 조각(chunked) 없이 한 번에 받기 → JSON 파싱 오류 방지
  if (!http.begin(*client, url)) return false;
  http.setTimeout(6000);
  int code = http.GET();
  if (code != 200) {
    snprintf(lastErr, sizeof(lastErr), &quot;HTTP %d&quot;, code);
    Serial.printf(&quot;HTTP %d %s\n&quot;, code, url.c_str());
    http.end(); return false;
  }
  DeserializationError err = deserializeJson(doc, http.getStream(), DeserializationOption::Filter(filter));
  http.end();
  if (err) {
    snprintf(lastErr, sizeof(lastErr), &quot;JSON %s&quot;, err.c_str());
    Serial.printf(&quot;JSON %s\n&quot;, err.c_str());
    return false;
  }
  return true;
}

bool fetchTicker() {
  JsonDocument filter, doc;
  filter[0][&quot;last&quot;] = true;
  filter[0][&quot;change_percentage&quot;] = true;
  filter[0][&quot;high_24h&quot;] = true;
  filter[0][&quot;low_24h&quot;] = true;
  filter[0][&quot;funding_rate&quot;] = true;
  String url = String(&quot;https://api.gateio.ws/api/v4/futures/usdt/tickers?contract=&quot;) + CONTRACT;
  if (!httpGetJson(url, doc, filter)) return false;
  JsonObject t = doc[0];
  if (t.isNull()) return false;
  tk.last      = atof(t[&quot;last&quot;] | &quot;0&quot;);
  tk.changePct = atof(t[&quot;change_percentage&quot;] | &quot;0&quot;);
  tk.high24    = atof(t[&quot;high_24h&quot;] | &quot;0&quot;);
  tk.low24     = atof(t[&quot;low_24h&quot;] | &quot;0&quot;);
  tk.funding   = atof(t[&quot;funding_rate&quot;] | &quot;0&quot;);
  return tk.last &gt; 0;
}

bool fetchCandles() {
  JsonDocument filter, doc;
  filter[0][&quot;o&quot;] = true; filter[0][&quot;h&quot;] = true;
  filter[0][&quot;l&quot;] = true; filter[0][&quot;c&quot;] = true;
  String url = String(&quot;https://api.gateio.ws/api/v4/futures/usdt/candlesticks?contract=&quot;) + CONTRACT +
               &quot;&amp;interval=&quot; + INTERVAL + &quot;&amp;limit=&quot; + NC;
  if (!httpGetJson(url, doc, filter)) return false;
  JsonArray arr = doc.as&lt;JsonArray&gt;();
  int n = 0;
  for (JsonObject o : arr) {
    if (n &gt;= NC) break;
    cd[n].o = atof(o[&quot;o&quot;] | &quot;0&quot;);
    cd[n].h = atof(o[&quot;h&quot;] | &quot;0&quot;);
    cd[n].l = atof(o[&quot;l&quot;] | &quot;0&quot;);
    cd[n].c = atof(o[&quot;c&quot;] | &quot;0&quot;);
    n++;
  }
  if (n == 0) return false;
  nCandle = n;      // 응답은 오래된 것 → 최신 순서
  return true;
}

// 현재가로 마지막(진행 중) 봉 갱신
void updateLastCandle() {
  if (nCandle == 0 || tk.last &lt;= 0) return;
  Candle&amp; c = cd[nCandle - 1];
  c.c = tk.last;
  if (tk.last &gt; c.h) c.h = tk.last;
  if (tk.last &lt; c.l) c.l = tk.last;
}

// ---------- 알람 ----------
void updateAlarm() {
  bool hi = (ALARM_HIGH &gt; 0 &amp;&amp; tk.last &gt;= ALARM_HIGH);
  bool lo = (ALARM_LOW  &gt; 0 &amp;&amp; tk.last &lt;= ALARM_LOW);
  if ((hi || lo) &amp;&amp; !alarmActive) { alarmActive = true; alarmMuted = false; }
  if (!hi &amp;&amp; !lo &amp;&amp; alarmActive) {
    bool backHi = (ALARM_HIGH &lt;= 0) || tk.last &lt; ALARM_HIGH * 0.998f;
    bool backLo = (ALARM_LOW  &lt;= 0) || tk.last &gt; ALARM_LOW  * 1.002f;
    if (backHi &amp;&amp; backLo) { alarmActive = false; alarmMuted = false; noTone(BUZZER); }
  }
}

void handleBuzzer() {
  if (digitalRead(BTN_ACK) == LOW &amp;&amp; alarmActive &amp;&amp; !alarmMuted) {
    alarmMuted = true; noTone(BUZZER);
    drawStatus(&quot;Alarm muted (FLASH button)&quot;, C_YELLOW);
  }
  if (alarmActive &amp;&amp; !alarmMuted &amp;&amp; millis() - lastBeep &gt; 1000) {
    lastBeep = millis();
    tone(BUZZER, 2700, 200);
  }
}

// ================================================================
void setup() {
  Serial.begin(115200);
  pinMode(BUZZER, OUTPUT);
  pinMode(BTN_ACK, INPUT_PULLUP);
#ifdef LCD_ST7789
  tft.init(240, 320);
  tft.invertDisplay(false);   // 이 패널은 색 반전 끔 (흰 배경/보라색으로 나오면 true↔false 바꾸기)
#else
  tft.begin();
#endif
  tft.setRotation(1);
  drawStatic();
  drawStatus(&quot;Connecting Wi-Fi...&quot;, C_YELLOW);

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  uint32_t t0 = millis();
  while (WiFi.status() != WL_CONNECTED &amp;&amp; millis() - t0 &lt; 20000) delay(250);
  if (WiFi.status() == WL_CONNECTED) {
    String s = &quot;Wi-Fi OK  &quot; + WiFi.localIP().toString();
    drawStatus(s.c_str(), C_GREEN);
  } else {
    drawStatus(&quot;Wi-Fi FAIL - check SSID/PASS (2.4GHz only)&quot;, C_RED);
  }
}

void loop() {
  handleBuzzer();
  uint32_t now = millis();

  if (WiFi.status() != WL_CONNECTED) {
    if (now - lastTick &gt; TICK_MS) {
      lastTick = now;
      drawStatus(&quot;Wi-Fi lost - reconnecting...&quot;, C_RED);
      WiFi.reconnect();
    }
    return;
  }

  bool redraw = false;

  if (lastCandle == 0 || now - lastCandle &gt;= CANDLE_MS) {
    lastCandle = now;
    if (fetchCandles()) redraw = true;
  }

  if (lastTick == 0 || now - lastTick &gt;= TICK_MS) {
    lastTick = now;
    if (fetchTicker()) {
      failCount = 0;
      if (prevLast &gt; 0) {
        if (tk.last &gt; prevLast)      lastDir = 1;
        else if (tk.last &lt; prevLast) lastDir = -1;   // 같으면 lastDir 그대로 (직전 색 유지)
      }
      prevLast = tk.last;
      updateLastCandle();
      updateAlarm();
      drawPrice();
      redraw = true;
      char s[64];
      if (nCandle == 0 &amp;&amp; lastErr[0])
        snprintf(s, sizeof(s), &quot;candles 0  err: %s  heap %u&quot;, lastErr, ESP.getFreeHeap());
      else
        snprintf(s, sizeof(s), &quot;%s  candles %d  heap %u  RSSI %d&quot;,
                 alarmActive ? (alarmMuted ? &quot;ALARM(muted)&quot; : &quot;ALARM!&quot;) : &quot;OK&quot;,
                 nCandle, ESP.getFreeHeap(), WiFi.RSSI());
      drawStatus(s, alarmActive ? C_RED : C_GRAY);
      Serial.printf(&quot;%s %.3f %+.2f%%\n&quot;, CONTRACT, tk.last, tk.changePct);
    } else {
      failCount++;
      char s[48];
      snprintf(s, sizeof(s), &quot;Fetch fail x%d (showing last value)&quot;, failCount);
      drawStatus(s, C_YELLOW);
    }
  }

  if (redraw) drawCandles();
}
</code></pre></details>

## 실제로 막혔던 것들

![LED 핀을 잇고 처음 켜진 화면](/assets/img/ticker-lcd-ok.jpg)

| # | 증상 | 원인 | 해결 |
|---|---|---|---|
| 1 | 업로드 실패 `dfu-util ... No DFU capable USB device`, exit status 74 | 보드가 Arduino Nano ESP32로 선택돼 있었다 | ESP8266 패키지 설치 → NodeMCU 1.0 선택 |
| 2 | 업로드는 됐는데 화면이 깜깜 (LCD VCC는 4.1V) | **LED(백라이트) 핀 미연결** | LED → 3V3 |
| 3 | 컴파일 오류 `Adafruit_ILI9341.h: No such file` | 핀 이름만 보고 ILI9341로 잘못 짐작. 실제 칩은 ST7789 | `#define LCD_ST7789` |
| 4 | 배경이 흰색, 초록이 보라색 | 패널 색 반전 설정이 반대 | `tft.invertDisplay(false)` |
| 5 | 현재가는 나오는데 캔들이 비어 있음, 상태줄 `candles 0` | 캔들 응답이 약 4.2KB인데 **HTTPS 수신 버퍼가 4KB**. 현재가(수백 바이트)만 통과 | `setBufferSizes(16384, 512)` → candles 45 |
| 6 | 거래소와 색 바뀌는 타이밍이 다름 | 5초 간격 두 점만 비교 | 갱신 주기 5초 → 2초 |

5번은 처음엔 "조각(chunked) 전송 문제"로 짐작했는데 틀렸다. PC에서 같은 주소로 요청해 응답 크기를 직접 재 보고서야 버퍼 크기가 원인인 걸 찾았다. **짐작보다 측정**이 빨랐다.

## 다음 단계

- 알람 값 넣고 부저 테스트
- 업비트 원화 시세 + 김치 프리미엄
- 휴대폰에서 와이파이·종목 설정 (코드 수정 없이)
- ESP8266은 2초 폴링이 한계라, 실시간(WebSocket) 버전은 **ESP32**로 옮길 예정

※ 투자 권유가 아니다. 서랍에 굴러다니던 보드로 공부 삼아 만든 공작이다.
