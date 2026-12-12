#!/usr/bin/env python3
"""Hostile controls for the historical intake digest guard."""
import hashlib
from pathlib import Path
import tempfile
import unittest

import check_research_intake_pins as guard


class ResearchIntakePinTests(unittest.TestCase):
    def test_digest_detects_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);path=root/'owner.txt';path.write_bytes(b'original')
            digest=hashlib.sha256(b'original').hexdigest()
            guard.verify_file(root,'owner.txt',digest)
            path.write_bytes(b'changed')
            with self.assertRaises(ValueError):
                guard.verify_file(root,'owner.txt',digest)

    def test_rejects_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                guard.verify_file(Path(tmp),'../outside','0'*64)


if __name__=='__main__':
    unittest.main()
