---
title: Pulled one resistor and the whole link died — what the 120 Ω terminator does
short: 120 Ω terminator
slug: termination-120
cat: m
episode: 2
date: 2026-11-30
summary: A signal doesn't vanish at the end of the cable — it bounces back. When the reflection overlaps the next bit, 0 and 1 get confused. A 120 Ω resistor, matching the twisted pair, at each far end absorbs it.
links: [termination, daisy-chain, rs485-basics, tool-485-check]
video: https://www.youtube.com/shorts/rPAgU8K-Kv4
---

## Symptom

While tidying the wiring you **remove the 120 Ω resistor** at the last device, and errors pour in.

![Without 120 Ω at the end, the signal bounces back](/assets/img/fig/termination-120-en.svg)

## Signals bounce off the cable end

- A signal reaching the end of a cable doesn't just disappear; it **reflects** back.
- When that reflection overlaps the next bit, 0 and 1 get confused and you get **communication errors**.

## Why 120 Ω

RS-485 twisted pair is roughly a **120 Ω cable** (characteristic impedance). A resistor of the **same value** at the end absorbs the signal so nothing bounces back. Any mismatch leaves some reflection.

## Rules

| | |
|---|---|
| ✔ | **One at each far end** — two in total |
| ✘ | None on middle devices → otherwise [the whole bus dies](/notes/termination/) |
| ※ | Short, slow links sometimes work without it |

## Check

Power off and measure A–B anywhere on the bus. With both ends terminated you read **about 60 Ω**. Near 120 Ω means one end is missing.
