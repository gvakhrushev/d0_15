"""Read stored logs at their declared scope. No program execution.

The runner saves at most 4000 characters from stdout + newline + stderr.
No inference from individual tokens, exit codes, or separate executions.
"""
import csv
from hashlib import sha256
import re
from typing import NamedTuple

COLUMNS = ("cert", "status", "returncode", "claims", "tail")
QNM = "vp_qnm_delta0_overtone_ladder.py"
E8 = "vp_e8_coldea_anchor.py"
STEP = "vp_phi_step_h_desi_dr2.py"
SDSS = "vp_phi_qso_redshift_levels_sdss_dr16q.py"
DESI = "vp_phi_qso_redshift_levels_desi_dr1.py"
DSS = "vp_critical_collapse_dss_echo_lattice.py"
MINCUT = "vp_finite_mincut_holographic_entropy.py"
# Native SKIP, rc=0, single original owner. The report does not prove which
# executable was used. This digest identifies only the observed message.
DSS_FIELDS_LOG = "d7b22714646e6b8a2aab02171455b6d08dbf8b7d2dad3acbabb0f2eb4c17c81e"


class Reading(NamedTuple):
    data: str
    verdict: str
    scope: str


# Match the complete pinned record per program. A program may serve several claims.
READINGS = {
    E8: Reading("not_required", "identity",
                "Проверены 2 cos(π/5) = φ, квадратное уравнение и отступ от 3/2. "
                "Экспериментальные моды не использованы."),
    STEP: Reading("hashes_checked", "rejected",
                  "Шесть радиальных измерений DESI DR2. Для D_H/r_d = C φ^floor(log_φ(1+z)) "
                  "при одной нормировке χ² = 7631,137391 с 5 степенями свободы."),
    SDSS: Reading("raw_cache_missing", "skipped", "Для SDSS DR16Q нет исходного кэша."),
    DESI: Reading("raw_cache_missing", "skipped", "Для DESI DR1 нет исходного кэша."),
    DSS: Reading("manifest_only", "partial",
                 "Исходная проверка ищет номер статьи в тексте манифеста. Вычисление в блокноте "
                 "пропущено. Наличие Wolfram по этому сообщению установить нельзя."),
    MINCUT: Reading("finite_example", "finite_check",
                    "Для 0→3 поток и минимальный разрез равны 0. У заданного разреза "
                    "ёмкость 4, после деления на 4 получается 1 по определению."),
    "vp_d0_redshift_drift_direct.py": Reading(
        "hashes_checked", "mixed",
        "При повторном отождествлении линии отвергнут обязательный ненулевой скачок "
        "на каждой базе. Положительный "
        "дрейф не обнаружен. При α = 0,001 непрерывная неотрицательная скорость остаётся."),
    "vp_redshift_drift_expansion_coupled.py": Reading(
        "hashes_checked", "rejected",
        "На шести точках отвергнута модель D_H/r_d = C/(1+z). "
        "Электронный такт несовместим с космологическим при указанном отождествлении. "
        "Тёмный отклик не проверялся. Повторно используются измерения DESI DR2."),
    "vp_core13_shell_geometry_passport.py": Reading(
        "hashes_checked", "diagnostic",
        "На фиксированных входах C = 0,973255. Устойчивость при совместном "
        "изменении входов программа не проверяла."),
    "vp_ckm_phason_holonomy_k0.py": Reading(
        "finite_example", "partial", "Проверены конечные матрицы. Физическая фаза CP "
        "и класс K остаются открытыми."),
    "vp_phason_domain_wall_mesons.py": Reading(
        "finite_example", "partial", "Проверены метки и расстояния на конечной выборке. "
        "Устойчивость и топологические метки не установлены."),
    "vp_final_external_passports.py": Reading(
        "references", "metadata", "Проверены ссылки и отказ при подмене полей. "
        "Строки FAIL_*_REJECTED описывают отрицательные контроли."),
    "vp_alpha_measurement_limit.py": Reading(
        "fixed_values", "diagnostic", "Два выпуска укладываются в заданную полосу. "
        "Следующий выпуск не проверялся."),
}
for name in ("vp_echo_no_detection_overclaim.py", "vp_echo_passport_negative_controls.py",
             "vp_horizon_hum_empirical_passport.py"):
    READINGS[name] = Reading("protocol_only", "protocol", "Проверены поля протокола. "
                             "Анализа сигнала в этом запуске нет.")


# The same missing-cache path can return 0 or 1, depending on --check.
ABSENT = {
    (SDSS, "SKIP_SDSS_DR16Q_RAW_CACHE_REQUIRED\n\n"): READINGS[SDSS],
    (DESI, "SKIP_DESI_DR1_QSO_RAW_CACHE_REQUIRED\n\n"): READINGS[DESI],
    (DESI, "SKIP_ASTROPY_REQUIRED\n\n"):
        Reading("tool_missing", "skipped", "Для чтения каталога не хватает Astropy."),
    (STEP, "SKIP_DESI_DR2_BAO_RAW_CACHE_REQUIRED\n\n"):
        Reading("raw_cache_missing", "skipped", "Нет полного кэша DESI DR2 BAO."),
}

HEADER = "=== D0-GRAV-QNM-001  QNM delta0 overtone-ladder passport gate (NO-GO proved) ==="
TOKEN = "NO_GO_QNM_DELTA0_OVERTONE_LADDER"
MODEL = "reason: missing preregistered D0 finite-depth ladder model"
MODES = "reason: missing extracted QNM mode table"
EMPTY = "reason: extracted QNM mode table contains no data rows"
UNWIRED = ("reason: preregistered inputs present and schema-valid, but the production delta0 "
           "overtone-ladder comparison + negative controls (perturbed delta0, random ladder, "
           "fitted ladder, Kerr-only baseline) are not implemented in this gate")


def qnm(tail):
    """A complete abstention can be recognized for several distinct causes."""
    prefix = HEADER + "\n" + TOKEN + "\n"
    if not tail.startswith(prefix) or not tail.endswith("\n\n"):
        return None
    reasons = tail[len(prefix):-2]
    for expected, data in ((MODEL + "\n" + MODES, "model_and_table_missing"),
                           (MODEL, "model_missing"), (MODES, "table_missing"),
                           (MODEL + "\n" + EMPTY, "model_missing_and_empty_table"),
                           (EMPTY, "empty_table")):
        if reasons == expected:
            return Reading(data, "blocked", "Нет обязательных входов для сравнения частот. "
                           "Проверка формы завершилась до сравнения с наблюдениями.")
    if reasons == UNWIRED:
        return Reading("schema_only", "not_implemented",
                       "Программа сообщила о приёме входов. Сравнения нет. "
                       "В исходной версии тот же текст давала и пустая таблица.")
    error = re.fullmatch(r"reason: failed to parse (?:model JSON|modes CSV): (.+)", reasons)
    if (error and error[1].strip() and reasons.splitlines() == [reasons] and "\0" not in reasons
            and not re.search(r"(?:^|\s)(?:PASS|SKIP|FAIL|NO_GO)(?:_|\s|:|$)", error[1])):
        return Reading("unreadable", "blocked", "Ошибка чтения входа. Сравнение не состоялось.")
    return None


def load_results(path):
    """Read the native tool output. Reject duplicate or malformed records."""
    try:
        return _parse_results(path)
    except csv.Error as error:
        raise ValueError(f"{path}: malformed CSV: {error}") from error


def _parse_results(path):
    rows = {}
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if tuple(next(reader, ())) != COLUMNS:
            raise ValueError(f"{path}: expected {','.join(COLUMNS)}")
        for values in reader:
            if len(values) != len(COLUMNS) or any("\0" in value for value in values):
                raise ValueError(f"{path}:{reader.line_num}: malformed CSV row")
            row = dict(zip(COLUMNS, values))
            name = row["cert"]
            if not re.fullmatch(r"[A-Za-z0-9_.-]+\.py", name) or name in rows:
                raise ValueError(f"{path}:{reader.line_num}: unknown or duplicate name {name!r}")
            claims = row["claims"].split(";")
            if (claims != sorted(set(claims))
                    or any(not re.fullmatch(r"[A-Za-z0-9_.-]+", cid) for cid in claims)):
                raise ValueError(f"{path}:{reader.line_num}: malformed runner owners")
            if not re.fullmatch(r"0|-?[1-9][0-9]{0,9}", row["returncode"]):
                raise ValueError(f"{path}:{reader.line_num}: invalid returncode")
            rows[name] = row
    if not rows:
        raise ValueError(f"{path}: empty result set")
    return rows


def interpret(reference, row):
    """Return a reading, without authorizing any registry or claim promotion."""
    name = reference["cert"]
    if row is None:
        return dict(cert=name, process="no_record", runner=None, returncode=None,
                    data="unknown", verdict="missing", scope="Нет строки отчёта.",
                    exact_log=False, issues=["missing result"])
    rc, status, tail = int(row["returncode"]), row["status"], row["tail"]
    exact = all(reference[key] == row[key] for key in COLUMNS)
    issues = []
    if name != row["cert"] or row["claims"] != reference["claims"]:
        issues.append("certificate or full owner list differs")
    if len(tail) > 4000:
        issues.append("exceeds runner log limit")
    process = "zero" if not rc else "nonzero"
    result = Reading("unknown", "unknown", "Формат или запись требуют ручной проверки.")
    absent = ABSENT.get((name, tail))
    if not issues and absent and (rc, status) in {(0, "SKIP"), (1, "FAIL")}:
        result = absent
        if rc:
            issues.append("required input unavailable, process returned 1")
    elif rc:
        if rc == 124 and status == "TIMEOUT":
            process = "timeout"
        elif status != "FAIL":
            issues.append("runner status inconsistent with failure")
        result = Reading("unknown", "interrupted", "Успешное завершение не установлено.")
        issues.append(f"process returned {rc}")
    elif status != reference["status"] or status not in {"PASS", "SKIP"}:
        issues.append("runner status differs or contradicts exit code")
    elif issues:
        result = Reading("unknown", "unknown", "Нарушена привязка или размер записи.")
    elif len(tail) == 4000:
        # The runner has no bit telling whether a prefix was lost.
        result = Reading("unknown", "review_only", "Достигнут предел в 4000 символов. "
                         "Полнота журнала не установлена.")
        if not exact:
            issues.append("different log at truncation boundary")
    elif name == QNM:
        parsed = qnm(tail)
        if parsed is None:
            issues.append("unknown or contradictory QNM record")
        else:
            result = parsed
    elif name == DSS and sha256(tail.encode("utf-8")).hexdigest() == DSS_FIELDS_LOG:
        result = Reading("citation_fields", "partial",
                         "Отчёт сообщает о проверке полей ссылки. "
                         "Внешний блокнот не запускался. Версия программы из CSV неизвестна.")
    elif exact:
        result = READINGS.get(name, Reading(
            "unclassified", "review_only", "См. разбор исходной строки реестра. "
            "Для программы нет отдельного правила интерпретации."))
    else:
        issues.append("log differs from pinned output, incomplete or unknown format")
    return dict(cert=name, process=process, runner=status, returncode=rc, exact_log=exact,
                issues=issues, **result._asdict())
