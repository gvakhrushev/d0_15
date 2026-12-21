"""Exercise the snapshot reader, selection and verdict without a network or a real cache."""
from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "04_CERTIFICATES"))
import vp_ligo_merger_mass_defect_current_catalog as gw


def event(n=0, **fields):
    record = {
        "commonName": f"GW{n}", "catalog.shortName": "example", "version": 1,
        "mass_1_source": 30, "mass_2_source": 20 + n, "final_mass_source": 48 + n,
        "chi_eff": 0, "far": 0, "p_astro": None,
        **{k + "_unit": "M_sun" for k in gw.MASS_FIELDS},
    }
    return {f"GW{n}-v1": {**record, **fields}}


class CatalogTest(unittest.TestCase):
    def test_selection_records_each_exclusion(self):
        records = {
            **event(0, chi_eff=None), **event(1, far=None), **event(2, final_mass_source=None),
            **event(3, mass_2_source=2, final_mass_source=31),
            **event(4, final_mass_source=60), **event(5, far=None, p_astro=0.9),
        }
        rows, dropped = gw.evaluate(records)
        self.assertEqual([r["event_name"] for r in rows], ["GW5"])
        self.assertEqual([r["reason"] for r in dropped], [
            "missing_spin", "missing_p_astro_and_far", "missing_mass",
            "component_below_3", "negative_mass_defect",
        ])
        self.assertEqual(len(gw.evaluate(records, historical=True)[0]), 3)
        self.assertEqual(len(gw.evaluate(records, all_events=True)[0]), 3)

    def test_bad_data_is_not_a_success(self):
        for records in (event(chi_eff=1.01), event(mass_2_source_unit="kg"),
                        {**event(), **event(1, commonName="GW0")}, event(version=2)):
            with self.assertRaises(ValueError):
                gw.evaluate(records)
        self.assertNotEqual(gw.loss(23, 17, 0.8, gw.PHI_INV), gw.loss(23, 17, -0.8, gw.PHI_INV))

    def test_verdict_does_not_hide_failures(self):
        records = {}
        for i in range(5):
            m = 20+i
            predicted = gw.d0_loss_fraction(30, m, 0)[1]
            records.update(event(i, final_mass_source=(30+m)*(1-predicted)))
        self.assertTrue(gw.comparison(*gw.evaluate(records))["beats_both"])
        with patch.object(gw, "PHI_INV", 0):
            self.assertFalse(gw.comparison(*gw.evaluate(records))["beats_both"])
        records.update(event(5, mass_1_source=35, mass_2_source=3, final_mass_source=37))
        report = gw.comparison(*gw.evaluate(records))
        self.assertEqual(report["selected"], 6)
        self.assertEqual(report["invalid_selected"], ["GW5-v1"])
        self.assertFalse(report["beats_both"])

    def test_fetch_and_probe(self):
        raw = b'{"events":{}}'
        buf = io.BytesIO()
        with tarfile.open(mode="w", fileobj=buf) as archive:
            member = tarfile.TarInfo("catalog.json")
            member.size = len(raw)
            archive.addfile(member, io.BytesIO(raw))
        content = buf.getvalue()
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "cache/data.json"
            data = dict(local_path=str(target), sha256=hashlib.sha256(raw).hexdigest(), status="READY",
                        archive_sha256=hashlib.sha256(content).hexdigest(), archive_member=member.name,
                        archive_bytes=len(content), download_url="https://example.invalid/table.tar")
            self.assertEqual(gw.manifest_probe(data)[0], gw.SKIP_TOKEN)
            for key in ("sha256", "archive_sha256"):
                with patch.object(gw, "urlopen", return_value=io.BytesIO(content)):
                    with self.assertRaises(ValueError):
                        gw.fetch({**data, key: "0"*64})
                    self.assertFalse(target.exists())
            with patch.object(gw, "urlopen", return_value=io.BytesIO(content)):
                gw.fetch(data)
            self.assertEqual(gw.manifest_probe(data)[0], gw.READY_PENDING_TOKEN)
            target.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                gw.manifest_probe(data)

    def test_missing_cache_and_synthetic_do_not_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            manifest = path / "manifest.json"
            manifest.write_text(json.dumps(dict(local_path=str(path / "absent"), sha256="0"*64)))
            with patch.multiple(gw, MANIFEST=manifest, SUMMARY=path / "summary",
                                RESULTS_CSV=path / "results", ANOMALIES_CSV=path / "anomalies"):
                for args, expected in (([], 0), (["--mode", "synthetic"], 0),
                                       (["--mode", "clean_BBH_run", "--check"], 1)):
                    with patch.object(sys, "argv", ["script"] + args), redirect_stdout(io.StringIO()):
                        self.assertEqual(gw.main(), expected)
                self.assertEqual(list(path.iterdir()), [manifest])


if __name__ == "__main__":
    unittest.main()
