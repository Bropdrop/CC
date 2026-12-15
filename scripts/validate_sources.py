"""Validate instrument-specific provision references without asserting legal accuracy."""

from datetime import date
from urllib.parse import urlsplit


def validate_legal_sources(entry, registry, section_maps):
    errors = []
    key = entry["id"]
    try:
        entry_checked = date.fromisoformat(entry["checked_on"])
    except (TypeError, ValueError):
        return [f"Invalid entry check date: {key}"]
    sources = entry.get("legal_sources")
    if not sources:
        return [f"No instrument-specific legal sources: {key}"]
    seen = set()
    for source in sources:
        instrument_id = source.get("instrument_id")
        instrument = registry["instruments"].get(instrument_id)
        if instrument is None:
            errors.append(f"Unknown legal instrument {instrument_id!r}: {key}")
            continue
        if instrument_id in seen:
            errors.append(f"Repeated instrument source record {instrument_id}: {key}")
        seen.add(instrument_id)
        sections = source.get("sections", [])
        provisions = source.get("provisions", [])
        if not sections or not provisions:
            errors.append(f"Missing declared legal scope for {instrument_id}: {key}")
        if len(sections) != len(set(sections)):
            errors.append(f"Repeated section in {instrument_id}: {key}")
        available = section_maps.get(instrument_id, {})
        for number in sections:
            if number not in available:
                errors.append(f"Unknown section {number} in {instrument_id}: {key}")
            elif available[number] != "section_record":
                errors.append(f"Section {number} is repealed or absent in the source snapshot: {key}")
        for provision in provisions:
            if provision.split("(", 1)[0] not in sections:
                errors.append(f"Provision {provision} is outside declared sections: {key}")
        snapshot = source.get("snapshot_current_to")
        if snapshot != instrument["pinned_snapshot_current_to"]:
            errors.append(f"Wrong snapshot date for {instrument_id}: {key}")
        if snapshot is not None:
            try:
                if date.fromisoformat(snapshot) > entry_checked:
                    errors.append(f"Snapshot is later than entry check: {key}")
            except (TypeError, ValueError):
                errors.append(f"Invalid snapshot date: {key}")
        checks = source.get("web_checks", [])
        if not checks:
            errors.append(f"No official source check for {instrument_id}: {key}")
        for check in checks:
            url = check.get("url", "")
            checked_urls = [url]
            if check.get("retrieved_url"):
                checked_urls.append(check["retrieved_url"])
            for checked_url in checked_urls:
                parsed = urlsplit(checked_url)
                host = (parsed.hostname or "").lower().removeprefix("www.")
                if (parsed.scheme != "https"
                        or host not in registry["official_source_hosts"]
                        or not any(parsed.path.lower().startswith(prefix) for prefix in instrument["source_path_prefixes"])):
                    errors.append(f"Official source URL does not match {instrument_id}: {key}")
            if url not in entry["source_urls"]:
                errors.append(f"Official source is not included in the entry's visible sources: {key}")
            try:
                checked = date.fromisoformat(check["checked_on"])
                if checked > entry_checked:
                    errors.append(f"Source check is later than entry check: {key}")
                current = check.get("current_to")
                if current is None:
                    if not str(check.get("date_note") or "").strip():
                        errors.append(f"Unknown consolidation date needs an explanation: {key}")
                elif date.fromisoformat(current) > checked:
                    errors.append(f"Consolidation date is later than source check: {key}")
            except (KeyError, TypeError, ValueError):
                errors.append(f"Invalid official source date: {key}")
    return errors
