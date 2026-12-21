---
title: The Chordian
code: SPEC 01
year: 2025
summary: Electronic Musical Instrument Design - An Electronic Accordion.
tags: Music, Sensors, Electronics, Manufacturing
aliases: project-one
order: 1
thumbnail: thumb.jpg
link: https://mma.pages.tufts.edu/emid/
---

## Overview

This project was completed over the fall semester of 2025, through the Electronic Musical Instrument Design course. After spending a few weeks learning about various sensors, software such as MAX MSP & Reason, MIDI, and synthesizers, small groups were formed, each tasked with creating an electronic musical instrument.

While the options of what kind of instrument were endless, it was advised to use an arduino to handle sensor reading, MAX to map different sensor values to different MIDI commands, and Reason to handle different synth presets and sounds. The project was split into two parts: the first month to make a prototype and present it to the class to show it’s potential and what could be done to improve it, and the second month to expand and improve on the first prototype (if our professor liked it enough).

![](woodRender.png)
![](testrig.jpg)
![](woodButton.jpg)
![](prototype.jpg)

## Approach

My group brainstormed and concluded it would be interesting to “extend” or “evolve” an already existing instrument by incorporating electronics to replace mechanisms or how the user would interact with the instrument. We also wanted the user to be able to perform the instrument by themselves, and be able to utilize chords and individual notes at the same time. We proposed the “Chordian”, an electronic accordion. After some early sketches and mock ups, we planned to create our prototype with two main bodies, one responsible for individual notes, and the other for chords. These two bodies would interact with each other through some sort of resistance like a spring to emulate the baffles of a real accordion.

One of the main features of the instrument is the “key box”, a housing that involves 8 metal keys, each with a linear soft potentiometer and a flex sensor. With 8 keys, the user could play every note of a scale, and depending on how hard the push, and where the push on the key, different timbre and expression could be achieved.


After a month of fabrication and testing, our prototype was ready to present to the class. It worked successfully, but still had many things we wanted to improve. Cleared by our professor, we were allowed to keep on working on it for the rest of the semester, another month to polish and present the final project.

![](arduino.jpg)
![](jude.jpg)
![](bix.jpg)

![](test.MOV)

## Outcome

After presenting our first prototype, we identified three big weaknesses to fix in our second month: a tangle of wires running from the instrument to external Arduinos on the desk, an imprecise IR-based bellows sensor, and a lack of physical resistance that made the bellows motion feel disconnected from the sound. We rebuilt the instrument around those problems.

We moved to a wireless architecture using ESP32 microcontrollers communicating over ESP-NOW, turning the instrument into a self-contained, battery-powered device that talks wirelessly to a desktop receiver instead of trailing cables. Partway through, we discovered that enabling WiFi on the ESP32 disables half of its analog-to-digital pins — since our 8 soft potentiometers and 8 force sensors needed all 16, we adapted by keeping one Arduino Mega on board to handle analog sensing and relay data to the ESP32 over I2C. We also swapped our original IR sensor for a Time-of-Flight sensor, giving us millimeter-accurate bellows tracking instead of multi-centimeter noise, and added springs between the two halves so pulling the bellows finally had resistance and felt like a real instrument.

The rebuilt Chordian worked: the force sensors gave clean, musically usable velocity readings (a big improvement over the noisy flex sensors in our first prototype), the soft potentiometers let players add expressive "vibrato" by sliding a finger along a key, and the bellows movement translated smoothly into MIDI expression control. We hit some late hurdles — a cracked solder joint took our TOF sensor down right before the demo, and a few button pins were mis-mapped — but both were fixable once diagnosed.

If we kept iterating, we'd add an analog multiplexer to achieve fully wireless communication between the two halves (removing the Mega entirely), move MIDI conversion onto the ESP32 itself so the Chordian could connect directly to any DAW over Bluetooth, and add silicone key covers to fix uneven sensing near the key edges. Overall, the project taught me a lot about designing around real hardware constraints — like the ESP32's ADC limitation — and iterating a mechanical-electrical system based on how it actually feels to play, not just how it measures on a bench.

![](render.jpg)
![](black.jpg)
![](max1.png)
![](max2.png)
![](softPot.jpg)
![](wire.jpg)
![](final.jpg)
![](thumb.jpg)
