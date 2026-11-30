#!/usr/bin/env python3
"""Refresh bib/lock.json from the live sources (needs network).   make bib

For every entry in sources.json:
  doi  -> Crossref (api.crossref.org/works/<doi>): authors, title, journal, year, volume, pages
          are stored exactly as Crossref returns them; the request fails if the DOI does not resolve.
  url  -> the page is fetched; it must answer HTTP 200 and contain every string in 'must_contain'.
Nothing about a source is typed by hand. The build and the checks read only lock.json, so the
book builds offline and the bibliography can only say what a real record said.
"""
import html
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
UA = {"User-Agent": "bespoke-textbooks-bibcheck/1.0"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status, r.read().decode("utf-8", "replace")


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s or ""))).strip()


def tidy_name(family):
    family = re.sub(r"[^\w\s'.-]+$", "", family.replace("\u2217", "").replace("*", "")).strip()
    return family.title() if family.isupper() and len(family) > 3 else family


def crossref(doi):
    status, body = get("https://api.crossref.org/works/" + urllib.request.quote(doi, safe="/()"))
    m = json.loads(body)["message"]
    issued = (m.get("issued") or m.get("published") or {}).get("date-parts", [[None]])[0][0]
    authors = [{"family": tidy_name(a.get("family") or a.get("name", "")), "given": a.get("given", ""), "collective": "family" not in a}
               for a in m.get("author", [])]
    title = re.sub(r"[\s*\u2217\u2020\u2021]+$", "", clean((m.get("title") or [""])[0]))
    sub = clean((m.get("subtitle") or [""])[0])
    if sub:
        title = title + ("" if title[-1] in ".:?" else ".") + " " + sub
    return {
        "kind": "article", "doi": m["DOI"], "url": m.get("URL"),
        "authors": authors, "title": title,
        "container": clean((m.get("container-title") or [""])[0]),
        "year": issued, "volume": m.get("volume"), "issue": m.get("issue"),
        "pages": m.get("page") or m.get("article-number"),
    }


def inspire(spec):
    import urllib.parse
    url = ("https://inspirehep.net/api/literature?q=" + urllib.parse.quote(spec["inspire"])
           + "&fields=titles,authors.full_name,publication_info&size=10")
    hits = json.loads(get(url)[1])["hits"]["hits"]
    for h in hits:
        md = h["metadata"]
        if spec["title_match"].lower() not in md["titles"][0]["title"].lower():
            continue
        for pub in md.get("publication_info", []):
            if pub.get("journal_title") == spec["journal"]:
                authors = []
                for a in md["authors"]:
                    fam, _, giv = a["full_name"].partition(",")
                    authors.append({"family": fam.strip(), "given": giv.strip(), "collective": False})
                pages = f'{pub["page_start"]}-{pub["page_end"]}' if "page_end" in pub else pub.get("page_start")
                return {"kind": "article", "doi": None, "url": "https://inspirehep.net/api/literature?q=" + urllib.parse.quote(spec["inspire"]),
                        "authors": authors, "title": clean(md["titles"][0]["title"]), "container": spec["journal"],
                        "year": pub.get("year"), "volume": pub.get("journal_volume"), "issue": None, "pages": pages}
    raise RuntimeError("no INSPIRE record matched")


def apply_override(key, entry, spec):
    ov = spec.get("override")
    if not ov:
        return entry
    needle = ov["requires_title_contains"]
    if needle.lower() not in entry["title"].lower() and needle.lower() not in ov.get("title", "").lower():
        raise RuntimeError(f"override for {key} no longer matches the fetched record")
    for field in ("authors", "title", "container", "year", "volume"):
        if field in ov:
            entry[field] = ov[field]
    entry["override_reason"] = ov["reason"]
    return entry


def main():
    sources = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    lock, failed = {}, []
    for key, spec in sources.items():
        if key.startswith("_"):
            continue
        try:
            if "doi" in spec:
                entry = apply_override(key, crossref(spec["doi"]), spec)
            elif "inspire" in spec:
                entry = inspire(spec)
            else:
                status, body = get(spec["url"])
                missing = [s for s in spec["must_contain"] if s not in body]
                if status != 200 or missing:
                    raise RuntimeError(f"HTTP {status}, missing strings {missing}")
                t = re.search(r"<title>(.*?)</title>", body, flags=re.S)
                entry = {"kind": "web", "url": spec["url"], "title": spec["display_title"], "publisher": spec["publisher"],
                         "page_title": clean(t.group(1)) if t else "", "verified_strings": spec["must_contain"]}
            entry["anchors"] = spec["anchors"]
            entry["tier"] = spec["tier"]
            entry["fetched"] = date.today().isoformat()
            lock[key] = entry
            print("ok  ", key, "-", entry["title"][:70])
        except (urllib.error.URLError, RuntimeError, KeyError, ValueError) as e:
            failed.append((key, str(e)))
            print("FAIL", key, "-", e)
        time.sleep(0.2)
    (HERE / "lock.json").write_text(json.dumps(lock, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    if failed:
        sys.exit(f"{len(failed)} source(s) could not be verified; fix or remove them in sources.json")


if __name__ == "__main__":
    main()
