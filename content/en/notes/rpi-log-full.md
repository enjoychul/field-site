---
title: Raspberry Pi logs fill up in a year — why deleting never works 100%
short: Raspberry Pi logs
slug: rpi-log-full
cat: g
episode: 21
date: 2026-12-08
video: https://www.youtube.com/shorts/rE6Oo-lVctc
summary: Everyone wants sensor values every second. They pile up in the database and in system logs, and after about a year the storage is full. I tried cleanup programs and system settings; none worked 100%. If data must be kept for long, store it somewhere else from the start.
links: [rpi-storage, rpi-vs-plc, modbus-40001]
---

## The short answer

**It runs fine at first. After about a year it is full.** Every cleanup method I tried fell short of 100%. If the data has to be kept for a long time, start by **planning to store it somewhere else**.

## Why it fills so fast — everyone wants 1 second

People receiving sensor data in the field do not like 10-second or 1-minute intervals. They all want values **every second**. That one setting changes the volume a lot.

| Interval | One sensor · per day | One sensor · per year |
|---|---|---|
| 1 s | 86,400 rows | 31,536,000 rows |
| 10 s | 8,640 rows | 3,153,600 rows |
| 1 min | 1,440 rows | 525,600 rows |

(Based on 86,400 seconds per day. Multiply by the number of sensors.)

![Rows per sensor per day, by logging interval](/assets/img/fig/rpi-log-full-en.svg)

## Two places fill up

1. **The database** — the sensor values themselves. Shorter interval, faster growth.
2. **System logs** — records the Pi (Linux) writes on its own: program messages, errors, logins. They grow separately from the sensor data.

Managing only one is not enough. Both share the same storage.

## A year is fine; after that is the problem

As episode 20 showed, the OS alone takes more than half the storage (3.5G of 6.9G on my CM4, 53%). The database and system logs share what is left. In my field experience it is **fine for about a year, then full**.

## I tried every way to delete

- Cleanup **programs**
- **System settings** to cut log volume

Result: **never 100%.** Fix one place and it piles up somewhere else; delete again and it fills again. Whack-a-mole. Clean the database and the system logs fill; trim the logs and something else takes the space.

## So — store it elsewhere from the start

For data you need to keep for a long time, do not build a setup that survives by deleting inside the Pi. **Give the data its own place from the start** — somewhere other than the Pi's built-in storage, like the SD card or external storage from episode 20. Let the Pi focus on receiving and passing values on, and let another place hold the years of records.

## Field case

| Item | Details |
|---|---|
| Device | Raspberry Pi CM4 gateway — receives sensor values and stores them in a database |
| Demand | Receivers dislike 10 s or 1 min intervals; everyone wants per-second data |
| Over time | Fine for about a year → after a year, storage full |
| Tried | Cleanup programs, system settings |
| Result | Never 100%. Fix one place and it piles up elsewhere |
| Conclusion | For long-term data, plan from the start to store it somewhere else |

## Commands to check

| Command | What it shows |
|---|---|
| `df -h` | Overall storage use |
| `du -sh /var/log` | Size of the system log folder |
| `journalctl --disk-usage` | Size of the system journal |
| `du -sh /path/to/db` | Size of the database — measure twice a day apart for daily growth |

## Checklist before you start

- [ ] Ask what interval the receiving side wants (usually 1 second)
- [ ] Sensors × interval → rows per day and per year
- [ ] Remember system logs grow separately from the database
- [ ] If you will keep more than a year, put the data outside the Pi's built-in storage from day one
- [ ] About a month after installing, re-check real growth with `df -h` and `du -sh`

## Next

The Pi's other weak spot: GPIO. A small shock on the line and the pins stop working — episode 23, [Raspberry Pi pins suddenly dead](/notes/rpi-gpio-weak/).
