"""Check common inline Markdown file links offline."""
import argparse
import os
from pathlib import Path
import re
from urllib.parse import unquote

LINK = re.compile(r'\]\(\s*(?:<([^>]+)>|((?:[^\s()]|\([^()]*\))+))(?:\s+"[^"]*")?\s*\)')
SKIP = {".git", ".venv", "node_modules", "__pycache__"}


def links(doc):
    fence = ""
    for number, line in enumerate(doc.read_text(encoding="utf-8-sig").splitlines(), 1):
        if fence:
            if re.fullmatch(fence + r"+\s*", line.lstrip()):
                fence = ""
            continue
        opening = re.match(r" {0,3}(`{3,}|~{3,})", line)
        if opening:
            fence = opening[1]
            continue
        for match in LINK.finditer(re.sub(r"(`+).+?\1", "", line)):
            raw = match[1] or match[2]
            path = unquote(re.split(r"[?#]", raw, 1)[0])
            if path and not re.match(r"^(?:[a-zA-Z][\w+.-]*:|[/\\])", path):
                yield number, path


def check(root):
    root = root.resolve()
    count = errors = 0

    def fail(error):
        raise error

    for folder, dirs, names in os.walk(root, onerror=fail):
        dirs[:] = sorted(set(dirs) - SKIP)
        for name in sorted(names):
            doc = Path(folder) / name
            if doc.suffix.lower() != ".md" or doc.is_symlink():
                continue
            for line, path in links(doc):
                count += 1
                try:
                    target = (doc.parent / path).resolve()
                    if not target.is_relative_to(root):
                        reason = "outside root"
                    elif not target.exists():
                        reason = "missing"
                    else:
                        continue
                except (ValueError, RuntimeError, OSError):
                    reason = "invalid path"
                print(f"{doc.relative_to(root).as_posix()}:{line}: {reason}: {path!r}")
                errors += 1
    print(f"{count} local links, {errors} issues")
    return int(errors > 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        raise SystemExit(check(args.folder))
    except (OSError, UnicodeError) as error:
        parser.error(str(error))

