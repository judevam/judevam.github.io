---
title: Jude's Impenetrable Vault - A Safe You Open With Your Fingers
year: 2026
summary: A safe that opens when you hold up a secret three-number code with your fingers. A neural network I built in PyTorch reads each number, then runs fully on an Arduino UNO Q.
tags: Machine Learning, Computer Vision, Embedded Systems, Python
order: 3
thumbnail: vault-build.png
link: https://github.com/judevam/ME193
glance: What: A safe that reads a three-digit code (each 1 to 5) from the number of fingers you hold up to a webcam | How: A convolutional neural network I wrote in PyTorch guesses a digit for each frame, and a separate lock policy decides whether to open | Result: Runs entirely on an Arduino UNO Q with no computer, and NumPy output matched PyTorch on all 300 test photos | Limit: Only 50% accurate on a person it had never seen, which I explain below | Tech: PyTorch, NumPy, Python, Arduino UNO Q, servo latch, LED matrix | Course: ME 193 midterm 2
---

## Overview

I built a lock that you open with your hand. You walk up to the safe, push the button, and show a secret pattern of three different numbers (1 to 5) to a webcam, using the number of fingers you hold up.

A neural network I built in PyTorch reads each number. If the three numbers match the code, a servo pulls the latch open. If not, the safe stays locked, and three wrong tries in a row set off a lockdown.

I trained the network on my laptop with a new USB webcam, then moved the trained weights to an Arduino UNO Q, which now runs the whole lock by itself: camera, neural network, decision logic, servo latch, and an optional live "vault" web page.

**Something fun that we didn't do in class:** a heist-themed live vault page, a live view of what each convolution layer sees, Grad-CAM heatmaps that show where the network looks, an alarm lockdown, and a status display on the UNO Q's built-in LED matrix.

## Demo Videos

**Vault demo: everything running on the UNO Q with no computer, then trying it on a friend (Luca)**

https://youtu.be/t6oTvjOx2SM

**Computer interface demo**

https://youtu.be/u7TjSd_4F7U

## Pictures

![Full build with no computer: the UNO Q on top of the safe, the webcam on a post over the red square](vault-build.png)
![The lock mechanism: a micro servo turns a latch that catches the door handle](lock-mechanism.png)

## Starting small: fitting a V by hand

Before the finger network, I trained tiny models on a V-shaped set of points, writing every gradient by hand in NumPy (I checked them against numerical gradients, and they agreed to about 1e-6).

- **One neuron (a line)** can't bend, so the best it can do is a nearly flat line. RMS error 22.5.
- **One ReLU neuron** follows one arm of the V and settles in a compromise. RMS error 34.2.
- **A layer of two ReLUs** follows the V closely, since two ReLUs facing opposite ways add up to an absolute value. RMS error 2.0, about the noise in the data.

Two lessons carried over to the finger network. Scaling the inputs matters: with raw values up to 100, a learning rate of 0.1 made the loss explode, and dividing by 100 fixed it. And local minima are real: in 3 of 8 random starts the ReLU layer got stuck at a much higher loss, so the script tries several starts and keeps the best.

The finger-lock network uses the same ideas, with many more weights and convolution layers.

## How the lock decides

The neural network only guesses a number for each camera frame. A separate, simple piece of code, the lock policy, turns those guesses into a decision.

**States:** `LOCKED` → (button) → `ARMED` → three digits → `OPEN` if the code matches, or `DENIED`, and after 3 wrong codes in a row `LOCKDOWN`.

**Rules for accepting one digit (1 to 5):**

1. The network must predict the **same** digit for **8 frames in a row** (about 0.8 seconds).
2. Its confidence must be **at least 75%** on every one of those frames.
3. After the digit is accepted, the hand has to leave (the fist or the empty-desk class) for **4 frames** before the next digit can start. This is why I added the empty class: one held hand can't be counted three times.
4. All three digits must be entered within **5 seconds**, or the safe locks again.

**After three digits:**

- **Correct code:** the servo opens the latch for 10 seconds, then locks again.
- **Wrong code:** denied for 3 seconds, and the latch stays shut.
- **Three wrong codes in a row:** lockdown. Entry is disabled for 20 seconds, with an alarm banner on the page and a flashing X on the board's LED matrix.

**Safety details:** the code is never stored as text, only as a salted SHA-256 hash, and it is compared in constant time. The digits are not displayed, only dots.

Real predictions flicker (a frame of "1" in the middle of a run of "2"s). The 8-in-a-row rule exists so one noisy frame never counts. I tested the policy with 10 automated tests (correct code opens, wrong denied, lockdown works, a held pose counts once, flicker is ignored, and so on).

## How the neural network works

1. **A photo is a grid of numbers.** The webcam image is cropped to the red square, turned gray, and shrunk to 96 × 96 = 9,216 pixels, each divided by 255.
2. **A neuron** multiplies each input by a weight, adds them up with a bias, and applies ReLU. Learning means adjusting these weights.
3. **Width and depth:** width is how many neurons in a layer, depth is how many layers. Mine: three convolution layers of 8, 16 and 32 filters, then one linear layer.
4. **Convolution:** a 5 × 5 filter (25 learned weights) slides across the image, and at each position produces one number (the sum of 25 products plus a bias). The result is a feature map that lights up where the image matches the filter's pattern. The first layer's filters find edges; later ones combine them into finger shapes.
5. **ReLU and pooling:** ReLU removes negatives. 2 × 2 max-pooling keeps the biggest of each block, halving the map and making the network tolerant of small shifts.
6. **Putting it together:** every layer's maps are shrunk to 4 × 4 and lined up (8 × 16 + 16 × 16 + 32 × 16 = **896** numbers); one linear layer turns them into 7 scores, and softmax turns the scores into probabilities.
7. **Loss:** cross-entropy, which is -ln(p), where p is the probability the network gave the correct answer. Confident and right is nearly 0, confident and wrong is large.
8. **Backpropagation and gradient descent:** the chain rule passes the error backward through every layer to give each weight a gradient, and each weight takes a small step against it. In the movie I show one real weight update (a weight of 0.117 and a slope of -1.83). I trained with Adam, a smarter version of this step, for 150 epochs.
9. **Data and augmentation:** 1,690 photos of 3 people, with random rotation, shift, zoom, flip and brightness changes during training so the network sees new versions every epoch.
10. **What it learned (Grad-CAM):** when it is right about 3, 4 or 5, the network looks at the fingertips. For 0 and 1 it mostly looks at empty desk, because "no finger there" is evidence too. On a new hand that it gets wrong, it often looks at empty areas instead of the fingers, which fits the drop on new hands.

Some of the training photos, one row per digit from 0 to 5:

![Sample training photos: one row per digit from 0 to 5](training-photos.png)
And where the trained network looks when it makes a guess (Grad-CAM):

![Grad-CAM heatmaps for each digit and person: red is where the network looks. Green titles are correct guesses, red are wrong](gradcam.png)

## Limitations

1. **New hands are much harder.** On photos from familiar sessions the network gets 90%, but a person it has never seen only gets **50%**. Before I added Sophie to the training data, the earlier model scored just 41% on her. She holds her fingers close together, her hand is larger in the frame, and it comes in at a different angle. Mine and Mia's are spread apart. The network learned "spread fingers at this position and size" more than "count the fingers". She showed the right number of fingers every time, but all 40 of her "2" photos were read as "3". Only 3 people are in the data, and the second and third have just 30 to 40 photos per number.
2. **The digit 3 is easily confused with 2.** In my tests, 12 of 40 test photos of 3 were read as 2, and 6 of the 40 photos of 2 were read as 1.
3. **It depends on a fixed camera and lighting.** The network was trained on the red square at one position, so a bumped camera, a shadow, or a different lamp changes the pixels it sees.
4. **Only 125 possible codes** (5 × 5 × 5), and the gestures are visible, so someone watching you could copy the code (shoulder surfing).
5. **No check that it's a real hand.** A printed photo of a hand held under the camera might fool it.
6. **The latch is only as strong as a micro servo.** It is a demonstration latch, not real security.

Ideas to improve: collect many more people and lighting conditions, use more digits or two-hand patterns, add a liveness check (the code must be entered with a short pause pattern), and a stronger latch.

## UNO Q vs computer

The weights are identical. On the laptop the network runs in PyTorch; on the UNO Q it runs in plain NumPy (I exported the weights and folded batch-norm into the filters). On 300 test photos the NumPy version gave the same answer as PyTorch on every one (probability difference about 2e-6).

- **Software:** PyTorch on the laptop, NumPy only (no PyTorch) on the UNO Q.
- **Time per photo:** about 2 to 5 ms on the laptop, about 25 to 31 ms on the UNO Q (about 9x slower).
- **Readings per second:** I capped it at 12 on the laptop and 10 on the UNO Q (the board could go a bit higher).
- **Camera:** the same SK-C201 webcam on both, through a USB hub on the UNO Q.
- **Extra jobs:** none on the laptop. The UNO Q also runs the servo latch, the LED matrix, and the web pages.
- **Setup:** `pip install` on the laptop. On the UNO Q I export the weights once, deploy the app, and set it as the default app so it starts at power-up.

**Differences I ran into:** the board has a single USB-C port, so I use a powered hub for the camera; Linux renumbers the camera between boots, so the app searches for it; and the board has no Servo library for D2, so the sketch makes the servo pulses itself.

## The build

- **Camera:** SK-C201 USB webcam on a fixed stand over a red square.
- **Brain:** Arduino UNO Q. The Linux side runs the network and the web pages; the microcontroller side drives the servo on D2 and the LED matrix.
- **Latch:** micro servo, calibrated to 70° (locked) and 15° (open).
- **Vault page:** live camera with target brackets, the detected number and a confidence bar for every class, three tumblers, a dial that turns as digits lock in, a security log, and a live feature-map panel.

## Important Code

All the code is on [GitHub](https://github.com/judevam/ME193).

- **`src/model.py`** (computer): defines the CNN (`FingerNet`) and the `preprocess` function that turns a camera frame into a 96x96 grayscale crop.
- **`src/train.py`** (computer): trains the network with augmentation, Adam and cross-entropy for 150 epochs, and keeps the best model.
- **`src/export_numpy.py`** (computer, once): folds batch-norm into the conv weights and saves everything to one `finger_cnn.npz` file for the board.
- **`src/lock_policy.py`** (both): the state machine that turns a stream of predictions into LOCKED / ARMED / UNLOCKED / DENIED / LOCKDOWN. Pure Python, so it runs anywhere.
- **`src/lock_server.py`** (computer): the laptop version of the lock and the vault web page.
- **`finger_infer.py`** (UNO Q): the same network in plain NumPy, no PyTorch.
- **`board_lock.py`** (UNO Q): the loop that grabs a frame, runs the network, feeds the policy, and updates the LED matrix.
- **`main.py`** (UNO Q): starts the camera, web pages and the button loop, and sends servo and matrix commands to the sketch.
- **`sketch.ino`** (UNO Q microcontroller): drives the servo on D2, reads the button on D7, and draws on the LED matrix.

## Reflection

**What I learned:** it takes a lot of photos to make a reasonable model. I ended up with over 1,600.

**What I am most proud of:** that it works on other people's hands, to an extent.

**What took a while:** the drop in accuracy on new people, and the digit 3, which the network kept confusing with 2.

**Most spectacular failure:** I thought I was finished, but when my friend Sophie tried to open it, the model recognized 0% of what she was actually holding up. That is why I added her photos to the training data.
