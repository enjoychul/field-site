-- 현장 문의 게시판 (Cloudflare D1)
CREATE TABLE IF NOT EXISTS posts (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  created     TEXT    NOT NULL,             -- ISO 시각 (UTC)
  lang        TEXT    NOT NULL DEFAULT 'ko',
  name        TEXT    NOT NULL,
  contact     TEXT    NOT NULL DEFAULT '',  -- 관리자만 봄
  category    TEXT    NOT NULL DEFAULT '',
  title       TEXT    NOT NULL,
  body        TEXT    NOT NULL,
  secret      INTEGER NOT NULL DEFAULT 1,
  pw_hash     TEXT    NOT NULL,
  pw_salt     TEXT    NOT NULL,
  answer      TEXT,
  answered_at TEXT,
  ip_hash     TEXT,
  hidden      INTEGER NOT NULL DEFAULT 0    -- 관리자가 숨긴 글(스팸 등)
);
CREATE INDEX IF NOT EXISTS idx_posts_created ON posts(created);
CREATE TABLE IF NOT EXISTS settings (k TEXT PRIMARY KEY, v TEXT);
