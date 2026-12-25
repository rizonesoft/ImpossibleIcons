# D01 T01 §2: releases with a version and checksums

## Plan self-check:

1. Each item names a test that changes something on purpose (one byte, a moved tag, a lost upload); the last is held against what a visitor downloads.
2. A full disk, an existing folder, a refused upload, a lost answer and a tag that moved are named; each ends with exit 1 and one sentence, nothing half is public, and a new run starts anew.
3. No contradiction found. `tools/release.py <tag> <what>` and `--verify-asset` stay as they are.
4. The calls to GitHub are the ones that published the releases of Impossible Sounds; `unzip`, `ditto` and `Expand-Archive` come with the runners.
5. Corrected in the section: `tools/release.py` exists and does something else today. `tools/common/release.py`, `CHANGELOG.md`, `release.json`, `release.yml`, `tests/opened.py` and `tests/test_release.py` are new.
6. The addresses of the two archives on the website stay; a third is added. `release.json` is `{}` until the first release, and the page and the README then say nothing of one.
7. Wrong versions, tags, dates, headings and orders are refused by name; an answer of GitHub that is not whole is "nobody can say" and changes nothing.
8. The workflow has a concurrency group without cancelling; the folder is built beside its place and renamed.
9. The archives are built on Linux and opened on Linux, a Mac and Windows; their names are plain ASCII and differ also without capitals.
10. A build reads only this repository; the folder to publish must equal what `--out` makes of the commit of the tag, and that commit must be on `main`.
11. Yes for each item.
12. Yes: see 2; the retry after each fault is tested.
13. Yes: the four parts stand in the section's line.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T06:46:42Z
- Candidate: e109211916a75898a185e28c97f5be8afafabbcf
- Effort: medium
- Lenses: plan
- Lines: 32
- Digest: 956210fb61485cef

1. **P1.** Publication can precede verification of the tagged commit. Lines 106, 110–112. Require `publish` to depend on successful version validation, the repository tests, archive verification and all three `opens` jobs for the same commit. Test that failure, cancellation or skipping of any prerequisite prevents publication. Path: A maintainer pushes a version tag with stale drawings or a mismatched changelog. Evidence: traced `.github/workflows/tests.yml:3–11,17–41`. The existing tests run independently on push and expose a reusable workflow requiring an explicit commit. The plan never binds these results to publication.

2. **P1.** The archive checks can accept incorrect contents. Lines 105, 108–111, 118. Require an independently derived inventory for each archive, including all three SVG variants, every PNG size, ICO contents, catalogue and licence where applicable. Compare extracted bytes against their sources, reject missing, additional and duplicate entries, and test incorrect content with regenerated checksums. Path: The shared archive builder consistently selects the wrong drawing or omits a size. Evidence: traced `tools/website.py:74–91` and `todo/01-icons/TODO-01-icons.md:370`. The catalogue identifies icons but does not establish every expected file or its bytes. The stronger website comparison belongs to §13, which §2 does not depend on.

3. **P1.** Checksums can verify an incomplete release. Lines 109, 112, 115, 118. Assert that `SHA256SUMS` contains exactly one correct digest for every expected archive, with safe relative filenames and no additional entries. Test omitted, duplicated, malformed and incorrect records against independently downloaded files. Path: The generator drops the ICO archive from the checksum list while publishing all three archives. Evidence: traced `todo/01-icons/TODO-01-icons.md:109,115,118`. The prescribed `sha256sum -c` verifies listed files only, and the single-byte checkpoint does not establish coverage.

4. **P1.** Interrupted builds have no complete recovery contract. Lines 99, 109. Extend the threat model to cover denied access, failed writes and renames, file locks and interrupted cleanup. Require staging beside the destination, atomic publication, preservation of existing output, safe treatment of abandoned staging directories and a successful retry. Inject failures and terminate builds at each publication boundary. Path: A WSL build is interrupted after creating the destination or writing its first archive. Evidence: traced `todo/01-icons/TODO-01-icons.md:99,109`. The next build must refuse an existing destination, while only disk exhaustion explicitly requires its absence.

5. **P1.** External release metadata lacks a defined acceptance contract. Lines 99, 112–113. Validate the repository, stable version, release state, tag, expected assets and download destinations before persisting or rendering metadata. Bound responses and reject malformed, truncated, misleading or redirected answers. Test that invalid answers preserve the last verified release and cannot supply executable links or redirect credentials. Path: GitHub returns an unexpected but syntactically valid release record or asset URL. Evidence: traced `tools/common/drift.py:207–224,318–335` and `todo/01-icons/TODO-01-icons.md:113`. The existing `made` handler delegates validation to the command, and the proposed broken-answer test leaves these acceptance rules unspecified.

6. **P1.** Draft recovery cannot reliably distinguish ownership. Line 112. Define how a retry identifies its own draft, reconciles a lost creation or publication response, refuses a conflicting human draft or incorrect public release, and reports the exact recovery action. Test preservation of the human draft and refusal when safe automatic recovery is impossible. Path: A maintainer has already prepared a draft for the same tag, or GitHub accepts publication before the connection fails. Evidence: traced `todo/01-icons/TODO-01-icons.md:112`. The unconditional requirement that the next run produce one correct release conflicts with preserving another person's draft when that draft occupies the intended release identity.

7. **P2.** The threat model omits two required execution platforms. Lines 99, 111. Include Windows and macOS for native extraction and comparison, with their actual filename, case, normalization, path-length and filesystem failure behaviour. Specify native extraction commands and negative fixtures for collisions and refused names. Path: A recipient extracts the release with Windows Explorer or macOS Archive Utility. Evidence: traced `todo/01-icons/TODO-01-icons.md:99,108,111`. The proposed model covers Linux alone despite explicitly promising native compatibility.

8. **P2.** The website can advertise a version while serving different bytes. Lines 94, 98, 108, 113, 115. Distinguish current-development downloads from versioned releases. Provide working links to the three immutable release assets, checksums and notes, retain the catalogue, and define the state before the first release and after refresh failure. Test actual destinations, downloaded bytes, keyboard access, script-free operation and layout at both specified widths and themes. Path: `main` receives new icons after 1.0.0 while the website still identifies 1.0.0 as newest. Evidence: traced `tools/website.py:74–91`, `site/index.html:16` and `design/SPEC.md:14–22`. Existing downloads are generated from the checkout. Checking that the page names a release cannot detect this mismatch. Correct the `Surface: no` declaration for this visible change.

9. **P2.** The release refresh lacks an end-to-end persistence test. Line 113. Specify the `release.json` schema, first-release bootstrap, stable-release selection, downgrade handling and repair ordering before README generation. Exercise the actual workflow trigger, repair allowlist, persisted read-back, rebuilt README and deployed page on a second version. Path: Release 1.0.1 succeeds while the README or live website remains on 1.0.0. Evidence: traced `family.json:210–212`, `tools/common/drift.py:42–43,361–364`, `tools/common/repairs.py:22–27` and `.github/workflows/drift.yml:38–49,106–134`. A fixture exercising `tools/drift.py` alone cannot establish this chain.

10. **P2.** Announcement can succeed for an unpublished release. Lines 110, 115. Require the announcement command to verify the public release, version and commit before messaging Impossible OS. Preserve `--verify-asset` and test successful, refused and repeated announcements, including recovery after a messaging failure. Path: A maintainer runs the existing announcement command after publication fails or while the release remains a draft. Evidence: traced `tools/release.py:54–79,82–97`. The command currently verifies Git references and repository assets without checking GitHub publication.

11. **P2.** Release notes and version validation lack positive proof. Lines 109–110, 112. Require a valid tag to succeed, assert that generated notes exactly match the intended changelog entry, and reject duplicate versions, mismatched current entries and invalid calendar dates. Test the public release body against that entry. Path: A maintainer adds a new version while the generator continues publishing the previous notes. Evidence: traced `todo/01-icons/TODO-01-icons.md:109–112`. The listed negative tests can pass with an always-refusing validator, and checking for changed text cannot establish that the original text was correct.

12. **P2.** The shared-kit change omits its required consumer checks. Lines 101, 109, 118. Add `python3 tests/sisters.py --run` and a successful `--check` against the final kit, followed by the prescribed post-stamp adoption requests and recording. Path: Shared release code adopted from Sounds changes the kit distributed to four repositories. Evidence: traced `AGENTS.md:15` and `todo/01-icons/TODO-01-icons.md:101,109,118`. The release-only checkpoint cannot establish compatibility or fulfil the adoption contract.

13. **P3.** Reproducibility proof is too narrow. Lines 105, 109. Compare clean builds of the same commit in separate destinations with different timestamps, working paths and time zones. Two immediate builds in one environment can conceal nondeterministic metadata.

14. **P3.** The download experience lacks a competitive acceptance target. Lines 94, 108, 113–115. Microsoft Fluent UI System Icons is the strongest relevant alternative for a maintained, openly distributed icon family. Beat its manual acquisition workflow with one-click versioned downloads showing format, size, version and checksum, plus concise verification instructions for each supported operating system. Test the complete download and verification journey without an account.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention

- Planned: gaps 1, 2, 3, 7, 10, 11, 12 and 13 in the section and its tests, in the commit after this review
- Planned: gap 4, in the threat model; a build is made in a folder of its own beside its place and renamed, so what a killed one left is in nobody's way, and a folder that exists is never touched
- Planned: gap 5, the rules stand in `newest()` of `tools/common/release.py`: public and no early version, a tag of three numbers, a real date, and an address that is put together here and not taken from the answer; anything else is no answer and changes nothing
- Planned: gap 6, a draft of `github-actions[bot]` is ours and is taken away, one of a person is named and stays and the run ends with exit 1, a public release is compared and never changed; each has its test in `tools/common/test_release.py`
- Planned: gap 8, `Surface: yes`, a third card, and a line that says which version never changes and leads to its three archives, checksums and notes; the cards are the drawings of today
- Planned: gap 9, the test of the row runs the real programs through a first and a later release; the workflow itself is proved by 1.0.0, on the live website
- Declined: gap 14, because the cards say format and size, the release holds the checksums and its notes the command, and a comparison with another family builds nothing a visitor misses
