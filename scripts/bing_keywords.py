"""Keyword research from the Bing Webmaster API, for the SEO routine in docs/seo/ROADMAP.md.

Usage:  BING_WEBMASTER_API_KEY=... python scripts/bing_keywords.py [docs/seo/keywords.txt] [seo-data]

For every seed and market it records Bing's exact and broad impressions over the last 13 weeks (GetKeyword)
and Bing's related keywords (GetRelatedKeywords), then writes seeds.csv, related.csv and relevant.csv
(related keywords filtered to the maker topics). The key comes only from the environment; never commit it.
ssl.bing.com drops connections at random, so each call retries, and every reply is cached in <out>/raw/,
so a stopped run picks up where it left off. Long-tail queries below Bing's reporting threshold come back as 0.
"""
import csv, datetime, json, os, pathlib, re, sys, time, urllib.error, urllib.parse, urllib.request

KEY = os.environ.get("BING_WEBMASTER_API_KEY") or sys.exit("Set BING_WEBMASTER_API_KEY first.")
API = "https://ssl.bing.com/webmaster/api.svc/json/"
END = datetime.date.today() - datetime.timedelta(days=1)
START = END - datetime.timedelta(weeks=13)
MARKETS = [("", ""), ("in", "en-IN"), ("us", "en-US"), ("gb", "en-GB")]  # "" = all markets
RELATED_MARKETS = MARKETS[:3]
TOPIC = re.compile(r"maker ?space|maker ?lab|maker ?faire|hacker ?space|hackspace|fab ?lab|fablab|fabrication lab|tinker|atal|"
                   r"tool (library|lending|checkout|crib|tracking)|library of things|lending library|3d print|print farm|laser cut|"
                   r"lab (equipment|inventory|management)|equipment (check|track|booking|management|inventory|list)|asset (track|management)|"
                   r"inventory (management|tracking|software|system)|hackathon|coworking", re.I)
NOISE = re.compile(r"booking\.com|hotel|movie|bambu|makerworld|maker world|makers world|login|careers|jobs?\b|salary|share price", re.I)

seeds_file = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "docs/seo/keywords.txt")
out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "seo-data")
raw = out / "raw"
raw.mkdir(parents=True, exist_ok=True)
seeds = [k for k in (line.strip() for line in seeds_file.read_text(encoding="utf-8").splitlines()) if k and not k.startswith("#")]


def call(method, q, country, language):
    slug = re.sub(r"\W+", "_", q)
    cache = raw / f"{method}_{START}_{slug}_{country or 'all'}.json"
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    qs = urllib.parse.urlencode({"apikey": KEY, "q": q, "country": country, "language": language,
                                 "startDate": f"{START}T00:00:00", "endDate": f"{END}T00:00:00"})
    for attempt in range(8):
        try:
            req = urllib.request.Request(f"{API}{method}?{qs}", headers={"User-Agent": "curl/8.0"})
            body = urllib.request.urlopen(req, timeout=40).read().decode("utf-8")
            data = json.loads(body)
            if not isinstance(data, dict) or "ErrorCode" in data:
                raise ValueError("Bing returned an error body")
            cache.write_text(body, encoding="utf-8")
            return data
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403):  # bad request or key: retrying will not help, and the URL holds the key
                sys.exit(f"Bing API refused {method} with HTTP {e.code}; check BING_WEBMASTER_API_KEY and the parameters.")
            time.sleep(1.5 * (attempt + 1))
        except Exception:
            time.sleep(1.5 * (attempt + 1))
    print(f"gave up: {method} {q!r} {country or 'all'}", flush=True)
    return None


with open(out / "seeds.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["keyword", "market", "exact_impressions_13wk", "broad_impressions_13wk"])
    for kw in seeds:
        for country, language in MARKETS:
            reply = call("GetKeyword", kw, country, language)
            k = (reply or {}).get("d") or {}
            w.writerow([kw, country or "all", k.get("Impressions", 0) if reply else "error", k.get("BroadImpressions", 0) if reply else "error"])
        print("seed", kw, flush=True)

related = {}
for kw in seeds:
    for country, language in RELATED_MARKETS:
        for r in ((call("GetRelatedKeywords", kw, country, language) or {}).get("d") or []):
            key = (r["Query"].lower(), country or "all")
            if key not in related or r.get("Impressions", 0) > related[key][0]:
                related[key] = (r.get("Impressions", 0), r.get("BroadImpressions", 0), kw)
    print("related", kw, flush=True)

rows = sorted(related.items(), key=lambda x: -x[1][0])
head = ["keyword", "market", "exact_impressions_13wk", "broad_impressions_13wk", "from_seed"]
for name, keep in (("related.csv", lambda q: True), ("relevant.csv", lambda q: TOPIC.search(q) and not NOISE.search(q))):
    with open(out / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows([q, m, i, b, s] for (q, m), (i, b, s) in rows if keep(q))
print(f"Done ({START} to {END}): {out / 'seeds.csv'}, {out / 'related.csv'}, {out / 'relevant.csv'}", flush=True)
