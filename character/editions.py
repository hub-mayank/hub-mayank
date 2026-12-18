"""Only reviewed records can drive a scheduled edition. No live API inputs."""

import hashlib
import json
import re
from datetime import UTC, date, datetime, time, timedelta
from html import escape
from pathlib import Path

from .art import SHAPES, render

ROOT = Path(__file__).resolve().parents[1]
PERIOD = timedelta(hours=48)
SIZES = ("wide", "narrow")
THEMES = ("light", "dark")
START = "<!-- last-character:start -->"
END = "<!-- last-character:end -->"
BANNER = "**Mayank Rajput** · I build React interfaces and the APIs behind them. B.Tech CSE (AI/ML) · Open to frontend and full-stack internships."
LINKS = (
    "[LifeLens intake](https://github.com/hub-mayank/LIfeLens/blob/HEAD/frontend/src/ContextIntake.jsx)"
    " · [evidlens](https://github.com/hub-mayank/pdf-rag-workbench)"
    " · [Portfolio](https://www.mayankrajput.dev/)"
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def anchor(day: str) -> datetime:
    """An explicit UTC start keeps the cycle independent of runner time zones."""
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", day):
        raise ValueError("Start must be YYYY-MM-DD")
    return datetime.combine(date.fromisoformat(day), time(3, 17), UTC)


def select(now: datetime, start: datetime, count: int) -> int | None:
    if now.utcoffset() is None or start.utcoffset() is None or count < 2:
        raise ValueError("Use timezone-aware dates and at least two editions")
    elapsed = now.astimezone(UTC) - start.astimezone(UTC)
    return None if elapsed < timedelta() else (elapsed // PERIOD) % count


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(records: list) -> None:
    require(type(records) is list and 2 <= len(records) <= 99, "Invalid edition count")
    seen = set()
    for r in records:
        require(
            set(r)
            == {"id", "topic", "pair", "question", "answer", "boundary", "source"},
            "Unexpected case fields",
        )
        require(r["id"] in SHAPES, "Unknown glyph")
        for field, limit in [
            ("topic", 25),
            ("question", 115),
            ("answer", 480),
            ("boundary", 340),
        ]:
            val = r[field]
            require(
                isinstance(val, str)
                and 0 < len(val) <= limit
                and val.isprintable()
                and val.strip() == val
                and not any(ch in val for ch in "<>[]`"),
                f"Invalid {field}",
            )
        pair = r["pair"]
        require(
            type(pair) is list and len(pair) == 2 and pair[0] != pair[1],
            "A distinct pair is required",
        )
        for t in pair:
            require(
                isinstance(t, str)
                and 1 <= len(t) <= 32
                and t.replace("\n", "").isprintable()
                and not any(c in t for c in "<>`")
                and not t.startswith(" ")
                and not t.endswith(" "),
                "Unsafe or overlong example",
            )
        s = r["source"]
        require(
            set(s)
            == {"repo", "pr", "author", "merged_at", "merge", "path", "blob", "lines"},
            "Incomplete evidence",
        )
        require(s["author"] == "hub-mayank", "Wrong author")
        datetime.strptime(s["merged_at"], "%Y-%m-%dT%H:%M:%SZ")
        require(
            re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9][A-Za-z0-9_.-]{0,19}", s["repo"])
            and type(s["pr"]) is int
            and 0 < s["pr"] < 100000,
            "Invalid PR",
        )
        require(
            re.fullmatch(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*", s["path"])
            and not set(s["path"].split("/")) & {".", ".."},
            "Invalid source path",
        )
        for k in ("merge", "blob"):
            require(re.fullmatch("[a-f0-9]{40}", s[k]), "Missing immutable revision")
        a, b = s["lines"]
        require(type(a) is int and type(b) is int and 1 <= a <= b, "Invalid test lines")
        key = (s["repo"].lower(), s["pr"])
        require(key not in seen, "Duplicate PR")
        seen.add(key)


def load(root=ROOT):
    records = json.loads((root / "editions/approved.json").read_text(encoding="utf-8"))
    validate(records)
    return records


def sources(case):
    s = case["source"]
    url = "https://github.com/" + s["repo"]
    first, last = s["lines"]
    return (
        s["repo"].split("/")[1] + f" #{s['pr']}",
        f"{url}/pull/{s['pr']}",
        f"{url}/blob/{s['merge']}/{s['path']}#L{first}-L{last}",
    )


def plates(records):
    """Produce all variants before touching any public files."""
    images = {}
    paths = []
    for i, r in enumerate(records):
        cover = {}
        for theme in THEMES:
            for size in SIZES:
                data = render(
                    r, i, len(records), dark=theme == "dark", mobile=size == "narrow"
                )
                require(len(data) < 200_000, "Cover exceeds 200 KB")
                name = f"assets/{r['id']}/{size}-{theme}-{sha(data)[:12]}.svg"
                images[name] = data
                cover[(theme, size)] = name
        paths.append(cover)
    return images, paths


def edition(records, idx, cover):
    r = records[idx]
    name, pr, tests = sources(r)
    prev = records[idx - 1]
    other, link, _ = sources(prev)
    a, b = [item.replace("\n", "\\n") for item in r["pair"]]
    alt = escape(
        "The last character. "
        + r["topic"]
        + " in "
        + name
        + ". Compare A and B below.",
        quote=True,
    )
    summary = "Read the test" if r["id"] == "s" else "Read the fix"
    return f'''<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="{cover["dark", "narrow"]}">
  <source media="(max-width: 600px)" srcset="{cover["light", "narrow"]}">
  <source media="(prefers-color-scheme: dark)" srcset="{cover["dark", "wide"]}">
  <img width="100%" alt="{alt}" src="{cover["light", "wide"]}">
</picture>

## {r["question"]}

**A**　`{a}`<br>
**B**　`{b}`

<details>
<summary>{summary}</summary>

{r["answer"]}

</details>

<details>
<summary>What else did I check?</summary>

{r["boundary"]}

</details>

**From my work**　[{name}]({pr}) · [Test lines]({tests}) · {LINKS}

Another case　[{other}]({link}) · {prev["topic"]}'''


def archive(records):
    parts = [
        "# The last character",
        str(len(records))
        + " selected changes by [Mayank Rajput](https://github.com/hub-mayank). The order follows the rotation. Each example links to its merged test.",
    ]
    for i, r in enumerate(records, 1):
        name, url, pin = sources(r)
        a, b = [t.replace("\n", "\\n") for t in r["pair"]]
        parts += [
            f"## {i:02} · {r['topic']}",
            f"[{name}]({url}) · [Test at merge]({pin}) · {r['source']['merged_at'][:10]} UTC",
            r["question"],
            f"A　`{a}`<br>\nB　`{b}`",
            r["answer"],
            r["boundary"],
        ]
    return ("\n\n".join(parts) + "\n").encode()
