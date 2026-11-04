"""Controls for the exact Book02 version gate and byte-boundary mapping."""
import hashlib
from pathlib import Path
import unittest

from tools import c0_book02_version as version


class Book02VersionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corrected = (Path(__file__).resolve().parents[1] / version.PATH).read_bytes()
        if cls.corrected.count(version.CORRECTED) != 1:
            raise AssertionError("corrected Book02 text is missing or ambiguous")
        cls.original = cls.corrected.replace(version.CORRECTED, version.ORIGINAL)

    def test_exact_versions_and_historical_evidence(self):
        old = version.classify(self.original, version.ORIGINAL_BLOB,
                               self.original, version.ORIGINAL_BLOB)
        new = version.classify(self.original, version.ORIGINAL_BLOB,
                               self.corrected, version.CORRECTED_BLOB)
        self.assertEqual(old["version"], "historical")
        self.assertEqual(new["version"], "corrected")
        self.assertEqual(old["section_range"], [12086, 15801])
        self.assertEqual(new["section_range"], [12086, 15810])
        self.assertEqual(new["semantic_acceptance"], "not_assessed")
        self.assertEqual(hashlib.sha256(self.corrected[12086:15810]).hexdigest(),
                         version.SECTION_CORRECTED_SHA256)

    def test_mutations_and_false_blob_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "source changed"):
            version.classify(self.original, version.ORIGINAL_BLOB,
                             self.corrected + b"x", version.CORRECTED_BLOB)
        with self.assertRaisesRegex(ValueError, "source changed"):
            version.classify(self.original, version.ORIGINAL_BLOB,
                             self.corrected, version.ORIGINAL_BLOB)
        with self.assertRaisesRegex(ValueError, "historical"):
            version.classify(self.original + b"x", version.ORIGINAL_BLOB,
                             self.corrected, version.CORRECTED_BLOB)

    def test_mapping_does_not_hide_internal_boundaries(self):
        self.assertEqual(version.translate_offset(version.OFFSET), version.OFFSET)
        self.assertEqual(version.translate_offset(version.OFFSET + len(version.ORIGINAL)),
                         version.OFFSET + len(version.CORRECTED))
        with self.assertRaisesRegex(ValueError, "inside"):
            version.translate_offset(version.OFFSET + 1)


if __name__ == "__main__":
    unittest.main()
