"""Tell Bing, Yandex and other IndexNow engines about every URL in dist/sitemap.xml. Run after a deploy.

    npm run indexnow            # submits all URLs
    npm run indexnow -- --dry   # prints what would be sent
"""
from pathlib import Path
import json
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SITE = json.loads((ROOT / "content/site.json").read_text(encoding="utf-8"))
KEY, HOST = SITE.get("indexnow_key"), SITE["url"].split("/")[2]
if not KEY:
    sys.exit("Set indexnow_key in content/site.json, rebuild and deploy so the key file is live, then run this again.")
urls = [n.text for n in ET.parse(ROOT / "dist/sitemap.xml").iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
body = {"host": HOST, "key": KEY, "keyLocation": f"{SITE['url']}{KEY}.txt", "urlList": urls[:10000]}
if "--dry" in sys.argv:
    print(f"{len(body['urlList'])} URLs for {HOST}, key file {body['keyLocation']}")
    sys.exit(0)
result = subprocess.run(["curl", "-sS", "-o", "/dev/null", "-w", "%{http_code}", "-X", "POST", "https://api.indexnow.org/indexnow",
                         "-H", "Content-Type: application/json; charset=utf-8", "--data-binary", json.dumps(body)],
                        capture_output=True, text=True, check=True)
print(f"IndexNow answered {result.stdout} for {len(body['urlList'])} URLs (200 or 202 means accepted).")
