---
title: DJude - The Desktop DJ Pet
year: 2026
summary: A desktop companion robot that controls Spotify with a joystick, picks playlists from colored vinyl records with a color sensor, and bobs its head to the music.
tags: Robotics, CAD, Embedded Systems, Electronics, Music
order: 1
thumbpos: center 25%
link: https://github.com/judevam/ME35/tree/main/Midterm%20Robot%20Pet
---

## Overview

DJude is a desktop DJ companion robot that I designed and built for my ME 35 midterm project. He sits next to my laptop and controls my music, so I can stay focused without switching windows and tabs.

- **Joystick:** push up or down for volume, left or right to go back or skip a song, and press to play or pause.
- **Vinyl records:** three colored "records" each start one of my playlists (blue is jazz, yellow is bossa nova, green is dance). A color sensor reads which record is on the turntable.
- **Personality:** while music plays, a DC motor spins the turntable, a servo bobs DJude's head at a tempo set for each record, and lights and beeps react to what I do.

An ESP32 running MicroPython does the thinking and talks to the Spotify Web API over WiFi. The enclosure is a custom 3D-printed design that I modeled in Onshape.

**The assignment:** Build a desktop pet/companion robot!

Requirements:

1. It has to have a name and a clear personality.
2. It has to help the owner in some meaningful way.
3. It has to respond in at least two distinct ways depending on what the user does.

Constraints:

1. Use at least one of the two new sensors in your product (joystick and/or accelerometer).
2. Use at least one of the topics discussed in class.
3. Do not use more than one servo and one DC motor.

## Final Photos

![](image.jpg)

![](image-1.jpg)

![](image-2.jpg)

![](image-3.jpg)

![](image-4.jpg)

![](image-5.jpg)

## Demo Video

https://youtu.be/4KWA6DySKw0

## Approach

My designs began with a few crude sketches. I had one main idea when this project was announced: make it music related! Whenever I am studying or working on projects, I love to listen to music, but switching between windows and tabs can make it pretty annoying to stay focused. I wanted to make a companion that would help me switch between playlists, skip songs, and control the volume. In addition to controlling the music, I wanted to incorporate a fun, enthusiastic personality, pumping me up and encouraging me to really listen to the music. As an aspiring DJ, I made DJude to inspire me to practice my DJ skills. Maybe one day I’ll be as skilled as him…

![](image-6.jpg)

![](image-7.jpg)

After a few sketches and a lot of mental modeling, I switched over to Onshape to start the CAD. I needed an enclosure for a lot of hardware:

- ESP32
- DC motor
- Servo
- color sensor
- joystick
- All of the wiring

This was the longest portion of the project. Making a fully enclosed system that was aesthetically pleasing and also allowed for all of the hardware to be accessible and functional. I made use of heat set inserts and compliant design to make mounting easy and satisfying. This also allowed easy disassembly and troubleshooting. I used Onshape’s “edit in context” feature to make sure that all of my different parts would correctly mesh together once printed out.

![](image-8.png)

![](image-9.png)

![](image-10.png)

![](image-11.png)

Once the CAD was done, I printed out each part and made sure that they were functional and worked with the overall system. This brought more issues up that I later iterated upon and revised the design.

## CAD Files

The STL files for every printed part (head, body, arms, lid, DJ deck, joystick housing, vinyl holder and records) are in the [GitHub repo](https://github.com/judevam/ME35/tree/main/Midterm%20Robot%20Pet).

## Code

The DJude software mostly revolves around a Spotify API call that can receive and post different commands using the different sensors. The Spotify API call requires an access token that refreshes every hour. In addition, I had to create a Spotify for Developers “app” that allowed me to acquire this token.

[View the full code on GitHub](https://github.com/judevam/ME35/tree/main/Midterm%20Robot%20Pet)

Important files:

- `DJude.py`: main program
- `spotifyAPI.py`: WiFi connection and Spotify Web API calls (play, pause, skip, volume, playlists, now playing)
- `joystick.py`: turns joystick readings into up, down, left, right and press events
- `colorScanner.py`: KNN color classifier for the records. Run this file to train it; the colors are saved to `colors.json`
- `veml6040.py`: color sensor driver
- `servoCalibrate.py`: interactive helper for finding the head-bob servo angles
- `plan.md`: original concept and design notes

**Sample output after running DJude.py:**

```
Now playing: Barbra Streisand - Duck Sauce
Now playing: Faz de Chicote - Lyu
Now playing: COCKPIT (feat. spill tab, binki & Harve) - Billy Lemos
Scanned record: blue
Now playing: Blues for Dottie Mae - Ben Webster
Now playing: Better Git It in Your Soul - Charles Mingus
Scanned record: yellow
Now playing: Falador Passa Mal - Os Originais Do Samba
Scanned record: blue
Now playing: Better Git It in Your Soul - Charles Mingus
Scanned record: green
Now playing: COCKPIT (feat. spill tab, binki & Harve) - Billy Lemos
Scanned record: yellow
Now playing: Tenha Fé, Pois Amanhã um Lindo Dia Vai Nascer - Os Originais Do Samba
Now playing: As Vezes - Toco
Now playing: Só Danço Samba - Stan Getz
Now playing: That's Life - Frank Sinatra
Now playing: Doce de coco - Rita Payés
Now playing: That's Life - Frank Sinatra
Now playing: Só Danço Samba - Stan Getz
Now playing: Réu Confesso - Tim Maia
Now playing: Meu Rio - Toco
Scanned record: green
Now playing: COCKPIT (feat. spill tab, binki & Harve) - Billy Lemos
Scanned record: yellow
Now playing: Balança Pema - Jorge Ben Jor
Scanned record: green
Now playing: COCKPIT (feat. spill tab, binki & Harve) - Billy Lemos
Scanned record: blue
Now playing: Better Git It in Your Soul - Charles Mingus
Scanned record: yellow
Now playing: Take It Easy My Brother Charles - Jorge Ben Jor
Scanned record: green
Now playing: COCKPIT (feat. spill tab, binki & Harve) - Billy Lemos
Now playing: Strawberry - Roy Blair
Scanned record: blue
Now playing: Better Git It in Your Soul - Charles Mingus
Now playing: Twisted - Wardell Gray
Now playing: Stoned - Wardell Gray
Now playing: The Shadow of Your Smile - Dexter Gordon
Now playing: 'Round Midnight - Dexter Gordon
Now playing: Confirmation - Dexter Gordon Quartet
Scanned record: yellow
Now playing: Água de Beber - Quarteto Em Cy
```

## Outcome and Challenges

I am extremely proud of DJude and excited to put him to good use! I really enjoy the head bobbing, the playlist selection interface, and the joystick usage. There are three “vinyl” records that you can additionally use: yellow, blue, and green. Each one corresponds to a playlist of mine (blue is jazz, yellow is bossa nova, and green is dance/energetic).

Although I am so happy of how it turned out, I can always improve:

Challenges and issues:

- The DC motor and servo motor make a lot of noise — so much that it is sort of distracting to have DJude running while music is playing. Headphones or a pretty loud speaker solve this issue. But DJude is pretty noisy.
- Latency. Actions like playing and pausing a song have a lot of latency. This is more of a network limitation.
- Color sensor: must be calibrated if environments change.

Bonus things I would add if I spent a few more days on the project:

- BPM matching — Although Spotify doesn’t provide a BPM API call, I could use a different API to get the BPM of the current song and have DJude bob its head to the correct tempo (getting it to actually bob its head on the correct beat might be too difficult)
- Accelerometer — An initial idea I had was to use the accelerometer to skip songs. I would attach it to a pair of headphones and train the data (probably KNN) to detect a skip or play the previous song.
- Add more playlist vinyls!
