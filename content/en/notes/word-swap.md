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

## Work it out instantly

Put both register values into the [32-bit and float converter](/tools/modbus-float/) — it decodes all four orders side by side so you can spot the right one.
