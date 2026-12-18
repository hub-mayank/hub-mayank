# The last character

8 selected changes by [Mayank Rajput](https://github.com/hub-mayank). The order follows the rotation. Each example links to its merged test.

## 01 · Final newline

[DeHTML #74](https://github.com/Aaqibhafeezkhan/DeHTML/pull/74) · [Test at merge](https://github.com/Aaqibhafeezkhan/DeHTML/blob/05070c662ed1c458c3a4ca3cab07519943da165f/src/utils/textTools.diff.test.js#L55-L69) · 2026-12-13 UTC

Two files say “hello”. Are they identical?

A　`hello`<br>
B　`hello\n`

Only B ends with a line feed. I changed the diff viewer to flag that last byte on screen and in the download. The matching line stays in place.

A second line feed creates a blank line. The test keeps that line in the diff.

## 02 · Filler words

[Voxam #82](https://github.com/hub-mayank/Voxam/pull/82) · [Test at merge](https://github.com/hub-mayank/Voxam/blob/26fec5216d2d9a8c41cd227c30fdc08495d12a64/backend/tests/test_scorer.py#L296-L306) · 2026-10-19 UTC

Which words reach the AI marker?

A　`An index uh like speeds reads.`<br>
B　`An index speeds reads.`

A is the stored answer. I removed “uh like” only from the text sent to the scorer, shown in B. The original transcript stays intact.

The filter leaves “I like hash tables because lookups are fast.” alone. Here “like” is a verb. This test uses scripted speech and cannot establish fairness on real recordings.

## 03 · Comment boundary

[8f4e #1644](https://github.com/8f4e/8f4e/pull/1644) · [Test at merge](https://github.com/8f4e/8f4e/blob/544afa32d210e676425542cb6febe30686f2ebc0/compiler/packages/sub-program/packages/tokenizer/src/syntax/isSkipExecutionDirective.test.ts#L12-L15) · 2026-12-03 UTC

Should one space change the editor menu?

A　`#skipExecution ; comment`<br>
B　`#skipExecution; comment`

Both lines mean the module is already skipped. I used the tokenizer’s comment boundary so the editor offers Unskip even when the semicolon touches the directive.

I checked both module and group menus. Unskip must remove the existing directive.

## 04 · Turkish speech

[voxloom #9](https://github.com/musbabaff/voxloom/pull/9) · [Test at merge](https://github.com/musbabaff/voxloom/blob/1e867364af8a7d8a2df47fa4489730e5890eb203/test/normalizer.test.ts#L63-L70) · 2026-12-03 UTC

How do you read 24’üncü aloud?

A　`24’üncü`<br>
B　`yirmi dördüncü`

I changed Turkish number expansion to join the suffix to the spoken number. Before this vowel, the final t of dört becomes d.

The identifier “A4'te” stays unchanged. The number rule should leave identifiers alone.

## 05 · Hex colors

[visual-prompter #44](https://github.com/VefkHQ/visual-prompter/pull/44) · [Test at merge](https://github.com/VefkHQ/visual-prompter/blob/15616aaad5e26be67b7d1011e5ebe8a4c7231c64/tests/render.test.ts#L58-L67) · 2026-12-12 UTC

Which color deserves a warning?

A　`#12aBcF`<br>
B　`#12345`

B is one digit short. I added warnings for malformed hex values while keeping the user’s original text in the rendered result.

The mixed case in A is valid. The word “blue” also triggers a warning in a hex field, and rendering still completes.

## 06 · Singular and plural

[webdeck #5](https://github.com/arthur-devv/webdeck/pull/5) · [Test at merge](https://github.com/arthur-devv/webdeck/blob/c35413876c982fdbc2457ab146332afde0cf26bc/tests/library.cjs#L100-L127) · 2026-12-13 UTC

When does the last s disappear?

A　`1 website`<br>
B　`2 websites`

At one website. I added a browser test for zero, one and two sites, checking both the library count and the result count against the visible cards.

Zero takes the plural. The test also restores the previous browser storage.

## 07 · Missing folder

[pacegate #12](https://github.com/farisbasha/pacegate/pull/12) · [Test at merge](https://github.com/farisbasha/pacegate/blob/18fbe685f07ad012560fd47ff69aa8d71697572e/test/unit/managed-dir.test.js#L5-L17) · 2026-12-14 UTC

Where does a missing folder point?

A　`--managed-dir`<br>
B　`--managed-dir "./my settings"`

A must stop before the command can fall back to a system folder. I made the parser require a folder whenever the flag is present. B shows the tested path in shell quotes.

A blank argument or another flag also fails. Omitting the option entirely is allowed.

## 08 · Import detection

[NoCodeComments #69](https://github.com/Aaqibhafeezkhan/NoCodeComments/pull/69) · [Test at merge](https://github.com/Aaqibhafeezkhan/NoCodeComments/blob/bdf5526274a893635ef1b24c66a994e5a3ea84d9/test/language-detection.test.js#L6-L28) · 2026-12-14 UTC

Does “import” always mean Python?

A　`import * as fs from "node:fs";`<br>
B　`import os.path as path`

A is a JavaScript namespace import. B is a Python alias. I fixed automatic language detection for ES modules and kept the Python cases working. These are the import lines from the tests.

A type annotation after an import still selects TypeScript.
