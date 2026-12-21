---
title: Load Lifting Robot
code: SPEC 02
year: 2025
summary: Electronics and Controls - Robot design to lift, move, and measure various payloads
tags: Raspberry Pi, Circuit Design, Robotics
aliases: project-three
order: 2
thumbnail: thumb1.jpg
---

## Overview

The goal of this project was to build a robot to pick up and move a payload. Ultimately, our robot would work with another group’s robot to each measure our respective payload’s weight and then balance the two payloads on a seesaw. The payloads could be one of three weights, and each group would pick up a randomly selected unknown payload.

The requirements of this project:
- the robot must be able to lift the heaviest payload (~1.1 kg)
- Use a load cell to measure the payload
- The robot must be controlled remotely (through wifi)

The rest was up to us. We were given DC motors, a raspberry pi, a kb2040, a load cell, and a steel bar (to act as the lifting arm). The first order of business was to construct a housing for our robot to attach our wheels, and brains of the machine. A more challenging task, however, was brainstorming an efficient method of lifting the payload using a low-torque, DC motor.

![](start.jpg)

![](firstTest.mov)

## Approach

The housing of the robot was made out of laser-cut acrylic and aluminum extrusions, to keep the robot as modular as possible during the prototyping process. We designed some 3D-printed housings for the DC motors and attached wooden wheels to the motor shafts. Using the Raspberry pi, I set up a website that connected to the RPi over wifi, allowing us to control the motor directions, and therefore the robot, with the WASD keys.

After going through many iterations and sketches of what our lifting mechanism should be, we opted for gearing our motor down to use a cam to lift our arm up. Because the DC motor had a high rpm, we needed to decrease the speed a lot, as a 1 kg payload would enact a large moment, and the robot would need a large amount of torque to counteract the weight.

I had laser cut and 3D printed spur gears before, but I wanted to use this project as a learning experience to try something new. After researching and going through class notes, I determined that a worm gear would most effectively and efficiently gear down our motor to our desired torque range. However, I knew that 3D printing an effective and consistent worm gear (and corresponding worm wheel) would be challenging.

It took a few iterations, but after finding the sweet spot of interaction between the worm gear and worm wheel, I had managed to get a good enough contact with the mechanism. After many tests using each weight, the mechanism finally worked consistently and felt robust. Using CAD, I could easily change the design to make every line up, and decrease any guesswork

Using an op amp circuit that we built, we could extract useful readings from the load cell. With the KB2040, we attributed certain voltage ranges to the weight class it corresponds to, then a respective LED would turn on. Yellow for the lightest payload, red for the middle, and green for the heaviest.

![](strain.jpg)
![](prototype.jpg)
![](assembly.png)
![](wheel.png)
![](worm.png)

![](gear.MP4)

## Outcome

Putting it all together required a bit of wire management, fine tuning, and troubleshooting. Eventually, the robot was very consistent and acting exactly as we wanted it to. All there was to do was to test!

Although our robot wasn’t the prettiest, it worked extremely well. I am proud of the mechanism of the lifting arm and how solid the robot felt while driving with the payload. However, there are always things to improve on. If I could spend more time on this project, or redo it entirely, I would try to make the robot more compact and durable. I would love to explore a more elegant mechanism to lift the payload with more ease, such as a compact pulley system. Also, I would experiment with the load cell placement, as it could be beneficial to move it closer to the main body of the robot.

![](thumb.jpg)
![](wiring.jpg)
![](thumb2.jpg)

![](worm.MP4)
https://youtu.be/rRcisWmbTk4
![](demo.MP4)
