---
title: Three kinds of sensor output — 4-20mA, 0-5V, RS-485
short: Sensor output types
slug: sensor-output
cat: s
episode: 15
date: 2026-12-05
video: https://www.youtube.com/shorts/WvKu1SD6k38
summary: Long runs use 4-20mA, short runs inside a panel can use 0-5V, and many values to a PLC go over RS-485. 4-20mA starts at 4, not 0, so a broken wire can be told apart from a real zero.
links: [do-sensor, shield-ground, tool-4-20ma, rs485-basics]
---

## Same sensor, three outputs

| Output | Carries | Strength | Weakness | Use |
|---|---|---|---|---|
| **4-20mA** | current | no loss over distance, noise-resistant | one value only | field standard |
| **0-5V** | voltage | simple | drops and picks up noise on long runs | short runs in a panel |
| **RS-485** | digital data | many values on one line | needs address, speed, 8N1 | several values to a PLC |

Think of current as **flow in a pipe** — it arrives intact — and voltage as **water height**, which drops over distance.

![4-20 mA: 4 is 0 %, 20 is 100 %](/assets/img/fig/sensor-output-en.svg)

## Why start at 4 mA?

- If the range started at 0, a **broken wire** and a **real zero** would both read 0.
- Starting at 4 means **0 mA always means a broken wire**.
- Readings well outside the range (roughly below 3.6 mA or above 21 mA) are usually treated as a sensor fault.

## Choosing

- Sensor **far** from the panel → 4-20mA
- **Several values** (DO, temperature…) into a PLC → RS-485
- Calculate now → [4-20mA scaler](/tools/4-20ma/)
