---
title: Raspberry Pi storage is half gone after the OS — do this math before logging
short: Raspberry Pi storage
slug: rpi-storage
cat: g
episode: 20
date: 2026-12-08
video: https://www.youtube.com/shorts/7C7F_otObj4
summary: Installing Raspberry Pi OS alone filled more than half of my CM4 storage. Add programs, Python and a database and almost nothing is left. If sensor data must pile up for years, calculate storage first and keep logs on separate storage.
links: [rpi-log-full, rpi-vs-plc, modbus-40001, rs485-basics]
---

## The short answer

**The OS alone takes half.** If the device will store sensor logs for one, two, three years, calculate storage before you start. Skip that and it will fall over.

## What my board actually showed

These values come from a CM4 I used in the field.

![df -h, lsblk and free -h on the CM4](/assets/img/rpi-cm4-storage.jpg)

| Item | Value | Meaning |
|---|---|---|
| `/dev/root` size | 6.9G | The whole partition holding the OS |
| Used | 3.5G | With Raspberry Pi OS installed |
| Available | 3.2G | Room left for programs and logs |
| Use% | **53%** | More than half gone with just the OS |
| `mmcblk0` | 7.3G | The on-board storage (eMMC) |
| Memory (RAM) | 909Mi | Not the same as storage — see below |

![Half gone after the OS — logs need years of room](/assets/img/fig/rpi-storage-en.svg)

## Install a few things and nothing is left

The Pi is convenient because it runs Linux. So you add programs, Python, a database. They all take their share of the 3.2G first. After a few installs there is hardly any room left for logs.

That is why you often end up **adding an SD card or external storage**.

## Sensor logs pile up for years

Sensor data is not something you look at for a month and throw away. You keep one, two, three years of it to compare and trace faults. The question is whether the free space can last that long. With the Pi's built-in storage alone, the odds are **badly against you**.

## Do this math first

```
Days it lasts = free space ÷ log per day
```

Measure the daily log size instead of guessing.

1. Start the program and check the log (DB) folder size → `du -sh /path/to/folder`
2. Run the same command a day later
3. The difference is your **log per day**
4. Divide the Avail value from `df -h` by it

If the result is shorter than the period you need (e.g. 3 years ≈ 1,095 days), add separate storage from day one and send the logs there.

## Field case

| Item | Details |
|---|---|
| Device | Raspberry Pi CM4 on a carrier board — several in the field as gateways that collect, store and send sensor data |
| State | Raspberry Pi OS only: 3.5G of 6.9G used (53%) |
| Symptom | After programs, Python and a database, almost no room left for logs |
| Fix | Added an SD card or external storage and wrote logs there |
| Still open | I tried every log-cleanup program; none worked 100% → episode 21 |

## Checklist before you start

- [ ] Run `df -h` right after installing the OS and note the Avail value
- [ ] Run `df -h` again after installing programs, Python and the DB — that is the real free space
- [ ] Measure the daily log size with `du -sh` twice, one day apart
- [ ] Days it lasts = free space ÷ log per day → compare with the years you need
- [ ] If it falls short, attach an SD card or external storage from day one and point logs there
- [ ] Check with `lsblk` that the added storage shows up

## Three commands to check

| Command | What it shows |
|---|---|
| `df -h` | Size, used, free and use% per partition |
| `lsblk` | Attached storage and partitions (eMMC, SD card, USB) |
| `free -h` | Memory (RAM) — not storage |

## Easy to mix up: memory vs storage

People in the field often call both "memory". **Storage** (eMMC, SD card) keeps data after power-off — it is where logs live. **Memory (RAM)** is only used while programs run. The "half" in this note is storage.

## Next

Even with logs moved elsewhere, records keep growing. Why a device that ran fine stops a few months later — episode 21.
