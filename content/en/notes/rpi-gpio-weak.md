---
title: Raspberry Pi pins suddenly dead — pull-down by default, weak against shocks
short: GPIO goes dead
tab: "GPIO goes dead — pull-down by default, weak against shocks"
slug: rpi-gpio-weak
cat: g
episode: 23
date: 2026-12-12
video: https://www.youtube.com/shorts/eYypPijMqQg
summary: Check a Raspberry Pi pin and it is pulled down by default. On site a pull-up is usually better, but that isn't the end of it. A small shock on the signal and the input either misbehaves or stops responding. So never wire field cables straight to the pins.
links: [rpi-vs-plc, rpi-log-full, rpi-storage]
---

## Bottom line

**A small shock and a Raspberry Pi pin goes dead.** Switching the default pull-down to a pull-up is only the start. Wire field cables straight to the pins and inputs misbehave or stop responding.

## Check the pin state first — pull-down by default

I checked four pins I wanted as inputs on a Raspberry Pi 4 (GPIO 12, 16, 20, 21).

```
$ raspi-gpio get 12,16,20,21
GPIO 12: level=0 fsel=0 func=INPUT pull=DOWN
GPIO 16: level=0 fsel=0 func=INPUT pull=DOWN
GPIO 20: level=0 fsel=0 func=INPUT pull=DOWN
GPIO 21: level=0 fsel=0 func=INPUT pull=DOWN
```

| Field | Meaning |
|---|---|
| `level=0` | Value read right now (0 or 1) |
| `func=INPUT` | Used as an input |
| `pull=DOWN` | Pulled toward 0 internally = **pull-down** |

All four are **pulled down**. With nothing connected they read 0.
(On a Raspberry Pi 5, use `pinctrl get` instead of `raspi-gpio`.)

## On site, use a pull-up

For field inputs a **pull-up** is usually the better choice.

| | Nothing connected | To read 1 / to read 0 |
|---|---|---|
| Pull-down (default) | 0 | **Must touch 3.3 V to read 1** |
| Pull-up (field) | 1 | **Reads 0 when tied to ground (GND)** |

![Pull-up: the contact pulls the pin to ground and it reads 0 — until a shock hits](/assets/img/fig/rpi-gpio-weak-en.svg)

With a pull-up, one side of the contact only needs to go to **ground**. Ground pulls the pin down to 0. No need to run 3.3 V out to the field. The catch: "pressed = 0", so invert it in software.

How to switch (GPIO 21 as the example):

| Method | Command / setting | Note |
|---|---|---|
| Right now | `raspi-gpio set 21 ip pu` | Reverts on reboot |
| Every boot | `gpio=21=ip,pu` in config.txt | `/boot/firmware/config.txt` (older OS: `/boot/config.txt`) |
| Python | `Button(21)` (gpiozero) | Pull-up by default; tied to GND = pressed |

No need to go deep into how pull-ups and pull-downs work. That's for another time.

## The real problem comes next — weak against shocks

Is switching to a pull-up enough? No. The real problem is what comes next. **A small shock on the signal** and:

- **It misbehaves** — reads 1 when nothing is pressed; 0 and 1 flip on their own.
- **It stops responding** — pressed, still 0.

The pin's internal pull resistors are weak, in the tens of kΩ. A longer cable, or one running past motor or inverter wiring, and noise easily overpowers them. And the pins only take **3.3 V**. They are not a place for the 24 V common on site.

## So — never wire straight to the pins

Do **not** connect field cables straight to Raspberry Pi pins. How to take the signal instead — episode 24.

## Field case

| Item | Details |
|---|---|
| Device | Raspberry Pi 4 — GPIO 12, 16, 20, 21 as inputs |
| Check | `raspi-gpio get 12,16,20,21` → all four INPUT, pull=DOWN, level=0 |
| How it's used on site | Pull-up — reads 0 when tied to ground |
| Problem | A small shock on the signal: misbehaves, or stops responding |
| Conclusion | Never connect field cables straight to the pins |

## Commands

| Command | Shows |
|---|---|
| `raspi-gpio get` | Value, direction and pull state of every pin |
| `raspi-gpio get 21` | One pin only |
| `pinout` | Pin map (GPIO number ↔ physical pin, GND and 3V3 positions) |
| `pinctrl get 21` | Same check on a Raspberry Pi 5 |

## Checklist before you start

- [ ] Check the default state of the pins with `raspi-gpio get` (pull-down by default)
- [ ] Field inputs: pull-up, contact to GND, read "pressed = 0"
- [ ] Put it in config.txt so it survives a reboot
- [ ] Pins take 3.3 V only — never feed field voltages such as 24 V directly
- [ ] Never wire field cables straight to the pins (how to take them: episode 24)

## Next

"Can't I just plug in two wires?!" — episode 24.
