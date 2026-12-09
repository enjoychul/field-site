---
title: One missing 100nF cap, one dead PCB — the bootstrap capacitor
short: Bootstrap cap
slug: pcb-boot-cap
cat: p
episode: 16
date: 2026-12-06
video: https://www.youtube.com/shorts/XNIUqV791c8
summary: Without the BOOT capacitor, a buck converter can't turn on its high-side switch and the output stays at 0V. It's the part most often missing from power circuits copied off the internet.
links: [pcb-cheap-diode, pcb-dc-bias, pcb-tvs-rating]
---

## Background

While designing an industrial carrier board for an STM32H743, I laid out the power stage first: 24V in, down to 5V, then 3.3V.

I started from power circuits I found online. **Not all of them were right.** I had AI review the design several times, and one of the things it caught was a **missing bootstrap (BOOT) capacitor**.

![The actual power-stage schematic](/assets/img/pcb-power-sch.jpg)

## Power-stage order

Input terminal → **fuse** → **reverse-polarity diode** → **TVS** → **buck converter** → catch diode → 5V → 3.3V

Keep the protection parts at the **board edge**, so surges are stopped before they reach anything else.

## What the BOOT pin does

![U1 BOOT pin and C6](/assets/img/pcb-boot-sch.jpg)

On the TPS54360B, a **100nF capacitor (C6)** sits between **pin 1 (BOOT)** and **pin 8 (SW)**.

The high-side switch inside the buck converter needs a gate voltage above the input voltage. Each switching cycle, this capacitor **pumps** the BOOT pin up to that higher voltage.

![Inside the chip — with the capacitor in place the high-side switch turns on](/assets/img/pcb-boot-chip.jpg)

- Capacitor present → high-side switch turns on → **5V output**
- Capacitor missing → switch never turns on → **0V output**, and the board you paid for does nothing

## Checklist

- Compare your circuit part by part against the datasheet's **typical application** circuit. Use circuits from the internet as a reference only.
- Check the BOOT capacitor's value (0.1µF for this chip) and its **placement** — shortest possible path between BOOT and SW.
- Review the power stage twice before ordering boards: **once with AI, once with your own eyes**.

The full power-stage design — component calculations, protection and polarity checks — is in chapter 4 of my [book](https://kmong.com/gig/872054) (Korean edition).
