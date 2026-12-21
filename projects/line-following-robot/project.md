---
title: Line Following Robot
year: 2026
summary: An autonomous robot that follows a black line with two color sensors and PD control, plays a different song for each colored marker it passes, and reports each color to a second ESP32 over ESP-NOW.
tags: Robotics, Controls, Embedded Systems, Sensors, CAD
order: 3
link: https://github.com/judevam/ME35/tree/main/ESPNOW
---

## Overview
My partner and I built an autonomous robot that can follow a black line on a white surface.

We used two color sensors to keep track of the black line made with an electrical tape.

Along the path there are red, green and blue pieces of tape. The robot detects the colors and plays a unique song for each color. The autonomous bot also sends a signal to the station module (another ESP32) every time it detects the color before it performs the maneuver. The station module will acknowledge the data reception from the autonomous bot by lighting up its Neopixel LEDs to the corresponding color.

## Demo Videos

**Easier line**

https://youtu.be/sLu1Cv9yuGg

**Hard line**

https://youtu.be/pb-pE93nbTc

## Pictures
![Side view](1e12d565-7bb4-408e-aa73-c52d70674ed0.jpg)

![Bottom view with color sensors](723a4b64-fcfc-4307-b861-c05543cc95ab.jpg)

![Front view](970434e5-b0a7-40e8-b2e7-7b5f1cee7fd9.jpg)

## Approach
My partner and I first discussed the layout of our robot, most importantly where we wanted the color sensors to be. We decided, the more color sensors, the more information the robot could be given, and therefore we would have a more robust line-follower. By spacing the color sensors apart, side-by-side, we could have one sensor on the edge of the tape, and one sensor detecting any tight corners. Additionally, with two sensors, we could tell the robot which side of the tape it was on, which later became very useful when programming. For mobility, we used two dc motors and a height adjustable bottlecap to act as a slider, allowing stability and rotation. We also wanted the robot to house the ESP32 and the external battery pack to power the dc motors.

## CAD Files

The STL file for the chassis is in the [GitHub repo](https://github.com/judevam/ME35/tree/main/ESPNOW).

## Code
To create the line-following architecture, we decided to use the PID control framework. I personally worked on this part of the project, first unit testing the motors and color sensors. I built off the KNN code as my DJude project to calibrate the color sensors. We took samples of the brightness of the white paper and the black tape and also calibrated the red, blue, and green tapes. This was saved in a .json file so we didn’t have to calibrate every time we wanted to run the code.

To get the robot to actually follow the line, I wrote a P controller. The error in the robot is how far the color sensor is away from the edge of the tape. If the left sensor dips onto the tape, that’s a corner, and it adds a strong turn-left error. The *correction* value is then calculated:

`correction = Kp * error`

The correction is then applied to the speed of each motor:

```
left_speed  = forward - correction
right_speed = forward + correction
LeftMotor.drive(left_speed, 0)
RightMotor.drive(right_speed, 1)
```

With a greater error, the speed changes more drastically, resulting in sharper turns. Just using a Kp term allowed us to get a working line-follower, but it wasn’t the most consistent because it would wobble and oscillate back and forth too much.

By adding a derivative term — Kd, I sought to dampen the oscillatory behavior and move the robot in a more controlled manner.

`derivative = error - last_error`

If the error is getting bigger, D adds to the correction in the same direction. If it's shrinking fast, D pulls against P, which eases off the turn so the robot doesn't overshoot and wobble.

```
correction = (Kp * error) + d_term
```

This PD controller turned out to be pretty effective, but there were still issues with consistency and cornering. Even after hours of tuning to get “good” Kp and Kd gains, the robot was still not performing the way I wanted it to. To give it more context of the line it needed more direction of what to do.

Because the color sensors were set up in a way that the right color sensor was on the *left* side edge of the tape and the left color sensor was over the paper, it made tight left turns extremely hard for the robot to deal with. The tape would pass underneath the left color sensor, and the right color sensor would read “high” from the white paper. The fix was to watch the left sensor too. It normally reads about 1.1 on white. If it dips below `LEFT_WHITE - LEFT_MARGIN` (about 1.0), the tape is under it. Then the code computes how far it dipped (`left_dark`) and uses `error = CORNER_GAIN * left_dark + ...`, which is positive and forces a **left** turn. A second case covers when both sensors see white but the tape was last on the left: it turns left by `abs(edge_error)`.

Another major logic addition was what happens when the robot loses the line entirely. The main thinking behind this is *what side of the tape was the robot last on?* By keeping track of this, I could set the robot to turn the correct direction back towards the line. Every step, if the left sensor sees tape it sets `tape_side = "left"`, and if the right sensor sees tape it sets `"right"`. To be “lost”, both sensors must read white for 5 steps in a row (250 ms). When it becomes lost, the robot pivots in place: one wheel drives at `LOST_SPEED`, the other stops, turning toward the side where the tape was last seen. When the tape comes back, the normal steering takes over. If it's still lost after 10 seconds, it stops.

After adding these logic additions to the PD controller, the line follower worked reliably! However, the robot still needed a few more functionalities to be built into the code.

When a color was detected, the robot had to perform some type of maneuver of recognition. I wrote a few melodies to different songs and assigned them a color. When the robot detected a color, it would use the buzzer on the board to play a fun little song. The biggest challenge was getting the song to play and not interrupt the movement of the robot.

Lastly, we used ESPNOW protocol (send and receive) to send what color was detected. A small payload was sent with an RGB value to set the listening ESP32’s LED lights the same color.

[View the full code on GitHub](https://github.com/judevam/ME35/tree/main/ESPNOW) (the line follower and the ESP-NOW receiver).

## Outcome and Challenges
Overall, I am incredibly proud in how the robot came out and how it performed. During the in class demo, we had a tournament of who’s robot could finish the course the fastest.

We secured the victory.

The project did not come without challenges and failures however. The biggest challenges I ran into were all code-based. I initially had many of the inputs/outputs flipped, and it took a long time for the robot to move in somewhat the right direction.

Apart from the challenges of getting the robot to complete tight corners, when color detection was integrated, it completely broke the code. I had to work around another sensor update in the loop. Constantly using the sensors to detect brightness and color at the same time destroyed the reaction time of the robot.

Lastly, color detection was inconsistent across many teams. Our robot initially detected green pretty much everywhere. It took a lot of different calibration samples and different methods (like moving the sensor while taking samples) to get somewhat reliable detection.
