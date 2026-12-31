"""Mutate temporary copies. No expected evidence or installed package is changed."""
import argparse
from hashlib import sha256
from pathlib import Path
import runpy
import shutil
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def local_digests(copy):
    files = sorted(p for p in copy.rglob("*") if p.suffix in {".lean", ".json", ".py"})
    (copy/"SHA256SUMS").write_text("".join(
        sha256(p.read_bytes()).hexdigest()+"  "+p.relative_to(copy).as_posix()+"\n" for p in files))


def mutation(which, repo):
    with TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        dest = work/"trial"
        shutil.copytree(ROOT, dest)
        runner = runpy.run_path(str(dest/"replay.py"))
        runner["manifest"]()
        lean = dest/"checks/AddressCredit.lean"
        expected = dest/"evidence/expected.json"
        why = "input files or digests differ"
        if which == "unlisted":
            (dest/"checks/extra.lean").write_text("import Admitted\n")
        elif which == "deleted":
            lean.unlink()
        elif which == "modified":
            lean.write_text(lean.read_text().replace("theorem saving", "theorem edited"))
        elif which == "modified evidence":
            expected.write_bytes(expected.read_bytes()+b" ")
        elif which == "link":
            lean.unlink()
            lean.symlink_to(ROOT/"checks/AddressCredit.lean")
            why = "input link"
        elif which == "new digest for false evidence":
            expected.write_text(expected.read_text().replace("10472", "10473"))
            local_digests(dest)
            why = "finite evidence differs"
        elif which == "new digest for false continuation":
            nxt = dest/"evidence/continuation.json"
            nxt.write_text(nxt.read_text().replace("243961", "243960"))
            local_digests(dest)
            why = "continuation evidence differs"
        elif which == "new digest for false calendar":
            cal = dest/"evidence/calendar.json"
            cal.write_text(cal.read_text().replace('"stop": 22', '"stop": 21'))
            local_digests(dest)
            why = "calendar evidence differs"
        elif which == "new digest for false joint bill":
            shared = dest/"evidence/shared.json"
            shared.write_text(shared.read_text().replace('"P61": 781', '"P61": 780'))
            local_digests(dest)
            why = "shared evidence differs"
        elif which == "new digest for false serial reading":
            serial = dest/"evidence/serial.json"
            serial.write_text(serial.read_text().replace('"kept_ticket": 783', '"kept_ticket": 781'))
            local_digests(dest)
            why = "serial evidence differs"
        elif which == "new digest for false frozen pair":
            output = dest/"evidence/path.json"
            output.write_text(output.read_text().replace('"expensive": 180', '"expensive": 179'))
            local_digests(dest)
            why = "path evidence differs"
        elif which == "new digest for false witness":
            output = dest/"evidence/debit.json"
            output.write_text(output.read_text().replace('"first_witness": 281', '"first_witness": 280'))
            local_digests(dest)
            why = "debit evidence differs"
        elif which == "new digest for false late answer":
            output = dest/"evidence/tail.json"
            output.write_text(output.read_text().replace('"count_1024": 7', '"count_1024": 0'))
            local_digests(dest)
            why = "tail evidence differs"
        elif which == "new digest for false rounding":
            output = dest/"evidence/rounding.json"
            output.write_text(output.read_text().replace('"small_cases": 1533', '"small_cases": 1532'))
            local_digests(dest)
            why = "rounding evidence differs"
        elif which == "new digest for false refund":
            output = dest/"evidence/prices.json"
            output.write_text(output.read_text().replace('"middle_four": 51', '"middle_four": 50'))
            local_digests(dest)
            why = "price evidence differs"
        elif which == "inputs changed during check":
            code = dest/"checks/check_account.py"
            code.write_text(code.read_text() + '\nfrom pathlib import Path\n'
                            'p=Path(__file__).with_name("Reference.lean")\n'
                            'p.write_text(p.read_text()+"\\n")\n')
            local_digests(dest)
        elif which == "duplicate theorem report":
            who = dest/"checks/TailCommon.lean"
            who.write_text(who.read_text().replace("common_close_at", "single_date"))
            local_digests(dest)
            why = "duplicate theorem report D0.Origin.Path.single_date"
        elif which == "missing theorem report":
            lean.write_text(lean.read_text().replace("#print axioms D0.Origin.saving", ""))
            local_digests(dest)
            why = "AddressCredit missing reports"
        elif which == "unproved theorem":
            lean.write_text(lean.read_text() + "\ntheorem err : False := by sorry\n")
            local_digests(dest)
            why = "unexpected proof shortcut"
        try:
            runner["manifest"]()
            if which in ("missing theorem report", "unproved theorem", "duplicate theorem report"):
                module = runner["pinned"](repo, work/"orders")
                pins, lib = work/"pins", work/"lib"
                module.extract(repo, pins)
                names = {n for n, _ in module.modules(pins)}
                lib.mkdir()
                runner["proof"](module, repo/"03_FORMALIZATION/.lake/packages", pins, lib, names, 1)
            runner["finite"]()
            runner["manifest"]()
        except ValueError as error:
            if why not in str(error):
                raise
            print("refused", which)
        else:
            raise AssertionError(which+" passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--git", type=Path, help="also test Lean guards with local Git inputs and elan")
    args = parser.parse_args()
    cases = ["unlisted", "deleted", "modified", "modified evidence", "link",
             "new digest for false evidence", "new digest for false continuation",
             "new digest for false calendar", "new digest for false joint bill",
             "new digest for false serial reading", "new digest for false frozen pair",
             "new digest for false witness", "new digest for false late answer", "new digest for false rounding",
             "new digest for false refund", "inputs changed during check"]
    if args.git:
        cases += ["missing theorem report", "unproved theorem", "duplicate theorem report"]
    for case in cases:
        mutation(case, args.git.resolve() if args.git else None)
    print(len(cases), "adverse runner checks passed")
