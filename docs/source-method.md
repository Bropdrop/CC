# Sources, dates and inventory limits

## Two kinds of evidence

The first batch uses a pinned bilingual XML snapshot for a reproducible structural inventory and provision-level Justice Laws checks for the reader entries. Court materials are identified in each entry, including when only relevant official excerpts or a passage reproduced by another court were checked.

Justice Canada's [FAQ](https://laws.justice.gc.ca/eng/FAQ/index.html) identifies [justicecanada/laws-lois-xml](https://github.com/justicecanada/laws-lois-xml) as its bulk XML repository. The [Open Government dataset](https://open.canada.ca/data/dataset/ff56de85-f8b9-4719-8dff-ecf362adf0af) also identifies the Department as publisher.

`data/source-manifest.json` pins commit `9c40b2a03bc38be8250ef7f86b1d5699afd08cbe`, each source path, exact byte size, Git blob SHA and SHA-256. Both source files were copied in full and their bytes verified against those blob SHAs.

| Date | Meaning for this batch |
| --- | --- |
| July 18, 2026 | Last amendment date recorded in the pinned XML. |
| July 21, 2026 | Consolidation current-to date recorded in the pinned XML. |
| September–November 2026 | Different consolidation dates displayed by the later section pages retrieved for individual entries. |
| November 29, 2026 | Current-to date displayed by the latest official web index observed. |
| December 15, 2026 | Date of this project's source checks and draft preparation. |

The check date does not certify the law through that date. The later web observations do not silently update the pinned XML. Amendments, commencement provisions and intervening judgments still require legal review for the relevant date and issue.

## What the inventory counts

The importer reads only direct `Statute/Body/Section` elements for its main index. In each language it finds:

- **1,696 section records.** Seven use grouped labels, so this is not a count of individually numbered provisions or offences.
- **126 records with a direct whole-record repeal marker.** A repealed subsection inside another section does not mark the whole section repealed.
- **One absent-section placeholder:** the label for 672.65 and 672.66 explicitly says there are no such sections.
- **104 appendix containers:** four named schedules, 98 forms, one Related Provisions appendix and one Amendments Not in Force appendix.

The 1,708 identifiers obtained by expanding all main-body labels include repeal groups and absent numbers. This figure is not presented as the number of operative provisions. Records without an explicit repeal or absence marker are not automatically declared in force.

Counting every `Section` element recursively would produce 1,835 nodes and mix in another 139 nodes from appendices and schedules. Some describe amending Acts or replacement provisions. They are deliberately excluded from the main-body inventory and remain outside the first draft's content coverage.

English labels using “and” or “to” and French labels using “et” or “à” are aligned by their numeric identifiers; their original labels remain recorded. Unexpected labels, overlapping identifiers or a genuine bilingual numbering mismatch stop generation.

The text fingerprints collapse whitespace and hash XML text. They help detect textual changes; they do not determine legal equivalence. No automated count or date field replaces a review of commencement and transitional rules.

## Reproduce the inventory

1. Download the **raw bytes** of the two files at the pinned publisher revision linked in `data/source-manifest.json`.
2. Save them as `.cache/C-46.en.xml` and `.cache/C-46.fr.xml` without changing encoding, byte order mark or line endings.
3. Run:

```bash
python scripts/build_inventory.py
python scripts/check_content.py
python -m unittest discover -s tests -v
```

The builder verifies sizes, Git blob SHAs, SHA-256 values and XML metadata before writing `data/section-inventory.json`. It makes no network requests. The full XML cache is ignored by Git; the manifest, derived inventory and builder are committed.

For a new source snapshot, first inspect the source and record its commit, exact byte checksums and dates in a separate change. Rebuild, inspect differences and revisit affected explanations. Do not describe unchanged prose as newly legally reviewed solely because a data file was regenerated.

## First-batch evidence limits

The seven Code provisions or selected subsections were checked against the complete English publisher XML and later official-site search text. The personal-safety author also compared the French statutory text for sections 34 and 265. Full professional bilingual review remains pending for every entry.

Direct Justice webpage retrieval was unavailable in this environment for several entries. Their official search results contained the relevant provision text, while the complete pinned XML supplied an independently preserved statutory source. These retrieval observations are recorded as evidence limits, not as a certification that the entire latest Code was reviewed.

Selected court passages support the specific case notes. Full original-judgment retrieval and subsequent-case review are still outstanding where the entries say so. The technical checks report document integrity and declared coverage, not legal correctness.

## Batch 002: separate legal instruments

The police-and-courts chapter uses both the Criminal Code and the Canadian Charter of Rights and Freedoms. `data/instruments.json` identifies them separately. The entry register's second schema version records each instrument's provisions, source checks and dates under `legal_sources`.

For the Charter, the small identifier register covers only sections 9, 10 and 11 used in this batch. It is not a complete constitutional inventory. The official HTML material retrieved for these rights did not show a consolidation date. That date is recorded as unknown with a reason; the Code's July 21 snapshot date is never assigned to the Charter.

The separately cited bilingual constitutional PDF result identifies January 1, 2024 as its consolidation date. That observation has its own source record. In `web_checks`, `url` is the link shown to readers; `retrieved_url`, when present, preserves the official search result's alternate URL, including query strings or additional path segments. Its reported date is an observation of that retrieved result, not an assertion that every URL variant was fetched directly. The checker validates the instrument association of both URLs; it does not test live availability.

The validator checks that official legislative links point to the declared instrument and that every unknown date has an explanation. Four new regression cases cover instrument confusion, a borrowed snapshot date and missing date explanations. These structural checks cannot confirm the interpretation of a constitutional right.

The bail entries account for the qualifications in Code section 493.11 and subsection 515(2.04), which appear in the main body of the pinned XML and the later official text. Justice Canada's [implementation page for the Bail and Sentencing Reform Act](https://justice.canada.ca/eng/csj-sjc/pl/c14/index.html) records Royal Assent on June 15, 2026 and coming into force on July 15, 2026. The [enacted text](https://www.parl.ca/DocumentViewer/en/45-1/bill/C-14/royal-assent) supplies the amending provisions. This batch does not use an older statement of the release principles as an unqualified description of the amended statute.
