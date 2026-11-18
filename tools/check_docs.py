"""Check local documentation links and wiki layout from either checkout."""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

from checkout_paths import Checkouts

WIKI = Path(__file__).resolve().parents[1]
SERVER = WIKI.parent / "venue-reader"
LINK = re.compile(r'\[[^\]\n]+\]\(([^\s)]+)(?:\s+"[^"\n]*")?\)')


def prose(text):
    """Ignore fenced examples when finding links and headings."""
    fence = None
    for line in text.splitlines():
        stripped = line.lstrip()
        marker = re.match(r"(`{3,}|~{3,})", stripped)
        if marker:
            token = marker.group(1)
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence is None:
            yield line


def anchors(path):
    found = set()
    counts = {}
    for line in prose(path.read_text(encoding="utf-8")):
        heading = re.match(r"^#{1,6}\s+(.+?)(?:\s+#+)?\s*$", line)
        if heading is None:
            continue
        title = heading.group(1).lower()
        title = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", title)
        slug = re.sub(r"[^\w\s-]", "", title).replace(" ", "-")
        count = counts.get(slug, 0)
        counts[slug] = count + 1
        found.add(f"{slug}-{count}" if count else slug)
    return found


def links(path):
    for line in prose(path.read_text(encoding="utf-8")):
        for match in LINK.finditer(line):
            raw = match.group(1).strip("<>")
            parsed = urlsplit(raw)
            wiki_prefix = "/sergluka/venue-reader/wiki/"
            if (
                parsed.scheme == "https"
                and parsed.netloc == "github.com"
                and parsed.path.startswith(wiki_prefix)
            ):
                target = WIKI / (unquote(parsed.path[len(wiki_prefix):]) + ".md")
            elif (
                parsed.scheme == "https"
                and parsed.netloc == "github.com"
                and parsed.path.startswith("/sergluka/venue-reader/blob/master/")
            ):
                target = SERVER / unquote(
                    parsed.path.removeprefix("/sergluka/venue-reader/blob/master/")
                )
            elif parsed.scheme or parsed.netloc:
                continue
            else:
                target = (path.parent / unquote(parsed.path)).resolve() if parsed.path else path
            yield target, unquote(parsed.fragment), raw


def check():
    errors = []
    if not (SERVER / "Cargo.toml").is_file():
        errors.append(f"required server checkout is missing: {SERVER}")
    readme = SERVER / "README.md"
    if not readme.is_file():
        errors.append(f"required README is missing: {readme}")
    pages = set()
    for directory, directories, files in os.walk(WIKI):
        directories[:] = [
            name for name in directories
            if name.casefold() not in {".git", "target", "__pycache__"}
        ]
        for name in files:
            path = Path(directory) / name
            if path.suffix.casefold() != ".md":
                continue
            relative = path.relative_to(WIKI)
            if relative == Path("AGENTS.md"):
                continue
            if any(part.casefold() in {"test", "tests"} for part in relative.parts[:-1]):
                errors.append(f"Markdown is forbidden under test directories: {relative}")
            elif path.parent != WIKI:
                errors.append(f"wiki pages must be at the repository root: {relative}")
            else:
                pages.add(path)
    errors.extend(
        f"required wiki page is missing: {name}"
        for name in ("Home.md", "_Sidebar.md", "Configuration-Reference.md")
        if WIKI / name not in pages
    )

    checked_links = 0
    for page in sorted(pages | ({readme} if readme.is_file() else set())):
        for target, fragment, raw in links(page):
            checked_links += 1
            if not target.exists():
                errors.append(f"{page.name}: missing target {raw}")
            elif (
                target.is_file()
                and target.suffix.casefold() == ".md"
                and fragment
                and fragment not in anchors(target)
            ):
                errors.append(f"{page.name}: missing anchor {raw}")

    reference_pages = pages - {WIKI / "Home.md", WIKI / "_Sidebar.md"}
    for navigation in (WIKI / "Home.md", WIKI / "_Sidebar.md"):
        if navigation in pages:
            targets = {target for target, _, _ in links(navigation)}
            errors.extend(
                f"{navigation.name}: missing navigation link to {missing.name}"
                for missing in sorted(reference_pages - targets)
            )

    ignored = subprocess.run(
        ["git", "-C", str(WIKI), "check-ignore", "--quiet", "AGENTS.md"],
        check=False, capture_output=True,
    )
    tracked = subprocess.run(
        ["git", "-C", str(WIKI), "ls-files", "--error-unmatch", "AGENTS.md"],
        check=False, capture_output=True,
    )
    if ignored.returncode != 0:
        errors.append("AGENTS.md must stay ignored")
    if tracked.returncode != 1:
        errors.append("AGENTS.md must stay untracked (and Git must be available)")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(
        f"Checked {len(pages)} wiki pages, server README, and {checked_links} local links; "
        "layout and navigation passed."
    )
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", default=os.environ.get("VENUE_READER_DOC_SERVER"))
    parser.add_argument("--wiki", default=os.environ.get("VENUE_READER_DOC_WIKI"))
    arguments = parser.parse_args()
    try:
        checkouts = Checkouts(WIKI)
        WIKI = checkouts.select("venue-reader.wiki", "Home.md", arguments.wiki)
        SERVER = checkouts.select("venue-reader", "Cargo.toml", arguments.server)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"ERROR: {error}\n")
    sys.exit(check())
