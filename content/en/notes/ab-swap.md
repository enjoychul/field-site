---
title: I swapped A and B — did I break it?
short: A/B swapped
slug: ab-swap
cat: m
episode: 6
date: 2026-12-02
summary: Swapping A and B normally burns nothing. The bits just invert and communication fails. Vendors even label A/B the opposite way, so the field habit is simple — if it won't talk, swap them and try.
video: https://www.youtube.com/shorts/J_QnzFk5L1E
links: [rs485-basics, tool-485-check, rs485-module]
---

## Short answer

**Nothing burns.** It just won't talk.

![Swap A and B and every bit flips](/assets/img/fig/ab-swap-en.svg)

## Why

RS-485 tells 0 from 1 by the **difference** between A and B. Swap the wires and the sign flips, so **every bit reads inverted**. You get no reply or framing errors; a normal transceiver is not damaged.

## Why it's confusing — labels differ by vendor

| Label | Meaning |
|---|---|
| A / B | some vendors make A the +, others the − |
| D+ / D− | polarity marked directly |
| + / − | same |

You can wire A to A and B to B exactly as the manual says and still get nothing.

## Field habit

1. Address, speed and wiring look right but there's no reply.
2. **Swap A and B.**
3. If it works, note the **actual polarity** on the drawing.
