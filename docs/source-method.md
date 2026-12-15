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
