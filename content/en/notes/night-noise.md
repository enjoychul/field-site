---
title: RS-485 drops only at night — motor and VFD noise
short: Drops at night
slug: night-noise
cat: m
episode: 4
date: 2026-12-01
summary: If RS-485 is fine by day and drops at night, suspect motors and VFDs run overnight on cheap night-rate power. Their noise enters comm cables laid in the same tray as power cables. Separate them, use shielded twisted pair, ground the shield at one end.
links: [shield-ground, rs485-basics, daisy-chain, tool-485-check]
video: https://www.youtube.com/shorts/lATzPbh_AAM
---

## Symptom

RS-485 works all day and drops **only at night**.

![Night-shift VFD noise rides into the comm cable](/assets/img/fig/night-noise-en.svg)

## The culprit — motors and VFDs that run at night

- Many plants run motors and VFDs **overnight** because night-rate power is cheaper.
- Their noise rides into **comm cables laid loosely in the same tray as power cables**.
- During the day that equipment is idle, so everything looks fine.

## Fix

1. **Separate** power and comm cables. Don't bundle them in one tray.
2. Use **shielded twisted pair**.
3. Ground the shield at **one end only**. Why → [Jumping values & shield](/notes/shield-ground/)

## Checks

- Log **when** it drops and compare with the run times of night-shift equipment.
- **Follow** the comm cable's real route — does it run next to VFD output cables?
- Condensation and moisture can also cause night-only faults; if noise fixes don't help, check the terminals.
