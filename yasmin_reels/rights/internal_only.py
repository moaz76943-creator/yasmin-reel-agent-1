"""INTERNAL_ONLY marking + publish block for NOT_CLEARED voices (670 Q4-6).
Supertonic M3 etc. may time animatics; publishing them is physically blocked."""
from __future__ import annotations
import hashlib, json
from pathlib import Path

def mark(path, provider, rights):
    p = Path(path)
    meta = {"provider": provider, "rights": rights,
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None,
            "internal_only": rights != "CLEARED"}
    side = p.with_suffix(p.suffix + ".rights.json")
    side.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    return meta

def publish_allowed(path, owner_approved_sha=None):
    p = Path(path)
    side = p.with_suffix(p.suffix + ".rights.json")
    if not side.exists():
        return {"pass": False, "reason": "no_rights_sidecar_fail_closed"}
    meta = json.loads(side.read_text(encoding="utf-8"))
    if meta.get("internal_only"):
        return {"pass": False, "reason": "INTERNAL_ONLY_not_cleared"}
    if owner_approved_sha != meta.get("sha256"):
        return {"pass": False, "reason": "owner_approval_sha_mismatch"}
    return {"pass": True, "sha256": meta["sha256"]}
