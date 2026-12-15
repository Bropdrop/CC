# Writing and review standard

## What we are making

Write a guide that a reader can understand and trace back to the law. Preserve legally important conditions even when they make an explanation longer. Aim for ordinary language a typical Grade 8–10 reader can follow, then check whether real readers understand the rule.

Use the existing entries as examples of tone and structure. The original section and paragraph numbers remain the project's reference points.

## Write an entry

1. Start with an everyday question and identify the exact provision covered.
2. Explain the core rule in short paragraphs or a numbered list. Make clear whether conditions operate together or as alternatives.
3. Preserve words about intention, knowledge, consent, reasonableness and other fault requirements. Explain technical terms where their meaning has been checked.
4. Include applicable protections, exceptions and the burden of proof, or expressly identify these as outside the entry's current scope.
5. Explain an example's assumptions and which facts could change the answer. Do not declare guilt from a short hypothetical.
6. Identify the legal instrument, relevant judgments and explanatory summaries separately. A Charter section and a Criminal Code section with the same number are different provisions. Cite the exact paragraph supporting a case-law point.
7. Record the source's consolidation date and the date checked. Keep the historical source snapshot's date separate.
8. State what remains to be covered. Update `data/entries.json` when scope, sources or review status changes. Schema version 2 records each legal instrument separately under `legal_sources`; give its section identifiers, exact provisions, any applicable snapshot date, and official source checks. If no consolidation date was displayed, use `null` with a specific `date_note`. Never copy another instrument's date into that field.

Where a term cannot yet be safely simplified, keep the term, explain the limit and add a review task. A guess is not a definition.

## Preserve the legal meaning

Review the draft against each relevant clause. In particular, check that it has not:

- replaced a required intention with a result;
- changed an alternative into a cumulative requirement, or the reverse;
- omitted a defence or exception;
- shifted the prosecution's burden to the accused;
- confused evidence sufficient to raise an issue with proof that the issue is true;
- treated a statutory maximum as the usual or inevitable sentence;
- treated an explanatory court summary as the reasons for judgment;
- described a repealed, reserved or not-yet-operative provision as current law.

Check the English and French official texts together. Both language versions of federal legislation are authoritative: [Official Languages Act, section 13](https://laws-lois.justice.gc.ca/eng/acts/O-3.01/section-13.html). A structural match between the XML labels is not a bilingual legal review.

## Review stages

| Stage | Meaning |
| --- | --- |
| Draft | A working explanation with its scope and evidence recorded. |
| Editorially reviewed | A second reader has checked clarity, source traceability and identified omissions. This is not professional legal approval. |
| Legally reviewed | A qualified Canadian legal reviewer has reviewed the stated scope against specified sources and recorded the exact revision reviewed. |

Review may cover a selected subsection; it must never imply that an entire topic or chapter was reviewed when it was not. A change after review needs a fresh review record for the changed text. AI checks and software tests must never be labelled professional legal review.

For a legal review, record the reviewer's identity, qualification, date, exact document revision or content hash, scope, sources and limitations in a review note. Do not invent a reviewer or imply approval from a person who has not given it.

## Check before submitting

Run the repository checker and inventory regression cases described in the README. Review the changed text as a reader would see it. Open a draft pull request describing the problem, scope, sources, checks and remaining legal questions. Use the review process to track unresolved points; do not silently remove them to make an entry appear complete.

## Attribution and licensing

Keep the source attribution in `NOTICE.md`. Government source information retains its applicable licence. This initial batch does not select a blanket licence for the project's original explanations or code; that is a separate maintainer decision. Do not suggest that the Government endorses the project.
