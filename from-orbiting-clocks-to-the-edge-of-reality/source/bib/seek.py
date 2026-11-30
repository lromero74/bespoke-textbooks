#!/usr/bin/env python3
"""Look for a PRIMARY source to replace any secondary one.   python3 seek.py   (make seek)

Policy: cite primary sources (the original paper or official record). A secondary source is
acceptable only when no primary can be found, and every build looks again. For each entry in
sources.json whose tier is not "primary" and that has a "seek_primary" block, this searches
Crossref and INSPIRE-HEP with its queries and prints candidates that have not already been
rejected (with the reason, in sources.json). It only REPORTS: a person (or reviewing agent)
must check that a candidate really supports the claim before it replaces anything.

Best-effort: offline or slow networks print "skipped" and never fail the build.
To record a review decision:  python3 seek.py --dismiss KEY "reason" (rejects all current candidates).
Exit code 0 always; the final line says how many unreviewed candidates were found.
"""
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
UA = {"User-Agent": "bespoke-textbooks-bibcheck/1.0"}


def get_json(url, timeout=20):
    return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read())


def candidates(query):
    out = []
    url = ("https://api.crossref.org/works?rows=8&query.bibliographic=" + urllib.parse.quote(query)
           + "&select=DOI,title,author,issued,container-title,is-referenced-by-count,type")
    for m in get_json(url)["message"]["items"]:
        year = (m.get("issued", {}).get("date-parts") or [[None]])[0][0]
        author = (m.get("author") or [{}])[0].get("family", "?")
        out.append({"id": m["DOI"].lower(), "label": f'{author} {year} "{(m.get("title") or [""])[0][:80]}" '
                    f'({(m.get("container-title") or [""])[0][:30]}) cited by {m.get("is-referenced-by-count")}',
                    "cites": m.get("is-referenced-by-count") or 0})
    url = "https://inspirehep.net/api/literature?size=5&fields=titles,authors.full_name,preprint_date,citation_count&q=" + urllib.parse.quote(query)
    try:
        for h in get_json(url)["hits"]["hits"]:
            md = h["metadata"]
            out.append({"id": "inspire:" + str(h["id"]), "label": f'{md["authors"][0]["full_name"] if md.get("authors") else "?"} '
                        f'"{md["titles"][0]["title"][:80]}" (INSPIRE {h["id"]}) cited by {md.get("citation_count")}',
                        "cites": md.get("citation_count") or 0})
    except Exception:
        pass
    return out


def dismiss(key, reason):
    """Record every candidate currently reported for KEY as reviewed and rejected, with REASON."""
    path = HERE / "sources.json"
    sources = json.loads(path.read_text(encoding="utf-8"))
    seek = sources[key]["seek_primary"]
    have = {(r.get("doi") or r.get("url") or "").lower() for r in seek.get("rejected", [])}
    added = 0
    for q in seek["queries"]:
        for c in candidates(q):
            if c["id"] not in have and c["id"] != (sources[key].get("doi") or "").lower():
                seek.setdefault("rejected", []).append({"doi" if not c["id"].startswith("inspire:") else "url": c["id"], "reason": reason})
                have.add(c["id"])
                added += 1
    path.write_text(json.dumps(sources, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"dismissed {added} candidate(s) for {key}")


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--dismiss":
        return dismiss(sys.argv[2], sys.argv[3])
    sources = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    total = 0
    for key, spec in sources.items():
        if key.startswith("_") or spec.get("tier", "primary") in ("primary", "official"):
            continue
        seek = spec.get("seek_primary")
        if not seek:
            print(f"WARNING: {key} is tier '{spec['tier']}' but has no seek_primary block")
            continue
        rejected = {(r.get("doi") or r.get("url") or "").lower() for r in seek.get("rejected", [])}
        rejected.add((spec.get("doi") or "").lower())
        seen, new = set(), []
        try:
            for q in seek["queries"]:
                for c in candidates(q):
                    if c["id"] not in rejected and c["id"] not in seen:
                        seen.add(c["id"])
                        new.append(c)
        except Exception as e:
            print(f"seek: skipped ({type(e).__name__}: {e}); will retry on the next build")
            return
        new.sort(key=lambda c: -c["cites"])
        print(f"seek: {key} is a {spec['tier']} source; {len(new)} candidate(s) not yet reviewed")
        for c in new[:5]:
            print("   candidate:", c["label"], "|", c["id"])
        for h in seek.get("hints", []):
            print("   hint:", h)
        total += len(new)
    print(f"seek: {total} unreviewed candidate(s). To dismiss one add it to 'rejected' with a reason; to adopt one, make it the entry.")


if __name__ == "__main__":
    main()
