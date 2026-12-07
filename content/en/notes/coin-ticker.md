---
title: A crypto price ticker from a NodeMCU found in a drawer
short: NodeMCU price ticker
slug: coin-ticker
cat: w
episode: 12
date: 2026-12-04
summary: A NodeMCU (ESP8266) that was lying around plus a 2-inch colour LCD, fetching prices over Wi-Fi and showing price, change and 5-minute candles. The buzzer alarm was left out this time.
links: [rs485-module]
video: https://www.youtube.com/shorts/kWV-zUOqzqA
---

## What it is

A **NodeMCU (ESP8266)** from the office drawer plus a **2-inch SPI colour LCD**. It fetches exchange prices over Wi-Fi and draws them on screen.

| Shows | |
|---|---|
| Price | live |
| Change | % |
| Chart | 5-minute candles |

## Parts

- NodeMCU (ESP8266)
- 2-inch SPI colour LCD
- a few jumper wires

## Flow

1. Join Wi-Fi
2. Request prices from the exchange
3. Draw price, change and candles on the LCD
4. Repeat on a timer

## Next

- No buzzer alarm this time — it needs more wiring.
- A build guide will follow on the blog.

※ Not investment advice. A learning build with a spare board.
