"""Regression tests for Code/Charter identity and unknown source dates."""

import copy
import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location("validate_sources", Path(__file__).parents[1] / "scripts/validate_sources.py")
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)

REGISTRY = {
    "official_source_hosts": ["laws-lois.justice.gc.ca"],
    "instruments": {
        "criminal_code": {"source_path_prefixes": ["/eng/acts/c-46/"], "pinned_snapshot_current_to": "2026-07-21"},
        "charter": {"source_path_prefixes": ["/eng/const/"], "pinned_snapshot_current_to": None},
    },
}
MAPS = {"criminal_code": {"10": "section_record"}, "charter": {"10": "section_record"}}
URL = "https://laws-lois.justice.gc.ca/eng/const/FullText.html"
ENTRY = {
    "id": "charter-10", "checked_on": "2026-12-15", "source_urls": [URL],
    "legal_sources": [{
        "instrument_id": "charter", "sections": ["10"], "provisions": ["10(b)"],
        "snapshot_current_to": None,
        "web_checks": [{"url": URL, "checked_on": "2026-12-15", "current_to": None,
                        "date_note": "No consolidation date displayed in the retrieved official text."}],
    }],
}


class SourceTests(unittest.TestCase):
    def test_charter_date_can_be_unknown_with_an_explanation(self):
        self.assertEqual(module.validate_legal_sources(ENTRY, REGISTRY, MAPS), [])

    def test_identical_section_number_does_not_make_instruments_interchangeable(self):
        entry = copy.deepcopy(ENTRY)
        entry["legal_sources"][0]["instrument_id"] = "criminal_code"
        entry["legal_sources"][0]["snapshot_current_to"] = "2026-07-21"
        errors = module.validate_legal_sources(entry, REGISTRY, MAPS)
        self.assertTrue(any("does not match criminal_code" in e for e in errors))

    def test_charter_cannot_inherit_the_code_snapshot_date(self):
        entry = copy.deepcopy(ENTRY)
        entry["legal_sources"][0]["snapshot_current_to"] = "2026-07-21"
        errors = module.validate_legal_sources(entry, REGISTRY, MAPS)
        self.assertTrue(any("Wrong snapshot date for charter" in e for e in errors))

    def test_unknown_date_without_explanation_is_rejected(self):
        entry = copy.deepcopy(ENTRY)
        entry["legal_sources"][0]["web_checks"][0]["date_note"] = None
        errors = module.validate_legal_sources(entry, REGISTRY, MAPS)
        self.assertTrue(any("needs an explanation" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
