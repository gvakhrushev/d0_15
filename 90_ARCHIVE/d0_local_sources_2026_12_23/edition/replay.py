"""Повторить расчёты из электронного издания D0. Команды выполняются локально."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path
import subprocess
import sys

here = Path(__file__).resolve().parent
cert = "04_CERTIFICATES/"
experiments = "05_EXPERIMENTS/CausalIntervals/"
paper = "90_ARCHIVE/d0_closure_2026_12_22/"


def expect(ok, message):
    if not ok:
        raise SystemExit("Расхождение. " + message)


def files():
    paths = set()
    for line in (here/"SHA256SUMS").read_text("utf-8").splitlines():
        h, name = line.split("  ", 1)
        f = here/name
        expect(f.is_file() and f.resolve().is_relative_to(here), name)
        expect(hashlib.sha256(f.read_bytes()).hexdigest() == h, name)
        paths.add(name)
    source_files = {f.relative_to(here).as_posix() for f in here.rglob("*.py")}
    expect(source_files == {name for name in paths if name.endswith(".py")}, "Состав программ изменился")
    print("Контрольные суммы совпали для", len(paths), "файлов.")


def run(folder, path, *args, stdin=None, code=0, show=False):
    command = [sys.executable, "-B", "-W", "error", path, *args]
    print(f"{folder}  {Path(path).name} {' '.join(args)}", flush=True)
    p = subprocess.run(command, cwd=here/folder, input=stdin, text=True, encoding="utf-8",
                       stdout=subprocess.PIPE)
    if show or p.returncode != code:
        print(p.stdout.rstrip())
    expect(p.returncode == code, path + "  " + str(p.returncode))
    if code == 2:
        expect("RESULT: HONEST-OPEN rc=2" in p.stdout, path)
        print("Условие остаётся открытым.")
    return p.stdout


def rows():
    seen = set()
    found = {}
    with (here/"readings.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            item = r["profile"], int(r["study_row"]), int(r["side_in_study"])
            v = Q(int(r["W_num"]), int(r["W_den"]))
            q = Q(int(r["signed_gap"]), int(r["group_size"]))
            cap = Q(int(r["threshold_num"]), int(r["threshold_den"]))
            expect(int(r["n"]) == 1024 and cap == Q(9, 256) and v == q * cap, str(item))
            expect(int(r["over_limit"]) == (abs(v) > cap), str(item))
            expect(int(r["interior_marks"]) == max(0, (abs(q.numerator)-1)//q.denominator), str(item))
            expect(item not in seen, str(item))
            seen.add(item)
            if abs(v) > cap:
                found.setdefault(item[0], set()).add(item[1:])
    frame = {0, 5, 10, 15}
    fields = {16, 17}
    wanted = {"circle":fields, "radiation":frame, "extra":frame | fields}
    expect(seen == {(k, i, s) for k in [*wanted, "line", "transverse"]
                    for i in range(74) for s in [-1, 1]}, "Состав таблицы")
    expect(found == {k:{(i, s) for i in indices for s in [-1, 1]}
                     for k, indices in wanted.items()}, "Строки за пределами допуска")
    print("В готовой таблице 740 значений, 24 за пределами 9/256.")


def quick():
    q8 = cert + "vp_q8_dedekind_minimality.py"
    future = cert + "close_gap_e_dimensional_check.py"
    scene = cert + "vp_spectral_scene_rigidity.py"
    bits = "01000000010000000000010000000100000100010000010000000100000000010000000100"
    run("main", q8)
    record = json.loads(run("main", q8, "--record", bits))
    expect(record["distinct_names"] == 8 and record["first_mismatch"] is None and
           record["identifies"] is None and record["pairs_after_a_b"] is None,
           "Сама запись не определяет обе границы")
    for filename, pairs in [("eight", [8, 8]), ("ninth-a", [9, 8]), ("ninth-b", [8, 9])]:
        machine = (here/"inputs"/(filename+".json")).read_text("utf-8")
        v = json.loads(run("main", future, "--machine", "-", stdin=machine))["single_record"]
        expect(v["observed"] == bits and v["pairs_after_a_b"] == pairs and
               v["identifies"] == (max(pairs) == 8), filename)
        print(f"  {filename}    пары {pairs}    совпали все 74 бита")
    run("main", future, "--future")
    run("main", future, code=2)
    for option, low, high in [("--edges", "330", "362"), ("--walks", "14719", "16565")]:
        match = json.loads(run("main", scene, option, low, high))["matches"]
        expect(match == [dict(sizes=[9,11,13], sites=33, edges=359, triangles=1287,
                             no_return=14990, all_walks=15708)], option)
    run("main", cert+"vp_scene_triple_unique.py")
    run("main", cert+"vp_detection_quadratic_types.py")
    draw = json.loads(run("main", cert+"vp_golden_readout_symmetrization.py",
                          "--repeat", "1/2", "0", "1/2", "0"))
    expect(draw["mean_in_1_p"] == ["2", "3/2"] and draw["repeat_from"] == 0, "Средняя работа")
    print("Три устройства, работа и размеры 9, 11, 13 проверены.")


def fields():
    run("main", paper+"d0_research_checks.py", show=True)
    first = run("main", paper+"d0_closure_checks.py", show=True)
    second = run("main", paper+"d0_closure_checks.py", "--digits", "100")
    expect(first == second, "Таблицы при точности 70 и 100")
    print("Таблицы при точности 70 и 100 совпали.")
    for name in ("check_interval", "check_price"):
        run("main", experiments+name+".py", show=True)
    run("main", cert+"vp_alpha_seam_form_forced.py", code=2)


def supplement():
    run(".", "compare_rows.py", show=True)
    for name in ("check_interval", "check_price", "check_order", "check_fields",
                 "check_delivery", "check_geodesics", "check_clocks"):
        run("draft-478", experiments+name+".py", show=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fields", action="store_true", help="добавить обе работы и проверки из main")
    ap.add_argument("--supplement", action="store_true", help="добавить черновик №478 и сверку CSV")
    args = ap.parse_args()
    expect(sys.version_info >= (3, 11) and __debug__, "Запустите Python 3.11 или новее без -O")
    files()
    rows()
    quick()
    if args.fields:
        fields()
    if args.supplement:
        supplement()
    print("Выбранные проверки выполнены. Физические условия и статус ОТО не изменились.")
