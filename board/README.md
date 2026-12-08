# 현장 문의 게시판 (Cloudflare Worker + D1)

- 화면: 사이트 `/contact/` 아래 게시판, 관리자 `/contact/admin/` (검색 제외)
- 서버: `src/index.js` (Cloudflare Worker), DB: `schema.sql` (D1)
- 사이트 연결: `site.yaml` 의 `board_api` 에 Worker 주소(예: https://ask.naturewide.co.kr)를 넣으면 게시판이 켜짐. 비워 두면 기존 이메일 안내만 보임.

## 비밀 값 (Cloudflare 화면에서 사장님이 직접 입력 — 코드·저장소에 넣지 않음)
| 이름 | 내용 |
|---|---|
| TELEGRAM_TOKEN | 텔레그램 봇(@fieldnote_alarm_bot) 토큰 |
| ADMIN_KEY | 관리자 화면 비밀번호 |
| TURNSTILE_SECRET | 스팸 방지(Turnstile) 비밀 키 |

## 기능
- 비밀글: 비밀번호는 PBKDF2 해시로만 저장. 목록에는 "비밀글입니다"만 보임
- 연락처: 관리자만 봄. 이름은 목록에서 가림(김**)
- 도배 방지: 숨은 칸(봇 함정) + Turnstile + 같은 곳에서 1시간 5건 제한
- 새 글 → 텔레그램 알림 (관리자 화면에서 "텔레그램 알림 연결" 한 번 누르면 연결)
- 관리자: 전체 글·연락처 보기, 답변 저장, 스팸 숨기기
