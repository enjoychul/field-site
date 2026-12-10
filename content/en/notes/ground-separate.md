---
title: Comms drop and readings drift — separate motor ground from board ground
short: Power vs signal ground
slug: ground-separate
cat: s
episode: 18
date: 2026-12-08
video: https://www.youtube.com/shorts/CjyOzkSnO5I
summary: When a control board's ground shares a bar with pump and motor grounds, motor noise rides the ground wire into the board every time the motor runs — comms drop and sensor readings drift. Keep power grounds and signal grounds apart.
links: [shield-ground, night-noise, sensor-output, rs485-basics]
---

## Symptoms

- On the remote screen (office PC, phone) the link **keeps dropping** and reconnecting.
- Even when connected, **sensor readings come in wrong.**
- The program and settings look **fine** no matter how long you stare at them.

If it runs fine while you are on site and acts up once you leave, it is usually not about you being there but about **how the equipment runs** at those hours. Look at it alongside the pump and motor run times.

Before digging further into code, find out **where each ground wire actually lands.**

![Keep power grounds and signal grounds apart](/assets/img/fig/ground-separate-en.svg)

## Cause — the heavy lifters and the signal side share one ground

- Pumps and motors draw large currents and make **noise** when they run. Part of it goes down the ground wire.
- If the control board's ground (its 0 V reference) sits on the **same ground bar**, that noise rides the ground wire **into the board.**
- The board reads signals and talks relative to 0 V. Shake the reference and you get **comm errors** and **drifting analog readings.**
- It often shows up only while the motor runs, or only after you have left the site, which makes it hard to catch.

## Why separating helps

A ground wire is still a wire. It has length and resistance, so a large or fast-changing current through it leaves a voltage difference between its two ends. When noise current from the motor runs through a ground wire the board also uses, the board sees its own 0 V moving. Comms rely on signals crossing the 0/1 threshold, so a shaking reference corrupts characters; analog inputs measure against that reference, so the reading shifts by the same amount. Give the motor current its own path and the board's 0 V goes quiet.

## Fix

1. Trace the board (signal) ground to its end and check whether it is **tied together with the pump/motor (power) ground.**
2. If it is, **separate** them: power on its own, signal on its own.
3. Bring the signal-side grounds back to **one point.** Grounding them all over the place creates a ground loop instead → [Sensor values jump now and then](/notes/shield-ground/)
4. Run power cables away from signal and comm cables → [Drops only at night](/notes/night-noise/)

## Narrowing it down (in order)

1. **When** does it drop? Lay out the trend or comm log and mark each dropout. If they line up with pump or motor run times, suspect noise first.
2. **Where** does it get in? Trace the board supply 0 V, the sensor common and the comm-cable GND by hand inside the panel and see which terminal and bar each lands on. Trust the actual wiring over the drawing.
3. **What** shares it? If pump or motor frames, inverters or heaters share the same bar, that is the noise path.
4. Change **one thing at a time.** Change everything at once and you never learn what fixed it. Lift one wire, run the motor, read the log again.
5. After the fix, **keep logging** for a day or two to make sure it does not drop again at the same times.

## Field case

| Item | Detail |
|---|---|
| System | Remote monitoring of a chemical dosing unit at a paper mill (OpenPLC control board + EasyView HMI, viewed from an office PC and a phone) |
| Location | Site in Daegu, viewer in Daejeon |
| Symptom | As soon as I was back in Daejeon, comms dropped and sensor values drifted. Nothing wrong in the program |
| Cause | The board ground was tied to the pump/motor ground → every time the motor ran, noise came into the board through the ground wire |
| Fix | Separated the board ground from the pump/motor ground completely |
| Result | Comms and readings were fine from then on |

**Watch out**

- Ground is not "all the same earth". What matters is what shares **the same wire or bar.**
- Separating is about **keeping noise out**, not removing grounding. Keep the protective enclosure earth (PE) as the code requires.
- Motors on inverters make even more noise. Keep their power and ground wiring well away from signal cables.
- Check a **trend log first** to see whether the dropouts line up with motor run times.

## Checklist

- [ ] Traced the board 0 V / signal ground wire **to its end**
- [ ] It is not on the **same bar** as pump, motor or inverter grounds
- [ ] Signal-side grounds brought to **one point**
- [ ] Power and comm cables not sharing **the same duct**
- [ ] Dropouts and jumps line up with **motor run times**?
