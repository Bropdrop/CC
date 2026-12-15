#!/usr/bin/env python3
"""Build a bilingual structural inventory from pinned Justice Canada XML bytes."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

LIMS = "{http://justice.gc.ca/lims}"
XML = "{http://www.w3.org/XML/1998/namespace}"


def text(node):
    return " ".join("".join(node.itertext()).split()) if node is not None else ""


def section_numbers(label):
    """Preserve a single section or expand the publisher's grouped repeal labels."""
    number = r"[0-9]+(?:\.[0-9]+)*"
    if re.fullmatch(number, label):
        return [label]
    pair = re.fullmatch(f"({number}) (?:and|et) ({number})", label)
    if pair:
        return list(pair.groups())
    span = re.fullmatch(r"([0-9]+) (?:to|à) ([0-9]+)", label)
    if span:
        start, end = map(int, span.groups())
        if start <= end and end - start < 1000:
            return [str(n) for n in range(start, end + 1)]
    raise ValueError(f"Unrecognized section label: {label!r}")


def verify_bytes(raw, expected):
    git_sha = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    if len(raw) != expected["size_bytes"]:
        raise ValueError("Source size does not match the pinned manifest")
    if git_sha != expected["git_blob_sha"]:
        raise ValueError("Source Git blob SHA does not match the pinned manifest")
    if hashlib.sha256(raw).hexdigest() != expected["sha256"]:
        raise ValueError("Source SHA-256 does not match the pinned manifest")


def parse_source(raw, language):
    root = ET.fromstring(raw)
    if root.tag != "Statute" or root.get(XML + "lang") != language:
        raise ValueError("Expected a Statute in the requested language")
    body = root.find("Body")
    if body is None:
        raise ValueError("Statute has no direct Body")
    records = {}
    seen_numbers = set()
    headings = {}
    for child in body:
        if child.tag == "Heading":
            level = int(child.get("level", "1"))
            headings = {k: v for k, v in headings.items() if k < level}
            headings[level] = " ".join(filter(None, [text(child.find("Label")), text(child.find("TitleText"))]))
        elif child.tag == "Section":
            label = text(child.find("Label"))
            numbers = section_numbers(label)
            number = ",".join(numbers)
            if any(n in seen_numbers for n in numbers):
                raise ValueError(f"Missing or repeated direct section label: {label!r}")
            seen_numbers.update(numbers)
            marked_repealed = child.find("./Text/Repealed") is not None or child.find("./Repealed") is not None
            absent = text(child.find("Text")).startswith(("[No sections ", "[Pas d’articles ", "[Pas d'articles "))
            records[number] = {
                "source_label": label,
                "section_numbers": numbers,
                "record_type": "no_sections_placeholder" if absent else "repealed" if marked_repealed else "section_record",
                "heading": text(child.find("MarginalNote")),
                "heading_path": [headings[k] for k in sorted(headings)],
                "marked_repealed": marked_repealed,
                "in_force_attribute": child.get("in-force"),
                "source_inforce_start_date": child.get(LIMS + "inforce-start-date"),
                "source_last_amended": child.get(LIMS + "lastAmendedDate"),
                "text_sha256": hashlib.sha256(text(child).encode("utf-8")).hexdigest(),
            }
    if not records:
        raise ValueError("No direct body sections found")
    schedules = root.findall("Schedule")
    return {
        "current_to": root.get(LIMS + "current-date"),
        "last_amended": root.get(LIMS + "lastAmendedDate"),
        "sections": records,
        "schedule_nodes": len(schedules),
        "appendix_categories": {
            "forms": sum(text(s.find("ScheduleFormHeading/Label")).startswith(("FORM ", "FORMULE ")) for s in schedules),
            "related_provisions": sum(s.get("id") == "RelatedProvs" for s in schedules),
            "amendments_not_in_force": sum(s.get("id") == "NifProvs" for s in schedules),
            "other_schedules": sum(s.get("id") not in ("RelatedProvs", "NifProvs") and not text(s.find("ScheduleFormHeading/Label")).startswith(("FORM ", "FORMULE ")) for s in schedules),
        },
        "schedule_labels": [text(s.find("ScheduleFormHeading/Label")) for s in schedules],
    }


def combine(english, french, manifest):
    if list(english["sections"]) != list(french["sections"]):
        raise ValueError("English and French body section labels or order differ")
    for source in (english, french):
        if source["current_to"] != manifest["source_current_to"]:
            raise ValueError("XML current-to date differs from the manifest")
        if source["last_amended"] != manifest["source_last_amended"]:
            raise ValueError("XML amendment date differs from the manifest")
    sections = [
        {"section": number, "en": english["sections"][number], "fr": french["sections"][number]}
        for number in english["sections"]
    ]
    return {
        "schema_version": 1,
        "generated_from_commit": manifest["commit"],
        "source_current_to": manifest["source_current_to"],
        "source_last_amended": manifest["source_last_amended"],
        "scope": "Direct Statute/Body/Section records, including grouped repeal labels; not a count of offences or current enforceable provisions",
        "text_fingerprint": "SHA-256 of joined XML text with whitespace collapsed; not a legal equivalence test",
        "counts": {
            "body_section_records": len(sections),
            "expanded_label_identifiers_including_placeholders": sum(len(s["en"]["section_numbers"]) for s in sections),
            "en_marked_repealed": sum(s["en"]["marked_repealed"] for s in sections),
            "fr_marked_repealed": sum(s["fr"]["marked_repealed"] for s in sections),
            "en_no_sections_placeholders": sum(s["en"]["record_type"] == "no_sections_placeholder" for s in sections),
            "fr_no_sections_placeholders": sum(s["fr"]["record_type"] == "no_sections_placeholder" for s in sections),
            "en_appendix_nodes": english["schedule_nodes"],
            "fr_appendix_nodes": french["schedule_nodes"],
        },
        "appendix_scope": "XML Schedule nodes include schedules, forms, related provisions and amendments not in force; their contents are not indexed as body sections",
        "appendix_categories": {"en": english["appendix_categories"], "fr": french["appendix_categories"]},
        "appendix_labels": {"en": english["schedule_labels"], "fr": french["schedule_labels"]},
        "sections": sections,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--english", type=Path, default=Path(".cache/C-46.en.xml"))
    parser.add_argument("--french", type=Path, default=Path(".cache/C-46.fr.xml"))
    parser.add_argument("--manifest", type=Path, default=Path("data/source-manifest.json"))
    parser.add_argument("--output", type=Path, default=Path("data/section-inventory.json"))
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    parsed = {}
    for language, path in (("en", args.english), ("fr", args.french)):
        raw = path.read_bytes()
        verify_bytes(raw, manifest["files"][language])
        parsed[language] = parse_source(raw, language)
    inventory = combine(parsed["en"], parsed["fr"], manifest)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(inventory["counts"], sort_keys=True))


if __name__ == "__main__":
    main()
