# Fish monitoring

<a href="https://certification.oshwa.org/ca000082.html"><img src="assets/oshw-certified-CA000082-wide.svg" alt="OSHW certified open source hardware, UID CA000082" width="240"></a>

Version 0.1 is [OSHWA-certified open source hardware](https://certification.oshwa.org/ca000082.html), ID CA000082. See [Open hardware](#open-hardware) for what that covers.

**Prototype (TRL 2)**. This is the stage shown on [oasisagritech.org](https://oasisagritech.org/products/fish/).

**First question** Can fixed-camera activity distinguish observed feeding bouts from routine swimming in this tank? Record matched pre-feed, active feeding and post-feed windows plus nonfeeding activity at similar times. Log water temperature, dissolved oxygen, lighting and pump changes. Species, stocking density and time of day may change schooling patterns.

**New to this?** [SETUP.md](SETUP.md) is a step-by-step guide with a parts list for a Raspberry Pi 5, ending with automatic recording. `python record.py --site farm1-tank1 --camera pi` (or `--camera usb` for a webcam) records a 30-second clip every 10 minutes and appends its features to `recordings/farm1-tank1/features.csv`, grouped by site and UTC day.

Mount a fixed camera and keep the tank interior in frame. To record a single clip by hand with a Pi camera, run `rpicam-vid -n -t 30000 --framerate 15 --codec libav -o session.mp4`, then `python monitor.py session.mp4 --group tank1-day1 --label feeding_observed > clip1.csv`. For a raw `.h264` stream, which carries no timing, pass the acquisition rate with `--fps 15`; for containers such as .mp4 the stored rate is used unless you override it. The extractor measures frame-to-frame change across the image and its upper half, and records `frame_rate` and `duration_s`. Frame-to-frame change depends on frame rate, so the evaluator refuses to compare clips recorded at different rates. A file OpenCV cannot open or decode is reported as such. Glare, bubbles and camera movement also change pixels. School cohesion and individual trajectories require a tracker and checks against manually marked heads.

Use [3D-ZeF](https://vap.aau.dk/3d-zef/) and its [reference code](https://github.com/mapeAAU/3D-ZeF) to benchmark tracking before labeling farm footage. Zebrafish identity tracks support motion studies. Feeding and illness outcomes need separate evidence from your own setting. Link health investigations to independently recorded clinical assessments.

## Oxygen, and a dawn study

The camera does not measure water chemistry. In ponds, run it beside an [AmmoniaEye](https://github.com/oasisagritech/oasis-ammoniaeye) pod, which logs dissolved oxygen, pH, salinity and temperature and sounds an offline alarm when oxygen falls. Keep both devices on UTC time; their exports share the Oasis format and merge in [oasis-discovery](https://github.com/oasisagritech/oasis-discovery). The pond kit no longer lists its own oxygen probe, so only one oxygen design has to be validated.

A second research question for ponds: fish that are short of oxygen gather and gasp at the surface. The extractor already measures activity in the upper half of the image (`upper_half_activity`). Record a 30-second clip every 10 minutes from 03:00 to 07:00 (night needs the optional 850 nm illuminator), and compare upper-half activity with the pod's oxygen log for the same minutes. The question is whether surface activity rises before the pod's low-oxygen alarm. Treat it as untested: aerator bubbles and changing dawn light also change the upper half, and the virtual run below shows both are the main risks for these features.

## Field dataset and first study

A [virtual run of the first study](sim/README.md) on synthetic footage shows that aerator bubbles, changing daylight and a webcam that drops frames are the main risks for these features.

Use one short clip per observation with fixed duration and acquisition settings. Give every continuous recording session one group ID, including all clips cut from it. Retain original media. In a field log keyed by the exported SHA-256, record UTC start time, site, enclosure, species, age or life stage, device position, sensor settings, observer, label definition, timestamped evidence, and environmental measurements with units. Mark uncertain observations and keep them out of training. Record quiet periods and equipment-only backgrounds as controls. Have a second observer independently score a subset and report agreement.

With Python 3.10+ and the packages in requirements.txt, run the command above from this project folder for each clip, using a unique CSV filename. Then run `python evaluate.py clip1.csv clip2.csv clip3.csv clip4.csv` with your labeled files. The evaluator learns class averages from the other sessions, predicts each held-out clip, and prints class counts, the confusion matrix, per-class recall and false alerts per monitored hour. A false alert for a class is a clip predicted as that class whose observed label differs; the hours are the summed `duration_s` of the evaluated clips. Add `--predictions predictions.csv` to save the per-clip predictions. Collect each class in multiple sessions. Reserve an entire later enclosure or farm for final testing. Report class counts, confusion matrix, per-class recall and false alerts per monitored hour, with uncertainty estimated across independent enclosures. Save the protocol, feature code version, dataset hashes and split assignments alongside results.

For a larger pilot, keep acquisition on a Raspberry Pi and benchmark any trained model on the hardware you mean to use before buying it. A private Cloudflare R2 bucket could archive recordings by hash, with code and versioned protocols in GitHub. For sheep or camels, reuse the recording and evaluation workflow with fresh species-specific observations and independent validation.

## Tests

Run `pip install pytest` and then `python -m pytest`. GitHub Actions runs the same tests on Python 3.10 and 3.13 for every pull request.

## Open hardware

Version 0.1 of this design was certified by the Open Source Hardware Association (OSHWA) on 11 December 2026, with the ID [CA000082](https://certification.oshwa.org/ca000082.html). The certification covers version 0.1 only; a later version would need its own certification and ID. It is about openness, meaning that the files below let anyone study, build, change and sell the design. It says nothing about how well the monitor works.

**Certified files.** The certificate covers the design files as they were in this repository on 11 December 2026, at [commit 76738fe](https://github.com/oasisagritech/oasis-fish-monitoring/tree/76738fe8a8a8b1bc082c263f7ac4082d34636c47). The v0.1.0 release archive does not contain them. Later changes, on the main branch and in later releases, are not covered by the certificate.

The physical design is open source hardware. Everything needed to build, modify and distribute it is in this repository:

- `hardware/camera-mount.scad`: editable OpenSCAD source for the printable camera case, arm and tank-rim clamp (print in PETG, 0.2 mm, 4 walls, 30 % infill).
- `hardware/BOM.csv`: parts list for the tank kit and the pond kit, with part numbers, specifications, quantities and USD price ranges.
- `hardware/ASSEMBLY.md`: wiring table (Pi pins, DS18B20 probe with a 4.7 kΩ pull-up, camera cable), printing and mounting. [SETUP.md](SETUP.md) covers the software side. The kit page at https://oasisagritech.org/products/fish/ carries the same files.

[`okh.toml`](okh.toml) lists the same files in the machine-readable Open Know-How format, so that open hardware search engines and reviewers (for example under DIN SPEC 3105) can find them.

Status: research prototype. The mount has not yet been print-tested on a real tank, and no field study has been run.

## Cite

Haddad H. (2026). Fish activity monitor v0.2.0 [Software]. Oasis Agritech. https://doi.org/10.5281/zenodo.24847297

This DOI always resolves to the latest archived version.

## Use of AI

Much of this repository (code, designs and documentation) was produced with generative AI tools, including Anthropic's Claude, OpenAI Codex and Google Gemini, under the direction of the author. Check anything here before you rely on it. See [AI-USE.md](.github/AI-USE.md) and [how generative AI was used](https://oasisagritech.org/pricing/#ai).

## License

- Software (`monitor.py`, `evaluate.py`, `record.py`, tests): MIT, see [LICENSE](LICENSE).
- Hardware design files (`hardware/`): CERN Open Hardware Licence Version 2, Permissive (CERN-OHL-P-2.0), see [LICENSE-HARDWARE.txt](LICENSE-HARDWARE.txt).
- Documentation (this README, SETUP.md, protocols): Creative Commons Attribution 4.0 (CC BY 4.0), see [LICENSE-DOCS.txt](LICENSE-DOCS.txt).

Copyright (c) 2026 Hicham Haddad (Oasis Agritech).

The OSHW certification mark in `assets/` belongs to OSHWA and is used under its certification licence. It is not covered by the licences above.

The [`LICENSES/`](LICENSES/) folder and [`REUSE.toml`](REUSE.toml) record which licence covers each file, in the machine-readable [REUSE](https://reuse.software/) format. Security problems: see [SECURITY.md](.github/SECURITY.md). Contributions: see [CONTRIBUTING.md](.github/CONTRIBUTING.md).

## 3D-printable parts

OpenSCAD source and STL files are in [`hardware/`](hardware/). [Turn them in 3D](https://oasisagritech.org/designs/fish/). CAD only: not yet sliced, printed or fit-checked.
