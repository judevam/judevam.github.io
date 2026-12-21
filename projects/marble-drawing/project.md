---
title: Marble Drawing Robots
year: 2026
summary: Two robots work together to recreate a 3x3 color-grid image with marbles: a remote-controlled robot collects and loads the marbles, and a camera-guided autonomous robot delivers and arranges them.
tags: Robotics, Computer Vision, Embedded Systems, CAD, Controls
order: 2
link: https://github.com/judevam/FinalRobotME35/tree/main
thumbnail: image-1.jpg
glance: What: Two cooperating robots that recreate a 3x3 color-grid image with marbles | How: An RC bot loads marbles into an autonomous bot, which a ceiling camera guides to each drop zone | My role: AutoBot software: overhead-camera localization, navigation controller, mission state machine and ESP32 firmware | Result: Both robots worked and passed marbles between them; the AutoBot completed full runs in testing and finished the live drawing after a tape jam and a loose wheel | Team: Group of six | Tech: Python, OpenCV and ArUco tags, ESP32, PD control, MQTT, Onshape
---

## Overview
Our team built two robots that worked together to recreate a 3×3 color-grid image using marbles. A remote-controlled robot collected marbles and dispensed them to an autonomous robot. The autonomous robot then delivered marbles to target zones and arranged the rest to reproduce the image.

**Team:** a group of six. Two teammates built the RC bot, two built the AutoBot's hardware, and I wrote the AutoBot's software together with one other teammate (more on my part under Individual Reflection).

![The arena: three drop zones (A, B, C), the loading dock, the RC bot dock and the drawing corner](image.png)

## Demo Videos

**AutoBot full run**

https://youtu.be/mHz3Gsk9PLo

**AutoBot drop testing**

https://youtu.be/F-2FKb1nBh0

**RC bot: picking up marbles and dispensing into the AutoBot**

https://youtu.be/PTjCdyM_aFQ

## Pictures

![The two robots: the AutoBot with its marble bins (left) and the yellow RC bot (right)](image-1.jpg)
![The AutoBot, with its ArUco tag on top for the overhead camera, next to the RC bot](image-2.jpg)
![AutoBot CAD model](image-3.png)
![RC bot iteration 1 (blue ramp) and iteration 2 (yellow dumper design)](image-4.jpg)
![Overhead camera photo of the finished drawing after the in-class demo on Dec 14](227ba2e9-d641-40cf-92dc-2373e245e923.jpg)
![Overhead camera photo after a completely successful run](drawing.jpg)
![Zoomed-in view of the drawn grid](drawing.jpg.png)
![The goal image for the successful run above](Screenshot_2026-12-16_at_1.42.26_PM.png)

## Remote-Controlled Car (RCBot)
When thinking about our initial design for the RCBot, the team came up with a design that worked similarly to a ski lift, where the robot would maneuver around the marbles in order to get them between a “pusher” and the ramp leading up to the funnel.  There were several issues with this design.  First off, the goal of the RCBot was to get the balls up high enough to be dispensed from a height of at least 6”.  To get to that height, the bot was required to get the balls around 9” off of the ground in order to leave room for the funnel and the marble run off of the back.  To get the balls up there using the ramp design, we figured that the maximum angle that the ramp could be was around 40*.  With that height and that angle, the overall length of the bot including the funnel and the marble run was well over the 1’ limit that the 3D printers could handle.  This presented a major issue where we had to slice up the CAD design in order to print it in parts, causing the main slider mechanism to be weak and the pusher, which was a small tube that would be pulled up using a DC motor and would follow the tracks on the side wall, would pop out and not run across the ramp smoothly.

Another major challenge with the first ramp design of the RCbot stemmed from the track needing to be cut in half to be printed.  When this happened, we tried to reinforce the design using a piece of sheet metal.  Although this did really help with the rigidity, it also caused the initial idea that the weight of the pusher would naturally reset it at the bottom of the ramp to not work.  That meant that we would have only been able to make one attempt at collecting the marbles into the funnel.  This required a redesign.

To begin with our redesign, we had a few goals in mind.  First off, we wanted to keep it as simple as possible.  Also, we wanted to make it much more efficient and the process more repeatable. This lead us to a design which would collect the balls in a front gate, then lift the balls like a dump truck and dispense them into the marble-run.  Once there, we had another servo that was used to ensure the balls could be dispensed one-at-a-time, and another that was used to pivot the rear piece to dispense the balls at various angles.  This all came together to be quite simple with only 4 servos and the 2 DC motors that were used to power the wheels.

In terms of challenges we ran into when building this robot, we first had to ensure that the dumper would line up perfectly with the marble run.  We also needed to ensure that the dumper would be able to be at an angle slightly past 90* so the balls would follow the marble run.  What was most useful in this design challenge was using the assembly feature in Onshape.  We were able to build each part, then create a custom design for the front of the marble run so the balls would flow smoothly.

Other than that, the second design worked really well and was able to consistently pick up the balls, and did a great job dispensing into the AutoBot.  One of the features that was most useful was that we could use the front scoop as a post to pitch the whole RCBot backwards, helping to dispense balls easier.  It was able to do this by pushing down on the ground with the front scoop, which would then pick the front end up.  This was a great feature and helped to ensure the success of our design.

![RC bot first design (CAD): a ramp with a pusher that carries marbles up to the funnel](Screenshot_2026-12-15_at_6.29.47_PM.png)

![RC bot second design (CAD): a front scoop that lifts and dumps marbles into the marble run](Screenshot_2026-12-15_at_6.28.47_PM.png)

## Autonomous Car (AutoBot): Hardware
The AutoBot was designed to receive marbles from the RCBot, transport them to designated drop zones, and arrange them into the 3×3 drawing grid. The main mechanism consisted of a rotating bin system with four separate compartments, each designed to hold a different marble color. The RCBot would dispense marbles into the corresponding bins, allowing the AutoBot to select and release the correct color throughout its run.

**Marble Storage and Dispensing:**

Servo 1 controlled the rotation of the four-bin assembly, aligning the selected color with a designated drop hole. Once the correct bin was aligned, Servo 2 controlled the release mechanism. It rotated upward to allow a single marble to enter the dispensing mechanism, then rotated 180 degrees downward to release the marble into the track that carried it toward the front of the robot.

**Drawing Mechanism:**

Servo 3 was mounted approximately halfway along the dispensing track and acted as a directional diverter. This mechanism allowed the robot to drive to the drawing grid, park in position, and redirect marbles into each of the three columns. The servo arm had three positions corresponding to the left, middle, and right columns. By combining these positions with the rotating four-bin assembly, the robot could dispense three marbles in a row with the correct colors without needing to reposition the entire robot between drops.

**Design Challenges and Improvements:**

Several design iterations were needed to improve the reliability of the marble dispensing system:

- **Marbles getting stuck in the track:** Initially, marbles would occasionally stop moving through the dispensing track. We increased the track angles to make them steeper, allowing gravity to move the marbles more consistently.
- **Clearance issues:** Some marbles became stuck in areas where the printed components had insufficient clearance. We modified the CAD models and reprinted the parts with larger openings to prevent interference.
- **Marbles jamming in the storage bins:** Multiple marbles could become jammed when entering the dispensing holes. To address this, we changed the bin design to use individual lanes that guided marbles toward the openings one at a time.
- **Camera localization issues:** The rotating bins occasionally obstructed the ArUco marker mounted on top of the robot. Since the overhead camera relied on this marker for localization, we extended its position farther above the robot using taped-on pencils. This kept the marker visible throughout the robot's operation.

These improvements made the AutoBot's mechanical systems more reliable and allowed it to consistently store, select, and dispense marbles during the demonstration.

## Autonomous Car (AutoBot): Software and Automation
The robot is controlled by two programs that talk over MQTT. A ceiling-mounted camera feeds a Python program on a laptop (`Camera.py`). That program tracks the robot, decides what it should do next, and sends commands to an ESP32 on the robot (`AutoBot.py`, MicroPython). The robot has no sensors of its own for navigation. The camera does all the localization and planning, and the ESP32 acts on commands.

**Localization:**

The camera detects ArUco tags with OpenCV. Reference tags are taped at known spots in the arena: the three drop zones and the 3x3 drawing platform. The program fits a pixel-to-centimeter mapping from them. It first fits a robust scale, rotation and shift model and discards any tag that disagrees with the rest. The fit is frozen once the mission starts, so the robot can't shift the map by covering a tag. The tag on top of the robot then gives its position and heading in arena coordinates. The program corrects for the offset between the tag, the dropper at the front and the wheel axle. It also steers toward where each floor tag actually appears in the image, not where the layout says it should be.

**Navigation:**

Motion is a go-to-point controller with *PD heading control.* Far from a target, the robot spins in place if it is badly misaligned and otherwise drives forward while steering. It predicts its heading a fraction of a second ahead to compensate for camera, network and motor lag. Close to a target it stops steering and creeps in, because the tag sits off the wheel axis and spinning would swing the position. Fine alignment uses short timed turn pulses, run by the ESP32 itself so they can be shorter than one camera frame. Each drop zone gets an approach point, then a straight final leg. The robot drives its axle to the spot where, after it turns, the dropper lands on the target. A stuck-guard timer keeps one bad stop from stalling the whole run.

**Mission logic and hardware:**

A state machine runs the mission. It waits for a "loaded" message and a message assigning a marble color to each zone, then orders the stops by travel distance (C, B, A). At each stop it selects the right marble color. A servo turns a four-bucket wheel to that color while the robot drives. Once the robot is parked and settled, a gate servo releases one marble. At the 3x3 platform, a third servo arm aims at the left, middle or right column. The robot drops the marbles in a pattern read from `goal.json`, which a separate script (`read_goal.py`) generates. The mission ends with a drive back to the dock and a photo of the finished drawing. On the ESP32, servo moves are ramped for smooth motion. A watchdog stops the wheels if drive commands stop arriving, and a NeoPixel LED shows WiFi and MQTT status. Calibration scripts store servo angles in `calib.json`, and every run writes a CSV log for tuning.

**Goal image parsing:**

As stated, (`read_goal.py`) generates `goal.json`.  It does so by parsing a jpg image of a 3x3 color matrix. Using OpenCV it looks for blocks of similar colors. This makes it robust to different goal.jpg formats. For example, we tested on images with each color block separated by black lines while the in class `goal.jpg` had a white grid separating colors. It creates a json with the dropping order of the balls (from left to right, filling in each column back to front).

## Code
Code for this project can be found on [GitHub](https://github.com/judevam/FinalRobotME35/tree/main).

**AutoBot**

- `autobot.py` is a copy of the `main.py` file running locally on the AutoBot.
- `calibrate.py` should be run on the AutoBot to calibrate servo positions when ever they are changed.
- `wheel_test.py` is optional, but should be run on the AutoBot when needed.
- `read_goal.py` should be run whenever a new goal.jpg is loaded in order to parse the image and save the drawing order.
- `camera.py` is the main file that boots up the camera, runs mission logic and MQTT communication.

**RC bot**

- `rc_car.py` is a copy of the `main.py` file running locally on the RcBot
- `controller.py` is what runs on the controller and communicates with the RcBot using BLE

## CAD Files
CAD files for this project can be found on [GitHub](https://github.com/yapsang/ME35/tree/main/Final)

## Outcome
Our group achieved functionality on both robots and successful passing of marbles from the RCBot to the AutoBot.

**In preparation:**

- The AutoBot was able to complete a full run in testing dropping the correct color marbles into each drop zone, align with the drawing zone and create the goal image, return to the loading zone, and take a picture.
- The RCBot was able to successfully navigate the arena, pick up marbles and release them into the desired AutoBot funnels.

**Live demo:**

- In the live Demo the RCBot was very successful. It consistently picked up marbles without them getting stuck. It cleanly loaded the marbles into the right color chambers on the AutoBot
- Physical interference of tape on the AutoBot and at one point a wheel coming loose, the autobot was only able to drop some of the marbles successfully. The tape interfered with the rotation of the marble storage stoping the release of the correct colors into the dropping zones. Once the tape was removed, this issue resolved. Physical intervention to fix the wheel meant the alignment with the drawing zone was messed up. After intervention to correct the AutoBots position, it finished the remainder of the drawing successfully.
- Even though the live demo was not completely smooth, each Bot demonstrated its own functionality as well as the functionality of the bot to bot interface. Full videos of successful runs of the AutoBot and the RCBot can be found earlier on this page.

## Individual Reflection
My main contributions to this project were focused on the AutoBot, specifically developing the software for its ability to be autonomous. I wrote the overhead-camera localization, the navigation controller, the mission state machine, and the ESP32 firmware that drives the motors and servos. I worked most closely with a teammate who also wrote code. I also worked with the two teammates who built the AutoBot hardware to fit their design into my code. That meant matching pin assignments, servo angles and timings to what they had built, and adjusting the software when the mechanical design changed.

I built a PD heading controller and an approach-then-align routine for each drop zone. Later I added the servo sequencing for the bucket wheel, gate and aiming arm, and the 3x3 drawing stage. I also wrote the calibration and wheel-test scripts.

The hardest part was reliability. The dropper sat ahead of the wheels, so every turn in place swung it sideways. That caused loops of drive, align, settle and drive again. Network and camera lag also made the robot overshoot turns. I fixed these by driving the axle to its target and then turning, predicting the heading a short time ahead, aligning with short timed pulses, and adding a stuck-guard timeout. I learned that a system with a camera, wireless messages and motors needs to be tested and logged in layers. Most of my debugging came from reading the CSV logs.

If I did it again, I would change a few things. I would build a small drive simulator early, so I could tune gains and tolerances in seconds instead of resetting the arena for every test. I would average the pose over several frames, so a single noisy frame can't start or stop a phase.

I would also split `Camera.py` into separate files for configuration, geometry, control and mission logic. It grew to about 550 lines, which made it harder to share with teammates and harder to merge.
