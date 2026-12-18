"""End-to-end demo pipeline: script -> audio -> align -> render -> QA assets."""
import argparse, json
from pathlib import Path
from .aligner import align_proportional, caption_html
from .audio_master import master
from .carousel_builder import build_carousel, platform_posts
from .config import check_text
from .fallback_render import render_frames, encode, scene_plan
from .tts_router import synthesize

HOOK = "لماذا تنسى الكلمة وهي على طرف لسانك؟"
SCRIPT = ("لماذا تنسى الكلمة وهي على طرف لسانك؟ لأن دماغك وجد المعنى "
          "وتعثر في الصوت. تذكر أول حرف وستعود الكلمة غالبا.")

def run_demo(out: Path, duration: float = 10.0) -> dict:
    if check_text(SCRIPT):
        raise ValueError("banned words in script")
    out.mkdir(parents=True, exist_ok=True)
    (out / "script.txt").write_text(SCRIPT, encoding="utf-8")
    raw = synthesize(SCRIPT, out / "voice-raw.wav", seconds=duration)
    audio = master(raw, out / "voice-master.wav")
    words = align_proportional(SCRIPT, duration - 0.4, start=0.2)
    (out / "captions.html").write_text(caption_html(words), encoding="utf-8")
    frames = render_frames(HOOK, words, duration, out / "frames")
    reel = encode(out / "frames", audio, out / "reel.mp4")
    slides = build_carousel([(HOOK, SCRIPT), ("الحل", "تذكر أول حرف من الكلمة")],
                            out / "carousel")
    posts = platform_posts(HOOK, SCRIPT)
    (out / "posts.json").write_text(json.dumps(posts, ensure_ascii=False, indent=2),
                                    encoding="utf-8")
    return {"reel": str(reel), "frames": frames, "cuts": scene_plan(duration),
            "slides": [str(s) for s in slides], "words": len(words)}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--demo", action="store_true")
    ap.add_argument("--out", default="output/demo"); args = ap.parse_args()
    print(json.dumps(run_demo(Path(args.out)), ensure_ascii=False, indent=2))
