# Ontology papers 2026

A searchable map of 535 research papers from 2026, nearly all with "ontology" or a related word in the title. Each paper is tagged by one question: What job does the ontology do?

| Job | Tag | Papers |
|---|---|---|
| Describes a field | `describe` | 106 |
| Gets built | `build` | 83 |
| Finds answers | `find` | 70 |
| Asks what exists (the philosophical sense) | `being` | 60 |
| Guides agents | `guide` | 58 |
| Trains models | `train` | 56 |
| Gets tested (the paper tests ontologies, or how well models handle them) | `tested` | 36 |
| Reasons with rules | `reason` | 34 |
| Checks the work (the ontology helps verify something else) | `check` | 32 |

## Use it

- Browse: Open the page in `docs/`. To run it on your computer, use `python3 -m http.server -d docs` and go to `http://localhost:8000`.
- Analyze: Use `docs/papers.json` or `papers.csv`.

To host the page on GitHub Pages, go to **Settings > Pages**, choose **Deploy from a branch**, and pick `main` and `/docs`.

## Add or correct a paper

1. Edit `docs/papers.json`. Keep one paper per line.
2. Run `python3 scripts/check.py`. It checks every record and rebuilds `papers.csv`.
3. If the counts changed, update the table above and the introduction in `docs/index.html`.
4. Open a pull request that says why the tag fits.

## Review new arXiv papers

Every Monday, a GitHub Action asks arXiv for papers submitted since October 1, 2026 with "ontology," "ontologies" or "ontological" in the title. It lists the ones that aren't on the map in `candidates/arxiv.json` and opens a pull request. Nothing reaches the page until a person tags it.

For each candidate in the pull request:

- **To add it:** Copy the record to `docs/papers.json`. Remove `abstract`, then add `job`, `field`, `summary`, `code` and `in_review`. Run `python3 scripts/check.py`.
- **To skip it:** Add its arXiv ID to `candidates/skip.txt` with a short reason.

To run the search yourself, use `python3 scripts/find_new.py`, or go to **Actions > Find new papers > Run workflow**.

## Know the limits

- **Coverage through October 23, 2026:** Every arXiv title match for "ontolog" in the [arXiv metadata snapshot](https://huggingface.co/datasets/librarian-bots/arxiv-metadata-snapshot), 275 papers after removing two false matches ("gerontological" and "odontological").
- **Journals:** 190 papers indexed in PubMed with "ontology" or "ontologies" in the title, as of December 30, 2026. Titles with "gene ontology" were left out of the search. So were entries with no abstract, letters, preprint copies, and papers where the word was incidental.
- **arXiv after October 23:** Partial. These papers come from the Lacuna research index, which focuses on machine learning and AI, plus one from arXiv directly.
- **Other sources:** A few conference papers, and one paper without "ontology" in its title because the article below cites it.
- **Dates:** Don't compare arXiv months after October 23 with earlier ones.
- **Tags and summaries:** Claude wrote them from abstracts and short index descriptions, not from the full papers. Read a paper before you cite it.
- **Code:** `code` is true when a public repository turned up. False means none was found.

## Credit

This map responds to Joshua Yu's article, [The Ontology Renaissance](https://medium.com/@yu-joshua/the-ontology-renaissance-a-review-of-ontology-research-in-2026-9b8999ac9d78). The 11 papers it references have `in_review` set to true. The nine groups are our own.
