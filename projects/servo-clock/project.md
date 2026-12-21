---
title: ESP32 Servo Clock
year: 2026
summary: An analog-style clock built from two geared servos. It sets itself from an online time API and, at the press of a button, points its hands at the two teams in the next Premier League match.
tags: Embedded Systems, CAD, Mechanisms, Fabrication, Electronics
order: 4
link: https://github.com/judevam/ME35/tree/main/Clock
---

## Overview
Using two servo motors, each with a gear ratio of 1:2, we achieved full 360 degree capability. Like a standard clock, we used a minute and hour hand to point to their respective values. In addition to the time, we added a push button to change the clock’s mode, and tell the user what next Premier League match scheduled is by pointing to the two teams playing.

## Photos
![The finished clock, front view, with the 20 Premier League crests around the dial](image.jpg)

![The finished clock from the side](image-1.jpg)

![Inside the clock: the ESP32 and wiring behind the laser-cut face](image-2.jpg)

![The geared servo mechanism that drives the hands, before assembly](image-3.jpg)

## Video Demo
https://youtube.com/shorts/voiaKa_X-8w

## Approach
This specific clock design was not our first idea. When brainstorming interesting solutions for this open-ended prompt, we first decided to design and fabricate a linear clock. This clock would work with geared up servo motors moving a belt, which would move the minute and hour hand. Unfortunately, even after multiple iterations, the gearing for the belt drive proved to be complicated for the short deadline.

## Linear clock
![Linear clock idea: a box with a numbered slot for the hands to slide along (CAD)](image-4.png)

![Gear stage for driving the linear clock (CAD)](image-5.png)

![Linear clock rail and belt-drive carriage (CAD)](image-6.png)

The main issue the linear clock posed was the issue of length of the belt drive and torque. With a longer belt, the servo motors needed to produce more torque to actuate the movement. If we wanted to continue with the linear idea, we would have had to compress the number notches, leaving us with very little amount of error. Because of this, we decided to ditch the belts, and instead pivot to a geared servo that rotated a hand.

## Building the clock
The fabrication of the clock and its logic consisted of three major parts:

1. Minute/hour hand mechanism
2. ESP32 Logic + API
3. Fabrication of clock shell

## Hand Mechanism
The gear mechanism consists of four gears, two 24 tooth and two 48 tooth gears. To get the hour and minute hand in the same axis, the orange gear goes through the sleeve of the blue gear. We encountered multiple challenges such as gear backlash, hour and minute hands slipping, and clearance issues. It took many iterations of trying different tooth quantities and dimensioning.

![Cross-section of the hand mechanism: the hour and minute shafts share one axis](image-7.jpg)

![Side section of the gear stack, with the two servos mounted underneath](Screenshot_2026-09-23_213116.png)

![The geared servo mount with both hands (CAD)](image-8.png)

## Code
The logic behind the clock utilizes two API calls: TimeAPI.io and api.football-data.org. After the ESP32 connects to the Wi-Fi, it is able to sync the clock’s time. The clock will then do a calibration, the minute and hour hand will point to 12, 3, 6, 9, and then back to 12. This shows the user if the hands are calibrated correctly. After calibration, the hands will go to the current time. When the button is pressed, a button handler in the code will make the match requested flag turn to true. The clock is divided into 20 points for each team. When the match is requested, the two Premier League teams that have the next scheduled match are pointed to be the hour and minute hand. The football API call receives all of the next Premier League matches in the three weeks.

[View the full code on GitHub](https://github.com/judevam/ME35/tree/main/Clock)

## Clock Fabrication
We found a graphic of all 20 Premier League teams (2026/27 season) and converted the image into a .dxf file.  We lasercutted a simple box to hold all of our components.

![The 20 team crests laid out around the dial, converted to a DXF for the laser cutter](image-9.png)
![The laser-cut box and clock face layout in CAD](Screenshot_2026-09-22_192723.png)

## Wiring Diagram
![Wiring: ESP32 with a mode button, two servos and an LED with a 330 ohm resistor](circuit.png)

## Challenges and Outcome
After finalizing our idea of what kind of clock we were going to create, our biggest challenge we faced was with the gearing and calibration. The first set of gears we printed out did not have enough teeth, and caused a lot of backlash, disallowing the servos to smoothly move the hands. Because of this backlash, precise motions were impossible, and the reading on the clock would be inaccurate. Therefore, we printed a bigger motor mount to account for new gears that had much more teeth. This addition of teeth made the connection between the servo and hand very smooth. Calibrating the clock was another issue, however, as we had to pulse the servo motors manually to set where the hands pointed. This was necessary because of the added gears, the servos were no longer able to tell where they were. To calibrate the clock, we set 6 known positions with their corresponding nanosecond pulse. With this data, we could then interpolate and use to make very precise movements.
