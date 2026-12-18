"""Prepare, verify, and atomically select reviewed profile editions."""

import argparse
import json
import os
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from .editions import (
    BANNER,
    END,
    ROOT,
    START,
    anchor,
    archive,
    edition,
    load,
    plates,
    require,
    select,
    sha,
    sources,
)


def file_at(root, name):
    path = root / name
    part = path
    while part != root:
        require(not part.is_symlink(), f"Refusing symlink at {part}")
        part = part.parent
    return path


def write(path: Path, data: bytes):
    if path.is_file() and path.read_bytes() == data:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        staged = Path(tmp.name)
        try:
            tmp.write(data)
            tmp.flush()
            os.fsync(tmp.fileno())
            tmp.close()
            staged.chmod(0o644)
            os.replace(staged, path)
        finally:
            staged.unlink(missing_ok=True)
    return True


def split(text):
    require(
        text.count(START) == text.count(END) == 1
        and text.index(START) < text.index(END),
        "README requires exactly one ordered marker pair",
    )
    before, rest = text.split(START)
    current, after = rest.split(END)
    return before + START, current, END + after


def generate(root):
    records = load(root)
    artifacts, maps = plates(records)
    bodies = ["\n\n" + edition(records, i, m) + "\n\n" for i, m in enumerate(maps)]
    artifacts["editions/ARCHIVE.md"] = archive(records)
    lock = {
        "catalog": sha((root / "editions/approved.json").read_bytes()),
        "files": {name: sha(content) for name, content in artifacts.items()},
        "editions": [sha(s.encode()) for s in bodies],
    }
    artifacts["editions/manifest.json"] = (
        json.dumps(lock, indent=2, sort_keys=True) + "\n"
    ).encode()
    return records, artifacts, bodies


def rebuild(root, number):
    """Explicit local authoring operation. This is never called by the rotator."""
    records, files, bodies = generate(root)
    require(1 <= number <= len(records), "Edition out of bounds")
    path = file_at(root, "README.md")
    original = (
        path.read_bytes().decode() if path.exists() else f"{BANNER}\n\n{START}{END}\n"
    )
    before, _, after = split(original)
    for name, data in files.items():
        write(file_at(root, name), data)
    write(path, (before + bodies[number - 1] + after).encode())


def checked(root):
    records, files, bodies = generate(root)
    for name, expected in files.items():
        actual = file_at(root, name).read_bytes()
        require(actual == expected, f"Unreviewed change or damaged asset: {name}")
    current = file_at(root, "README.md").read_bytes().decode()
    before, body, after = split(current)
    require(
        body in bodies,
        "Unknown content in managed README region. Review changes before rebuilding.",
    )
    return records, bodies, before, after, bodies.index(body)


def rotate(root, now, start, apply=False):
    records, bodies, before, after, old = checked(root)
    target = select(now, start, len(records))
    if target is None:
        return "Waiting for launch"
    label = sources(records[target])[0]
    if target == old:
        return f"Already current — {label}"
    if not apply:
        return f"Dry run — would select {label}"
    path = file_at(root, "README.md")
    require(
        path.read_bytes() == (before + bodies[old] + after).encode(),
        "README changed during validation",
    )
    write(path, (before + bodies[target] + after).encode())
    return f"Selected {label}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    commands.add_parser(
        "check", help="Verify all content, artwork, manifest and README"
    )
    build = commands.add_parser(
        "build", help="Rebuild from reviewed sources, resetting the managed portion"
    )
    build.add_argument("--edition", type=int, required=True, help="One-based edition")
    clock = commands.add_parser(
        "rotate", help="Check the UTC clock. Dry run unless --apply is supplied."
    )
    clock.add_argument(
        "--start", required=True, help="Launch date YYYY-MM-DD, 03:17 UTC"
    )
    clock.add_argument(
        "--apply", action="store_true", help="Update only the local README"
    )
    clock.add_argument(
        "--at", help="Simulate an ISO timestamp with time zone, dry run only"
    )
    args = parser.parse_args()
    try:
        if args.cmd == "build":
            rebuild(ROOT, args.edition)
        elif args.cmd == "rotate":
            if args.at and args.apply:
                parser.error("Simulated clocks cannot alter the README")
            now = datetime.fromisoformat(args.at) if args.at else datetime.now(UTC)
            print(rotate(ROOT, now, anchor(args.start), args.apply))
            return
        records, _, _, _, idx = checked(ROOT)
        print(f"Verified {len(records)} editions. Current — {sources(records[idx])[0]}")
    except (ValueError, TypeError, OSError, KeyError) as err:
        parser.exit(1, f"Stopped: {err}\n")
