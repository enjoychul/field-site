---
title: The TVS clamped the surge, so why did the capacitor fail? — clamp voltage vs ratings
short: TVS vs capacitor rating
slug: pcb-tvs-rating
cat: p
date: 2026-12-07
summary: A 24 V protection TVS (SMBJ33A) rises to about 53 V while clamping a surge. Any capacitor or IC behind it rated lower won't survive. The 50 V capacitor became 63 V and the 28 V IC became a 60 V IC.
links: [pcb-boot-cap, pcb-dc-bias, pcb-cheap-diode]
---

## Field 24 V is not 24 V

An industrial 24 V supply can briefly go above 30 V, and a surge goes much higher. So the input gets protection.

| Part | Role | Choice |
|---|---|---|
| PTC fuse | overcurrent, resets when cool | PTC |
| Reverse diode | survives reversed +/− | SS210 |
| TVS | absorbs surges | SMBJ33A |
| Input electrolytic | supply stability | **47 µF 63 V** (changed from 50 V) |

![Even while clamping, the TVS lets the rail reach ~53 V](/assets/img/fig/pcb-tvs-rating-en.svg)

## The trap — clamping still means a high voltage

The SMBJ33A rises to **around 53 V** while clamping. The first input capacitor choice was 50 V — it would not survive that moment.

**Rule: parts behind a protection device must be rated above its clamp voltage.**

## The IC changed for the same reason

The old buck converter, TPS54531, had a **28 V maximum input**. That fits a 24 V supply on paper but leaves no margin, so it was replaced with the **TPS54360B, rated to 60 V input**.

## Placement order

Input terminal → fuse → reverse diode → TVS, all at the **board edge**. Stop the surge before it gets inside the board.
