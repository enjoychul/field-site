---
title: Baud rate matches at 9600, still nothing — 8N1 and distance
short: Baud rate & 8N1
slug: baud-8n1
cat: m
episode: 10
date: 2026-12-03
summary: Matching the baud rate is not enough. Data bits, parity and stop bits (8N1) must match as a set. The longer the run, the lower the speed; if that still fails, add a repeater.
video: https://www.youtube.com/shorts/9AUIzQznBzY
links: [rs485-basics, tool-485-check, modbus-40001]
---

## Symptom

Both sides are set to **9600** and there's still no reply.

## 8N1 — the three settings that go with speed

| Letter | Meaning | Common values |
|---|---|---|
| **8** | data bits | 8 (sometimes 7) |
| **N** | parity | N none / E even / O odd |
| **1** | stop bits | 1 (sometimes 2) |

If one side is 8N1 and the other 8E1, they can't understand each other. Find **speed, parity and stop bits** in the manual and match them as a set.

## How far does it go?

- "1.2 km" assumes **low speed**.
- Slower goes farther, faster goes shorter. A rough rule: **bps × metres ≤ 10⁸**. At 115200 bps that's a few hundred metres.
- Cable quality (twisted pair), termination, grounding and device count can shorten it further.

## Field fix for long runs

1. Drop to about **9600**. It's the safest choice.
2. Still failing? Split the run with a **repeater**.
