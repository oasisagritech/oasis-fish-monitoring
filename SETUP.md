# Beginner setup guide

This guide takes you from a new device to automatic recording at a tank. You do not need programming experience. Commands go into the **Terminal** app: type or paste each line, then press Enter.

What you get at the end: the device records a 30-second video clip every 10 minutes, saves it as `.mp4`, and adds one line of movement measurements per clip to `recordings/<site>/features.csv`. It starts by itself whenever the device is switched on. It does **not** yet recognise feeding or send alerts. That comes after you label clips and run the evaluation (step 7).

## 1. The device

Use a Raspberry Pi 5 (4 GB or 8 GB) with Raspberry Pi OS. Use the Raspberry Pi Camera Module 3 (`--camera pi`) or a USB webcam (`--camera usb`).

## 2. Shopping list

**Raspberry Pi 5 kit**
- Raspberry Pi 5, 4 GB or 8 GB
- Official Raspberry Pi 27 W USB-C power supply
- microSD card, 128 GB or larger, "A2" rated (video uses about 1–3 GB per day at the default settings)
- Case with fan, or the official Active Cooler
- Raspberry Pi Camera Module 3 (the *NoIR* version plus an infrared light if the tank is dark)
- **Raspberry Pi 5 camera cable** (the cable in the camera box does not fit the Pi 5); a longer one, 300–500 mm, helps placement
- Camera mount or small tripod, fixed so it cannot move
- Splash-proof box for the device; keep it away from water
- **Clock battery:** the official Raspberry Pi RTC battery (SC1163, about $5–8). It plugs into the BAT socket next to the USB-C power socket and keeps the Pi 5's built-in clock running through power cuts, so every clip keeps its true time. On a Raspberry Pi 4 use a DS3231 clock module instead (Adafruit 5188, about $14, plus a CR1220 coin cell); see `hardware/ASSEMBLY.md` for its four wires

For first setup you also need a computer to write the SD card, and a keyboard, mouse and screen. The Pi 5 uses a **micro-HDMI** cable.

## 3. Install the operating system

**Raspberry Pi 5:** on your computer, install [Raspberry Pi Imager](https://www.raspberrypi.com/software/). Choose *Raspberry Pi 5*, *Raspberry Pi OS (64-bit)* and your SD card. In the settings, set a username, password and Wi-Fi. Write the card. With the Pi switched off, connect the camera cable (contacts facing the right way, see the camera's leaflet), put the card in and switch on.

## 4. Install this project

Open Terminal and run these lines one by one:

```sh
sudo apt update
sudo apt install -y git python3-venv
git clone https://github.com/oasisagritech/oasis-fish-monitoring.git
cd oasis-fish-monitoring
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

The `.venv` folder is a private Python setup for this project. Raspberry Pi OS refuses `pip install` without it.

## 5. Test the camera

**Pi camera:** run `rpicam-hello --list-cameras`. Your camera should be listed. `rpicam-hello -t 10000` shows a 10-second preview on the screen, which helps you aim it at the tank.

**USB webcam:** plug it in and run `ls /dev/video*`. The first camera is usually `/dev/video0`, which is `--usb-index 0`.

Aim the camera so the tank interior fills the picture. Avoid reflections of lamps and windows on the glass, and keep pumps and bubbles out of frame where you can.

Now take two real clips, 30 seconds apart, as a check (use `--camera usb` for a webcam):

```sh
.venv/bin/python record.py --site farm1-tank1 --camera pi --count 2 --every 30
```

You should see two lines with a time, a file name and a `moving` value, and a new `recordings/farm1-tank1/features.csv`. Open one `.mp4` to check the picture.

### Set and check the clock

On a Raspberry Pi 5 with the RTC battery fitted, switch on battery charging once (the official battery is rechargeable; never do this with a non-rechargeable cell):

```sh
echo dtparam=rtc_bbat_vchg=3000000 | sudo tee -a /boot/firmware/config.txt
```

On a Raspberry Pi 4 with a DS3231 module:

```sh
echo dtoverlay=i2c-rtc,ds3231 | sudo tee -a /boot/firmware/config.txt
sudo apt purge -y fake-hwclock
```

Reboot with the internet connected once so the clock is set, then run `.venv/bin/python clockcheck.py`. It prints the system time and the clock chip's time; compare them with a phone. `record.py` will not record while the clock reads a date before 2026, and prints why in `record.log`.

## 6. Record automatically

Choose a short site name such as `farm1-tank1`. Run `crontab -e` (pick `nano` if asked), go to the bottom and add one line:

```
@reboot sleep 30 && cd $HOME/oasis-fish-monitoring && .venv/bin/python record.py --site farm1-tank1 --camera pi >> record.log 2>&1
```

Use `--camera usb` instead for a webcam. Save with Ctrl+O, Enter, then exit with Ctrl+X. Restart with `sudo reboot`. A few minutes later, check it is working:

```sh
tail ~/oasis-fish-monitoring/record.log
```

Useful options for `record.py`: `--every 300` records every 5 minutes, `--seconds 60` makes longer clips, `--width 1920 --height 1080` for a sharper picture, `--min-free-gb 5` stops earlier when the card fills up. Keep clip length, frame rate, picture size, camera position and lighting the same for a whole study.

## 7. Label clips and check accuracy

1. While recording runs, watch the tank at some of the recorded times, especially before, during and after feeding, and note what happened.
2. Copy `features.csv` to your computer and open it in a spreadsheet. Find each clip you watched by its `utc_start` time (UTC, not local time) and type a label in the `label` column, such as `feeding_observed` or `routine_swimming`. Leave clips you did not watch empty.
3. Save it as CSV and run `.venv/bin/python evaluate.py features.csv`. You need each label on at least two different days.

The evaluator tests each day against the others and prints how many clips of each label it got right and how many false alerts it would raise per hour of watching. Add `--predictions predictions.csv` to also save what it predicted for each labeled clip. See the README for how to report results.

## 8. Pass or fail

Run `.venv/bin/python targets.py recordings/farm1-tank1/features.csv` after a few days of recording, and add `--predictions predictions.csv` after step 7. Each line says PASS, FAIL or SKIP; the last line is the overall result. The limits for a first study are:

| Check | Limit |
| --- | --- |
| Clips on schedule | at least 95 % of the clips the schedule should have made |
| Clock | every clip dated after 1 January 2026 and in time order |
| Frame rate | every clip within 5 % of the 15 frames per second asked |
| Water temperature (website kit, which logs the probe) | at least 99 % of readings between 5 and 40 °C; 85.0 and −127 °C are probe faults |
| Held-out days | at least 3 |
| Feeding recall | at least 0.80 of `feeding_observed` clips found |
| False alerts | at most 1 per monitored hour |

These are limits set before any tank test, not results. A run that fails a recording check is fixed and repeated before its clips are labelled.

## 9. Export the results

To share a run in the common Oasis format (one CSV with site, batch, UTC time, kit version and DOI on every row), run:

```sh
.venv/bin/python oasis_export.py recordings/farm1-tank1/features.csv --out farm1-tank1-export.csv --site farm1 --entity tank1 --batch 2026-12 --origin measured --time-column utc_start
```

It only reads `features.csv` and never overwrites an existing export.

## 10. Copy recordings off the device

Copy the `recordings` folder to a USB drive or your computer regularly. Recording stops by itself when less than 2 GB of space is left, and writes that in `record.log`.

## Troubleshooting

- **`rpicam-vid: command not found`**: you are not on Raspberry Pi OS. Use `--camera usb`.
- **`no cameras available`**: switch off, reseat both ends of the camera cable, and check it is the Pi 5 cable.
- **`Cannot open USB camera 0`**: check `ls /dev/video*` and try `--usb-index 1`.
- **No new lines in `record.log`**: run the `record.py` command from step 5 yourself and read the message.
- **`externally-managed-environment` error**: you ran `pip` without `.venv/bin/` in front.
