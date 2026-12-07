---
title: Added one device and the whole bus died — termination and addresses
short: Termination
slug: termination
cat: m
episode: 5
date: 2026-12-01
summary: If only some devices fail, suspect a duplicate address. If the whole bus gets flaky, suspect a termination switch left on mid-bus. Terminate only the two ends. Check the resistor first, the address second.
video: https://www.youtube.com/shorts/osqp5Ib6WZU
links: [rs485-basics, daisy-chain, tool-485-check, termination-120]
---

## Symptom

You add one more device to the RS-485 bus and **everything** goes dead or flaky.

![Terminate only the two ends — measure A–B with power off](/assets/img/fig/termination-en.svg)

## Split the cause by symptom

| Symptom | Suspect | Why |
|---|---|---|
| **Only one address** fails | Duplicate address | Two devices answer at once and collide |
| **Whole bus** is flaky | Termination ON in a middle device | Extra load, weaker bias |

## Termination rule

- **120 Ω at the two ends only.**
- If the new device sits in the middle, turn its TERM switch (jumper) **off**.
- Three 120 Ω resistors in parallel make about 40 Ω. The signal weakens and the whole bus drops intermittently.

## Measure it (power off)

- Measure **A–B resistance** anywhere on the bus.
- Two ends terminated: 120 Ω ∥ 120 Ω ≈ **60 Ω**.
- Near 40 Ω means one too many; near 120 Ω means one is missing.

## Check order

**1. Termination → 2. Address.**
