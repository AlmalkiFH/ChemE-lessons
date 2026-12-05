#!/usr/bin/env python3
"""Render a lesson podcast script to audio/LNN.mp3 with Kokoro-82M (CPU, ONNX).

Script: src/podcast/LNN.txt, one turn per line:
    HOST: text            HOST[1.1]: text   (optional per-turn speed)
    ENGINEER: text        '||' inside a turn inserts a short dramatic pause
Both voices are American English: HOST = af_heart, ENGINEER = am_michael.

Rendering runs at roughly 1.3x real time on 2 CPU cores, so it is resumable: each turn
is cached as it finishes. Run it again until it prints DONE.
    python3 tools/podcast/render.py 9 --budget 500
Exit 0 = DONE, exit 3 = PARTIAL (run again).
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[2]
CACHE = Path(os.environ.get("EJ_TTS_CACHE", Path.home() / ".cache" / "ej-tts"))
VOICES = {"HOST": ("af_heart", 1.06), "ENGINEER": ("am_michael", 1.02)}
SR = 24000
TURN = re.compile(r"^(HOST|ENGINEER)(?:\[([\d.]+)\])?:\s*(.+)$")


def chime():
    def note(f, dur, amp):
        t = np.arange(int(SR * dur)) / SR
        return amp * np.exp(-t * 4.5) * np.minimum(1, t * 80) * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t))
    a, b = note(523.25, 0.9, 0.18), note(783.99, 1.3, 0.16)
    out = np.zeros(int(SR * 1.7))
    out[:len(a)] += a
    out[int(SR * 0.22):int(SR * 0.22) + len(b)] += b
    return out.astype(np.float32)


def silence(s):
    return np.zeros(int(SR * s), np.float32)


# Show name, spelled for the voice (Kokoro reads "Metis" as "MEH-riz"; this gives "MEE-tis").
SHOW_SPOKEN = "Chem-E Meetiss"
RENAME = [("Daily Chem-E", SHOW_SPOKEN), ("Daily ChE", SHOW_SPOKEN), ("ChE Metis", SHOW_SPOKEN),
          ("Chem-E Metis", SHOW_SPOKEN), ("ChE Mētis", SHOW_SPOKEN), ("Chem-E Mētis", SHOW_SPOKEN), ("See you tomorrow.", "See you in the next lesson.")]


def spoken(text):
    for old, new in RENAME:
        text = text.replace(old, new)
    return text


def parse(path):
    turns = []
    for n, ln in enumerate(spoken(path.read_text()).splitlines(), 1):
        if not ln.strip():
            continue
        m = TURN.match(ln.strip())
        if not m:
            sys.exit(f"{path.name}:{n}: line must start with HOST: or ENGINEER:")
        who, spd, text = m.groups()
        voice, speed = VOICES[who]
        turns.append((who, voice, float(spd) if spd else speed, [c.strip() for c in text.split("||") if c.strip()]))
    return turns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("number", type=int)
    ap.add_argument("--budget", type=float, default=500, help="seconds of rendering before stopping (resumable)")
    a = ap.parse_args()
    stem = f"L{a.number:02d}"
    script = ROOT / "src" / "podcast" / f"{stem}.txt"
    turns = parse(script)
    seg_dir = CACHE / "segments" / stem
    seg_dir.mkdir(parents=True, exist_ok=True)

    from kokoro_onnx import Kokoro
    k = Kokoro(str(CACHE / "kokoro-q8.onnx"), str(CACHE / "voices.npz"))
    t0, todo = time.time(), 0
    keys = []
    for who, voice, speed, chunks in turns:
        for chunk in chunks:
            key = hashlib.sha1(f"{voice}|{speed}|{chunk}".encode()).hexdigest()[:16]
            keys.append(key)
            f = seg_dir / f"{key}.npy"
            if f.exists():
                continue
            if time.time() - t0 > a.budget:
                todo += 1
                continue
            audio, sr = k.create(chunk, voice=voice, speed=speed, lang="en-us")
            assert sr == SR
            np.save(f, audio.astype(np.float32))
    if todo:
        print(f"PARTIAL: {todo} of {len(keys)} pieces left; run again")
        sys.exit(3)

    pieces, prev, i = [chime(), silence(0.35)], None, 0
    for who, voice, speed, chunks in turns:
        pieces.append(silence(0.38 if who != prev else 0.3))
        for j, _ in enumerate(chunks):
            if j:
                pieces.append(silence(0.42))
            pieces.append(np.load(seg_dir / f"{keys[i]}.npy"))
            i += 1
        prev = who
    pieces += [silence(0.5), chime()]
    wav = np.concatenate(pieces)
    out = ROOT / "audio" / f"{stem}.mp3"
    out.parent.mkdir(exist_ok=True)
    tmp = seg_dir / "full.wav"
    sf.write(tmp, wav, SR)
    meta_path = ROOT / "src" / f"{stem}.meta.json"
    meta = json.loads(meta_path.read_text())
    title = meta.get("title") or f"Lesson {a.number:02d}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp),
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ac", "1", "-ar", "24000",
                    "-codec:a", "libmp3lame", "-b:a", "48k",
                    "-metadata", f"title=Lesson {a.number:02d}", "-metadata", "artist=Engineering Judgment",
                    str(out)], check=True)
    tmp.unlink()
    meta["audio"] = {"file": f"audio/{stem}.mp3", "bytes": out.stat().st_size, "seconds": round(len(wav) / SR)}
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    print(f"DONE: {out.relative_to(ROOT)} {len(wav) / SR / 60:.1f} min, {out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
