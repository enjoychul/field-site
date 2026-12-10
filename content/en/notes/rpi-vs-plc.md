---
title: Why a Raspberry Pi instead of a PLC? — pros and cons from the field
short: Raspberry Pi vs PLC
slug: rpi-vs-plc
cat: g
episode: 19
date: 2026-12-08
video: https://www.youtube.com/shorts/oXPuH6uBdK8
summary: A PLC is tough, but adding Ethernet, screens or JSON costs money every time. A Raspberry Pi runs Linux, so it does all of that. Run it in the field long enough, though, and three problems show up — storage, logs and GPIO.
links: [rpi-storage, ground-separate, rs485-basics, modbus-40001, sensor-output]
---

## The short answer

**A PLC is tough; a Raspberry Pi can do everything.** In the field it is not either/or — you split the work by what each one is good at.

## PLC — great, but changes cost money

- A PLC is **tough.** It takes field signals (contacts, analog) and runs for years without dying.
- But today's sites want more:
  - pushing data up over **Ethernet**
  - **screens** to view from the office or a phone
  - sending signals as **JSON**, which AI tools and web servers like
- A PLC **can** do it: add a comm module, an HMI, a converter. The catch is that each one **costs money.**

## Raspberry Pi — it runs Linux, so it does it all

- A Raspberry Pi is a small computer with **Linux (Raspberry Pi OS)** on it.
- Ethernet, web pages, JSON, a database and Python programs all run on one board **with no extra hardware.**
- On site I have run a lot of **CM4 (Compute Module 4)** boards, which plug into a carrier board. It really is convenient.

![A PLC costs more with every add-on; a Pi does it on one board](/assets/img/fig/rpi-vs-plc-en.svg)

## The combination that works on site

The setup that causes the least trouble on site is **a PLC and a Raspberry Pi together.** Field signals such as contacts and analog go into the PLC or isolated inputs that were built for that job. The Pi reads those values over comms (Modbus and the like), stores them in a database, shows them on a web page and passes them on as JSON where needed. Split this way, the PLC rarely needs changing, and changing requirements (a new screen, a new transfer format) only mean editing the Pi's program. Software replaces buying one expensive module after another.

![A Raspberry Pi CM4 I used in the field, on its carrier board](/assets/img/rpi-cm4-board.jpg)

## Side by side

| Item | PLC | Raspberry Pi (CM4) |
|---|---|---|
| Taking field signals | Tough (I/O built for the field) | Weak → episodes 22–23 |
| Ethernet · screens · JSON | Add modules = money | Built in |
| Changing the program | Vendor tool, limited | Linux · Python, anything |
| Running for months | Strong | Storage and logs need care |

## Three problems after running it for a long time

1. **Storage** — installing the OS fills nearly half the storage. (episode 20)
2. **Logs** — logs keep piling up. Every cleanup method I tried still did not get it to 100%. (episode 21)
3. **GPIO** — the pins are weak. A little outside interference and they freeze or misbehave. (episodes 22–23)

The next notes go through them one by one.

## Terms in one line

- **CM4 (Compute Module 4)**: the core of a Raspberry Pi 4 as a small module that plugs into a carrier board, which makes it easy to build into field equipment.
- **Raspberry Pi OS**: Linux for the Pi. Python, web servers and databases install as usual.
- **JSON**: a text format that pairs names and values, like `{"temp": 23.5}`. Web and AI software read it most easily.
- **GPIO**: the board's general-purpose I/O pins. They work at 3.3 V, so never wire 24 V field signals straight to them.

## Field case

| Item | Detail |
|---|---|
| Board | Raspberry Pi CM4 (module on a carrier board) |
| Job | Read field sensors, store to a database, show graphs, pass values to other equipment over comms |
| Count | Many units across many sites |
| Good | Ethernet, screens and JSON on one board with no extra cost |
| To manage | Storage and logs, GPIO durability |

**Watch out**

- Be careful wiring a Raspberry Pi straight to field signals **in place of** a PLC. Take signals through a PLC or isolated inputs and keep the Pi on the **collect-and-send** side.
- If it will run for a long time, decide **how you will manage storage and logs** before you start.
- A regular board (4 or 5) and a CM4 are used differently. For site installs, plan the case, power and mounting too.

## How to choose

- [ ] Need to take contacts or analog signals **directly**? → PLC
- [ ] Need Ethernet, screens, JSON, a database? → Raspberry Pi
- [ ] Both? → PLC takes the signals, the Pi collects and sends — **use them together**
- [ ] Running for months or years? → plan storage and logs first
