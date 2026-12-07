---
title: Separate runs to every device don't work — daisy chain vs star
short: Daisy chain
slug: daisy-chain
cat: m
episode: 11
date: 2026-12-02
summary: RS-485 is not Ethernet. Don't run a separate cable from the panel to every device (star). Run one line terminal to terminal, like a clothesline. Keep stubs short and terminate both ends.
video: https://www.youtube.com/shorts/_1e4aiiN3dA
links: [rs485-basics, termination]
---

## Symptom

You ran a **separate** cable from the panel to every device (a star) and communication fails or is unstable.

![RS-485 is one line, not a star](/assets/img/fig/daisy-chain-en.svg)

## RS-485 is a clothesline

| Topology | Shape | On RS-485 |
|---|---|---|
| Star | separate runs from a centre | ✗ |
| **Daisy chain** | device → device → device | ✓ |

Ethernet is wired as a star around a switch. RS-485 is a **single-line bus**: the signal travels to the end of the line and stops there.

## Why a star fails

- Every branch **reflects** the signal back.
- There are **many ends**, so there's no right place for termination.

## Wiring rules

1. Go **through** each device, terminal to terminal, in one line.
2. Keep each stub from the trunk to a device **as short as possible**.
3. Terminate **the first and last** device only. → [Termination](/notes/termination/)
