#!/usr/bin/env python3
"""Audit structural Markdown and certificate links across the book corpus."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = ("glued_headings", "tables", "fences", "footnotes_in_code",
              "certificates", "selector_identifiers")


def cells(line):
    """Split on unescaped pipes outside inline code spans."""
    parts, current, code, i = [], [], 0, 0
    while i < len(line):
        char = line[i]
        if char == '`':
            j = i
            while j < len(line) and line[j] == '`':
                j += 1
            size = j - i
            if not code:
                code = size
            elif size == code:
                code = 0
            current.extend(line[i:j])
            i = j
            continue
        if char == '\\' and i + 1 < len(line):
            current.extend(line[i:i + 2])
            i += 2
            continue
        if char == '|' and not code:
            parts.append(''.join(current).strip())
            current = []
        else:
            current.append(char)
        i += 1
    parts.append(''.join(current).strip())
    if parts and not parts[0]:
        parts.pop(0)
    if parts and not parts[-1]:
        parts.pop()
    return parts


def separator(line):
    parts = cells(line)
    return bool('|' in line and parts and all(re.fullmatch(r':?-{3,}:?', x) for x in parts))


def audit_book(path, certificate_dir):
    issues = {category: [] for category in CATEGORIES}
    text = path.read_text(encoding='utf-8')
    lines = text.splitlines()
    inside, marker, start, code_lines = False, '', 0, set()
    for number, line in enumerate(lines, 1):
        fence = re.match(r'^ {0,3}(`{3,}|~{3,})', line)
        if fence:
            token = fence.group(1)
            if not inside:
                inside, marker, start = True, token, number
            elif (token[0] == marker[0] and len(token) >= len(marker)
                  and not line[fence.end():].strip()):
                inside = False
            code_lines.add(number)
            continue
        if inside:
            code_lines.add(number)
            if re.search(r'\[\^b\d+-\d+\]', line):
                issues['footnotes_in_code'].append(number)
        elif re.search(r'[^\s`#]##\s+\d', line):
            issues['glued_headings'].append(number)
    if inside:
        issues['fences'].append(start)
    for index, line in enumerate(lines):
        if index + 1 in code_lines or not separator(line) or index == 0:
            continue
        expected = len(cells(line))
        if len(cells(lines[index - 1])) != expected:
            issues['tables'].append(index)
        row = index + 1
        while row < len(lines) and lines[row].strip() and '|' in lines[row] and row + 1 not in code_lines:
            if len(cells(lines[row])) != expected:
                issues['tables'].append(row + 1)
            row += 1
    for name in sorted(set(re.findall(r'\bvp_[A-Za-z0-9_]+\.py\b', text))):
        if not (certificate_dir / name).is_file():
            issues['certificates'].append(name)
    for number, line in enumerate(lines, 1):
        if re.search(r'`D0\.[^`\n]*finite variational selector[^`\n]*`', line):
            issues['selector_identifiers'].append(number)
    return issues


def main():
    totals = {category: 0 for category in CATEGORIES}
    books = sorted((ROOT / '01_BOOKS').glob('BOOK_*.md'))
    ids = [match.group(1) for path in books
           if (match := re.match(r'BOOK_(\d{2})(?:_|\.)', path.name))]
    if len(books) != 10 or set(ids) != {f'{number:02d}' for number in range(10)}:
        print('FAIL expected exactly one book for each ID BOOK_00 through BOOK_09')
        return 1
    for path in books:
        for category, items in audit_book(path, ROOT / '04_CERTIFICATES').items():
            totals[category] += len(items)
            for item in items:
                print(f'ERROR {path.relative_to(ROOT)} {category}: {item}')
    for category, count in totals.items():
        print(f'{category}={count}')
    if any(totals.values()):
        print('FAIL book markdown audit')
        return 1
    print('PASS book markdown audit')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
