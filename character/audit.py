"""Optional public provenance verification. Never part of scheduled rotation."""

import hashlib
import json
from urllib.request import Request, urlopen

from .editions import load, require, sources


def get(url):
    request = Request(url, headers={"User-Agent": "last-character-source-review"})
    with urlopen(request, timeout=20) as response:
        data = response.read(2_000_001)
    require(len(data) <= 2_000_000, "Unexpectedly large upstream response")
    return data


def verify(record, pr, data):
    source = record["source"]
    require(pr["user"]["login"] == source["author"] == "hub-mayank", "Author mismatch")
    require(
        pr["number"] == source["pr"]
        and pr["base"]["repo"]["full_name"].lower() == source["repo"].lower(),
        "PR mismatch",
    )
    require(
        pr["merged"] is True
        and source["merged_at"] == pr["merged_at"]
        and pr["merge_commit_sha"] == source["merge"],
        "Merge mismatch",
    )
    # Git's blob identifier verifies the precise file at the recorded revision.
    header = f"blob {len(data)}\0".encode("ascii")
    require(
        hashlib.sha1(header + data, usedforsecurity=False).hexdigest()
        == source["blob"],
        "Upstream blob changed",
    )
    lines = data.decode().splitlines()
    a, b = source["lines"]
    require(b <= len(lines), "Missing proof lines")
    excerpt = "\n".join(lines[a - 1 : b])
    for text in record["pair"]:
        if record["id"] == "dash":
            # The README displays shell quotes for the two arguments in the test.
            require(
                text in ("--managed-dir", '--managed-dir "./my settings"')
                and all(
                    arg.strip() in excerpt for arg in text.split('"') if arg.strip()
                ),
                "CLI example mismatch",
            )
        else:
            require(text.replace("\n", "\\n") in excerpt, "Fixture not in pinned test")


if __name__ == "__main__":
    for record in load():
        source = record["source"]
        pr = json.loads(
            get(f"https://api.github.com/repos/{source['repo']}/pulls/{source['pr']}")
        )
        data = get(
            f"https://raw.githubusercontent.com/{source['repo']}/{source['merge']}/{source['path']}"
        )
        verify(record, pr, data)
        print("Verified", sources(record)[0])
