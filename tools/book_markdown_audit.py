#!/usr/bin/env python3
"""Audit structural Markdown and certificate links across the book corpus."""
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = ("glued_headings", "tables", "fences", "math", "footnotes_in_code",
              "certificates", "selector_identifiers", "footnotes", "links")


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


# Audit local inline links and GitHub fragments used by the books.
LINK = re.compile(r'\]\(([^()\s]+)\)')
FOOTNOTE = re.compile(r'\[\^([\w-]+)\]')
HEADING = re.compile(r'^#{1,6}\s+(.+?)\s*$')


def slug(title):
    """GitHub-style fragments for plain text and inline code in this corpus."""
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', title)
    text = re.sub(r'<[^>]+>', '', text)
    return re.sub(r'[^\w -]', '', text.strip().lower()).replace(' ', '-')


def fenced_lines(lines):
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
    return code_lines, start if inside else None


def fragments(path):
    seen, anchors = set(), set()
    lines = path.read_text(encoding='utf-8').splitlines()
    skip, _ = fenced_lines(lines)
    for n, line in enumerate(lines, 1):
        if n in skip:
            continue
        anchors.update(re.findall(r'<a\s+(?:name|id)="([^"]+)"', line))
        if match := HEADING.match(line):
            base = name = slug(match[1])
            suffix = 0
            while name in seen:
                suffix += 1
                name = f'{base}-{suffix}'
            seen.add(name)
    return len(lines), seen | anchors


def link_problem(path, url, targets):
    parsed = urlsplit(url)
    if parsed.scheme or parsed.netloc:
        return None
    target = (path.parent / unquote(parsed.path)).resolve() if parsed.path else path.resolve()
    anchor = unquote(parsed.fragment)
    if not target.exists():
        return f'missing file {url}'
    if not anchor or not target.is_file():
        return None
    line = re.fullmatch(r'L(\d+)(?:-L?(\d+))?', anchor)
    if not line and target.suffix != '.md':
        return None
    if target not in targets:
        targets[target] = fragments(target)
    count, anchors = targets[target]
    if line:
        if not 1 <= int(line[1]) <= int(line[2] or line[1]) <= count:
            return f'bad line range {url}'
    elif target.suffix == '.md' and anchor not in anchors:
        return f'unknown heading {url}'
    return None


def references(path, lines, skip, issues):
    definitions, uses, targets = {}, set(), {}
    for n, line in enumerate(lines, 1):
        if n in skip:
            continue
        if definition := re.match(r'^\[\^([\w-]+)\]:', line):
            if definition[1] in definitions:
                issues['footnotes'].append(f'duplicate {definition[1]} at {n}')
            definitions[definition[1]] = n
            line = line[definition.end():]
        line = re.sub(r'`+[^`]*`+', '', line)
        uses.update(FOOTNOTE.findall(line))
        for url in LINK.findall(line):
            if problem := link_problem(path, url, targets):
                issues['links'].append(f'{n} {problem}')
    for name in sorted(uses - definitions.keys()):
        issues['footnotes'].append(f'undefined {name}')
    for name in sorted(definitions.keys() - uses):
        issues['footnotes'].append(f'unused {name} at {definitions[name]}')


def math_issues(lines, fenced):
    """Check dollar pairs in prose. Treat fenced examples and inline code as opaque."""
    block = None
    for number, line in enumerate(lines, 1):
        if number in fenced:
            continue
        text = re.sub(r'`+[^`]*`+', 'code', line).strip()
        text = text.replace(r'\$', '')
        if block is not None:
            if text.endswith('$$'):
                block = None
            elif text.startswith('#') or '$' in text:
                yield f'unclosed display at {block}'
                block = None
            continue
        if text.startswith('$$'):
            if text == '$$' or not text.endswith('$$'):
                block = number
        elif text.count('$') % 2:
            yield f'unpaired inline dollar at {number}'
    if block is not None:
        yield f'unclosed display at {block}'


def audit_book(path, certificate_dir):
    issues = {category: [] for category in CATEGORIES}
    text = path.read_text(encoding='utf-8')
    lines = text.splitlines()
    code_lines, unclosed = fenced_lines(lines)
    issues["math"].extend(math_issues(lines, code_lines))
    if unclosed is not None:
        issues['fences'].append(unclosed)
    for number, line in enumerate(lines, 1):
        if number in code_lines:
            if re.search(r'\[\^b\d+-\d+\]', line):
                issues['footnotes_in_code'].append(number)
        elif re.search(r'[^\s`#]##\s+\d', line):
            issues['glued_headings'].append(number)
    references(path, lines, code_lines, issues)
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


def navigation_paths(root):
    """Audit the entry documents and the local Markdown linked from AGENTS."""
    registry = root / '02_REGISTRY'
    agents = root / 'AGENTS.md'
    paths = {root / 'README.md', agents, registry / 'research/README.md',
             *registry.glob('*.md'), *(registry / 'frontier').glob('*.md')}
    formal = root / '03_FORMALIZATION/README.md'
    if formal.is_file():
        paths.add(formal)
    for url in LINK.findall(agents.read_text(encoding='utf-8')):
        parsed = urlsplit(url)
        if parsed.scheme or parsed.netloc:
            continue
        path = (root / unquote(parsed.path)).resolve()
        if path.is_relative_to(root) and path.suffix == '.md' and path.is_file():
            paths.add(path)
    return sorted(paths)


def navigation_issues(paths):
    targets = {}
    for path in paths:
        lines = path.read_text(encoding='utf-8').splitlines()
        skip, _ = fenced_lines(lines)
        for n, line in enumerate(lines, 1):
            if n in skip:
                continue
            for url in LINK.findall(re.sub(r'`+[^`]*`+', '', line)):
                if problem := link_problem(path, url, targets):
                    yield path, n, problem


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
    for path, line, problem in navigation_issues(navigation_paths(ROOT)):
        print(f'ERROR {path.relative_to(ROOT)}:{line} {problem}')
        totals['links'] += 1
    for category, count in totals.items():
        print(f'{category}={count}')
    if any(totals.values()):
        print('FAIL book markdown audit')
        return 1
    print('PASS book markdown audit')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
