#!/usr/bin/env python3
"""Automated Research Dossier Builder for Vintage Dossier & cinematic-film projects.

Fetches free public research leads (no API keys required) and saves a structured
dossier ready for fact-checking before writing scripts or shots.json:

  python research_dossier.py --topic "Roopkund"
  python research_dossier.py --topic "Bombay Dock Explosion 1944" --out research --images 10

Sources queried (each fails gracefully if offline or rate-limited):
  1. Wikipedia API (summary, sections, dated timeline sentences, reference URLs)
     -> Marked strictly as LEADS TO VERIFY against primary sources.
  2. Wikimedia Commons API (candidate archival photos/documents + license tags)
     -> Generates a starter photos_candidates.json compatible with fetch_commons.py.
  3. Library of Congress JSON API (primary-source photos, newspapers, maps, records)

Outputs inside <out>/<slug>/:
  - research.md             Readable research brief + fact-check checklist
  - sources.json            Full structured JSON dossier
  - photos_candidates.json  Free-license Commons candidates ready for fetch_commons.py
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import pathlib
import re
import time
import urllib.error
import urllib.parse
import urllib.request

UA = "VintageDossierResearch/1.0 (+local-documentary-workspace)"
FREE_LIC_RE = re.compile(r"public domain|^pd\b|^pd-|cc0|cc[- ]by(?!.*\bnc\b)(?!.*\bnd\b)", re.I)
YEAR_RE = re.compile(r"\b((?:[1-9]\d{2}|1\d{3}|20[0-2]\d)(?:\s*(?:BC|BCE|AD|CE))?)\b")


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return s[:64] or "topic"


def strip_html(value: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", value or "")).strip()


def fetch_json(url: str, timeout: int = 25, retries: int = 2):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    last_err = None
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                return json.loads(raw)
        except urllib.error.HTTPError as exc:
            last_err = exc
            if exc.code in (429, 503) and attempt < retries:
                time.sleep(2.0 * (attempt + 1))
                continue
            raise
        except Exception as exc:
            last_err = exc
            if attempt < retries:
                time.sleep(1.0)
                continue
            raise
    raise last_err


def extract_timeline(text: str, max_items: int = 20):
    """Extract candidate chronological facts (year + sentence) from plain text."""
    clean = re.sub(r"={2,}\s*[^=]+?\s*={2,}", " ", text or "")
    sentences = re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", clean).strip())
    found = []
    seen = set()
    for sent in sentences:
        if len(sent) < 25 or len(sent) > 360:
            continue
        m = YEAR_RE.search(sent)
        if not m:
            continue
        tok = m.group(1)
        # Skip area/elevation numbers like "1000 to 1500 m2" or "5000 m"
        after = sent[m.end():m.end() + 18].lower()
        if re.match(r"^\s*(?:to\s+\d+\s*)?(?:m2|m²|sq|ft|feet|km|meter|metre|m\b|kg|cm|mm|people|skeletons|individuals)", after):
            continue
        num_m = re.match(r"(\d+)", tok)
        if not num_m:
            continue
        year_num = int(num_m.group(1))
        if year_num < 500 or year_num > 2026:
            continue
        # Only accept 3-digit years if tagged BC/BCE/AD/CE
        if year_num < 1000 and not re.search(r"\b(BC|BCE|AD|CE)\b", tok, re.I):
            continue
        if re.search(r"\b(BC|BCE)\b", tok, re.I):
            sort_key = -year_num
        else:
            sort_key = year_num
        key = (tok, sent[:70].lower())
        if key in seen:
            continue
        seen.add(key)
        found.append({"year": tok, "sort_year": sort_key, "claim": sent})
    found.sort(key=lambda item: item["sort_year"])
    # Deduplicate heavily repeated years while keeping variety
    out = []
    year_counts = {}
    for item in found:
        y = item["sort_year"]
        if year_counts.get(y, 0) >= 2:
            continue
        year_counts[y] = year_counts.get(y, 0) + 1
        out.append({"year": item["year"], "claim": item["claim"]})
        if len(out) >= max_items:
            break
    return out


def fetch_wikipedia(topic: str, max_refs: int = 18):
    api = "https://en.wikipedia.org/w/api.php"
    out = {
        "status": "ok",
        "title": "",
        "url": "",
        "description": "",
        "summary": "",
        "sections": [],
        "timeline_leads": [],
        "external_links": [],
        "error": "",
    }
    try:
        search_url = api + "?" + urllib.parse.urlencode({
            "action": "query",
            "list": "search",
            "srsearch": topic,
            "srlimit": 3,
            "format": "json",
            "formatversion": 2,
        })
        sr = fetch_json(search_url)
        hits = (sr.get("query") or {}).get("search") or []
        if not hits:
            out["status"] = "empty"
            out["error"] = "No matching Wikipedia article found."
            return out
        title = hits[0]["title"]
        out["title"] = title

        # Summary from REST API
        rest_url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(title.replace(" ", "_"), safe="")
        summary_data = fetch_json(rest_url)
        out["description"] = summary_data.get("description", "")
        out["summary"] = summary_data.get("extract", "")
        out["url"] = ((summary_data.get("content_urls") or {}).get("desktop") or {}).get("page", "")

        # Plain-text article extract + external links (great for timeline & source leads)
        ext_url = api + "?" + urllib.parse.urlencode({
            "action": "query",
            "titles": title,
            "prop": "extracts|extlinks|info",
            "explaintext": 1,
            "ellimit": 40,
            "inprop": "url",
            "format": "json",
            "formatversion": 2,
        })
        qd = fetch_json(ext_url)
        pages = (qd.get("query") or {}).get("pages") or []
        if pages:
            pg = pages[0]
            out["url"] = out["url"] or pg.get("fullurl", "")
            full_text = pg.get("extract") or out["summary"]
            # Collect section headings from "== Heading ==" markers
            headings = re.findall(r"^==\s*([^=]+?)\s*==$", full_text, re.M)
            out["sections"] = [
                h.strip() for h in headings
                if h.strip().lower() not in ("see also", "references", "external links", "further reading", "notes", "bibliography")
            ]
            out["timeline_leads"] = extract_timeline(full_text)
            links = []
            seen_u = set()
            for el in pg.get("extlinks") or []:
                u = el.get("url") or el.get("*") or ""
                if not u.startswith("http"):
                    continue
                if any(bad in u.lower() for bad in ("web.archive.org/save", "wikimedia.org", "wikidata.org", "geohack")):
                    continue
                if u in seen_u:
                    continue
                seen_u.add(u)
                links.append(u)
                if len(links) >= max_refs:
                    break
            out["external_links"] = links
    except Exception as exc:
        out["status"] = "error"
        out["error"] = f"{type(exc).__name__}: {exc}"
    return out


def fetch_commons(topic: str, limit: int = 10):
    api = "https://commons.wikimedia.org/w/api.php"
    out = {"status": "ok", "items": [], "error": ""}
    try:
        # Two-step query (search titles, then imageinfo) for reliable mime/extmetadata
        s_url = api + "?" + urllib.parse.urlencode({
            "action": "query",
            "list": "search",
            "srsearch": topic,
            "srnamespace": 6,
            "srlimit": limit,
            "format": "json",
            "formatversion": 2,
        })
        s_data = fetch_json(s_url)
        titles = [h["title"] for h in ((s_data.get("query") or {}).get("search") or []) if h.get("title")]
        if not titles:
            return out
        i_url = api + "?" + urllib.parse.urlencode({
            "action": "query",
            "titles": "|".join(titles),
            "prop": "imageinfo",
            "iiprop": "url|size|mime|extmetadata",
            "format": "json",
            "formatversion": 2,
        })
        data = fetch_json(i_url)
        order = {t: idx for idx, t in enumerate(titles)}
        pages = sorted((data.get("query") or {}).get("pages") or [], key=lambda p: order.get(p.get("title"), 999))
        for p in pages:
            ii = (p.get("imageinfo") or [{}])[0]
            mime = (ii.get("mime") or "").lower()
            title_l = (p.get("title") or "").lower()
            is_img_ext = title_l.endswith((".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".gif", ".svg"))
            if mime and not mime.startswith("image/"):
                continue
            if not mime and not is_img_ext:
                continue
            md = ii.get("extmetadata") or {}
            g = lambda k: strip_html((md.get(k) or {}).get("value", ""))
            lic = g("LicenseShortName") or g("UsageTerms")
            is_free = bool(FREE_LIC_RE.search(lic or ""))
            out["items"].append({
                "title": p.get("title", ""),
                "w": ii.get("width"),
                "h": ii.get("height"),
                "mime": mime or pathlib.Path(title_l).suffix.lstrip("."),
                "license": lic or "Unknown",
                "license_ok": is_free,
                "credit": (g("Artist") or g("Credit"))[:120],
                "date": (g("DateTimeOriginal") or g("DateTime"))[:32],
                "source": ii.get("descriptionurl", ""),
                "desc": g("ImageDescription")[:180],
            })
    except Exception as exc:
        out["status"] = "error"
        out["error"] = f"{type(exc).__name__}: {exc}"
    return out


def fetch_crossref(topic: str, limit: int = 6):
    """Fetch peer-reviewed paper / DOI leads from the open Crossref API."""
    out = {"status": "ok", "items": [], "error": ""}
    try:
        url = "https://api.crossref.org/works?" + urllib.parse.urlencode({
            "query": topic,
            "rows": limit,
        })
        data = fetch_json(url)
        for item in ((data.get("message") or {}).get("items") or [])[:limit]:
            titles = item.get("title") or []
            title = re.sub(r"\s+", " ", strip_html(str(titles[0]))).strip() if titles else ""
            if not title:
                continue
            dp = ((item.get("issued") or {}).get("date-parts") or [[None]])[0]
            year = str(dp[0]) if dp and dp[0] else "-"
            journal_list = item.get("container-title") or []
            journal = str(journal_list[0]).strip() if journal_list else ""
            doi_url = str(item.get("URL") or "").strip()
            out["items"].append({
                "title": title[:160],
                "year": year,
                "journal": journal[:80],
                "url": doi_url,
            })
    except Exception as exc:
        out["status"] = "error"
        out["error"] = f"{type(exc).__name__}: {exc}"
    return out


def fetch_loc(topic: str, limit: int = 6):
    out = {"status": "ok", "items": [], "error": ""}
    try:
        url = "https://www.loc.gov/search/?" + urllib.parse.urlencode({
            "q": topic,
            "fo": "json",
            "c": limit,
        })
        data = fetch_json(url)
        for item in (data.get("results") or [])[:limit]:
            title = str(item.get("title") or "").strip()
            item_url = str(item.get("id") or item.get("url") or "").strip()
            date = str(item.get("date") or "").strip()
            fmt = ", ".join(str(x) for x in (item.get("original_format") or [])[:3])
            if title and item_url:
                out["items"].append({
                    "title": title[:160],
                    "date": date[:32],
                    "format": fmt,
                    "url": item_url,
                })
    except Exception as exc:
        out["status"] = "error"
        out["error"] = f"{type(exc).__name__}: {exc}"
    return out


def build_markdown(dossier: dict) -> str:
    topic = dossier["topic"]
    wiki = dossier["wikipedia"]
    commons = dossier["commons"]
    crossref = dossier.get("crossref") or {"status": "empty", "items": [], "error": ""}
    loc = dossier["loc"]

    lines = [
        f"# Research Dossier: {topic}",
        "",
        f"- **Generated:** {dossier['generated_at']}",
        f"- **Purpose:** Pre-script research & fact-check leads (verify every date, number, and quote against primary sources before locking `script.json`).",
        "",
        "## 1. Wikipedia Lead Summary *(verify claims independently)*",
        "",
    ]
    if wiki["status"] == "ok":
        lines.append(f"- **Article:** [{wiki['title']}]({wiki['url']})")
        if wiki["description"]:
            lines.append(f"- **Description:** {wiki['description']}")
        if wiki["sections"]:
            lines.append(f"- **Sections:** {', '.join(wiki['sections'])}")
        lines.extend(["", wiki["summary"] or "_No summary text returned._", ""])
    else:
        lines.extend([f"_Unavailable ({wiki['status']}): {wiki['error']}_", ""])

    lines.extend(["## 2. Extracted Timeline Leads *(chronological candidates)*", ""])
    t_leads = wiki.get("timeline_leads") or []
    if t_leads:
        lines.append("| Year | Candidate Claim (from Wikipedia — verify) |")
        lines.append("|---|---|")
        for row in t_leads:
            claim = row["claim"].replace("|", "\\|")
            lines.append(f"| **{row['year']}** | {claim} |")
        lines.append("")
    else:
        lines.extend(["_No dated timeline sentences extracted._", ""])

    lines.extend(["## 3. Reference URLs & External Leads", ""])
    ext = wiki.get("external_links") or []
    if ext:
        for u in ext:
            lines.append(f"- {u}")
        lines.append("")
    else:
        lines.extend(["_No external reference links collected._", ""])

    lines.extend(["## 4. Peer-Reviewed & Academic Leads (Crossref DOIs)", ""])
    if crossref["status"] == "ok" and crossref["items"]:
        lines.append("| Year | Title | Journal | DOI |")
        lines.append("|---|---|---|---|")
        for it in crossref["items"]:
            t = it["title"].replace("|", "\\|")
            j = (it["journal"] or "-").replace("|", "\\|")
            lines.append(f"| {it['year']} | {t} | {j} | [Link]({it['url']}) |")
        lines.append("")
    else:
        msg = crossref["error"] if crossref["status"] == "error" else "No academic records found."
        lines.extend([f"_{msg}_", ""])

    lines.extend(["## 5. Library of Congress Primary-Source Leads", ""])
    if loc["status"] == "ok" and loc["items"]:
        lines.append("| Date | Title | Format | Record |")
        lines.append("|---|---|---|---|")
        for it in loc["items"]:
            t = it["title"].replace("|", "\\|")
            lines.append(f"| {it['date'] or '-'} | {t} | {it['format'] or '-'} | [View]({it['url']}) |")
        lines.append("")
    else:
        msg = loc["error"] if loc["status"] == "error" else "No matching records found."
        lines.extend([f"_{msg} (Search manually at https://www.loc.gov/ if needed.)_", ""])

    lines.extend(["## 6. Wikimedia Commons Archival Image Leads", ""])
    if commons["status"] == "ok" and commons["items"]:
        lines.append("| Status | File | Size | Licence | Credit |")
        lines.append("|---|---|---|---|---|")
        for it in commons["items"]:
            st = "FREE" if it["license_ok"] else "CHECK"
            sz = f"{it['w']}x{it['h']}" if it["w"] and it["h"] else "-"
            title = it["title"].replace("|", "\\|")
            cred = (it["credit"] or "-").replace("|", "\\|")
            lines.append(f"| `{st}` | [{title}]({it['source']}) | {sz} | {it['license']} | {cred} |")
        lines.append("")
    else:
        msg = commons["error"] if commons["status"] == "error" else "No image results found."
        lines.extend([f"_{msg}_", ""])

    lines.extend([
        "## 7. Vintage Dossier Fact-Check Gate (Before Writing Script)",
        "",
        "- [ ] Cross-check every key date, count, and name against at least one primary/museum/peer-reviewed source.",
        "- [ ] Clearly label local folklore/legends vs documented historical evidence.",
        "- [ ] Spell out years and numbers as words in spoken TTS text (`make_beats.py` catches leftover digits).",
        "- [ ] Never use AI images to impersonate real living people or as fake archival evidence; credit Commons photos in `credits.md`.",
        "",
    ])
    return "\n".join(lines)


def build_photos_candidates(commons_items: list) -> dict:
    photos = []
    idx = 1
    for it in commons_items:
        if not it.get("license_ok"):
            continue
        photos.append({
            "id": f"P{idx:02d}",
            "what": it.get("desc") or it.get("title", ""),
            "kind": "photo",
            "commons": it.get("title", ""),
            "license": it.get("license", ""),
            "credit": it.get("credit", ""),
            "source": it.get("source", ""),
        })
        idx += 1
    return {"grade": "bw", "photos": photos, "recreations": []}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--topic", required=True, help="Documentary topic or historical event to research")
    ap.add_argument("--out", default="research", help="Base output directory (default: research)")
    ap.add_argument("--slug", default="", help="Optional subfolder name (defaults to slugified topic)")
    ap.add_argument("--images", type=int, default=10, help="Max Wikimedia Commons image leads")
    ap.add_argument("--archive-limit", type=int, default=6, help="Max Library of Congress records")
    ap.add_argument("--refs", type=int, default=18, help="Max external reference URLs from Wikipedia")
    args = ap.parse_args()

    slug = args.slug.strip() or slugify(args.topic)
    out_dir = pathlib.Path(args.out) / slug
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Researching '{args.topic}' -> {out_dir}")
    wiki = fetch_wikipedia(args.topic, max_refs=args.refs)
    print(f"  Wikipedia: {wiki['status']}" + (f" ({wiki['title']}, {len(wiki['timeline_leads'])} timeline leads, {len(wiki['external_links'])} refs)" if wiki["status"] == "ok" else f" - {wiki['error']}"))
    commons = fetch_commons(args.topic, limit=args.images)
    free_count = sum(1 for x in commons["items"] if x["license_ok"])
    print(f"  Commons:   {commons['status']}" + (f" ({len(commons['items'])} images, {free_count} free-license)" if commons["status"] == "ok" else f" - {commons['error']}"))
    crossref = fetch_crossref(args.topic, limit=args.archive_limit)
    print(f"  Crossref:  {crossref['status']}" + (f" ({len(crossref['items'])} papers/DOIs)" if crossref["status"] == "ok" else f" - {crossref['error']}"))
    loc = fetch_loc(args.topic, limit=args.archive_limit)
    print(f"  LOC:       {loc['status']}" + (f" ({len(loc['items'])} primary records)" if loc["status"] == "ok" else f" - {loc['error']}"))

    dossier = {
        "topic": args.topic,
        "slug": slug,
        "generated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "wikipedia": wiki,
        "commons": commons,
        "crossref": crossref,
        "loc": loc,
    }

    sources_path = out_dir / "sources.json"
    md_path = out_dir / "research.md"
    photos_path = out_dir / "photos_candidates.json"

    sources_path.write_text(json.dumps(dossier, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    md_path.write_text(build_markdown(dossier), encoding="utf-8")
    photos_path.write_text(json.dumps(build_photos_candidates(commons["items"]), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Saved: {md_path}")
    print(f"Saved: {sources_path}")
    print(f"Saved: {photos_path}")


if __name__ == "__main__":
    main()
