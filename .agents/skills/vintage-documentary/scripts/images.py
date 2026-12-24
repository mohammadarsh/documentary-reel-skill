"""Find and download archival images from Wikimedia Commons, with licence info.
  python3 images.py search "Tokyo 1945" "Hirohito portrait"      -> candidates (title, size, licence, date)
  python3 images.py fetch PROJECT want.json                        -> PROJECT/img/<key>.jpg + PROJECT/credits.json
  python3 images.py sheet PROJECT                                  -> PROJECT/sources_sheet.jpg
want.json: {"key": "Exact File Title.jpg", ...}  (titles exactly as search printed them)
Search one subject per query; Commons search is literal, so try 2-3 phrasings if a query returns nothing.
"""
import sys, os, json, re, time, io, urllib.request, urllib.parse
from PIL import Image, ImageDraw

API = "https://commons.wikimedia.org/w/api.php?"
UA = {"User-Agent": "vintage-documentary-skill/1.0 (archival image lookup for documentary editing)"}

def get(url, tries=6, raw=False):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                b = r.read(); return b if raw else json.loads(b)
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500: time.sleep(6 * (i + 1)); continue
            raise
        except Exception:
            time.sleep(4 * (i + 1))
    raise SystemExit("network error: cannot reach commons.wikimedia.org from this shell")

def clean(s): return re.sub(r"<[^>]+>", "", s or "").strip()[:60]

def info(params):
    q = {"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": "2400"}; q.update(params)
    for i in range(5):
        r = get(API + urllib.parse.urlencode(q))
        if "error" not in r: return r.get("query", {}).get("pages", {})
        print("  (commons busy, retrying:", r["error"].get("code"), ")"); time.sleep(8 * (i + 1))
    print("  commons search unavailable right now - try again in a minute"); return {}

def search(queries, n=10):
    for q in queries:
        print(f"## {q}")
        pages = info({"generator": "search", "gsrsearch": q + " filetype:bitmap", "gsrnamespace": "6", "gsrlimit": str(n)})
        rows = sorted(pages.values(), key=lambda p: p.get("index", 99))
        k = 0
        for p in rows:
            ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
            if ii.get("width", 0) < 800: continue
            lic = clean(md.get("LicenseShortName", {}).get("value", "?")); date = clean(md.get("DateTimeOriginal", {}).get("value", ""))
            print(f"  {k}. {p['title'][5:][:80]}  {ii.get('width')}x{ii.get('height')}  | {lic}  | {date}"); k += 1
        time.sleep(1.5)

def fetch(proj, want):
    os.makedirs(os.path.join(proj, "img"), exist_ok=True)
    cpath = os.path.join(proj, "credits.json")
    credits = json.load(open(cpath, encoding="utf-8")) if os.path.exists(cpath) else {}
    for key, title in json.load(open(want, encoding="utf-8")).items():
        pages = info({"titles": "File:" + title}); p = next(iter(pages.values()))
        if "imageinfo" not in p: print("MISSING", key, title); continue
        ii = p["imageinfo"][0]; md = ii.get("extmetadata", {})
        im = Image.open(io.BytesIO(get(ii.get("thumburl") or ii["url"], raw=True))).convert("RGB")
        if im.width > 2400: im = im.resize((2400, int(im.height * 2400 / im.width)), Image.LANCZOS)
        im.save(os.path.join(proj, "img", key + ".jpg"), quality=92)
        credits[key] = {"file": title, "licence": clean(md.get("LicenseShortName", {}).get("value", "")),
                        "author": clean(md.get("Artist", {}).get("value", "")), "source": ii.get("descriptionurl", "")}
        print("ok", key, im.size, credits[key]["licence"]); time.sleep(1.0)
    with open(cpath, "w", encoding="utf-8") as f:
        json.dump(credits, f, indent=1, ensure_ascii=False)

def sheet(proj):
    d = os.path.join(proj, "img"); fs = sorted(f for f in os.listdir(d) if f.lower().endswith((".jpg", ".jpeg", ".png")))
    cols = 5; tw, th = 320, 220; s = Image.new("RGB", (cols * tw, ((len(fs) + cols - 1) // cols) * (th + 24))); dr = ImageDraw.Draw(s)
    for i, f in enumerate(fs):
        im = Image.open(os.path.join(d, f)).convert("RGB"); im.thumbnail((tw - 8, th - 8))
        x, y = (i % cols) * tw, (i // cols) * (th + 24); s.paste(im, (x + 4, y + 4)); dr.text((x + 6, y + th + 4), f"{f[:-4]} {Image.open(os.path.join(d, f)).size}", fill=(255, 220, 0))
    out = os.path.join(proj, "sources_sheet.jpg"); s.save(out, quality=85); print(out)

if __name__ == "__main__":
    c = sys.argv[1]
    if c == "search": search(sys.argv[2:])
    elif c == "fetch": fetch(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else os.path.join(sys.argv[2], "want.json"))
    elif c == "sheet": sheet(sys.argv[2])
