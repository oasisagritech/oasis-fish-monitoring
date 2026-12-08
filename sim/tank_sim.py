"""Virtual first study for fish monitoring: can monitor.py's activity features tell observed feeding
from routine swimming and from other bursts of activity, across days that differ in aeration and
lighting?

Synthetic 320 x 180 grayscale tank footage (dark fish on a lighter tank, optional aerator bubbles
near the surface, optional daylight steps as clouds pass) is saved as .npy frame stacks and measured by the
unchanged monitor.measure. evaluate.py's own cross_validate (one day held out) scores the clips.
A second part runs record.record_usb against a stand-in camera that delivers fewer frames than
asked for, as webcams do in low light.

    python sim/tank_sim.py             # about a minute

The footage is a crude model, not a tank; see sim/README.md.
"""
import argparse
import json
import sys
import tempfile
import types
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import evaluate  # noqa: E402
import monitor  # noqa: E402

W, H, FPS, SECONDS = 320, 180, 15, 10
CLASSES = ("routine_swimming", "feeding_observed", "startle_not_feeding")
YY, XX = np.mgrid[0:H, 0:W]


def footage(rng, label, bubbles=False, flicker=0.0, fps=FPS, seconds=SECONDS, n_fish=12):
    """Frames (uint8) of one clip."""
    n = int(fps * seconds)
    base = 150 + rng.normal(0, 4, (H, W))                       # tank wall texture
    pos = np.column_stack([rng.uniform(20, W - 20, n_fish), rng.uniform(20, H - 20, n_fish)])
    speed = {"routine_swimming": 25, "feeding_observed": 60, "startle_not_feeding": 90}[label]   # px/s
    top = label == "feeding_observed"
    heading = rng.uniform(0, 2 * np.pi, n_fish)
    frames = np.empty((n, H, W), dtype=np.uint8)
    light = 1.0
    for k in range(n):
        heading += rng.normal(0, 0.3, n_fish)
        step = speed / fps * rng.uniform(0.5, 1.5, n_fish)
        pos += np.column_stack([np.cos(heading), np.sin(heading)]) * step[:, None]
        if top:                                                  # fish gather under the pellets
            pos[:, 1] += (30 - pos[:, 1]) * 0.05
        pos[:, 0] = np.clip(pos[:, 0], 10, W - 10)
        pos[:, 1] = np.clip(pos[:, 1], 8, H - 8)
        img = base.copy()
        for (x, y), hd in zip(pos, heading):
            c, s = np.cos(hd), np.sin(hd)
            y0, x0 = max(0, int(y) - 10), max(0, int(x) - 10)
            yy, xx = YY[y0:int(y) + 11, x0:int(x) + 11], XX[y0:int(y) + 11, x0:int(x) + 11]
            u, v = (xx - x) * c + (yy - y) * s, -(xx - x) * s + (yy - y) * c
            img[y0:int(y) + 11, x0:int(x) + 11][(u / 9) ** 2 + (v / 3.5) ** 2 <= 1] = 60
        if bubbles:                                              # aerator stone near the surface, left
            for _ in range(25):
                bx, by = rng.normal(60, 10), rng.uniform(5, 70)
                img[(XX - bx) ** 2 + (YY - by) ** 2 <= 4] = 235
        if flicker and rng.random() < flicker:                   # a cloud passes: daylight steps ~10%
            light = float(np.clip(light * rng.choice([0.9, 1.1]), 0.8, 1.2))
        frames[k] = np.clip(img * light, 0, 255).astype(np.uint8)
    return frames


def collect(setting, days=6, clips=3, seed=1):
    rng = np.random.default_rng(seed)
    rows = []
    with tempfile.TemporaryDirectory() as folder:
        for day in range(days):
            bubbles = setting["bubbles_by_day"][day % len(setting["bubbles_by_day"])]
            for k, label in enumerate(CLASSES * clips):
                path = Path(folder) / f"d{day}-{k}.npy"
                np.save(path, footage(rng, label, bubbles=bubbles, flicker=setting["flicker"]))
                row = dict(sha256=monitor.sha256_of(path), group=f"farm1-tank1-2027-01-0{day + 1}",
                           label=label, **monitor.measure(path, fps=FPS))
                row["_source"] = path.name
                rows.append(row)
    return rows


def score(rows):
    _, x, y, groups, durations = evaluate.prepare(rows)
    m = evaluate.metrics(list(y), list(evaluate.cross_validate(x, y, groups)), durations)
    return {"recall": m["recall"], "false_alerts_per_hour": m["false_alerts_per_hour"]}


SETTINGS = {
    "same conditions every day": {"bubbles_by_day": [False], "flicker": 0.0},
    "aerator on some days (bubbles near the surface)": {"bubbles_by_day": [False, True], "flicker": 0.0},
    "daylight steps as clouds pass (1 in 15 frames)": {"bubbles_by_day": [False], "flicker": 1 / 15},
}


# --- record_usb against a webcam that delivers fewer frames than asked -----------------------------
def record_usb_with_slow_camera(delivered_fps, asked_fps=FPS, seconds=SECONDS, seed=3):
    """Run the unchanged record.record_usb with a stand-in cv2 whose camera delivers
    `delivered_fps`. Returns what monitor.measure reports for the written clip and for the same
    scene recorded at the asked rate."""
    import record
    rng = np.random.default_rng(seed)
    scene = footage(rng, "routine_swimming", fps=delivered_fps, seconds=seconds)
    clock = {"t": 0.0}
    written = {}

    class Camera:
        def __init__(self, index):
            self.k = 0

        def isOpened(self):
            return True

        def set(self, prop, value):
            return True

        def read(self):
            clock["t"] += 1 / delivered_fps
            frame = scene[min(self.k, len(scene) - 1)]
            self.k += 1
            return True, np.repeat(frame[:, :, None], 3, axis=2)

        def release(self):
            pass

    class Writer:
        def __init__(self, path, fourcc, fps, size):
            written.update(path=path, fps=fps, frames=[])

        def write(self, frame):
            written["frames"].append(frame[:, :, 0])

        def release(self):
            pass

    fake = types.SimpleNamespace(VideoCapture=Camera, VideoWriter=Writer, VideoWriter_fourcc=lambda *c: 0,
                                 CAP_PROP_FRAME_WIDTH=3, CAP_PROP_FRAME_HEIGHT=4, CAP_PROP_FPS=5)
    saved_cv2, saved_time = sys.modules.get("cv2"), record.time
    sys.modules["cv2"] = fake
    record.time = types.SimpleNamespace(monotonic=lambda: clock["t"])
    try:
        args = types.SimpleNamespace(usb_index=0, width=W, height=H, fps=asked_fps, seconds=seconds)
        with tempfile.TemporaryDirectory() as folder:
            try:
                record.record_usb(Path(folder) / "clip.mp4", args)
            except OSError as refused:                 # the guard added after this study
                return {"asked_fps": asked_fps, "delivered_fps": delivered_fps, "refused": str(refused),
                        "frames_written": len(written["frames"])}
            stack = Path(folder) / "clip.npy"
            np.save(stack, np.array(written["frames"]))
            # the MP4 carries the writer's rate, so measure it at that rate
            as_written = monitor.measure(stack, fps=written["fps"])
            np.save(stack, footage(np.random.default_rng(seed), "routine_swimming", fps=asked_fps, seconds=seconds))
            honest = monitor.measure(stack, fps=asked_fps)
    finally:
        record.time = saved_time
        if saved_cv2 is None:
            sys.modules.pop("cv2", None)
        else:
            sys.modules["cv2"] = saved_cv2
    return {"asked_fps": asked_fps, "delivered_fps": delivered_fps, "refused": None,
            "frames_written": len(written["frames"]),
            "frame_rate_in_file": written["fps"], "duration_s_reported": as_written["duration_s"],
            "moving_fraction_slow_camera": as_written["moving_fraction"],
            "moving_fraction_at_asked_rate": honest["moving_fraction"]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--clips", type=int, default=3, help="clips per class per day")
    parser.add_argument("--output", type=Path, default=HERE / "results" / "tank_sim.json")
    args = parser.parse_args(argv)
    report = {"note": "Synthetic tank footage; not recordings.", "settings": {}}
    for name, setting in SETTINGS.items():
        r = score(collect(setting, clips=args.clips))
        report["settings"][name] = r
        rec = "  ".join(f"{c} {r['recall'][c]:.0%}" for c in CLASSES)
        print(f"{name:50s} recall: {rec}   false feeding alerts/h {r['false_alerts_per_hour']['feeding_observed']:.0f}")
    report["usb_slow_camera"] = {}
    for delivered in (10, 14.5):
        u = record_usb_with_slow_camera(delivered_fps=delivered)
        report["usb_slow_camera"][str(delivered)] = u
        if u["refused"]:
            print(f"USB camera asked for {u['asked_fps']} fps, delivered {delivered}: refused ({u['refused']})")
        else:
            print(f"USB camera asked for {u['asked_fps']} fps, delivered {delivered}: kept, file says "
                  f"{u['frame_rate_in_file']} fps, duration {u['duration_s_reported']:.1f} s of {SECONDS}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"wrote {args.output}")
    return report


if __name__ == "__main__":
    main()
