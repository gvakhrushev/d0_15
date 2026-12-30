"""Rebuild the 2026-12-29 declarations.csv from ClaimAudit.lean stdout."""

import argparse
import csv
import hashlib
import io
from pathlib import Path

BASE = "1cc7a6992de75eafaacb1e1072604421b3f9aca2"
# evidence/declarations.csv in the original audit package, with BOM and CRLF.
SHA256 = "20cbd6085409423c10e6083c8009eaaa96fe53da0aacb9c994b5856b1c77b0ae"
HEADER = ("claim_id", "module", "name", "kind", "axioms", "syntactic_bridges",
          "is_prop", "statement", "source")


def declarations(log):
    claims = []
    types = {}
    for number, line in enumerate(log.splitlines(), 1):
        tag, *fields = line.split("\t")
        if tag == "CLAIM" and len(fields) == 6:
            claims.append(fields)
        elif tag == "TYPE" and len(fields) == 3 and fields[0] not in types:
            name, prop, statement = fields
            types[name] = prop, statement
        else:
            raise ValueError(f"unexpected or duplicate record at line {number}")
    if not claims or {row[2] for row in claims} != types.keys():
        raise ValueError("CLAIM and TYPE names do not match")
    out = io.StringIO(newline="")
    writer = csv.writer(out)
    writer.writerow(HEADER)
    for row in claims:
        module = row[1].replace(".", "/")
        source = f"https://github.com/gvakhrushev/d0_15/blob/{BASE}/03_FORMALIZATION/{module}.lean"
        writer.writerow([*row, *types[row[2]], source])
    return out.getvalue().encode("utf-8-sig")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        data = declarations(args.log.read_text(encoding="utf-8"))
        digest = hashlib.sha256(data).hexdigest()
        if digest != SHA256:
            raise ValueError(f"unexpected declarations.csv SHA-256 {digest} for {BASE}")
        with args.output.open("xb") as dest:
            dest.write(data)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(digest, args.output)


if __name__ == "__main__":
    main()
