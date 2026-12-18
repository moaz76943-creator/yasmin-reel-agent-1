"""Pluggable TTS router. No provider is production-approved by default:
each needs layered-rights proof + measured Arabic + owner listening."""
import subprocess
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class Provider:
    name: str; tier: int; enabled: bool; note: str

PROVIDERS = {
    "habibi": Provider("habibi", 1, False, "GPU Arabic; rights per variant unresolved"),
    "audar": Provider("audar", 1, False, "rights unresolved"),
    "qwen3": Provider("qwen3", 1, False, "Apache-2.0; Arabic quality unmeasured here"),
    "kokoro": Provider("kokoro", 1, False, "Apache-2.0; no proven Arabic"),
    "piper": Provider("piper", 2, False, "DISABLED: A5 conflict, owner must resolve"),
    "edge": Provider("edge", 3, False, "test only, external service warning"),
    "test-tone": Provider("test-tone", 9, True, "pipeline test only, NOT a voice"),
}

def synthesize(text: str, out: Path, provider: str = "test-tone", seconds: float = 10.0) -> Path:
    p = PROVIDERS.get(provider)
    if p is None:
        raise ValueError(f"unknown provider {provider}")
    if not p.enabled:
        raise RuntimeError(f"provider {provider} disabled: {p.note}")
    out.parent.mkdir(parents=True, exist_ok=True)
    # Deterministic non-musical test signal with word-like pulses (not speech).
    expr = "0.35*sin(2*PI*180*t)*(0.6+0.4*sin(2*PI*2*t))"
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i",
                    f"aevalsrc={expr}:s=48000:d={seconds}",
                    "-ac", "1", str(out)], check=True, capture_output=True)
    return out
