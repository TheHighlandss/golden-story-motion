"""Suggest a tempo and export a fixed-tempo frame grid with nearby audio attacks."""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess

import numpy as np

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("audio", type=Path)
parser.add_argument("--duration", type=float, required=True, help="Seconds from the beginning")
parser.add_argument("--fps", type=int, default=60)
parser.add_argument("--bpm", type=float, help="Known tempo. Without it, estimate between 80 and 170 BPM")
parser.add_argument("--offset-ms", type=float, default=0, help="Time of the first grid line in milliseconds")
parser.add_argument("--out", type=Path, help="New JSON file, defaults to stdout")
args = parser.parse_args()
if not (0 < args.duration <= 3600 and 0 <= args.offset_ms < args.duration * 1000 and 0 < args.fps <= 240):
    parser.error("Check duration (0–3600 s), offset and fps")
if args.bpm is not None and not 1 <= args.bpm <= 500:
    parser.error("Check BPM")
if args.out and args.out.exists():
    parser.error("Choose a new --out file")

rate, window, hop = 24000, 1200, 120
raw = subprocess.check_output([os.getenv("FFMPEG", "ffmpeg"), "-v", "error", "-i", args.audio,
                               "-t", str(args.duration), "-map", "0:a:0", "-ac", "1", "-ar", str(rate),
                               "-f", "f32le", "-"])
samples = np.frombuffer(raw, np.float32)
if len(samples) < max(2 * rate, int(args.duration * rate) - rate * .03):
    parser.error("Need at least two seconds and enough audio for the requested duration")

# Overlap one spectrum at block boundaries so positive differences stay continuous.
windows = np.lib.stride_tricks.sliding_window_view(samples, window)[::hop]
taper = np.hanning(window)
flux = []
for start in range(0, len(windows) - 1, 512):
    block = windows[start:start + 513] * taper
    spectrum = np.log(.7 + np.abs(np.fft.rfft(block, axis=1)[:, :400]))
    flux.append(np.maximum(0, np.diff(spectrum, axis=0)).mean(axis=1))
envelope = np.concatenate(flux)
if np.max(envelope) < 1e-6:
    parser.error("No measurable attacks")
centered = envelope - envelope.mean()
energy = np.dot(centered, centered)
if energy <= 0:
    parser.error("No rhythmic variation")
steps = rate / hop
scores = [(float(np.dot(centered[:-lag], centered[lag:]) / energy), lag)
          for lag in range(math.ceil(steps * 60 / 170), math.floor(steps * 60 / 80) + 1)]
score, lag = max(scores)
estimated = round(60 * steps / lag, 3)
bpm = args.bpm or estimated
peak = np.flatnonzero((envelope[1:-1] >= envelope[:-2]) & (envelope[1:-1] > envelope[2:])
                      & (envelope[1:-1] >= np.percentile(envelope, 72))) + 1
times = ((peak + .5) * hop + window / 2) / rate

def frame(t):
    return math.floor(t * args.fps + .5)

grid = []
for index in range(math.ceil(args.duration * bpm / 60)):
    t = args.offset_ms / 1000 + index * 60 / bpm
    if frame(t) >= frame(args.duration):
        break
    row = {"beat": index, "seconds": round(t, 6), "frame": frame(t), "nearby_attack": None}
    a, b = times.searchsorted([t - .05, t + .05])
    if b > a:
        nearest = times[a:b][np.argmin(abs(times[a:b] - t))]
        row["nearby_attack"] = frame(nearest)
    grid.append(row)
report = {"estimated_bpm": estimated, "autocorrelation": round(score, 4), "bpm": bpm,
          "offset_ms": args.offset_ms, "fps": args.fps, "duration": args.duration, "grid": grid}
payload = json.dumps(report, indent=2)
if args.out:
    with args.out.open("x", encoding="utf8") as out:
        print(payload, file=out)
    print("Candidate BPM", estimated, "used", bpm, "lines", len(grid))
else:
    print(payload)
