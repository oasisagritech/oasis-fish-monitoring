"""Checks on the virtual fish study (sim/tank_sim.py). Uses monitor.measure, evaluate.py and
record.record_usb unchanged."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tank_sim  # noqa: E402

S = tank_sim.SETTINGS


def recall(name):
    return tank_sim.score(tank_sim.collect(S[name], days=4, clips=1))["recall"]


def test_classes_separate_when_every_day_looks_the_same():
    assert min(recall("same conditions every day").values()) >= 0.75


def test_aerator_bubbles_on_some_days_break_it():
    assert min(recall("aerator on some days (bubbles near the surface)").values()) <= 0.5


def test_daylight_steps_cost_recall():
    r = recall("daylight steps as clouds pass (1 in 15 frames)")
    assert sum(r.values()) / len(r) < 0.7


def test_a_slow_usb_camera_clip_is_refused_not_mislabelled():
    u = tank_sim.record_usb_with_slow_camera(delivered_fps=10)
    assert u["refused"] and "10.0 frames per second of the 15" in u["refused"]


def test_a_camera_within_five_percent_is_kept():
    u = tank_sim.record_usb_with_slow_camera(delivered_fps=14.5)
    assert u["refused"] is None and u["frame_rate_in_file"] == 15
