"""Rights manifest: fail-closed. Any UNKNOWN layer blocks production use."""
import json
from pathlib import Path

LAYERS = ("code", "weights", "training_data", "voice_consent", "assets", "fonts")
CLEARED = {"MIT", "Apache-2.0", "BSD-2", "BSD-3", "ISC", "CC0-1.0", "OFL-1.1",
           "OWNED", "PUBLIC-DOMAIN"}

def check_manifest(manifest: dict) -> dict:
    problems = []
    for name, layers in manifest.get("assets", {}).items():
        for layer in LAYERS:
            v = layers.get(layer, "UNKNOWN")
            if v not in CLEARED:
                problems.append(f"{name}.{layer}={v}")
    return {"pass": not problems, "problems": problems}

def load_and_check(path) -> dict:
    return check_manifest(json.loads(Path(path).read_text(encoding="utf-8")))

# Honest current state: test-tone pipeline only; no Arabic voice is cleared.
CURRENT = {"assets": {
    "render-engine-pillow-raqm": {"code": "MIT", "weights": "OWNED",
        "training_data": "OWNED", "voice_consent": "OWNED",
        "assets": "OWNED", "fonts": "OFL-1.1"},
    "arabic-voice": {"code": "UNKNOWN", "weights": "UNKNOWN",
        "training_data": "UNKNOWN", "voice_consent": "UNKNOWN",
        "assets": "OWNED", "fonts": "OFL-1.1"},
}}
