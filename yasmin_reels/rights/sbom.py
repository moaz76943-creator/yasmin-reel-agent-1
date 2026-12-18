"""Asset SBOM + blocked-artifact fingerprints.

No asset ships without an SBOM line per layer (fonts, icons, background,
voice) at 100% CLEARED. A failed final (<70) is fingerprinted into a
blocked registry so it can never be silently re-uploaded.
"""
import hashlib
import json
from pathlib import Path
from .asset_manifest import check_manifest


def build_sbom(manifest):
    result = check_manifest(manifest)
    return {"assets": manifest.get("assets", {}),
            "cleared": result["pass"], "problems": result["problems"]}


def fingerprint(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class BlockedRegistry:
    def __init__(self, path):
        self.path = Path(path)
        self.data = json.loads(self.path.read_text()) if self.path.exists() else {}

    def block(self, path, score, reason):
        if score >= 70:
            return {"blocked": False, "reason": "score >=70 not auto-blocked"}
        fp = fingerprint(path)
        self.data[fp] = {"score": score, "reason": reason, "file": Path(path).name}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, ensure_ascii=False, indent=2))
        return {"blocked": True, "sha256": fp}

    def is_blocked(self, path):
        return fingerprint(path) in self.data
