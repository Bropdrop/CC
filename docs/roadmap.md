# Whole-Code completion plan

The previous 13 draft batches are preserved as history, not the unit of future work. The integrated main branch is the working reader edition.

[Complete provision index](provision-index.md) is the explicit inventory of draft references and gaps. The source is a pinned July 21, 2026 snapshot. Later official section checks have separate dates.

Completion requires more than an index: rewrite every applicable provision at clause level, document repeal/commencement and transitional rules, cover forms and schedules, check full current English/French text, include material constitutional and case-law qualifications, and obtain independent editorial and professional legal review. Mark unresolved provisions as unwritten or limited scope, not complete.

Prioritize remaining interpretation and general rules, then systematically work through each Part in original numbering. Existing reader chapters retain practical questions and exact source links. Refresh the index on every change to the entry register; do not count a reference as completion of a whole section.

Rebuild the coverage artifacts with `node scripts/build_coverage.mjs`; use `node scripts/build_coverage.mjs --check` to reject stale generated files. This does not validate legal meaning.
