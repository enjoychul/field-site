---
title: A cheaper diode almost shorted 5 V — recheck polarity
short: Cheap diode, reversed pins
slug: pcb-cheap-diode
cat: p
date: 2026-12-07
summary: To cut cost, the buck converter's catch diode was changed from SS36 to SS210 — and the two parts' symbol pins ran in opposite directions. Built as drawn, it would have shorted. Recheck polarity every time a part changes.
links: [pcb-boot-cap, pcb-dc-bias, pcb-tvs-rating]
---

## What happened

On v1.1 of an industrial board (an STM32H743 carrier), the buck converter's catch diode was changed from SS36 to **SS210** to **cut cost**. On paper it looked at least as good, so the part was simply swapped in the schematic.

![Libraries number diode pins differently (example)](/assets/img/fig/pcb-cheap-diode-en.svg)

## Caught at the final polarity check

After the schematic was done, every polarised part was checked one by one.

- Input electrolytic pin 1 (+) = +24 V
- 3.3 V tantalum pin 1 (+) = 3.3 V
- Catch diode pin 1 (cathode) = switch node

That's where it showed: **the two parts' symbols had their pins in opposite directions**. Built as drawn, the supply would have **shorted**.

## Why this happens

- Some libraries make pin 1 the anode, others the cathode.
- Sometimes the symbol is right but the **footprint's pin 1 is reversed**.

## Checklist

- [ ] Recheck polarised parts (diodes, electrolytic/tantalum caps, LEDs) **every time a part changes**
- [ ] Check **both symbol and footprint**
- [ ] Match the datasheet's **cathode band** to the footprint marking

The full polarity check for this board is in chapter 4 of the [ebook](https://kmong.com/gig/872054) (Korean).
