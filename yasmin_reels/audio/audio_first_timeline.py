"""Audio-first timeline: voice first, trim silence, derive scene times.

Never stretch audio (no atempo). If trimmed audio is under target, the
caller must lengthen the script and regenerate.
"""
import json, re, subprocess
from pathlib import Path

def probe_duration(path) -> float:
    r = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries",
                        "format=duration", "-of", "csv=p=0", str(path)],
                       check=True, capture_output=True, text=True)
    return float(r.stdout.strip())

def speech_segments(path, noise_db=-40, min_silence=0.25):
    """Return [(start,end)] speech spans from ffmpeg silencedetect."""
    dur = probe_duration(path)
    r = subprocess.run(["ffmpeg", "-i", str(path), "-af",
                        f"silencedetect=noise={noise_db}dB:d={min_silence}",
                        "-f", "null", "-"], capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r.stderr)]
    spans, cur = [], 0.0
    for s, e in zip(starts, ends + [dur] * (len(starts) - len(ends))):
        if s > cur:
            spans.append((cur, s))
        cur = max(cur, e)
    if cur < dur:
        spans.append((cur, dur))
    return [(round(a, 3), round(b, 3)) for a, b in spans if b - a > 0.05]

def trim_silence(src, dst, keep_gap=0.18, reveal_gap=0.32, reveal_at=None):
    """Concat speech spans keeping small gaps; longer breath before reveal."""
    spans = speech_segments(src)
    if not spans:
        raise RuntimeError("no speech detected")
    parts, timeline, t = [], [], 0.0
    for i, (a, b) in enumerate(spans):
        gap = 0.0 if i == 0 else (reveal_gap if reveal_at is not None
                                  and a >= reveal_at and spans[i-1][1] < reveal_at
                                  else keep_gap)
        parts.append((a, b, gap))
        timeline.append({"start": round(t + gap, 3),
                         "end": round(t + gap + (b - a), 3),
                         "src_start": a, "src_end": b})
        t += gap + (b - a)
    filt, labels = [], []
    for i, (a, b, gap) in enumerate(parts):
        filt.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,"
                    f"adelay={int(gap*1000)}:all=1[s{i}]")
        labels.append(f"[s{i}]")
    filt.append("".join(labels) + f"concat=n={len(parts)}:v=0:a=1[out]")
    Path(dst).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-i", str(src), "-filter_complex",
                    ";".join(filt), "-map", "[out]", "-ar", "48000", str(dst)],
                   check=True, capture_output=True)
    return {"duration": round(probe_duration(dst), 3), "segments": timeline}

def build_timeline(sentences, segment_times, reveal_index):
    """Map sentences onto measured segment times (audio is the clock)."""
    if len(sentences) != len(segment_times):
        raise ValueError("sentence/segment count mismatch: regenerate per sentence")
    scenes = [{"index": i, "text": s, "start": seg["start"], "end": seg["end"]}
              for i, (s, seg) in enumerate(zip(sentences, segment_times))]
    return {"scenes": scenes,
            "reveal_sec": scenes[reveal_index]["start"],
            "duration": scenes[-1]["end"]}

def save_timeline(timeline, path):
    Path(path).write_text(json.dumps(timeline, ensure_ascii=False, indent=2),
                          encoding="utf-8")
