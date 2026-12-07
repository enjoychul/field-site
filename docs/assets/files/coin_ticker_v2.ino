/*
 * coin_ticker_v2 — SOL 현재가 + 5분봉 캔들 차트 + 알람
 * 보드 : NodeMCU 1.0 (ESP-12E, ESP8266)
 * LCD  : 2" SPI ST7789 240x320 (ILI9341 패널이면 #define LCD_ST7789 줄을 지우기)
 * 데이터: Gate 선물 공개 API (키 필요 없음)
 *   - 현재가 : /futures/usdt/tickers       (2초마다)
 *   - 5분봉  : /futures/usdt/candlesticks  (30초마다, 사이에는 현재가로 마지막 봉 갱신)
 *
 * 라이브러리: Adafruit GFX, Adafruit ST7735 and ST7789, ArduinoJson(v7)
 * 출처: 현장맨 김폭기 https://field.naturewide.co.kr/notes/coin-ticker/
 * 배선: LCD VCC→3V3 GND→G CS→D8 RESET→D2 DC→D1 SDI→D7 SCK→D5 LED→3V3 / 부저+→D6
 */

#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <WiFiClientSecureBearSSL.h>
#include <ArduinoJson.h>
#include <Adafruit_GFX.h>

#define LCD_ST7789          // 이 화면은 ST7789
#ifdef LCD_ST7789
  #include <Adafruit_ST7789.h>
#else
  #include <Adafruit_ILI9341.h>
#endif

// ================== 사용자 설정 ==================
const char* WIFI_SSID   = "YOUR_WIFI";     // 2.4GHz 와이파이 이름
const char* WIFI_PASS   = "YOUR_PASSWORD"; // 와이파이 비밀번호

const char* CONTRACT    = "SOL_USDT";     // Gate 선물 종목
const char* INTERVAL    = "5m";           // 1m 5m 15m 30m 1h 4h ...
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
char lastErr[40] = "";     // 마지막 통신 오류 (상태줄 표시용)

// ---------- 레이아웃 320x240 ----------
const int W = 320;
const int Y_PRICE = 32, Y_INFO = 76, Y_CH = 100, CH_H = 118, Y_STAT = 224;
const int CH_X = 2, CW = 6;              // 캔들 폭 6px (몸통 4 + 간격 2)
const int CH_W = NC * CW;                // 270px
const int AX_X = CH_X + CH_W + 4;        // 오른쪽 가격 눈금 시작

// ================================================================
const char* fmtPrice(float p, char* buf, size_t n) {
  if (p >= 1000)      snprintf(buf, n, "%.1f", p);
  else if (p >= 10)   snprintf(buf, n, "%.2f", p);
  else if (p >= 1)    snprintf(buf, n, "%.3f", p);
  else                snprintf(buf, n, "%.5f", p);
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
  tft.print("Gate Futures");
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
  // 큰 숫자: 거래소처럼 "직전 가격 대비" 올랐으면 초록, 내렸으면 빨강, 같으면 직전 색 유지
  uint16_t priceCol = (lastDir > 0) ? C_GREEN : (lastDir < 0) ? C_RED : C_WHITE;
  // 변동률: 24시간 기준 플러스 초록 / 마이너스 빨강
  uint16_t pctCol   = (tk.changePct >= 0) ? C_GREEN : C_RED;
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
    if (lastDir > 0) tft.fillTriangle(ax, ay + 20, ax + 14, ay + 20, ax + 7, ay + 6, C_GREEN);
    else             tft.fillTriangle(ax, ay + 6,  ax + 14, ay + 6,  ax + 7, ay + 20, C_RED);
  }

  tft.setTextSize(2);
  tft.setTextColor(pctCol);
  tft.setCursor(200, Y_PRICE + 14);
  tft.printf("%+.2f%%", tk.changePct);

  tft.fillRect(0, Y_INFO, W, 20, C_BLACK);
  tft.setTextSize(1);
  tft.setTextColor(C_GRAY, C_BLACK);
  char h[16], l[16];
  tft.setCursor(6, Y_INFO + 4);
  tft.printf("24h H %s  L %s   Fund %.4f%%",
             fmtPrice(tk.high24, h, sizeof(h)), fmtPrice(tk.low24, l, sizeof(l)),
             tk.funding * 100);
}

int yOf(float p, float mn, float mx) {
  return Y_CH + CH_H - 4 - (int)((p - mn) / (mx - mn) * (CH_H - 8));
}

void drawCandles() {
  tft.fillRect(0, Y_CH, W, CH_H, C_BLACK);
  tft.drawRect(0, Y_CH, CH_W + 4, CH_H, C_DGRAY);
  if (nCandle < 1) return;

  float mn = cd[0].l, mx = cd[0].h;
  for (int i = 1; i < nCandle; i++) { mn = min(mn, cd[i].l); mx = max(mx, cd[i].h); }
  float pad = (mx - mn) * 0.05f; if (pad <= 0) pad = 0.01f;
  mn -= pad; mx += pad;

  // 가로 눈금 3줄 + 오른쪽 가격 표시
  tft.setTextSize(1);
  tft.setTextColor(C_GRAY, C_BLACK);
  char b[16];
  for (int k = 0; k <= 2; k++) {
    float p = mn + (mx - mn) * (k / 2.0f);
    int y = yOf(p, mn, mx);
    for (int x = CH_X; x < CH_X + CH_W; x += 4) tft.drawPixel(x, y, C_DGRAY);
    tft.setCursor(AX_X, y - 3);
    tft.print(fmtPrice(p, b, sizeof(b)));
  }

  // 알람 기준선
  if (ALARM_HIGH > 0 && ALARM_HIGH > mn && ALARM_HIGH < mx)
    tft.drawFastHLine(CH_X, yOf(ALARM_HIGH, mn, mx), CH_W, C_YELLOW);
  if (ALARM_LOW > 0 && ALARM_LOW > mn && ALARM_LOW < mx)
    tft.drawFastHLine(CH_X, yOf(ALARM_LOW, mn, mx), CH_W, C_YELLOW);

  // 캔들 (오른쪽 끝이 최신)
  int start = NC - nCandle;
  for (int i = 0; i < nCandle; i++) {
    const Candle& c = cd[i];
    int x = CH_X + (start + i) * CW;
    uint16_t col = (c.c >= c.o) ? C_UP : C_DN;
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
bool httpGetJson(const String& url, JsonDocument& doc, JsonDocument& filter) {
  std::unique_ptr<BearSSL::WiFiClientSecure> client(new BearSSL::WiFiClientSecure);
  client->setInsecure();
  client->setBufferSizes(16384, 512);  // 수신 버퍼 16KB: 응답이 4KB를 넘는 캔들 데이터도 받기 위해
  HTTPClient http;
  http.useHTTP10(true);   // 응답을 조각(chunked) 없이 한 번에 받기 → JSON 파싱 오류 방지
  if (!http.begin(*client, url)) return false;
  http.setTimeout(6000);
  int code = http.GET();
  if (code != 200) {
    snprintf(lastErr, sizeof(lastErr), "HTTP %d", code);
    Serial.printf("HTTP %d %s\n", code, url.c_str());
    http.end(); return false;
  }
  DeserializationError err = deserializeJson(doc, http.getStream(), DeserializationOption::Filter(filter));
  http.end();
  if (err) {
    snprintf(lastErr, sizeof(lastErr), "JSON %s", err.c_str());
    Serial.printf("JSON %s\n", err.c_str());
    return false;
  }
  return true;
}

bool fetchTicker() {
  JsonDocument filter, doc;
  filter[0]["last"] = true;
  filter[0]["change_percentage"] = true;
  filter[0]["high_24h"] = true;
  filter[0]["low_24h"] = true;
  filter[0]["funding_rate"] = true;
  String url = String("https://api.gateio.ws/api/v4/futures/usdt/tickers?contract=") + CONTRACT;
  if (!httpGetJson(url, doc, filter)) return false;
  JsonObject t = doc[0];
  if (t.isNull()) return false;
  tk.last      = atof(t["last"] | "0");
  tk.changePct = atof(t["change_percentage"] | "0");
  tk.high24    = atof(t["high_24h"] | "0");
  tk.low24     = atof(t["low_24h"] | "0");
  tk.funding   = atof(t["funding_rate"] | "0");
  return tk.last > 0;
}

bool fetchCandles() {
  JsonDocument filter, doc;
  filter[0]["o"] = true; filter[0]["h"] = true;
  filter[0]["l"] = true; filter[0]["c"] = true;
  String url = String("https://api.gateio.ws/api/v4/futures/usdt/candlesticks?contract=") + CONTRACT +
               "&interval=" + INTERVAL + "&limit=" + NC;
  if (!httpGetJson(url, doc, filter)) return false;
  JsonArray arr = doc.as<JsonArray>();
  int n = 0;
  for (JsonObject o : arr) {
    if (n >= NC) break;
    cd[n].o = atof(o["o"] | "0");
    cd[n].h = atof(o["h"] | "0");
    cd[n].l = atof(o["l"] | "0");
    cd[n].c = atof(o["c"] | "0");
    n++;
  }
  if (n == 0) return false;
  nCandle = n;      // 응답은 오래된 것 → 최신 순서
  return true;
}

// 현재가로 마지막(진행 중) 봉 갱신
void updateLastCandle() {
  if (nCandle == 0 || tk.last <= 0) return;
  Candle& c = cd[nCandle - 1];
  c.c = tk.last;
  if (tk.last > c.h) c.h = tk.last;
  if (tk.last < c.l) c.l = tk.last;
}

// ---------- 알람 ----------
void updateAlarm() {
  bool hi = (ALARM_HIGH > 0 && tk.last >= ALARM_HIGH);
  bool lo = (ALARM_LOW  > 0 && tk.last <= ALARM_LOW);
  if ((hi || lo) && !alarmActive) { alarmActive = true; alarmMuted = false; }
  if (!hi && !lo && alarmActive) {
    bool backHi = (ALARM_HIGH <= 0) || tk.last < ALARM_HIGH * 0.998f;
    bool backLo = (ALARM_LOW  <= 0) || tk.last > ALARM_LOW  * 1.002f;
    if (backHi && backLo) { alarmActive = false; alarmMuted = false; noTone(BUZZER); }
  }
}

void handleBuzzer() {
  if (digitalRead(BTN_ACK) == LOW && alarmActive && !alarmMuted) {
    alarmMuted = true; noTone(BUZZER);
    drawStatus("Alarm muted (FLASH button)", C_YELLOW);
  }
  if (alarmActive && !alarmMuted && millis() - lastBeep > 1000) {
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
  drawStatus("Connecting Wi-Fi...", C_YELLOW);

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  uint32_t t0 = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - t0 < 20000) delay(250);
  if (WiFi.status() == WL_CONNECTED) {
    String s = "Wi-Fi OK  " + WiFi.localIP().toString();
    drawStatus(s.c_str(), C_GREEN);
  } else {
    drawStatus("Wi-Fi FAIL - check SSID/PASS (2.4GHz only)", C_RED);
  }
}

void loop() {
  handleBuzzer();
  uint32_t now = millis();

  if (WiFi.status() != WL_CONNECTED) {
    if (now - lastTick > TICK_MS) {
      lastTick = now;
      drawStatus("Wi-Fi lost - reconnecting...", C_RED);
      WiFi.reconnect();
    }
    return;
  }

  bool redraw = false;

  if (lastCandle == 0 || now - lastCandle >= CANDLE_MS) {
    lastCandle = now;
    if (fetchCandles()) redraw = true;
  }

  if (lastTick == 0 || now - lastTick >= TICK_MS) {
    lastTick = now;
    if (fetchTicker()) {
      failCount = 0;
      if (prevLast > 0) {
        if (tk.last > prevLast)      lastDir = 1;
        else if (tk.last < prevLast) lastDir = -1;   // 같으면 lastDir 그대로 (직전 색 유지)
      }
      prevLast = tk.last;
      updateLastCandle();
      updateAlarm();
      drawPrice();
      redraw = true;
      char s[64];
      if (nCandle == 0 && lastErr[0])
        snprintf(s, sizeof(s), "candles 0  err: %s  heap %u", lastErr, ESP.getFreeHeap());
      else
        snprintf(s, sizeof(s), "%s  candles %d  heap %u  RSSI %d",
                 alarmActive ? (alarmMuted ? "ALARM(muted)" : "ALARM!") : "OK",
                 nCandle, ESP.getFreeHeap(), WiFi.RSSI());
      drawStatus(s, alarmActive ? C_RED : C_GRAY);
      Serial.printf("%s %.3f %+.2f%%\n", CONTRACT, tk.last, tk.changePct);
    } else {
      failCount++;
      char s[48];
      snprintf(s, sizeof(s), "Fetch fail x%d (showing last value)", failCount);
      drawStatus(s, C_YELLOW);
    }
  }

  if (redraw) drawCandles();
}
