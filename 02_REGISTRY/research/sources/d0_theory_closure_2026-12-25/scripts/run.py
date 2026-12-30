#!/usr/bin/env python3
"""Запускает расчёты папки и сверяет вывод с expected/.

python3 -B run.py            быстрые расчёты (около минуты)
python3 -B run.py --all      вместе с долгими (около десяти минут)
python3 -B run.py ИМЯ ...    отдельные расчёты по имени файла в expected/
python3 -B run.py --write …  записать вывод вместо сверки (только после осознанной правки расчёта)

Числа сверяются с относительным допуском 1e-6 и абсолютным 1e-9, остальной текст дословно.
"""
import math, os, re, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
CHK = str(REPO / "90_ARCHIVE/d0_closure_2026_12_22/d0_closure_checks.py")
FAST = {
    "core_checks": [], "hidden_symmetry": [], "direct_reading": [], "inner_rows": [],
    "deadline_general": [], "selection": [], "selection_full": [], "matter_scale": [],
    "length_test": [], "first_question": [], "order_question": [], "order_names": [], "readings": [], "sign_questions": [], "pass_price": [], "payment_balance": [],
    "order_width": [], "consequences": [CHK], "exact_waves": [CHK, "16"],
    "staggered_A": [CHK, "A", "16"], "staggered_C": [CHK, "C", "16", "64"],
    "staggered_centres": [CHK, "A"], "one_axis": [CHK, "16"], "repaired_star": [CHK, "16"],
}
SLOW = {"lattice_modes": [], "retained_letters": [], "flat_spectrum": [], "frame_rows": [], "rough_wave": [], "flat_record": [],
    "lattice_spectrum": [], "graviton_law": [], "disp3": [], "sigma": [], "sigma2": [], "axis": [],
    "corners": [], "joint_kernel": [], "closure_kernel": [], "gauge_check": [], "two_stars": [],
    "shell_waves": [], "weak_limit": [], "repo_crosscheck": [CHK], "density_check": ["2", "1"],
    "two_stars_int": [CHK, "16"], "skew": [CHK, "16", "sqrt"], "fast_waves": [CHK, "32"],
}
SCRIPT = {"staggered_A": "staggered", "staggered_C": "staggered"}
NUM = re.compile(r"[-+]?(?:\d+\.(?=[eE][-+]?\d)|\d+(?:\.\d+)?|(?<![\d.])\.\d+)(?:[eE][-+]?\d+)?")
NONFINITE = re.compile(r"(?<!\w)(?:nan|inf(?:inity)?)(?!\w)", re.IGNORECASE)


def same(got, want):
    a, b = got.split(), want.split()
    if len(a) != len(b):
        return f"разное число слов: {len(a)} и {len(b)}"
    for x, y in zip(a, b):
        p, q = NUM.findall(x), NUM.findall(y)
        if (NONFINITE.search(x) or NONFINITE.search(y)
                or any(not math.isfinite(float(number)) for number in p + q)):
            return f"нечисловой или бесконечный результат: {x!r}, {y!r}"
        if x == y:
            continue
        if NUM.sub("#", x) != NUM.sub("#", y) or len(p) != len(q):
            return f"{x!r} вместо {y!r}"
        for u, v in zip(map(float, p), map(float, q)):
            if abs(u - v) > 1e-9 + 1e-6 * max(abs(u), abs(v)):
                return f"{x!r} вместо {y!r}"
    return None


def main(argv):
    if not __debug__:
        sys.exit("Для проверки нужны assert. Запустите без -O и PYTHONOPTIMIZE.")
    unknown = [a for a in argv if a.startswith("--") and a not in ("--write", "--all")]
    if unknown:
        sys.exit("неизвестный параметр: " + ", ".join(unknown))
    write = "--write" in argv
    names = [a for a in argv if not a.startswith("--")]
    if "--all" in argv and names:
        sys.exit("Укажите либо --all, либо имена отдельных расчётов.")
    jobs = {**FAST, **SLOW}
    names = names or list(jobs if "--all" in argv else FAST)
    bad = [n for n in names if n not in jobs]
    if bad:
        sys.exit("нет такого расчёта: " + ", ".join(bad))
    env = {**os.environ, "OPENBLAS_NUM_THREADS": "1", "PYTHONIOENCODING": "utf-8"}
    # A parent started with -E can still pass PYTHONOPTIMIZE to its children.
    env.pop("PYTHONOPTIMIZE", None)
    failed = 0
    for name in names:
        start = time.time()
        run = subprocess.run([sys.executable, "-B", f"{SCRIPT.get(name, name)}.py", *jobs[name]],
                             cwd=HERE, env=env, capture_output=True, text=True, encoding="utf-8")
        out = HERE / "expected" / f"{name}.txt"
        text = "\n".join(l.rstrip() for l in run.stdout.splitlines()) + "\n"
        if run.returncode:
            why = run.stderr.strip().splitlines()[-1:] or ["код " + str(run.returncode)]
            why = why[0]
        elif write:
            out.write_text(text, encoding="utf-8"); why = None
        else:
            why = same(text, out.read_text(encoding="utf-8"))
        failed += bool(why)
        print(f"{'РАСХОДИТСЯ' if why else 'совпало' if not write else 'записано':10} {name} "
              f"({time.time() - start:.0f} с)" + (f": {why}" if why else ""), flush=True)
    sys.exit(bool(failed))


if __name__ == "__main__":
    main(sys.argv[1:])
