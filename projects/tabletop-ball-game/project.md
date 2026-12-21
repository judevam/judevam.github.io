---
title: Two-Player Motorized Tabletop Ball Game
code: SPEC 03
year: 2025
summary: Electronics and Controls - Building a game from scratch using microcontrollers and motors
tags: Design, Electronics, Controls, Sensors
aliases: project-two
order: 3
thumbnail: front.jpg
---

## Overview

Build an electromechanical game controlled by a KB2040 microcontroller that uses H-bridges to drive motors
- Implements user input (button, knob,sensor, etc.) that talks to the KB2040 microcontroller
- It has at least one part that moves, driven by one of the motors in your kit.

Because of the open ended prompt, I came up with a few of my own goals for this project to narrow down what I wanted to make:
- Create a two player game
- Use a sensor in a creative way
- Make it look nice!

When I was younger, I used to have an air hockey table. I spent countless hours playing against others. Recalling that memory, I let it inspire my project, creating a unique game that combines air hockey, foosball, and pinball!

For my game, I brainstormed some non-negotiable features. I first wanted to use pinball-style flippers to hit the ball, with two buttons on each side to determine the direction. I also wanted to use an ultrasonic sensor to track when someone scores. Lastly, I wanted to count the score of the game and represent it using LEDs.

Here are a few sketches of the brainstorming process (Note: I initially wanted to use three motors, but I deemed it too ambitious once I began designing)

![](sketch.jpg)
![](onshapeTable.png)

## Approach

I started designing my game in Onshape and at the same time, started thinking about how to track if a ball crosses one of the player's goals.

Instead of a hockey puck, I decided to use a marble, as it could be easily struck by my pinball flipper design. However, the ultrasonic sensors I chose to use can not receive reliable signals from smaller, spherical objects. Therefore, I needed to come up with a way to turn the marble's momentum into some sort of motion.

Through some sketching and testing, I came up with a solution: a "hinge" will flips up in front of the sensor. I designed the hinge to have a small slope, allowing the marble to move to the furthest point of the hinge. When the marble falls through, the hinge will return back to its original position, as the high sloped side is heavier.

After laser cutting all of the parts of the table and 3D printing the hinge, it was time to tackle the electronics.

I used the KB2040 microcontroller to handle all of the logic of the game:
- Each button corresponds to a direction and a motor
- One of the LEDs receive power when a goal is scored (and all LEDs light up when a player reaches three goals before their opponent)
- I set threshold values for the ultrasonic sensors to determine when the hinge is moved.

I also used my custom H-Bridge PCB that I designed in KiCad and soldered myself to drive one of the motors (I used a L298N driver for the other motor)

![](laser1.png)
![](laser2.png)
![](backwire.jpg)
![](front.jpg)
![](hbridge.jpg)
![](top.jpg)

## Outcome

After all of the wiring and coding was completed, it was time to play! The main issue was that the marble could get stuck in the playing area, outside of the range of a player's flipper. However, I couldn't be happier as all of the LEDs worked and people had fun playing my game.

If I had more time with this project, I would change a couple things:
- Add third motor in the middle of the playing area with some sort of agitator/flipper that is not controlled by any player - add randomness into the game
- Curve the corners of the playing area to prevent the marble from getting stuck

![](demo.jpg)

## More

![](Win.mp4)
![](Hinge.mp4)
