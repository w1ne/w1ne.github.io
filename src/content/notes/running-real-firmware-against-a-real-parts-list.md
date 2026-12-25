---
title: Running real firmware against a real parts list
description: >-
  Why I stopped drawing circuits and started simulating the exact part, pinout
  and I2C address the firmware will meet on the board.
date: '2026-12-25'
tags:
  - firmware
  - simulation
  - labwired
  - embedded
featured: false
draft: true
---
Most firmware bugs I have shipped were not logic bugs. They were wiring facts: a sensor strapped to `0x77` while the code talked to `0x76`, a pull-up missing, a pin that was an output on the schematic and an input in the driver.

That is the reason I keep building [LabWired](https://labwired.com/). The idea is simple: run the unmodified firmware against a model of the board, not only the chip, and make the model come from the datasheet.

## Start from the part, not the drawing

Every part in the [parts library](https://labwired.com/parts/) has its own page with the pinout, supply range, bus address and a link to the datasheet. Take the [BME280](https://labwired.com/parts/bme280.html): I2C at default address `0x76`, 1.71–3.6 V supply, six pins. The page also says whether LabWired simulates it and how that model was validated, so you know what you are trusting.

## Analog and firmware in the same run

The [circuit simulator](https://labwired.com/circuit-simulator/) page walks through an Arduino Nano driving one pin and measuring another through a 1 MΩ resistor. The capacitances are inputs to the model, not a measurement of a real touch sensor, and the page says so. What I like about it is that the firmware, the netlist and the oscilloscope are all in one place and you can check each of them.

## Open a finished project

If you would rather read than build, the [project library](https://app.labwired.com/library) has finished boards you can open and run. Two I would start with: an [ESP32 board with an INA219 current sensor](https://app.labwired.com/p/andrii/3d869e6e9d5bd06e031f9c8699b9e742/edit?run=1) with a routed two-layer PCB, and a [bare-metal synthesizer on an STM32F411](https://app.labwired.com/p/andrii/7b09c1734f84013f78512cd7e3536b97/edit?run=1).

## From an AI agent

The same engine is exposed over MCP, so a coding agent can build a board, compile firmware, simulate it and read the result back. Setup is on the [MCP page](https://labwired.com/mcp). The core simulator is open source at [w1ne/labwired-core](https://github.com/w1ne/labwired-core).

A simulation is not a bench test. It catches the wiring facts above before the board exists; it does not replace the first power-up.
