---
title: The manual says 40001, but the PLC wants 0?
short: Address 40001
slug: modbus-40001
cat: m
episode: 13
date: 2026-12-03
summary: In Modbus, the leading 4 or 3 is a register type, not part of the address. Subtract one and count from zero. If a value looks wrong, suspect an off-by-one first.
video: https://www.youtube.com/shorts/iRK2R1ipSss
links: [word-swap, tool-modbus-address, rs485-basics]
---

## Symptom

The sensor manual lists the value at **register 40001**, yet the PLC or software only returns it when you enter **0**. Type 40001 as-is and you get garbage or an exception response.

## Cause — the first digit is a type, and addresses start at zero

In the classic 5-digit notation, the leading digit tells you the **data type**, not the location.

| Notation | Type | Read function code | Protocol address |
|---|---|---|---|
| 0xxxx | Coil | 1 | subtract one, start at 0 |
| 1xxxx | Discrete input | 2 | subtract one, start at 0 |
| 3xxxx | Input register | **4** | subtract one, start at 0 |
| 4xxxx | Holding register | **3** | subtract one, start at 0 |

- **40001 → holding register, function code 3, address 0**
- 40010 → address 9
- 30001 → input register, function code 4, address 0

## Field checks

- pH should read 7 but shows something odd → check for an **off-by-one** first. Try the address one higher and one lower.
- Some devices and drivers are already 1-based. Look for "0-based / 1-based" or "PLC address vs. protocol address" in the manual.
- Reading a 4xxxx register with function code 4 is a classic mistake. **4xxxx uses function code 3.**

## Work it out instantly

The [Modbus address converter](/tools/modbus-address/) takes the number from the manual and gives you the type, function code and zero-based address.
