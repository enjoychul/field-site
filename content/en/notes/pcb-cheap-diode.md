---
title: A cheaper diode almost shorted 5 V — recheck polarity
short: Cheap diode, reversed pins
slug: pcb-cheap-diode
cat: p
episode: 17
date: 2026-12-07
video: https://www.youtube.com/shorts/mH7BbFqmvsM
summary: To cut cost, the buck converter's catch diode was changed from SS36 to SS210 — and the two parts' symbol pins ran in opposite directions. Built as drawn, it would have shorted. Recheck polarity every time a part changes.
links: [pcb-boot-cap, pcb-dc-bias, pcb-tvs-rating]
---

## What happened

On v1.1 of an industrial board (an STM32H743 carrier), the 5 V buck converter's catch diode (D3) was changed from SS36 to **SS210** to **cut cost**. On paper it looked at least as good, so the part was simply swapped in the schematic.

| Item | SS36 (original) | SS210 (replacement) |
|---|---|---|
| Reverse voltage | 60 V | **100 V** |
| Forward current | 3 A | 2 A |
| Current this circuit needs | inductor peak ≈ 1.7 A | same |
| Reason for change | — | cost |

Higher voltage, enough current. So far the call was right. The problem was somewhere **the spec table doesn't show**.

![Libraries number diode pins differently (example)](/assets/img/fig/pcb-cheap-diode-en.svg)

## What a catch diode does

When the buck converter's high-side switch turns off, the inductor wants to keep its current flowing. The catch diode is the path for that current: from GND, through the diode, back to SW (the switch node).

- **Anode = GND, cathode = SW** is the correct direction.
- Normally, when SW rises to 24 V, the diode is reverse-biased and blocks.

## Caught at the final polarity check

After the schematic was done, every polarised part was checked one by one.

- Input electrolytic pin 1 (+) = +24 V
- 3.3 V tantalum pin 1 (+) = 3.3 V
- Catch diode pin 1 (cathode) = switch node

That's where it showed: **the two parts' symbols had their pins in opposite directions**. Dropping the SS210 into the SS36's place put the anode where the cathode should be, on SW.

## If it had been built

With the diode reversed, every time the high-side switch turns on, the 24 V on SW passes **forward** through the diode straight to GND.

- The input supply is **shorted** through the switch and the diode
- No 5 V, so the MCU, comms and sensors all stop
- The diode or the buck IC can be damaged

It was caught before the PCB was ordered and fixed by **rotating D3 180°**.

## How to read diode direction

| Where | Cathode mark | How to check |
|---|---|---|
| Schematic symbol | The **bar** at the triangle's tip | Check whether the bar-side pin is number 1 or 2 |
| PCB footprint | The pad on the **band/line** side of the silkscreen | The band-side pad number must match the symbol's cathode number |
| Real part | The **white/grey band** on the body | Confirm band = cathode in the datasheet outline |
| Multimeter | **Black lead** side in diode mode | Shows roughly 0.2–0.5 V (Schottky) only with red = anode, black = cathode; reversed reads OL |

All three (symbol bar → footprint band → part band) must line up. Skip checking the numbers just because "the shape looks the same" and this is exactly what happens.

## Why this happens

- Some libraries make pin 1 the anode, others the cathode. The symbols look identical, so you can't see the difference.
- Sometimes the symbol is right but the **footprint's pin 1 is reversed**.
- On the same board, the 12 LED footprints were a mix of pin 1 = anode and pin 1 = cathode.
- A cost-down swap looks like "just changing a part", but it is a **design change**. The swap was done together with AI; it did the swap it was asked to do but missed what the swap did to pin direction. What caught it was a rule: re-check polarity after applying changes.

## Field case

| Item | Detail |
|---|---|
| Board | STM32H743 industrial carrier v1.1, 24 V → 5 V buck (TPS54360) |
| Part changed | Catch diode D3: SS36 → SS210 |
| Why | Cost (fewer part types that add assembly fees) — and the part was out of stock |
| Found | Polarity re-check after the schematic, before ordering |
| Fix | Rotate D3 180° |
| If missed | Switch node shorted to GND through the diode → no 5 V, dead board |

**Watch out**

- Better specs (voltage, current) say nothing about pin direction. Re-check after every swap.
- Match the datasheet's **cathode band** to the footprint's silkscreen mark.
- Power up the first time from a current-limited supply. A short shows up at once as current pinned at the limit.

## Checklist

- [ ] Recheck polarised parts (diodes, electrolytic/tantalum caps, LEDs) **every time a part changes**
- [ ] Check **both symbol and footprint**
- [ ] Match the datasheet's **cathode band** to the footprint marking
- [ ] Do one more polarity pass after any cost-down or substitute-part work

The full polarity check for this board is in chapters 4 and 7 of the [ebook](https://kmong.com/gig/872054) (Korean).
