---
title: Custom PCB Design
code: SPEC 05
year: 2025
summary: Electronics and Controls - Two custom PCBs designed in KiCad: a multi-voltage breadboard power supply and a high-current H-bridge motor driver.
tags: KiCad, PCB Design, Electronics
aliases: project-five
order: 5
thumbnail: hbridge.jpg
---

## BreadBoard Voltage Regulator

This project consisted of creating a custom PCB that would supply three different voltages to my breadboard: 12V, 5V, and 3.3V. By receiving a 12V supply through the barrel jack, the screw terminal would give out 12V, the left rails on the breadboard would supply 3.3V, and the right rails would supply 5V. I first created the circuit using components on my breadboard. After designing the schematic on KiCad, I created the PCB design and had it fabricated.

![](power.jpg)
![](powerSchem.png)
![](powerKi.png)

## H-Bridge Motor Controller

This PCB was designed to drive a DC motor in both directions, specifically for microcontrollers. It also accepts power from a 2.1 x 5.5 mm plug from a 12V wall adapter, has a power LED that lights up when motor power is available. Additionally, the motor current traces can handle 12V and 5 A continuously without melting. To first test the functionality of the circuit, I created my own H-Bridge circuit only using components and the breadboard. After testing this, I drew out the schematic in KiCad and then designed the PCB. To ensure safety, I made the traces thicker where 5 A could flow through. This amperage was based on the motor's stall current. Additionally, I designed for absolute efficiency and tried to save as much space as possible.

![](hbridge.jpg)
![](hbirdgeSchem.png)
![](hbridgeKi.png)
