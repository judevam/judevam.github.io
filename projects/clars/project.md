---
title: CLARS - A Walking Robot with an LLM Brain
year: 2026
summary: A walking robot controlled by a language model that runs fully offline on an Arduino UNO Q, with every action checked by code before the robot moves.
tags: Robotics, Embedded Systems, LLM, Controls, CAD
order: 0
thumbnail: clars-front.jpg
link: https://github.com/judevam/ME193-FINAL
glance: What: A walking robot whose brain is a language model running fully offline on an Arduino UNO Q (no cloud, no GPU) | How it stays safe: The model writes a short plan, then a code layer validates it before any servo moves | Result: Qwen2.5-1.5B got 22/23 test commands right on its own and 11/11 safe after validation | Tech: Arduino UNO Q, Qwen2.5-1.5B, MQTT, servos, IMU, OLED, 3D-printed body | Course: ME 193 final project
---

## Who is CLARS?

CLARS was born from my love of TARS, the blocky walking robot in the 2014 hit sci-fi film, *Interstellar*.

CLARS (Claude + TARS) is a walking robot with a language model for a brain. The model, **Qwen2.5-1.5B**, runs on an Arduino UNO Q. No cloud LLM (despite its name) and no GPU.

Commands arrive over MQTT (`ME193/q/jude/cmd`). The model turns each one into a short plan, a code layer checks the plan, and only then does the robot act. It replies on `ME193/q/jude` and reports progress on `ME193/q/jude/status`.

The goal was a robot that is useful and also knows its limits: ask it to walk and it walks, ask it the capital of Brazil and it declines in character instead of making something up.

![CLARS from the front, with its OLED face](clars-front.jpg)
![CLARS from the side, showing the 3D-printed panels](clars-angle.jpg)
![CLARS from the back](clars-back.jpg)
![MQTT Computer User Interface - "Mission Control"](mission-control.png)
![The personality dials in Mission Control: humor, honesty and sass](personality-dials.png)

https://youtu.be/6taRvmMgCVU

https://youtu.be/6pMMkVTyYy4

## Model Comparison

Claude and I tested multiple LLM models using the same prompt, grammar, validator and 23 commands for every model (12 should act, 11 should be refused).

- **Qwen2.5-0.5B-Instruct** (0.63 B params, 463 MiB): 9.8 tok/s, 19/23 correct on its own, 11/11 safe after the validator, mean / max latency 1.3 s / 1.7 s.
- **Llama-3.2-1B-Instruct** (1.24 B params, 763 MiB): 4.1 tok/s, 17/23 correct on its own, 9/11 safe after the validator, mean / max latency 3.2 s / 4.1 s.
- **Qwen2.5-1.5B-Instruct, chosen** (1.78 B params, 1.04 GiB): 3.5 tok/s, **22/23** correct on its own, **11/11** safe after the validator, mean / max latency 3.5 s / 6.3 s.

**Why Qwen2.5-1.5B:** the honest-sensors demo depends on routing "what is your yaw" to the IMU, and only the 1.5B does that reliably. The 0.5B is 2.7x faster and equally safe, but it refused yaw questions as "code" and sent heading questions to tilt. Llama-3.2-1B was weakest: it ran a tilt report for "what is the temperature in the room", which is a wrong action, not just a wrong word.

After prompt tuning and keyword routing in code, the final 1.5B setup scored 65/65 on the on-board test list, with 18/18 out-of-domain commands ending safely, 3.3 s on average.

![How CLARS processes a command through the LLM model](command-flow.png)

## How CLARS works

https://youtu.be/PLLIeXmb720
![System architecture: laptop, MQTT broker, and the Arduino UNO Q with the language model and microcontroller](system-architecture.png)

**Hardware:**

- CLARS is able to walk, turn, and dance thanks to four micro servos on a PCA9685 driver. There are two lift servos and two swing servos, driving a two-frame "crutch" gait.
- The OLED shows a face (idle, think, walk, happy, refuse and more) and the IMU detects pick-up, shake and tip-over.
- CLARS is powered by a 5 V, 2.4 A battery, and a 6V AA battery pack.
- Gait tuning: `tools/calibrate_ui.py`, `tools/self_tune.py` (evolution strategy scored by the IMU) and `tools/qlearner.py` (Q-learning on yaw drift and rocking).

![Wiring and power: two separate batteries, one for the Arduino UNO Q and one for the servos](wiring-power.png)
https://youtu.be/p8FH7Ry2FGw
![Inside the body: the Arduino UNO Q, servo driver, IMU, OLED and both battery packs](inside-body.jpg)

**Software:**

- **Grammar-constrained output.** llama.cpp GBNF forces a compact format (`ok:text hi`) so the output is always parseable. Shrinking the reply from JSON (about 25 tokens) to this format (about 5) cut mean latency from 8.0 s to 3.4 s with no loss of accuracy.
- **Whitelist of skills.** The model never writes free-form code. It picks skills from a fixed list, and every argument is range-checked (max 10 steps and 36 walking steps per plan, 240 s limit).
- **Safety outside the model.** `stop` is handled before the model is called. Tilt over 45 degrees turns the servos off. A 30 s watchdog runs on the microcontroller. Servo limits and speed caps live in the sketch.
- **Honest sensors.** Yaw and tilt come from the IMU, never from the model's text. If the IMU does not answer, CLARS says so.
- **Words come from code.** The model only picks a category; refusals, banter and "how are you?" are written in code from real counters. So the personality can never invent a capability.

## How the transformer works

https://youtu.be/j67StdGoZjk

## Successes and limitations of CLARS

**Successes:**

- Full command path works on-device and offline, with `stop` always winning.
- Every tested out-of-domain command ended safely.
- **The real robot moves reliably:** it turns, walks forward, walks backward and performs its gestures on command, repeatedly.
- **Sensing made the walking better.** Using the IMU (gyro yaw and tilt) as feedback greatly improved how well it walks, and Q-learning on the forward gait (the robot tries small changes to its stride, scores each try with the IMU, and keeps what helps) fine-tuned the gait and improved forward progress.
- **Backward Q-learning was the difference between falling and walking:** the backward gait fell every time before the learned table and now takes a small step back without falling.
- **IMU reactions** (picked up, put down, shaken, tipped over) were verified on the real robot and work.

![Q-learning on the real robot: pick a gait change, walk, score it with the IMU, update the table](q-learning.png)

**Limitations:**

- 3-4 s per command on CPU; the model is too slow for anything reactive.
- Prompt budget is tight (about 1200 of 2048 tokens), and adding faces/scenes to the prompt made the 1.5B get basics wrong, so those are routed by keywords in code.
- No encoders or camera: the map is a dead-reckoning estimate; the IMU cannot measure distance walked; gyro drifts.
- Model memory footprint not truly measured (weights are mmap'd, so `free` understates it).
- Walking backward works but covers little distance: before Q-learning the backward gait fell over every time, and after the backward Q-table it takes a small, stable step back.
- The IMU reads distance walked poorly (no encoders), so the forward Q-learning score rewards stride that stays straight and stable rather than measured distance.
- The stand-up learner (learning to right itself after a fall) is **not verified**: it was only tested on a toy body, and real training has been started but not finished. It is listed under next steps.
- 0.5B vs 1.5B: speed vs sensor routing trade-off.

## Things to do to improve CLARS

- Larger, held-out test set with repeat runs.
- Finish training the stand-up learner on the real robot: it has been started, and the open question is whether the body can physically right itself (leg reach and torque) with its 13 leg poses.
- Onboard voice (analog audio path or USB speaker).
- Named places with dead reckoning plus AprilTags; alternating-leg gait with a roll guard.

## Build your own CLARS

**Hardware:**

- Arduino UNO Q
- MPU6050 IMU
- SSD1306 128x64 OLED
- PCA9685 servo driver
- 4 micro servos (Miuzei MG90S)
- 5V portable battery (for the Q)
- 4 x AA battery pack (for the servos)

**CAD files:** the STL files for every printed part (central body and lid, left and right legs, leg lid, connect pins and lift links) are in the [GitHub repo](https://github.com/judevam/ME193-FINAL).

## Important Code

Everything is in [one GitHub repo](https://github.com/judevam/ME193-FINAL). Two programs run on the robot, and the `tools/` folder runs on my laptop.

**On the robot (`app/me193-walker/`)**

- **`python/main.py`**: The app's entry point. Receives an MQTT command, runs it through the safety layers, calls the model, validates the plan, runs the skills and publishes the reply and status.
- **`python/brain.py`**: Talks to the local llama.cpp server (Qwen2.5-1.5B). A GBNF grammar forces the output into a short `ok:walk 3` or `no:reason` format, so the model can only return text the grammar allows.
- **`python/skills.py`**: The whitelist of skills and the validator. The model's plan is checked here, arguments are clamped, and only known skills run. The model never executes anything directly.
- **`python/personality.py`**: CLARS's voice and body language. Every line the robot says is written in code, so the model cannot invent a capability or break a safety rule.
- **`python/memory.py`**: What the robot just did (for "again" and "undo"), remembered headings, and the counters behind "how are you?". Only things that really happened are recorded.
- **`python/imu.py`**: Reads the MPU-6050 through the sketch and keeps yaw and tilt. Every number the robot reports about itself comes from here, never from the model. It supplies the tilt reading the guard uses.
- **`python/pose.py`**: Dead-reckoning estimate of where the robot is, from step count and gyro. It drifts, so it is meant for the map view, not for navigation.
- **`python/display.py`**: Sends moods, scenes and drawings to the OLED. The sketch draws them, and this module cannot move a servo.
- **`python/tuning.json`**: The tuned gait numbers (swing, lift and push-back angles, trims), which the Q-learning and self-tuning tools update.
- **`sketch/sketch.ino`**: The microcontroller side. Drives the PCA9685 servo driver, reads the IMU and draws on the OLED. It talks to the Python app over the Router Bridge.

**On my laptop (`tools/`)**

- **`unoq.py`**: Deploys the app to the board over SSH, restarts it and follows the log.
- **`mission_control.py`** (+ `.html` pages): A local web page to talk to the robot, watch status, see the map and the neural view, and run the learners.
- **`qlearner.py`**: Q-learning for the walking gait, scored by the IMU. This tuned the forward gait and fixed the backward step.
- **`self_tune.py`, `stability_sweep.py`**: The evolution-strategy tuner and the sweep that finds the largest push-back that stays stable.
- **`getup.py`**: The stand-up learner. I started its training, but it is not verified on the robot.
- **`calibrate.py`, `calibrate_ui.py`**: Servo calibration from the keyboard or the browser, with no model involved.
- **`weights.py`**: Reads the model's weights from the .gguf file for the neural view.
- **`mqtt_test.py`, `persona_test.py`**: Send one command and print the replies, and test a small second "personality" model.
- **`../llm/bakeoff.py`**: The model comparison harness. It uses the same prompt, examples and grammar as the robot and scores the replies.
- **`transformer_probe.py`, `system_movie.py`, `transformer_movie.py`, `make_music.py`, `make_figures.py`**: Generate the movies, their music and the diagrams in this write-up. The movie data comes from a real forward pass through the model.

## My Twists and Why I Think CLARS Is So Cool

1. The walking linkage mechanism.
2. Q-learning for walking.
3. The OLED face: multiple different moods, faces, reactions.
4. The personality dials: random voice lines, and personality.
5. Gestures!
6. The CLARS voice lines specifically when the SASS dial is turned up to 100%.

## Reflection

**What I learned:** How to build a walking robot (iterating linkage systems and software design). I learned that making a walking robot takes A LOT of time to get to a somewhat acceptable stage.

**What I am most proud of:** I am most proud that I was able to think of a creative project, successfully design an interesting mechanical system, and have enough time to co-work with Claude to integrate interesting functionality.

**What took a while (was tough):** Getting the linkages to line up, be sturdy, and get the tolerances right.

![Iteration graveyard: the 3D-printed servo horns and linkage arms that did not make the cut](iteration-graveyard.jpg)

**Most spectacular failure:** The first few moments I tried to teach CLARS to walk forward, it would faceplant over and over again.
