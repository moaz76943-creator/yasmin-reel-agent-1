"""FFmpeg mastering: silence trim + loudnorm to -14 LUFS. No music ever."""
import json, re, subprocess
from pathlib import Path
from .config import TARGET_LUFS

def _run(cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True)

def measure_lufs(path: Path) -> float:
    r = subprocess.run(["ffmpeg", "-i", str(path), "-af",
                        "loudnorm=print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    if not m:
        raise RuntimeError("loudnorm measurement failed")
    return float(json.loads(m.group(0))["input_i"])

def master(src: Path, dst: Path) -> Path:
    dst.parent.mkdir(parents=True, exist_ok=True)
    af = ("silenceremove=start_periods=1:start_threshold=-45dB:"
          "stop_periods=-1:stop_threshold=-45dB:stop_duration=0.35,"
          f"loudnorm=I={TARGET_LUFS}:TP=-1.5:LRA=11,aresample=48000")
    _run(["ffmpeg", "-y", "-i", str(src), "-af", af, "-ac", "2", str(dst)])
    return dst

def silence_gaps(path: Path, noise_db: int = -40) -> list[float]:
    r = subprocess.run(["ffmpeg", "-i", str(path), "-af",
                        f"silencedetect=noise={noise_db}dB:d=0.1", "-f", "null", "-"],
                       capture_output=True, text=True, check=True)
    return [float(x) for x in re.findall(r"silence_duration: ([0-9.]+)", r.stderr)]
