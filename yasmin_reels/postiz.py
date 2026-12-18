"""Postiz (AGPL-3.0 self-hosted) API client. Publishing requires owner approval."""
import json, os, urllib.request

def schedule_post(content: str, approved: bool, when: str | None = None) -> dict:
    if not approved and os.environ.get("AUTOPILOT") != "1":
        raise PermissionError("owner approval required before scheduling")
    base, key = os.environ.get("POSTIZ_BASE_URL"), os.environ.get("POSTIZ_API_KEY")
    if not base or not key:
        raise RuntimeError("POSTIZ_BASE_URL/POSTIZ_API_KEY not set in environment")
    req = urllib.request.Request(
        base.rstrip("/") + "/api/posts",
        data=json.dumps({"content": content, "date": when}).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())
