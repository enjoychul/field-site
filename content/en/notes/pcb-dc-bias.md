---
title: A 22 µF capacitor is only 12 µF at 5 V? — ceramic DC bias
short: "22 µF → 12 µF?"
slug: pcb-dc-bias
cat: p
date: 2026-12-07
summary: Ceramic capacitors lose capacitance under DC voltage. A 22 µF part may be about 12 µF at 5 V. Don't trust the nominal value — check the real part's DC-bias curve.
links: [pcb-boot-cap, pcb-tvs-rating, pcb-cheap-diode]
---

## The trap

The buck converter output got a **22 µF** ceramic capacitor. The calculation said it was enough. At **5 V it is actually about 12 µF**.

![Ceramic capacitors lose capacitance under DC voltage](/assets/img/fig/pcb-dc-bias-en.svg)

## What DC bias is

- Multilayer ceramic capacitors (MLCC, especially X5R/X7R) **lose capacitance as DC voltage rises.**
- Smaller cases and lower voltage ratings lose more. A 40–50 % drop is common.

## The "needs checking" list was the real value

The AI computed the buck converter values from the datasheet equations, but the most useful output was its **needs-checking list**.

| Item | Note |
|---|---|
| Ceramic DC bias | 22 µF drops 40–50 % at 5 V → check the real curve |
| Input capacitors | 2.2 µF × 2 is marginal at high input voltage |

The input capacitors ended up as **three 2.2 µF 100 V parts**.

## Checks

- Find the manufacturer's **DC-bias curve** and read the capacitance at your real voltage.
- If margin is thin, pick a **higher voltage rating**, a **bigger case**, or **add parts**.
