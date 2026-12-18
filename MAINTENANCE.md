# The last character

Every 48 hours, my [GitHub profile](https://github.com/hub-mayank) features a different engineering decision from a merged pull request. Each illustration pairs a character with two small examples. The artwork and text are generated together so the example stays readable with images disabled.

[Read all eight cases](editions/ARCHIVE.md) · [SVG renderer](character/art.py) · [Rotation workflow](.github/workflows/rotate.yml)

## Local checks

Run these commands in this folder with Python 3.11 or newer. The renderer and tests use the standard library only.

```sh
python3 -B -m character check
python3 -B -m unittest discover -s tests -v
python3 -B -m character rotate --start 2026-12-18 --at 2026-12-20T03:16:59Z
python3 -B -m character rotate --start 2026-12-18 --at 2026-12-20T03:17:00Z
```

These dates target DeHTML and Voxam respectively. If an edition is already selected, the dry run reports it as current. Simulated times cannot be combined with an actual write. To inspect another edition in Markdown, run the following in a disposable copy. It regenerates all artwork and replaces the managed region with edition 3.

```sh
python3 -B -m character build --edition 3
```

The optional command below makes read-only requests to public GitHub endpoints. It checks author, PR number, merge timestamp and commit, Git blob identifier and selected test fragments. It needs network access and may hit an unauthenticated rate limit. It sends no credentials. Rate limits or outages never block the offline schedule.

```sh
python3 -B -m character.audit
```

## Evidence and editorial policy

[approved.json](editions/approved.json) holds the eight selected merged changes by hub-mayank, in publishing order. Each source includes a test path and line range pinned to the merge revision. The selected strings are drawn from those tests. The CLI case presents its arguments with shell quotes. The import case shows only the import lines. The Voxam example uses a scripted test. A and B can be different inputs, a transformed string or two equivalent forms. The return symbol in the graphic means a line feed. The Markdown prints the escaped form.

The prose describes the engineering change. No background job writes new claims or reads a live feed. A case is never presented as a new commit. The tests verify recorded inputs and reproducible output. A human reviewer remains responsible for the interpretation of the upstream change.

To extend the rotation, review the merge and test first. Add a record to the catalog with a supported symbol or extend the paths in character/art.py. Keep both example lines within 32 characters and verify the longest text in the narrow theme. Run the public audit, build a complete edition set, then run both local checks. Review the new and changed SVGs, archive, manifest and README together. Include only reviewed public material. Never supply a private transcript or paste untrusted markup.

## Rotation on GitHub

1. The read-only workflow verifies pushes and pull requests. The separate writer checks the exact repository and default branch and requires a nonempty Actions repository variable named `LAST_CHARACTER_START`. Use a UTC date in `YYYY-MM-DD` form for the first edition. Leave the variable absent to stay paused. This package has no preconfigured live date.
2. The anchor is 03:17 UTC (08:47 India time) on that date. Edition 1 is already the initial README. The writer checks at 03:17 and 04:17 UTC daily. It computes completed 48-hour intervals since the anchor and takes the remainder modulo the number of cases. The second run is a retry and makes no commit when current. The eight-case cycle repeats every 16 days. Publish a new set at a cycle boundary and reset the anchor to preserve the intended order.
3. The workflow needs permission for the Actions bot to write repository contents. A protected branch may reject a direct update. Respect branch protection and use a reviewed PR if required. The workflow does not force-push. The only tracked file it stages is README.md. No personal access token, deployment service, runtime API or third-party image host is needed.
4. After a change, verify the actual GitHub rendering on phone and desktop, both themes, zoom and keyboard navigation. The image selection uses the browser’s preferred scheme, which can differ from GitHub’s manually selected theme. The background travels with the SVG. Text and links remain useful with images off.

GitHub [scheduled workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) can be delayed, skipped or disabled after inactivity. The published profile can lag the 48-hour boundaries. A delayed run selects the current slot without replaying old ones. Manual dispatch on the default branch uses the same clock. Cached images have content-specific filenames.

## Recovery

The writer validates every image, edition, archive and checksum before replacing the README. Content outside the marker pair is preserved. Missing markers, an unexpected edit inside the generated region, altered inputs or an invalid asset stop the update. The manifest detects drift, not malicious changes to both the code and manifest. Review changes to both workflows as carefully as changes to the evidence.

To pause after launch, clear the start variable and cancel any active writer. For rollback restore a known good release through normal review, including its matching manifest, catalog, assets, renderer and README. Inspect the failed run and rerun the checks. Avoid hand-editing the managed region. Use the explicit build command only when intentionally regenerating reviewed content. Reset the start date when making the restored release active.
