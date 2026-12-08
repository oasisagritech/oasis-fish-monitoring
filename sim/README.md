# Fish monitoring: virtual first study

Runs the README's first study on a computer before a camera goes over a tank. Synthetic
320 × 180 grayscale footage is measured by the unchanged `monitor.measure` (as `.npy` frame
stacks, which it accepts) and scored by the unchanged `evaluate.py`, holding out one day at a time
(6 days, 3 clips of each class a day). A second part runs the unchanged `record.record_usb` against
a stand-in webcam.

Three classes: **routine_swimming** (twelve fish cruising), **feeding_observed** (faster, gathered
under the pellets near the surface) and **startle_not_feeding** (fast, spread through the tank, as
after a pump change). The footage is a crude model; it shows which day-to-day changes the two
activity features can survive, not how well the real system will do.

    python -m pytest -q tests sim     # tests/ need OpenCV (requirements.txt); sim/ does not
    python sim/tank_sim.py            # about a minute and a half

## What it found (2026-12-08)

Recall per class, one day held out at a time:

| Days differ in | Routine | Feeding | Startle | False feeding alerts per hour |
| --- | --- | --- | --- | --- |
| Nothing | 100% | 100% | 100% | 0 |
| Aerator on some days (bubbles near the surface) | **50%** | **50%** | **50%** | 33 |
| Daylight steps as clouds pass (about one a second) | **17%** | 56% | 61% | 67 |

1. **Bubbles near the surface look like feeding.** `upper_half_activity` is the feature that
   should pick out fish rising to pellets, and aerator bubbles light up exactly that half. With the
   aerator running on some days and not others, every class fell to a coin toss. Film with the
   aerator in a fixed state, or mask its column out of the frame, and log it on every clip (the
   README already asks for pump changes).
2. **Changing daylight counts as motion.** `monitor.py` counts a pixel as moving when it changes by
   more than 15 grey levels, and a 10% brightness step on a mid-grey tank does that to the whole
   frame for one frame. With clouds passing, routine swimming was recognised only 17% of the time.
   Shade the tank from direct daylight, or film under steady artificial light.
3. **A webcam that cannot keep up is logged at the rate it was asked for.** `record_usb` writes
   the MP4 at `--fps` (15) whatever the camera delivers. A camera giving 10 frames a second in dim
   light produced a 10-second clip that reports `frame_rate` 15 and `duration_s` 6.7, and fish
   moved further between frames, so `moving_fraction` read 13% higher. `evaluate.py` refuses mixed
   frame rates, but it cannot see this one because the file says 15. A simple guard: in
   `record_usb`, compare the frames written with `seconds × fps` and fail (or log the true rate) if
   it is more than a few percent short. **Fixed:** `record_usb` now measures the rate the camera
   delivered and refuses a clip more than 5% short, deleting it and saying what rate it got
   ("Add light, or set --fps 10 for every clip"). The stand-in camera at 10 fps is now refused;
   one at 14.5 fps is kept.

## Assumptions

| Item | Value |
| --- | --- |
| Footage | 10 s at 15 fps (the field default is 30 s), 320 × 180, tank grey 150 with texture, fish dark (60) ellipses 18 × 7 px |
| Swimming speed | routine 25, feeding 60, startle 90 px/s, with random turns |
| Bubbles | 25 bright specks in a column near the surface on the left |
| Daylight | brightness steps of ±10% with a 1 in 15 chance each frame |
