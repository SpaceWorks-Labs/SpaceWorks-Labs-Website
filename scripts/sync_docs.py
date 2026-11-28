"""Vendor the public docs of every Space Works repository into vendor/docs/, at pinned commits.

    python3 scripts/sync_docs.py            # re-fetch the commits in content/docs.lock.json
    python3 scripts/sync_docs.py --update   # move every product to the latest commit of its ref

Only files matched by content/docs.json are kept, plus the images those files reference.
"""
from pathlib import Path, PurePosixPath
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "content/docs.json").read_text(encoding="utf-8"))
LOCK_PATH = ROOT / "content/docs.lock.json"
VENDOR = ROOT / "vendor/docs"
ORG = "SpaceWorks-Labs"
IMAGE = re.compile(r'!\[[^\]]*\]\(\s*<?([^)\s>]+)>?|<img[^>]+src="([^"]+)"')
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
MAX_IMAGE = 1_500_000


def get(url, binary=False):
    """Fetch with curl, which uses the system certificate store on every platform."""
    command = ["curl", "-fsSL", "--retry", "2", "-A", "spaceworks-site-docs-sync", url]
    if os.environ.get("GITHUB_TOKEN"):
        command[1:1] = ["-H", "Authorization: Bearer " + os.environ["GITHUB_TOKEN"]]
    body = subprocess.run(command, check=True, capture_output=True, timeout=300).stdout
    return body if binary else json.loads(body)


def matches(path, pattern):
    """Glob match where `*` never crosses a `/`."""
    parts, wanted = PurePosixPath(path).parts, PurePosixPath(pattern).parts
    return len(parts) == len(wanted) and PurePosixPath(path).match(pattern)


def patterns(product):
    return [f for section in product["sections"] for f in section["files"]]


def sync(product, pin):
    url = f"https://codeload.github.com/{ORG}/{product['repo']}/tar.gz/{pin['sha']}"
    with tempfile.NamedTemporaryFile(suffix=".tar.gz") as archive:
        archive.write(get(url, binary=True))
        archive.flush()
        with tarfile.open(archive.name) as tar:
            members = {m.name.split("/", 1)[1]: m for m in tar.getmembers() if m.isfile() and "/" in m.name}
            members = {k: v for k, v in members.items() if not PurePosixPath(k).is_absolute() and ".." not in PurePosixPath(k).parts}
            docs = sorted(p for p in members if any(matches(p, w) for w in patterns(product)))
            target = VENDOR / product["key"]
            shutil.rmtree(target, ignore_errors=True)
            images = set()
            for path in docs:
                text = tar.extractfile(members[path]).read()
                out = target / path
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(text)
                for groups in IMAGE.findall(text.decode("utf-8", "replace")):
                    ref = (groups[0] or groups[1]).split("#")[0]
                    if not ref or "://" in ref or ref.startswith(("//", "data:")):
                        continue
                    if ref.startswith("/"):  # an app's own public/ folder, e.g. /screens/x.webp
                        resolved = "public" + ref
                    else:
                        resolved = os.path.normpath(str(PurePosixPath(path).parent / ref)).replace(os.sep, "/")
                    if resolved in members and PurePosixPath(resolved).suffix.lower() in IMAGE_EXT \
                            and members[resolved].size <= MAX_IMAGE:
                        images.add(resolved)
            for path in sorted(images):
                out = target / path
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(tar.extractfile(members[path]).read())
    print(f"{product['key']}: {len(docs)} docs, {len(images)} images at {pin['sha'][:10]}")


def main():
    update = "--update" in sys.argv
    lock = json.loads(LOCK_PATH.read_text(encoding="utf-8")) if LOCK_PATH.exists() else {}
    for product in CONFIG["products"]:
        if update or product["key"] not in lock:
            commit = get(f"https://api.github.com/repos/{ORG}/{product['repo']}/commits/{product['ref']}")
            lock[product["key"]] = {"repo": product["repo"], "ref": product["ref"], "sha": commit["sha"],
                                    "date": commit["commit"]["committer"]["date"][:10]}
        sync(product, lock[product["key"]])
    LOCK_PATH.write_text(json.dumps(lock, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
