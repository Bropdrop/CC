#!/usr/bin/env python3
"""Check declared coverage, dates, source links and local document integrity."""

from datetime import date
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(root=ROOT):
    errors = []
    register = read_json(root / "data/entries.json")
    manifest = read_json(root / "data/source-manifest.json")
    inventory = read_json(root / "data/section-inventory.json")
    if inventory["generated_from_commit"] != manifest["commit"]:
        errors.append("Inventory and source manifest refer to different commits")
    if inventory["source_current_to"] != manifest["source_current_to"]:
        errors.append("Inventory and source manifest have different consolidation dates")
    records = inventory["sections"]
    if inventory["counts"]["body_section_records"] != len(records):
        errors.append("Inventory count differs from its actual records")
    by_section = {}
    for record in records:
        if record["en"]["section_numbers"] != record["fr"]["section_numbers"]:
            errors.append(f"Bilingual identifier mismatch: {record['section']}")
        for number in record["en"]["section_numbers"]:
            if number in by_section:
                errors.append(f"Repeated inventory identifier: {number}")
            by_section[number] = record
    entries = register["entries"]
    seen_paths = set()
    seen_ids = set()
    for entry in entries:
        key = entry["id"]
        path = (root / entry["path"]).resolve()
        if key in seen_ids:
            errors.append(f"Duplicate entry id: {key}")
        seen_ids.add(key)
        if path in seen_paths:
            errors.append(f"Duplicate entry path: {key}")
        seen_paths.add(path)
        if not path.is_relative_to(root.resolve()) or not path.is_file():
            errors.append(f"Missing or invalid entry path: {key}")
            continue
        raw = path.read_bytes()
        body = raw.decode("utf-8")
        if hashlib.sha256(raw).hexdigest() != entry["content_sha256"]:
            errors.append(f"Entry changed since its register record: {key}")
        if not body.startswith("# ") or "**Scope:**" not in body:
            errors.append(f"Missing title or scope: {key}")
        status = entry["review_status"]
        if status != "draft" or entry["professional_legal_review"] is not None:
            errors.append(f"This initial register supports drafts only; add a reviewed-revision workflow before promoting: {key}")
        if "Draft — source checked; professional legal review pending." not in body:
            errors.append(f"Draft status is not visible: {key}")
        try:
            checked = date.fromisoformat(entry["checked_on"])
            current = date.fromisoformat(entry["web_consolidation_current_to"])
            snapshot = date.fromisoformat(entry["xml_snapshot_current_to"])
            if current > checked or snapshot > checked:
                errors.append(f"Source date is later than check date: {key}")
        except (TypeError, ValueError):
            errors.append(f"Invalid date: {key}")
        if entry["xml_snapshot_current_to"] != manifest["source_current_to"]:
            errors.append(f"Wrong pinned source date: {key}")
        if not entry["statute_sections"] or not entry["statute_scope"]:
            errors.append(f"No declared statute scope: {key}")
        for number in entry["statute_sections"]:
            if number not in by_section:
                errors.append(f"Unknown section {number}: {key}")
            elif by_section[number]["en"]["record_type"] != "section_record":
                errors.append(f"Entry targets a repealed or absent snapshot record: {key}")
        if not entry["source_urls"]:
            errors.append(f"No sources: {key}")
        for url in entry["source_urls"]:
            if urlsplit(url).scheme != "https" or url not in body:
                errors.append(f"Source URL is invalid or not visible in entry: {key}")
    actual_paths = {p.resolve() for p in (root / "content").rglob("*.md")}
    if actual_paths != seen_paths:
        errors.append("Content files and entry register do not match")
    for path in root.rglob("*.md"):
        if ".cache" in path.parts or ".git" in path.parts:
            continue
        for target in LINK.findall(path.read_text(encoding="utf-8")):
            parts = urlsplit(target)
            if parts.scheme or parts.netloc or not parts.path:
                continue
            destination = (path.parent / unquote(parts.path)).resolve()
            if not destination.is_relative_to(root.resolve()) or not destination.exists():
                errors.append(f"Broken local link in {path.relative_to(root)}: {target}")
    return errors, len(entries), len(records)


def main():
    try:
        errors, entries, records = check()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Validation could not complete: {exc}", file=sys.stderr)
        return 1
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"PASS: {entries} draft entries; {records} structural records; source dates, hashes and local links checked.")
    print("Legal correctness, source URL availability and professional review are not established by this check.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
