---
title: Sensor values jump now and then — grounding and shields
short: Jumping values & shield
slug: shield-ground
cat: s
episode: 7
date: 2026-12-01
summary: When the sensor supply and the PLC are grounded at different points, the voltage difference between those grounds shows up as jumps in the reading. Bring grounds to one point and ground the shield at one end, usually the panel.
video: https://www.youtube.com/shorts/S2Hw-A2q9lk
links: [sensor-output, rs485-basics, do-sensor, night-noise]
---

## Symptom

A 4–20 mA reading is fine most of the time, then **suddenly jumps**.

![Two ground points: the voltage between them shows up as jumps](/assets/img/fig/shield-ground-en.svg)

## Cause — ground is not the same everywhere

- The sensor supply is grounded to **rod A**, the PLC to **rod B**.
- "Ground" is not one single potential. There's a **voltage difference** between the two points.
- That difference leaks into the signal, the 0 V reference wobbles, and the value jumps. This is a **ground loop**.

## Fix

1. Bring instrument and control grounds to **one common ground bar**.
2. Ground the shield at **one end only**, usually the panel. Grounding both ends lets current circulate in the shield.
3. Route signal cables **away from** VFD and motor power cables.

## Checks

- Compare the jump times with motor/VFD starts on a trend.
- **Follow each ground wire to where it really goes.** Drawings and reality often differ.
