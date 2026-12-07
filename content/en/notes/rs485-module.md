---
title: Two kinds of cheap RS-485 modules — which one? 4-pin auto vs DE/RE
short: Choosing a 485 module
slug: rs485-module
cat: m
episode: 9
date: 2026-12-03
summary: If the logic side has 4 pins (VCC, TXD, RXD, GND) it switches direction by itself — just wire TX and RX. If DE and RE are exposed (MAX485 etc.), tie them to one MCU pin and switch transmit/receive in code. Leave that pin floating and it hogs the bus.
links: [ab-swap, rs232-422-485, rs485-basics, tool-485-check]
video: https://www.youtube.com/shorts/nLYPNfKLDJ4
---

## Tell them apart by the pins

| Logic-side pins | Type | What you do |
|---|---|---|
| **VCC · TXD · RXD · GND** (4 pins) | auto-direction | wire TX and RX, done; the module switches direction itself |
| **DI · RO · DE · RE** (MAX485 etc.) | manual direction | turn transmit on before sending and off after — **in code** |

E stands for Enable: DE = driver enable, RE = receiver enable.

![DE/RE module: High only while sending, Low after the last byte](/assets/img/fig/rs485-module-en.svg)

## Using a DE/RE module

1. **Tie DE and RE together** to one MCU pin.
2. That pin is **High = transmit, Low = receive**.
3. Set it High just before sending; set it Low only **after the last byte has fully left**.

## The trap — a floating pin

If the DE/RE pin is **left floating**, the driver can stick in transmit and **hog the whole bus** — every other device stops talking. A **pull-down** keeps it in receive by default.

## On STM32

The USART's **hardware RS-485 DE** (HAL_RS485Ex_Init) handles DE timing for you and avoids cutting off the last byte.

## Before you buy

- Slow, short, quick tests → auto-direction
- Precise timing or STM32 hardware DE → DE/RE exposed
- Cheap modules vary a lot. Buy a few and test each.
