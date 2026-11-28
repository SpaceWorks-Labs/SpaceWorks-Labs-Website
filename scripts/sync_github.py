"""Pull the GitHub star and fork counts of the Space Works platform repository into content/github.json (needs the gh CLI).

    python3 scripts/sync_github.py

Run before every deploy (npm run deploy does). The page's CSP blocks browser calls to api.github.com, so the counts are
baked in at build time. If gh fails, the last saved counts stay.
"""
from datetime import date
from pathlib import Path
import json
import subprocess

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content/github.json"
REPO = "SpaceWorks-Labs/SpaceWorks"

result = subprocess.run(["gh", "api", f"repos/{REPO}", "--jq", "{stars: .stargazers_count, forks: .forks_count}"],
                        capture_output=True, text=True)
if result.returncode != 0:
    print(f"github: kept {OUT.name} ({result.stderr.strip() or 'gh failed'})")
else:
    counts = json.loads(result.stdout)
    OUT.write_text(json.dumps({"repo": REPO, **counts, "checked": date.today().isoformat()}, indent=2) + "\n", encoding="utf-8")
    print(f"github: {counts['stars']} stars, {counts['forks']} forks")
