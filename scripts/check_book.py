"""Validate the textbook's structure and local links without network access."""

from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "book"
LINK = re.compile(r"\[[^\]]+\]\(([^\s)]+)(?:\s+\"[^\"]*\")?\)")


def prose_lines(text):
    """Ignore code blocks when examining headings and Markdown links."""
    fence = None
    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            marker = stripped[:3]
            if fence is None:
                fence = marker
            elif marker == fence:
                fence = None
            continue
        if fence is None:
            yield line
    if fence is not None:
        raise ValueError("unclosed fenced code block")


def main():
    errors = []
    chapters = sorted((BOOK / "chapters").glob("*.md"))
    if [p.name[:2] for p in chapters] != [f"{n:02}" for n in range(1, 16)]:
        errors.append("Expected exactly chapters 01 through 15")
    nav = (ROOT / "mkdocs.yml").read_text()
    nav_paths = set(re.findall(r":\s+([\w/-]+\.md)\s*$", nav, re.MULTILINE))
    files = sorted(BOOK.rglob("*.md"))
    for path in files:
        if path.relative_to(BOOK).as_posix() not in nav_paths:
            errors.append(f"{path.relative_to(ROOT)}: missing from book navigation")
    for rel in nav_paths:
        if not (BOOK / rel).is_file():
            errors.append(f"Navigation points to a missing page: {rel}")
    word_count = 0
    for path in files + [ROOT / "README.md", ROOT / "ATTRIBUTION.md"]:
        text = path.read_text(encoding="utf-8")
        word_count += len(text.split())
        try:
            lines = list(prose_lines(text))
        except ValueError as exc:
            errors.append(f"{path.relative_to(ROOT)}: {exc}")
            continue
        if len([line for line in lines if line.startswith("# ")]) != 1:
            errors.append(f"{path.relative_to(ROOT)}: expected one top-level title")
        for number, line in enumerate(lines, 1):
            for match in LINK.finditer(line):
                raw = match.group(1).strip("<>")
                url = urlsplit(raw)
                if url.scheme or url.netloc or not url.path:
                    continue
                target = (path.parent / unquote(url.path)).resolve()
                if not target.exists():
                    errors.append(f"{path.relative_to(ROOT)}: local link missing: {raw} (prose line {number})")
    if word_count < 12000:
        errors.append(f"Book unexpectedly short: {word_count} words")
    if errors:
        print("Book validation failed:", *errors, sep="\n- ", file=sys.stderr)
        return 1
    print(f"Book checked: {len(chapters)} chapters, {len(files)} pages, {word_count:,} words; local links and navigation valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
