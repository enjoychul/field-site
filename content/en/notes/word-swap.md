---
title: The flow totalizer should read 100,000 — it shows 2.26 billion
short: Word swap
tab: "Word swap — The flow totalizer shows 2.26 billion"
slug: word-swap
cat: m
episode: 14
date: 2026-12-04
summary: One Modbus register holds up to 65,535. Bigger numbers span two registers, and reading them in the wrong order turns 100,000 into 2,258,632,705.
video: https://www.youtube.com/shorts/UcUF4FNVF_0
links: [modbus-40001, tool-modbus-float]
---

## Symptom

A flow meter's totalizer should be **100,000**, but the HMI shows **2,258,632,705**. The value isn't slightly off — it's absurdly large.

## Cause — the order of the two registers

A Modbus register is 16 bits wide: 0 to 65,535. Anything bigger is split across **two registers (32 bits)**.

100,000 in hex is `0x0001 86A0`.

| | First register | Second register | Value read |
|---|---|---|---|
| Order the device sends | `0x0001` (1) | `0x86A0` (34,464) | 100,000 ✓ |
| Read in reverse | `0x86A0` | `0x0001` | 2,258,632,705 ✗ |

The formal name for this is **endianness**, but on site all you need to know is which register holds the high half.

## Fix

Tell the PLC, HMI or gateway to **swap the two words**. Every vendor names the setting differently:

- Word swap / Swap words
- Byte order: ABCD, CDAB, BADC, DCBA
- Big-endian / Little-endian

## Field checks

- A value that's wildly large, or suddenly negative → check the **word order** first.
- Floats behave the same way. Wrong order gives 0.0000… or an enormous number.
- The same device model can change order between firmware versions. One unit working doesn't prove they all will.

## Finding it with the Signal Analyzer (episode 22)

On site there's no time to work the order out by hand. So I built a program that does it for you: the **Signal Analyzer** (currently in testing).

1. **No real device needed** — on one PC, run a slave as a fake flow meter. Register 0 = `34464`, register 1 = `1` (hex `86A0` · `0001`): 100,000 split across two registers.
2. **Read it with the master** — both register values come in as they are, and all four orders are decoded at once.

| Order | Value read | Verdict |
|---|---|---|
| CDAB | 100,000 | ✓ makes sense |
| DCBA | 16,818,310 | ✗ |
| ABCD | 2,258,632,705 | ✗ (about 2.26 billion) |
| BADC | 2,693,136,640 | ✗ |

3. **Pick the one that makes sense and lock that order. Done.** This fake meter sends the low register first, so CDAB is right.

Only one of the four gives 100,000. When a value is absurdly large, don't start calculating — lay out all four orders and pick the sensible one.

▶ Episode 22: https://www.youtube.com/shorts/EJhvQdlL2ts

## Work it out instantly

Put both register values into the [32-bit and float converter](/tools/modbus-float/) — it decodes all four orders side by side so you can spot the right one.
