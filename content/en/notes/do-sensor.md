---
title: Aeration tank DO sensor — 235 means 2.35? -150 shows as 65,386?
short: Aeration DO sensor
slug: do-sensor
cat: s
date: 2026-12-07
summary: Reading DO or ORP over RS-485, you'll often see an integer with no decimal point (235) or a negative turned into a huge number (65,386). It's a scale factor (×0.01) and signed-integer setting problem.
links: [sensor-output, modbus-40001, word-swap, shield-ground]
---

## Why DO matters in an aeration tank

An aeration tank supplies oxygen to microbes. The **DO (dissolved oxygen)** reading decides how hard the blowers or aerators run. Choose the sensor by output type → [Sensor output types](/notes/sensor-output/)

## Common traps over RS-485

### 1. It shows 235 — scale factor

Modbus registers hold **integers**. So the sensor sends 2.35 mg/L as **235** and the manual says "multiply by 0.01".

- 235 on screen → check the manual's **scale / decimal point** → ×0.01 → **2.35**

### 2. −150 shows as 65,386 — sign

Values that go **negative**, like ORP, are sent as a **signed 16-bit integer (int16)**.

| Read as | −150 becomes |
|---|---|
| unsigned (uint16) | **65,386** ✗ |
| signed (int16) | **−150** ✓ |

Set the PLC/HMI tag type to **INT (signed)**.

### 3. An absurdly large value — register order

For sensors that send a float across two registers, it's an order problem → [Word swap](/notes/word-swap/)

## Check order

1. Is the address off by one? → [Register 40001](/notes/modbus-40001/)
2. Scale (×0.1, ×0.01)
3. Sign (int16 / uint16)
4. For two-register values, word order
