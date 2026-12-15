"""Regression cases for the inventory's scope and source identity."""

import hashlib
import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location("inventory", Path(__file__).parents[1] / "scripts/build_inventory.py")
inventory = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(inventory)


def xml(language="en", label="1"):
    return f'''<Statute xmlns:lims="http://justice.gc.ca/lims" xml:lang="{language}"
        lims:current-date="2026-07-21" lims:lastAmendedDate="2026-07-18">
      <Body><Heading level="1"><TitleText>Example</TitleText></Heading>
        <Section><Label>{label}</Label><Text><Repealed>Repealed</Repealed></Text></Section>
      </Body>
      <Schedule><ScheduleFormHeading><Label>FORM 1</Label></ScheduleFormHeading>
        <Section><Label>1</Label><Text>A form's own numbering</Text></Section>
        <RelatedOrNotInForce><Section><Label>1</Label><Text>Another Act</Text></Section></RelatedOrNotInForce>
      </Schedule></Statute>'''.encode()


class InventoryTests(unittest.TestCase):
    def test_nested_numbering_is_excluded_and_repealed_record_retained(self):
        parsed = inventory.parse_source(xml(), "en")
        self.assertEqual(list(parsed["sections"]), ["1"])
        self.assertTrue(parsed["sections"]["1"]["marked_repealed"])
        self.assertEqual(parsed["schedule_nodes"], 1)

    def test_duplicate_body_numbering_is_an_error(self):
        raw = xml().replace(b"</Body>", b"<Section><Label>1</Label></Section></Body>")
        with self.assertRaisesRegex(ValueError, "repeated"):
            inventory.parse_source(raw, "en")

    def test_bilingual_label_mismatch_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "labels"):
            inventory.combine(inventory.parse_source(xml(), "en"), inventory.parse_source(xml("fr", "2"), "fr"), {})

    def test_translated_grouped_repeals_share_identifiers(self):
        for english, french, expected in (("157 and 158", "157 et 158", ["157", "158"]),
                                           ("614 to 619", "614 à 619", [str(n) for n in range(614, 620)]),
                                           ("672.65 and 672.66", "672.65 et 672.66", ["672.65", "672.66"])):
            self.assertEqual(inventory.section_numbers(english), expected)
            self.assertEqual(inventory.section_numbers(french), expected)

    def test_no_sections_placeholder_is_not_marked_repealed_or_active(self):
        raw = xml(label="672.65 and 672.66").replace(b"<Repealed>Repealed</Repealed>", b"[No sections 672.65 and 672.66]")
        record = inventory.parse_source(raw, "en")["sections"]["672.65,672.66"]
        self.assertEqual(record["record_type"], "no_sections_placeholder")
        self.assertFalse(record["marked_repealed"])

    def test_changed_source_byte_is_rejected(self):
        raw = xml()
        expected = {
            "size_bytes": len(raw),
            "git_blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
        inventory.verify_bytes(raw, expected)
        with self.assertRaisesRegex(ValueError, "Git blob SHA"):
            inventory.verify_bytes(raw.replace(b"Example", b"example"), expected)


if __name__ == "__main__":
    unittest.main()
