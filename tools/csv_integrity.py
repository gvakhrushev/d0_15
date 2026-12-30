"""Check the shape of registry records and their local file references."""
import re


def record_width_errors(rows):
    """Return record indices and shape errors for parsed CSV rows."""
    errors = []
    for index, row in enumerate(rows, start=2):
        if None in row:
            errors.append((index, f"{len(row[None])} extra field(s)"))
        missing = [key for key, value in row.items() if key is not None and value is None]
        if missing:
            errors.append((index, "missing field(s): " + ", ".join(missing)))
    return errors


def missing_support_files(root, references):
    """Check paths in numbered project directories alongside IDs and free text."""
    for item in references.split(";"):
        path = item.strip().partition("#")[0]
        if re.match(r"^[0-9]{2}_[A-Z0-9_]+/", path) and not (root / path).is_file():
            yield path
