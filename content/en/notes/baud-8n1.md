---
title: Baud rate matches at 9600, still nothing — 8N1 and distance
short: Baud rate & 8N1
slug: baud-8n1
cat: m
episode: 10
date: 2026-12-03
summary: Matching the baud rate is not enough. Data bits, parity and stop bits (8N1) must match as a set. The longer the run, the lower the speed; if that still fails, add a repeater.
video: https://www.youtube.com/shorts/9AUIzQznBzY
links: [rs485-basics, tool-485-check, modbus-40001, rs485-distance]
---

## Symptom

Both sides are set to **9600** and there's still no reply.

![One character on the wire — 8N1](/assets/img/fig/baud-8n1-en.svg)

## 8N1 — the three settings that go with speed

| Letter | Meaning | Common values |
|---|---|---|
| **8** | data bits | 8 (sometimes 7) |
| **N** | parity | N none / E even / O odd |
| **1** | stop bits | 1 (sometimes 2) |

If one side is 8N1 and the other 8E1, they can't understand each other. Find **speed, parity and stop bits** in the manual and match them as a set.

## Long runs

The longer the run, the lower the speed. 1.2 km assumes low speed. Details → [RS-485 distance](/notes/rs485-distance/)
