---
title: "RS-485 basics — if A and B are enough, why is there a GND terminal?"
short: RS-485 basics
slug: rs485-basics
cat: m
episode: 1
date: 2026-11-30
summary: RS-485 sends data as the difference between two wires, so it shrugs off noise. But every device sits on a slightly different ground, and if that offset exceeds the transceiver's range the link drops. On site, wire GND too.
video: https://www.youtube.com/shorts/K4SypeHQ3M8
links: [ab-swap, termination, daisy-chain, baud-8n1, modbus-40001]
---

## What does RS mean?

RS stands for Recommended Standard. The number is a **standard number**, not a version.

| | RS-232 | RS-422 | RS-485 |
|---|---|---|---|
| Signalling | one wire vs GND | difference of two wires | difference of two wires |
| Topology | 1:1 | 1 sender : many receivers | many devices taking turns |
| Wires | TX, RX + GND | 4 | usually 2 (+GND) |
| Distance | ~15 m | ~1.2 km | ~1.2 km (at low speed) |
| Typical use | laptop ↔ device | one-way broadcast | most field Modbus |

## Why it resists noise

A and B always move **in opposite directions**. The receiver only looks at the **difference**. Noise that lands equally on both wires cancels out.

## So why the GND terminal?

On a real site, each device's ground sits at a different voltage: long runs, separate supplies, leakage from VFDs.

- The **difference** stays fine, but **both wires** float up relative to the receiver's ground.
- Once that exceeds what the transceiver tolerates (roughly −7 V to +12 V for common parts), the link just **drops**.

## Field rule

- Wire A, B **and GND**. Don't stop at two wires.
- Ground the shield at **one end only**, usually the panel. → [Jumping sensor values](/notes/shield-ground/)
- Run one line device to device → [Daisy chain](/notes/daisy-chain/), terminate both ends → [Termination](/notes/termination/)
