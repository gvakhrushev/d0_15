"""Guard the numerical readout of an exact, cancellation-prone Q(phi) value."""
from decimal import Decimal, localcontext
from math import sqrt
from pathlib import Path
import unittest


class GoldenFeedbackPrecisionTest(unittest.TestCase):
    def test_exact_isocoupling_value_is_not_rounded_before_cancellation(self):
        path = (Path(__file__).resolve().parents[1] / "02_REGISTRY/research/certificates/"
                "a4d_single_native_feedback_sourced_einstein_bridge_check.py")
        source = path.read_text(encoding="utf-8").split("\np = Golden(0, 1)", 1)[0]
        namespace = {"__name__": "golden_feedback_precision_test"}
        # dataclasses needs a registered module; the source prefix only declares
        # imports and the exact-number class, without executing the certificate.
        import types
        import sys
        module = types.ModuleType(namespace["__name__"])
        sys.modules[module.__name__] = module
        try:
            exec(compile(source, str(path), "exec"), module.__dict__)
            value = module.Golden(-199345341682624, 322547539127872) / 5040809
            with localcontext() as context:
                context.prec = 110
                reference = (Decimal(-199345341682624) +
                             Decimal(322547539127872) * (Decimal(5).sqrt()-1)/2) / Decimal(5040809)
            old_float = float(value.a) + float(value.b) * (sqrt(5)-1)/2
            self.assertLess(abs(value.value()-float(reference)), 1e-15)
            self.assertGreater(abs(old_float-float(reference)), 1e-10)
        finally:
            del sys.modules[module.__name__]


if __name__ == "__main__":
    unittest.main()
