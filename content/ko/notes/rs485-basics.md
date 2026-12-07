---
title: "RS-485 기초 — A, B 두 선이면 된다면서 GND 단자는 왜 있을까"
short: 485 기초
slug: rs485-basics
cat: m
episode: 1
date: 2026-11-30
summary: 485는 두 선의 차이로 신호를 보내 노이즈에 강하다. 그래도 장비마다 바닥 전압(GND)이 달라 칩 허용 범위를 넘으면 끊긴다. 현장에선 GND까지 같이 잇는다.
video: https://www.youtube.com/shorts/K4SypeHQ3M8
links: [ab-swap, termination, daisy-chain, baud-8n1, modbus-40001, rs232-422-485, night-noise]
---

## RS는 무슨 뜻?

RS는 Recommended Standard, **권장 규격**이라는 뜻이다. 232·422·485의 차이는 → [232·422·485 차이](/notes/rs232-422-485/)

![두 선이 반대로 움직이고, 받는 쪽은 차이만 본다](/assets/img/fig/rs485-basics.svg)

## 왜 노이즈에 강한가

485는 A와 B 두 선이 **항상 반대로** 움직인다. 받는 쪽은 둘의 **차이만** 본다. 잡음이 두 선에 똑같이 들어와도 빼 버리면 없어진다.

## 그런데 GND 단자는 왜 있나

현장에선 장비마다 바닥 전압(GND)이 다르다. 배선이 길거나, 전원이 다르거나, 인버터에서 새는 전기 때문이다.

- 신호의 **차이**는 멀쩡한데, 두 선 **전체**가 바닥 기준으로 붕 떠 버린다.
- 이게 트랜시버 칩이 견디는 범위(일반 칩은 대략 −7V~+12V)를 넘으면 통신이 **뚝** 끊긴다.

## 현장 원칙

- A, B **그리고 GND**까지 같이 잇는다. 두 선만 잇고 끝내지 않는다.
- 동력선과 같은 트레이에 깔면 노이즈를 탄다. → [밤에만 끊김](/notes/night-noise/)
- 실드는 보통 **판넬 쪽 한쪽만** 접지한다. → [센서값 튐·실드 접지](/notes/shield-ground/)
- 배선은 한 줄로 줄줄이 → [데이지체인](/notes/daisy-chain/), 양 끝엔 → [종단저항](/notes/termination/)
