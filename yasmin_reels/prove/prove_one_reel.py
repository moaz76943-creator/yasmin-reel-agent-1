"""Prove-one-reel: frozen slots, one reel, independent critique decides.

Audio here is a deterministic test signal, NOT a human voice. The reel
therefore cannot pass the voice/rights gate until an owned Arabic voice
exists and the owner listens. This script proves the pipeline, not approval.
"""
import argparse, json, subprocess
from pathlib import Path
from ..audio.audio_first_timeline import trim_silence, build_timeline, save_timeline
from ..audio_master import master, measure_lufs, silence_gaps
from ..qa.shift_left_runner import stage1_script, stage2_audio, stage3_render
from ..render.atomic_io import atomic_publish, temp_path
from ..render.engine import render_video, unknown_glyphs
from ..rights.asset_manifest import CURRENT, check_manifest

HOOK = "ليش أول ثانية بالساعة بتطول؟"
OPTIONS = ["بطارية", "عينك", "دماغك"]
ANSWER_TERMS = ["كرونوستاسيس", "يملأ", "فجوة"]
REVEAL_TEXT = "دماغك يملأ فجوة حركة العين"
SENTENCES = [
    "ليش أول ثانية بالساعة بتطول أكثر من كل الثواني بعدها؟",
    "هل السبب بطارية الساعة أم عينك أم دماغك نفسه؟",
    "انظر فجأة إلى عقرب الثواني دون أي تحذير مسبق أبدا.",
    "ستشعر أن أول حركة تأخرت بشكل غريب وغير طبيعي فعلا.",
    "عينك تقفز بسرعة كبيرة بين النقاط المختلفة حولك كل لحظة.",
    "أثناء القفزة يوقف دماغك الصورة مؤقتا حتى يحميك من التشويش.",
    "ثم يعيد تركيب المشهد كاملا كأنه لم ينقطع أبدا.",
    "فيبدو الزمن أطول عند أول نظرة مركزة على الساعة.",
    "وكلما كررت النظرة بسرعة زاد هذا الشعور الغريب عندك أكثر.",
    "دماغك لا يسجل الزمن كما هو بل كما يفسره.",
    "هذا هو الكرونوستاسيس ودماغك يملأ فجوة حركة العين كاملة.",
    "جربها الآن بنفسك واكتب كم ثانية شعرت بها فعلا اليوم.",
]
REVEAL_INDEX = 10
BOXES = [{"label": "title", "x": 90, "y": 300, "w": 810, "h": 240},
         {"label": "options", "x": 70, "y": 1140, "w": 830, "h": 130},
         {"label": "caption", "x": 80, "y": 1330, "w": 820, "h": 150}]

def synth_sentence_audio(out: Path, gap=1.2):
    """Test signal with sentence pulses and real silence gaps to trim."""
    parts = []
    for i in range(len(SENTENCES)):
        f = 150 + i * 12
        secs = len(SENTENCES[i].split()) / 155 * 60
        parts.append(f"sine=frequency={f}:duration={secs:.3f}")
    filt = ";".join(f"[{i}]" for i in range(len(parts)))
    inputs = []
    for p in parts:
        inputs += ["-f", "lavfi", "-i", p]
    # interleave silence via concat of tone+silence pairs
    fc, labels = [], []
    for i in range(len(parts)):
        fc.append(f"[{i}:a]volume=0.4[t{i}]")
        fc.append(f"anullsrc=r=48000:cl=mono,atrim=0:{gap}[g{i}]")
        labels += [f"[t{i}]", f"[g{i}]"]
    fc.append("".join(labels) + f"concat=n={len(labels)}:v=0:a=1[out]")
    subprocess.run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(fc),
                    "-map", "[out]", "-ar", "48000", str(out)],
                   check=True, capture_output=True)
    return out

def run(out_dir: Path) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    script = " ".join(SENTENCES)
    s1 = stage1_script(script, HOOK, ANSWER_TERMS, BOXES)
    glyphs = unknown_glyphs(script + HOOK + REVEAL_TEXT)
    raw = synth_sentence_audio(out_dir / "voice-raw.wav")
    trimmed = trim_silence(raw, out_dir / "voice-trimmed.wav",
                           reveal_at=REVEAL_INDEX * 5.8)
    # segment count must equal sentences; merge/split guard
    segs = trimmed["segments"]
    if len(segs) != len(SENTENCES):
        raise RuntimeError(f"segments {len(segs)} != sentences {len(SENTENCES)}")
    timeline = build_timeline(SENTENCES, segs, REVEAL_INDEX)
    save_timeline(timeline, out_dir / "timeline.json")
    audio = master(out_dir / "voice-trimmed.wav", out_dir / "voice-master.wav")
    lufs = measure_lufs(audio)
    gaps = silence_gaps(audio)
    silence_share = round(sum(gaps) / timeline["duration"], 4)
    s2 = stage2_audio(timeline, lufs, silence_share)
    final = out_dir / "reel-001.mp4"
    tmp = temp_path(final)
    render_video(timeline, HOOK, OPTIONS, REVEAL_TEXT, audio, tmp)
    atomic_publish(tmp, final)
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
    from qa_gate import check as qa_check
    (out_dir / "script.txt").write_text(script, encoding="utf-8")
    qa = qa_check(final, out_dir / "script.txt")
    s3 = stage3_render(qa)
    rights = check_manifest(CURRENT)
    report = {"reel": str(final), "duration": timeline["duration"],
              "reveal_sec": timeline["reveal_sec"], "lufs": round(lufs, 2),
              "silence_share": silence_share, "unknown_glyphs": glyphs,
              "stage1": s1, "stage2": s2, "stage3": s3, "qa": qa,
              "rights": rights,
              "voice": "TEST SIGNAL, NOT HUMAN VOICE - NOT_CLEARED",
              "scaling_frozen": True,
              "send_eligible": False}
    (out_dir / "prove-one-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="output/prove-one")
    args = ap.parse_args()
    print(json.dumps(run(Path(args.out)), ensure_ascii=False, indent=2))
