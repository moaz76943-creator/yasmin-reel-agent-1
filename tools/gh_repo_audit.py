"""GitHub REST audit: stars, last push, LICENSE. No token, UNKNOWN on failure.
Usage: python3 tools/gh_repo_audit.py owner/repo [owner/repo...]"""
import json, sys, urllib.request, urllib.error

def audit(repo):
    out = {"repo": repo, "stars": "UNKNOWN", "pushed_at": "UNKNOWN", "license": "UNKNOWN"}
    for path, key in [(f"https://api.github.com/repos/{repo}", None)]:
        try:
            req = urllib.request.Request(path, headers={"User-Agent": "yasmin-reel-agent-1",
                                                        "Accept": "application/vnd.github+json"})
            with urllib.request.urlopen(req, timeout=10) as r:
                d = json.load(r)
            out["stars"] = d.get("stargazers_count", "UNKNOWN")
            out["pushed_at"] = d.get("pushed_at", "UNKNOWN")
            out["license"] = (d.get("license") or {}).get("spdx_id", "UNKNOWN")
        except Exception as e:
            out["error"] = type(e).__name__
    return out

if __name__ == "__main__":
    print(json.dumps([audit(r) for r in sys.argv[1:]], ensure_ascii=False, indent=1))
