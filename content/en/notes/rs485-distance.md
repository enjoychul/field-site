---
title: RS-485 is good for 1.2 km? Mine drops at a few hundred metres
short: RS-485 distance
slug: rs485-distance
cat: m
episode: 8
date: 2026-12-02
summary: 1.2 km assumes low speed. Faster means shorter — keep bps × metres under about 10⁸. On long runs drop to 9600; if that still fails, split the run with a repeater.
links: [baud-8n1, termination-120, rs232-422-485, tool-485-check]
video: https://www.youtube.com/shorts/MtbHlPFw1fw
---

## Symptom

You were told RS-485 reaches 1.2 km, but it **drops at a few hundred metres**.

![Faster speed, shorter reach](/assets/img/fig/rs485-distance-en.svg)

## 1.2 km comes with conditions

- The ~1,200 m figure assumes **low speed** (roughly 100 kbps or less).
- **Slower goes farther, faster goes shorter.**

| Speed | Rough reach |
|---|---|
| 9600 bps | up to ~1,200 m |
| 115200 bps | a few hundred metres (under ~800–900 m) |

Rule of thumb: **bps × metres ≲ 10⁸**

## In practice it's shorter

- Cable quality (is it 120 Ω twisted pair?)
- Termination → [120 Ω terminator](/notes/termination-120/)
- Grounding and number of devices on the bus

## Field fix

1. Drop to about **9600**. It's the safest. Match 8N1 on both sides. → [Baud rate & 8N1](/notes/baud-8n1/)
2. Still failing? Add a **repeater** to split the run. Many are isolated, which also breaks ground problems.
