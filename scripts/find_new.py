"""Find arXiv papers with "ontology" in the title that aren't on the map yet.

Run: python3 scripts/find_new.py [--since 2026-10-01]
Writes candidates/arxiv.json and candidates/summary.md for a person to review.
Follows arXiv's API terms: One connection, at least three seconds between requests.
"""
import argparse, datetime, json, pathlib, re, sys, time
import urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
API = "https://export.arxiv.org/api/query"
AGENT = "ontology-papers-2026 (https://github.com/jkelleman/ontology-papers-2026)"
WORDS = "ti:ontology OR ti:ontologies OR ti:ontological"
NS = {"a": "http://www.w3.org/2005/Atom", "o": "http://a9.com/-/spec/opensearch/1.1/"}
PAGE, WAIT, TRIES = 100, 4, 5


def clean(text):
    return re.sub(r"\s+", " ", text or "").strip()


def key(title):
    return re.sub(r"\W+", "", title.lower())


def parse(xml):
    """Return the total match count and the papers on one page of results."""
    feed = ET.fromstring(xml)
    papers = []
    for e in feed.findall("a:entry", NS):
        m = re.search(r"/abs/(\d{4}\.\d{4,5})", e.findtext("a:id", "", NS))
        if not m:
            raise ValueError("arXiv returned an entry without a paper ID: " + clean(e.findtext("a:summary", "", NS)))
        i = m.group(1)
        papers.append({"id": i, "title": clean(e.findtext("a:title", "", NS)), "month": f"20{i[:2]}-{i[2:4]}",
                       "venue": "arXiv", "url": f"https://arxiv.org/abs/{i}", "source": "arXiv",
                       "abstract": clean(e.findtext("a:summary", "", NS))})
    return int(feed.findtext("o:totalResults", "0", NS)), papers


def get_page(query, start):
    url = API + "?" + urllib.parse.urlencode({"search_query": query, "start": start, "max_results": PAGE,
                                              "sortBy": "submittedDate", "sortOrder": "descending"})
    problem = ""
    for n in range(TRIES):
        time.sleep(WAIT if n == 0 else 30 * n)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENT}), timeout=90) as r:
                total, papers = parse(r.read())
            if papers or start >= total:
                return total, papers
            problem = "an empty page"  # arXiv sometimes sends these by mistake
        except (urllib.error.URLError, TimeoutError, ConnectionError, ET.ParseError) as e:
            problem = str(e)
        print(f"Try {n + 1} of {TRIES} failed: {problem}", file=sys.stderr)
    sys.exit(f"arXiv didn't return results after {TRIES} tries. Last problem: {problem}")


def find_new(found, on_map, skip):
    ids, titles = {p["id"] for p in on_map} | skip, {key(p["title"]) for p in on_map}
    new = {}
    for p in found:
        if p["id"] not in ids and key(p["title"]) not in titles:
            new[p["id"]] = p
    return sorted(new.values(), key=lambda p: p["id"], reverse=True)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--since", default="2026-10-01", type=datetime.date.fromisoformat)
    since = a.parse_args().since
    query = f"({WORDS}) AND submittedDate:[{since:%Y%m%d}0000 TO 209912312359]"

    found, total = [], 1
    while len(found) < total:
        total, page = get_page(query, len(found))
        if not page:
            break
        found += page

    on_map = json.loads((ROOT / "docs/papers.json").read_text(encoding="utf-8"))
    out = ROOT / "candidates"
    skip = {l.split("#")[0].strip() for l in (out / "skip.txt").read_text(encoding="utf-8").splitlines()} - {""}
    new = find_new(found, on_map, skip)

    (out / "arxiv.json").write_text("[\n" + ",\n".join(json.dumps(p, ensure_ascii=False) for p in new) + "\n]\n", encoding="utf-8")
    lines = [f"arXiv has {total} matching papers submitted since {since}. Not on the map yet: {len(new)}.", "",
             "These papers have no tags, so they don't appear on the page. The README explains how to add or skip one.", ""]
    for p in new:
        title = re.sub(r"([\\`*_\[\]<>@#$|~])", r"\\\1", p["title"])
        lines.append(f"- [{title}]({p['url']}) ({p['month']})")
    text = "\n".join(lines)
    (out / "summary.md").write_text(text[:60000] + "\n", encoding="utf-8")
    print(lines[0])


if __name__ == "__main__":
    main()
