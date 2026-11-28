"""Pull the latest GitHub release of every Space Works repository into content/versions.json (needs the gh CLI).

    python3 scripts/sync_versions.py

The build reads versions.json, so product pages, structured data and llms.txt always show the real latest release.
"""
from pathlib import Path
import json
import subprocess

ROOT = Path(__file__).resolve().parent.parent
REPOS = {"hub": "SpaceWorks", "inventory": "SpaceWorks-Inventory", "machines": "SpaceWorks-Machines", "events": "SpaceWorks-Events",
         "bookings": "SpaceWorks-Bookings", "organization": "SpaceWorks-Organization", "workspace": "SpaceWorks-Workspace",
         "android": "SpaceWorks-Android", "ios": "SpaceWorks-iOS", "design": "SpaceWorks-Design-System"}


def latest(repo):
    result = subprocess.run(["gh", "release", "list", "-R", f"SpaceWorks-Labs/{repo}", "--exclude-drafts", "--exclude-pre-releases",
                             "-L", "1", "--json", "name,tagName,publishedAt"], capture_output=True, text=True)
    rows = json.loads(result.stdout or "[]") if result.returncode == 0 else []
    if not rows:
        return None
    tag = rows[0]["tagName"].lstrip("v").split("-")[0]
    return {"version": tag, "released": rows[0]["publishedAt"][:10], "tag": rows[0]["tagName"]}


versions = {key: latest(repo) for key, repo in REPOS.items()}
(ROOT / "content/versions.json").write_text(json.dumps(versions, indent=2) + "\n", encoding="utf-8")
for key, v in versions.items():
    print(f"{key:13} {v['version'] + '  ' + v['released'] if v else 'no release'}")
