"""Offline checks for the two QNM input contracts and the actual command."""
from itertools import combinations, permutations
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CERT = ROOT / "04_CERTIFICATES"
sys.path.insert(0, str(CERT))
import vp_qnm_delta0_overtone_ladder as gate

FROZEN = {"delta0", "ladder_spacing", "generation_count"}
FITS = {"mass", "spin", "phase", "amplitude"}
MODEL = gate._clean_model()
HEADER = "event_id,mode_label,omega_real,omega_imag,sigma_real,sigma_imag,source,extraction_method\n"
ROW = "example,n0,1,-2e-1,0,0.01,fixture,test\n"


def schema(name):
    return json.loads((CERT / "schemas" / name).read_text(encoding="utf-8"))


class ModelTests(unittest.TestCase):
    def test_public_model_contract(self):
        doc = schema("qnm_delta0_model.schema.json")
        self.assertEqual(set(doc["required"]), set(MODEL))
        self.assertEqual(doc["type"], "object")
        props = doc["properties"]
        self.assertEqual(set(props), set(MODEL))
        self.assertEqual(props["delta0_source"], {"type": "string", "enum": ["D0.NumberTheory"]})
        self.assertEqual(props["pre_registered_before_data"], {"type": "boolean", "const": True})
        for key in ("model_version", "mode_formula"):
            self.assertEqual(props[key], {"type": "string"})
        for key in ("free_parameters", "allowed_fit_parameters", "forbidden_fit_parameters"):
            self.assertEqual(props[key]["type"], "array")
            self.assertEqual(props[key]["items"]["type"], "string")
        rule = props["forbidden_fit_parameters"]
        self.assertEqual(set(rule["items"]["enum"]), FROZEN)
        self.assertEqual({x["contains"]["const"] for x in rule["allOf"]}, FROZEN)
        self.assertEqual(set(props["allowed_fit_parameters"]["items"]["enum"]), FITS)
        self.assertEqual(set(props["free_parameters"]["items"]["not"]["enum"]), FROZEN)
        self.assertEqual(set(MODEL["forbidden_fit_parameters"]), FROZEN)
        self.assertFalse(gate.validate_model_schema(MODEL))

    def test_frozen_and_allowed(self):
        for key in MODEL:
            partial = {k: v for k, v in MODEL.items() if k != key}
            self.assertTrue(gate.validate_model_schema(partial), key)
        for key in ("allowed_fit_parameters", "free_parameters", "forbidden_fit_parameters"):
            for value in [None, 1, {}, "delta0 ladder_spacing generation_count", [1], [None]]:
                self.assertTrue(gate.validate_model_schema(dict(MODEL, **{key: value})))
        for param in FROZEN:
            for key, names in [("free_parameters", [param]), ("allowed_fit_parameters", [param]),
                               ("forbidden_fit_parameters", sorted(FROZEN - {param}))]:
                self.assertTrue(gate.validate_model_schema(dict(MODEL, **{key: names})))
        self.assertTrue(gate.validate_model_schema(
            dict(MODEL, forbidden_fit_parameters=sorted(FROZEN) + ["spin"])))
        for order in permutations(sorted(FROZEN)):
            for n in range(5):
                for fits in combinations(sorted(FITS), n):
                    legal = dict(MODEL, forbidden_fit_parameters=list(order),
                                 allowed_fit_parameters=list(fits))
                    self.assertFalse(gate.validate_model_schema(legal))
        for wrong in [dict(model_version=1), dict(mode_formula=[]), dict(delta0_source="fitted"),
                      dict(pre_registered_before_data=1), dict(pre_registered_before_data=False)]:
            self.assertTrue(gate.validate_model_schema(dict(MODEL, **wrong)))

    def test_csv_numeric_fields(self):
        doc = schema("qnm_extracted_modes.schema.json")
        self.assertEqual(set(doc["required"]), set(gate.COLUMNS))
        self.assertEqual(set(doc["properties"]), set(gate.COLUMNS))
        row = dict(zip(gate.COLUMNS, ROW.strip().split(",")))
        self.assertFalse(gate.validate_modes_schema([row]))
        for name in gate.COLUMNS:
            self.assertTrue(gate.validate_modes_schema([{k: v for k, v in row.items() if k != name}]))
            if name in gate.NUMERIC:
                self.assertEqual(doc["properties"][name], {"type": "number"})
                for bad in ["", "NaN", "-Infinity", "1_2", "1a", "1e", "1,2"]:
                    self.assertTrue(gate.validate_modes_schema([row, dict(row, **{name: bad})]))
            else:
                self.assertEqual(doc["properties"][name], {"type": "string"})


class GateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        folder = self.root / "04_CERTIFICATES"
        data = folder / "data"
        data.mkdir(parents=True)
        self.program = folder / Path(gate.__file__).name
        shutil.copyfile(gate.__file__, self.program)
        shutil.copyfile(CERT / "cert_runtime.py", folder / "cert_runtime.py")
        self.model = data / gate.MODEL_FILE.name
        self.table = data / gate.MODES_FILE.name

    def observe(self, *reasons, optimized=False):
        process = subprocess.run([sys.executable, "-E", "-B", "-S",
                                  *(["-OO"] if optimized else []), str(self.program)],
                                 cwd=self.root, timeout=10, text=True, capture_output=True)
        lines = process.stdout.splitlines()
        self.assertFalse(any(x.startswith("PASS") for x in lines))
        if reasons:
            self.assertEqual(process.returncode, 0, process.stderr)
            self.assertEqual(process.stderr, "")
            self.assertEqual(lines.count(gate.NO_GO_TOKEN), 1)
            self.assertEqual(len(lines), 2 + len(reasons))
            for reason, line in zip(reasons, lines[2:]):
                self.assertIn(reason, line)
        else:
            self.assertNotEqual(process.returncode, 0, process.stdout)
            self.assertNotIn(gate.NO_GO_TOKEN, lines)
            self.assertIn("Error", process.stderr)

    def test_missing_empty_complete(self):
        self.observe("missing preregistered", "missing extracted")
        self.table.write_text(HEADER, encoding="utf-8")
        self.observe("missing preregistered", "no data rows")
        self.model.write_text(json.dumps(MODEL), encoding="utf-8")
        self.observe("no data rows")
        self.table.write_text(HEADER + ROW, encoding="utf-8")
        self.observe("not implemented in this gate")
        self.table.write_text("extra," + HEADER + "ok," + ROW, encoding="utf-8")
        self.observe("not implemented in this gate", optimized=True)
        self.table.unlink()
        self.observe("missing extracted")

    def test_corrupt_or_ambiguous_model(self):
        raw = json.dumps(MODEL)
        for value in ["broken", "[]", "{}", '{"delta0_source":"fit",' + raw[1:],
                      raw[:-1] + ', "unknown": NaN}', json.dumps(dict(MODEL, free_parameters=["delta0"]))]:
            self.model.write_text(value, encoding="utf-8")
            self.observe()
        self.table.write_text(HEADER + ROW, encoding="utf-8")
        self.observe(optimized=True)

    def test_corrupt_or_ambiguous_table(self):
        for value in ["", "event_id\n", HEADER + "x\n", HEADER + ROW.rstrip() + ",x\n",
                      "event_id," + HEADER + "second," + ROW, HEADER + '"unterminated',
                      HEADER + ROW.replace("-2e-1", "nan")]:
            self.table.write_text(value, encoding="utf-8")
            self.observe()
        self.model.write_text(json.dumps(MODEL), encoding="utf-8")
        self.observe(optimized=True)

    def test_selftest_survives_optimization(self):
        raw = self.program.read_text(encoding="utf-8")
        self.program.write_text(raw.replace("return (p - p * p) / 2.0", "return 0.0"), encoding="utf-8")
        self.observe(optimized=True)


if __name__ == "__main__":
    unittest.main()
