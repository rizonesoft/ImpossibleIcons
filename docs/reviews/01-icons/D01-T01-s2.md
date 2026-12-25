# D01 T01 §2: releases with a version and checksums

## Plan self-check:

1. Each item names a test that changes something on purpose (one byte, a moved tag, a lost upload); the last is held against what a visitor downloads.
2. A full disk, a refused write or rename, an existing folder, a refused upload, a lost answer and a tag that moved are named; each ends with exit 1 and one sentence, nothing half is public, and a new run starts anew.
3. No contradiction found. `tools/release.py <tag> <what>` and `--verify-asset` stay as they are.
4. The calls to GitHub are the ones that published the releases of Impossible Sounds; `unzip`, `ditto` and `Expand-Archive` come with the runners.
5. The first plan review (`docs/reviews/01-icons/D01-T01-s2-chain1.md`) is answered in the section: its threat model names the three systems and refused writes, and it is a visible section. What it names is there since d6ea71b.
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
- Run: 2026-12-25T07:07:56Z
- Candidate: 1d6b14678bd970601137cb45800b4654bcb3f884
- Effort: medium
- Lenses: plan
- Lines: 26
- Digest: c7233996dc4d03ec

1. **P1.** The published archives can differ from the ones tested on all three systems. §2 lines 113, 118–119 must require publication of the exact artifact that passed `opens`, verified against the tagged commit. Path: GitHub runs the build and publication jobs on separate runners. Evidence: traced `.github/workflows/release.yml:38-43,79-87,104-109`. Publication rebuilds the archives independently. `tests/test_release.py:155-180` even requires that rebuild without comparing it with the tested artifact.

2. **P1.** A moved tag can leave an incorrect release publicly available. §2 lines 103, 106 and 119 must require enforced tag immutability and release protection, with verification before publication and a documented recovery procedure. Path: a maintainer accidentally moves a tag during publication. Evidence: traced `tools/common/release.py:209-215` and `tools/common/test_release.py:123-131,181-182`. The existing test accepts detection after publication, although the contract requires that nothing wrong becomes public.

3. **P1.** Publication accepts insufficiently verified GitHub release identities and states. §2 lines 106 and 119 must require checking the returned release ID, tag, draft status and prerelease status before mutation, before publication and on public read-back. Path: GitHub returns an unexpected release record or a maintainer has already published a prerelease under the intended tag. Evidence: traced `tools/common/release.py:169-179,195-205,209-215`. Matching files and text can produce a successful result for a prerelease that `tools/release.py:73-74` subsequently refuses to announce.

4. **P1.** An incomplete release listing can erase or downgrade the advertised version. §2 line 120 must distinguish the initial empty state from loss of a previously confirmed release, reject regressions pending verification, and test empty, truncated and older-only answers against populated records. Path: the scheduled drift run receives an incomplete GitHub listing. Evidence: traced `tools/common/release.py:227-259` and `tests/test_release.py:136-151`. An empty list produces `{}` and can replace the known release. The populated-state tests omit this case.

5. **P1.** The archive checks can accept visually incorrect drawings and unusable ICO files. §2 line 115 must require verification of resolved SVG colours, geometry and rendering, plus ICO headers, directory entries and decoded images at every promised size. Path: a change to colour substitution or ICO encoding damages exported icons while retaining paths or embedded PNG bytes. Evidence: traced `tests/test_release.py:73-91`. The SVG comparison extracts only `d` attributes and excludes unresolved palette tokens. The ICO comparison ignores several directory and header fields.

6. **P2.** The release cards and version link lack sufficient browser acceptance criteria. §2 lines 103–106, 115 and 120 must include the supported browsers, keyboard navigation, visible focus, script-free operation, both themes, 390 and 1280 pixel layouts, the catalogue link, the empty release state and correct destinations for all three downloads. Path: a visitor downloads icons on a phone, with a keyboard or without JavaScript. Evidence: traced `design/SPEC.md:14,20-22`, `site/index.html:16`, `tools/website.py:115-116` and `tests/test_site.py:16-22`. §13 line 380 covers general script-free downloads but does not explicitly exercise the populated release treatment or each archive destination.

7. **P2.** The reproducibility and interrupted-write checks do not prove the complete command contract. §2 lines 106, 112, 116 and 127 must compare two independently written output directories, exercise refused writes and renames, terminate a build during staging, and verify that a retry ignores abandoned staging files while preserving existing output. Path: a WSL build is interrupted or the filesystem refuses a rename. Evidence: traced `tests/test_release.py:38-44` and `tools/common/test_release.py:67-86`. The second build is an in-memory calculation, and the disk test injects a write failure without exercising interruption or rename refusal.

8. **P2.** The recovery requirement contradicts the protection of human drafts. §2 lines 119 and 121 must distinguish automatically recoverable failures from a human-owned draft, a conflicting public release and a moved tag. Require an actionable refusal, preservation of the conflicting record and a tested retry after the documented corrective action. Path: a maintainer prepares a draft manually before pushing the version tag. Evidence: traced `tools/common/release.py:201-205`, `tools/common/test_release.py:207-217` and `CONTRIBUTING.md:43-48`. An unchanged retry cannot resolve the human draft, despite the unconditional next-run success criterion.

9. **P2.** The announcement test can pass with the publication check disconnected. §2 lines 123–124 must exercise the actual announcement command with a captured Heliograph transport, asserting zero messages for every refusal and exactly one correctly addressed message containing the verified tag and commit on success. Path: a maintainer invokes the announcement command before publication finishes. Evidence: traced `tools/release.py:77-103` and `tests/test_release.py:107-114`. The negative tests invoke `public()` directly and would survive removal of its call from `announce()`.

10. **P2.** The first release precedes its required commit in the written order. §2 lines 121–125 must place the implementation commit, push and tag before the live publication and announcement checkpoint, then record the resulting release and deployment evidence. Path: the operator follows the checklist in order to publish 1.0.0. Evidence: traced `CONTRIBUTING.md:32-41` and `.github/workflows/release.yml:32-38`. Publication requires an already committed, tagged revision on main.

11. **P3.** The versioned download experience falls short of the strongest comparable alternative, [IconArchive](https://www.iconarchive.com/). §2 lines 103–105 and 120 should offer direct versioned downloads for each format alongside the current files, a clearly labelled checksum download and concise verification instructions. Test that a visitor can select and verify a pinned format without navigating GitHub’s asset list.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention

- Planned: gap 1, the job `publish` takes the files that the job `opens` opened, and `--publish` compares them with what the tagged commit makes
- Planned: gap 2, a tag that moves in the moment of publication takes the release back into a draft; before that moment nothing is public. A rule of GitHub that locks `v*` is a setting of the repository, so it is put to the owner in the run file
- Planned: gaps 3, 4, 5, 6, 7, 8, 9 and 10 in the section, the code and its tests, in the commit after this review
- Declined: gap 11, because the page of the release is one click away and shows the three files, the checksums and the command; a second set of links on the page would stand beside the first for the same three names

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T07:56:24Z
- Candidate: 21038ec455a61d2c3ba70065796cf22cd10a9b6d
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization, design
- Lines: 48
- Digest: 8d2bd95839713e98

## adversarial: needs-attention

1. **P1.** A malformed GitHub response can cause deletion of a public release. `tools/common/release.py:201-209` classifies releases by truthiness and deletes every apparent bot-owned draft without validating its state or reading it back.
   - Path: GitHub returns a release record with `"draft": "false"` instead of a Boolean.
   - Evidence: ran `PYTHONPATH=tools python3 -B` with a mocked GitHub response containing that value and the bot's login. `publish()` called `hub.remove()` on release 7. The real implementation issues `DELETE` at `tools/common/release.py:162`.

2. **P1.** A prerelease tag bypasses the public-release check. `tools/release.py:67-68` treats every tag outside the strict three-number format as a legacy tag.
   - Path: A maintainer pushes and announces `v1.0.0-rc1` or mistakenly uses `v1.0`. Both are accepted by the announcement command.
   - Evidence: ran `PYTHONPATH=tools python3 -B` with `drift.get` mocked to return no answer. Both calls to `public()` returned successfully with zero GitHub requests. `announce()` proceeds directly to Heliograph at `tools/release.py:99-102`.

## integration: needs-attention

3. **P1.** The release and drift jobs omit a required Python dependency. `.github/workflows/release.yml:31` and `:103`, and `.github/workflows/drift.yml:39`, install only `requirements.txt`, which contains Markdown alone. Importing `tools/release.py` unconditionally imports Pillow through `pack.py`.
   - Path: A fresh Python environment on the GitHub runner executes `--check`, `--publish` or `--newest`.
   - Evidence: ran `python3 -S -B tools/release.py --check v1.0.0`. It failed with `ModuleNotFoundError: No module named 'PIL'` through `tools/release.py:16`, `tools/pack.py:12` and `tools/icon_quality.py:14`. The installed local environment returned `1.0.0`.

4. **P1.** Linux extraction fails because the destination's parent directory is absent. `.github/workflows/release.yml:85-87` passes `out/<archive>` to `unzip` without creating `out`.
   - Path: Every clean Ubuntu `opens` job downloads the artifact into `release/`. The checkout contains no tracked `out/` directory.
   - Evidence: ran `unzip -q /usr/lib/python3/dist-packages/pkg_resources/tests/data/my-test-package-zip/my-test-package.zip -d /proc/impossible-out/example` with an absent parent. Info-ZIP returned `cannot create extraction directory`, `No such file or directory`, exit 2. The workflow consequently stops before publication.

## source-defect: approve

## consistency: needs-attention

5. **P2.** An unavailable release source is recorded as verified. `tools/common/release.py:256-258` returns success when GitHub cannot provide an answer, contrary to the shared drift protocol.
   - Path: GitHub times out, rate-limits the request or returns malformed JSON during scheduled drift or after publication.
   - Evidence: traced `tools/common/drift.py:207-215`, where exit 0 means verified and exit 75 means unreachable. `tools/common/drift.py:330-336` consequently records the release as `in step`. `tests/test_release.py:144-148` explicitly requires this misleading result.

## quality: needs-attention

6. **P2.** The workflow test passes with an unusable release pipeline. `tests/test_release.py:163-185` checks YAML fragments and matrix labels without exercising the extraction command or importing the release entry point with the workflow's declared dependencies.
   - Path: A maintainer runs the required release tests before pushing the first version tag.
   - Evidence: traced the assertions against `.github/workflows/release.yml:31-35` and `:83-87`. Both failures in findings 3 and 4 satisfy every corresponding assertion. The archive test at `tests/test_release.py:61` uses Python's `extractall()`, which creates missing parent directories and therefore conceals the Linux failure.

## optimization: approve

## design: approve

LENS adversarial: findings  
LENS integration: findings  
LENS source-defect: clean  
LENS consistency: findings  
LENS quality: findings  
LENS optimization: clean  
LENS design: clean

HIGHEST: P1  
OVERALL: needs-attention

- Implemented: gap 1, a list with a wrong type is refused, and each draft is asked for itself before it goes, in c489791 at tools/common/release.py:215; python3 -m pytest -q tests/test_release.py tests/test_os_pack.py -> 40 passed
- Implemented: gap 2, a tag that begins like a version has to be one, in c489791 at tools/release.py:71; python3 -m pytest -q tests/test_release.py tests/test_os_pack.py -> 40 passed
- Implemented: gap 3, Pillow is asked for only by the archive of the announcement, in c489791 at tools/release.py:39; python3 -m pytest -q tests/test_release.py tests/test_os_pack.py -> 40 passed
- Implemented: gap 4, the folder is made before the first archive is opened, in c489791 at .github/workflows/release.yml:85; python3 -m pytest -q tests/test_release.py tests/test_os_pack.py -> 40 passed
- Implemented: gap 5, no answer ends with 75, which drift.py calls unreachable, in c489791 at tools/common/release.py:266; python3 -m pytest -q tests/test_release.py tests/test_os_pack.py -> 40 passed
- Implemented: gap 6, a test runs the step of the workflow as it stands, and the three commands without Pillow and numpy, in c489791 at tests/test_release.py:167; python3 -m pytest -q tests/test_release.py tests/test_os_pack.py -> 40 passed

## Release 1.0.0

- Rehearsal: https://github.com/rizonesoft/ImpossibleIcons/actions/runs/51756746908 on c43d649, started by hand: the check, the tests and the three systems passed, and nothing was published
- Publication: https://github.com/rizonesoft/ImpossibleIcons/actions/runs/51758288326 on the tag v1.0.0 (c43d649265e908f28e8b91893c4d68ca652afd67), https://github.com/rizonesoft/ImpossibleIcons/releases/tag/v1.0.0
- From outside: the four files were taken without an account, `sha256sum -c SHA256SUMS` passed for the three archives, and each file is byte for byte what `--out` makes in a new clone of the tag
- The website and the README: named 1.0.0 through 41f05b3, which `drift.yml` made without a hand after the workflow Release ended
- The message: Heliograph 1798192276430402-ca6a78 to impossible/main, sent by `python3 tools/release.py v1.0.0 "<what>"`
- The whole suite at 723e6aa on conclave-srv: 57 files, and one test of `tests/test_release.py` could not pass there because that server has no `unzip`; the test says so now and is skipped there, and GitHub, where it has to run, passed it at c43d649

## Completion review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T09:59:49Z
- Candidate: 612dca99cba16709bc471ada09bf32585e5751bc
- Effort: low
- Lenses: plan-delivery, record, excellence
- Lines: 52
- Digest: cdbfae53ed07f151

## Part 1. Completeness

1. **present**. Shared archive generation, catalogue coverage, licence, drawing colours, PNG fidelity and ICO decoding. `tools/website.py:85-89`, `tests/test_release.py:40-101`.
2. **missing-in-scope, P2**. Browser acceptance for all three download cards. The static HTML test checks destinations, but the browser suite never exercises the downloads across the required browser, viewport and theme combinations. `tests/test_site.py:30-36`, `tools/common/browser/check.mjs:56-83`, `tools/browser/product.mjs:1-46`.
3. **present**. Deterministic builds, checksums, release notes, interrupted builds, refused replacement and disk failure handling. `tools/common/test_release.py:36-102`.
4. **present**. Version, tag, changelog ordering, date and malformed-entry validation. `tools/common/test_release.py:36-67`.
5. **present**. Native extraction on three operating systems and comparison with the original archive contents. `.github/workflows/release.yml:55-90`, `tests/test_release.py:102-115,167-192`.
6. **present**. Publication of the tested artifact, draft verification, retry handling and protection of existing releases. `.github/workflows/release.yml:92-116`, `tools/common/test_release.py:178-336`.
7. **present**. Automatic release discovery, malformed-answer refusal, regression protection and website and README updates. `tests/test_release.py:129-166`, `tools/common/test_release.py:358-387`, `tests/test_site.py:30-45`.
8. **present**. Release instructions and recovery procedures. `CONTRIBUTING.md:28-50`.
9. **missing-in-scope, P2**. The published verification command fails for someone who downloads only their chosen archive and the checksum file. `CHANGELOG.md:9-13`, `tools/common/release.py:83`.
10. **present**. Shared kit verification. I ran `python3 tests/sisters.py --check`, which exited successfully. The recorded kit matches the candidate's Git tree. All four sister projects have passing results.
11. **present**. Public-only announcements, refusal of unsuitable releases and recovery after a lost acknowledgement. `tests/test_release.py:116-126`, `tests/test_os_pack.py:156-167`.
12. **present**. Publication record, anonymous download verification, automated metadata update and Impossible OS notification. `docs/reviews/01-icons/D01-T01-s2.md:129-136`. The local tag resolves to the recorded `c43d649` commit, and `41f05b3` updates the two recorded metadata files. I could not independently replay the external publication or notification.
13. **missing-in-scope, P3**. All ten substantive checklist items remain unticked despite the recorded implementation and publication. `todo/01-icons/TODO-01-icons.md:116-125`. The separate Commit item and Implementation Order row are correctly excluded from this finding.

## Part 2. Excellence

COMPETITOR: Font Awesome Free 6.7.2

[Font Awesome 6.7.2](https://github.com/FortAwesome/Font-Awesome/releases/tag/6.7.2) provides versioned distribution packages for different consumption workflows. Its [download page](https://fontawesome.com/download) separates web and desktop use.

1. **P2.** Single-package verification produces misleading failure feedback. A visitor choosing one format should be able to validate that download independently. Target one archive, one checksum file, one command and exit zero for authentic bytes. **in-scope**.
2. **P3.** Verification instructions assume a GNU checksum utility despite explicitly supporting Windows and macOS extraction. Target one tested native verification example for each supported operating system, including PowerShell `Get-FileHash` and macOS `shasum`. **in-scope**.

The ordinary download takes one click from the candidate's download section. I found no substantiated disadvantage in that click count. I could not establish comparative transfer speed, damaged-file processing time, assistive-technology behaviour or visual polish from the available evidence. The candidate has no interactive installer or persistent user settings to compare.

## Gap list

1. **P2.** Browser acceptance omits the three archive downloads. `missing-in-scope`  
   Class: archive-browser-coverage  
   Path: Visitors select a download card using Chromium, Firefox or WebKit at phone or desktop widths, in either theme.  
   Evidence: traced `todo/01-icons/TODO-01-icons.md:116`, `tests/test_site.py:30-36`, `tools/common/browser/check.mjs:56-83` and `tools/browser/product.mjs:1-46`. Static destination assertions and generic page checks can pass with an unusable download card. Exercise all three destinations across the 12 required combinations.

2. **P2.** The documented checksum command fails for a valid individual download. `missing-in-scope`, `in-scope`  
   Class: single-archive-verification  
   Path: A visitor downloads the ICO-only archive and `SHA256SUMS`, then follows the release notes.  
   Evidence: traced `CHANGELOG.md:9-13` and `tools/common/release.py:83`. The manifest contains all three filenames. Ran `printf '%064d  missing.zip\n' 0 | sha256sum -c -` and observed `FAILED open or read`. Document and test verification of one selected archive as well as the complete set.

3. **P3.** The delivery checklist does not reflect the recorded implementation and publication. `missing-in-scope`  
   Class: delivery-checklist-record  
   Reconcile `todo/01-icons/TODO-01-icons.md:116-125` with the evidence in `docs/reviews/01-icons/D01-T01-s2.md:122-136`, ticking each earned item and retaining unresolved work as open.

4. **P3.** Native checksum instructions are missing for Windows and macOS. `in-scope`  
   Class: native-checksum-guidance  
   Add one verified command per supported operating system to the release guidance, with expected success and mismatch results.

LENS plan-delivery: findings  
LENS record: findings  
LENS excellence: findings  
HIGHEST: P2  
COMPLETION: gaps

- Implemented: gap 1, each of the three archives is pressed in Chromium, Firefox and WebKit at 390 and 1280, light and dark, and what arrives is compared with the file of the website, in 8c2b9a3 at tools/browser/product.mjs:57; tools/common/browser/all.sh build/site -> 8 pages passed in chromium, firefox and webkit
- Implemented: gap 2, the guide checks one archive or all with one command, in 8c2b9a3 at docs/use.md:58; python3 -m pytest -q tests/test_release.py -k guide -> 1 passed
- Implemented: gap 3, the items are ticked with the evidence above, in ca2b3db at todo/01-icons/TODO-01-icons.md:116; python3 scripts/todo-graph.py validate -> 14 sections passed
- Implemented: gap 4, Windows, a Mac and Linux each have their own words, and release.yml runs them there on a whole and on a damaged archive, in 8c2b9a3 at tests/opened.py:32; gh run view 51769238054 -> opens passed on ubuntu, macos and windows

With a script on the page that stops the press, the new check names every archive in each browser. The notes of 1.0.0 keep their first words, because a public release is never changed; the website and `CHANGELOG.md` lead to the guide.

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T10:22:31Z
- Candidate: 043230ce57e4043a0e2f10621baddcad3a9e9385
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 29
- Digest: 200e7fceae075a33

1. **closed.** Browser acceptance covers all three archives.
   Class: archive-browser-coverage
   `tools/browser/product.mjs:48-59` exercises the twelve combinations and verifies downloaded filenames and bytes. The passing browser run is recorded at `docs/reviews/01-icons/D01-T01-s2.md:202`.

2. **open, P2.** The release notes still prescribe the failing single-archive command. (recurring: completion, reconciliation 1)
   Class: single-archive-verification
   Path: A visitor downloads the ICO archive and checksum manifest and follows the version-specific release instructions.
   Evidence: traced `CHANGELOG.md:13` and `tools/common/release.py:71-84`. The corrected guide linked at `CHANGELOG.md:3` falls outside the version entry used for release notes. The implementation record at `docs/reviews/01-icons/D01-T01-s2.md:203` proves the guide works but leaves the original instruction unchanged. Running the documented command against a missing manifest entry produced `FAILED open or read`. Preserve the immutable public release and explicitly qualify the historical command in the maintained documentation.

3. **closed.** The delivery checklist reflects the recorded work.
   Class: delivery-checklist-record
   All ten substantive items are ticked at `todo/01-icons/TODO-01-icons.md:116-125`, supported by `docs/reviews/01-icons/D01-T01-s2.md:129-136` and the implementation record at `docs/reviews/01-icons/D01-T01-s2.md:204`. The Commit item and Implementation Order row remain correctly unstamped.

4. **closed.** Native checksum guidance covers all three systems.
   Class: native-checksum-guidance
   `docs/use.md:39-59` provides native commands. `tests/opened.py:32-49` exercises individual and complete downloads with intact and damaged bytes. The workflow invokes this at `.github/workflows/release.yml:91-92`, with passing results recorded at `docs/reviews/01-icons/D01-T01-s2.md:205`.

5. **P2.** The repair changed the reviewed section contract.
   Class: reconciliation-contract-change
   Path: The normal stamp operation compares the repaired candidate against the failed completion candidate.
   Evidence: ran the dispatcher's `contract_changed()` from `scripts/review-dispatch.py:2615-2630` against the two supplied commits. It returned `True`. The additional acceptance wording at `todo/01-icons/TODO-01-icons.md:116` and `todo/01-icons/TODO-01-icons.md:119` strengthens the requirements but prevents reconciliation from settling under `scripts/review-dispatch.py:2737-2742`. Restore the original promise text while retaining the implementation, tests and earned checkbox changes.

LENS adversarial: clean
LENS integration: findings
LENS plan-delivery: findings
LENS record: findings
HIGHEST: P2
RECURRING: 2
RECONCILIATION: gaps

- Implemented: gap 2, the guide says what the short command in the notes of 1.0.0 asks for, and a test keeps it out of the notes of a later version, in 7fe18f6 at docs/use.md:61; python3 -m pytest -q tests/test_release.py -k guide -> 1 passed
- Implemented: gap 5, the promises of the section stand word for word as the completion review read them, with their ticks, in 7fe18f6 at todo/01-icons/TODO-01-icons.md:116; python3 scripts/todo-graph.py validate -> 14 sections passed

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T10:25:02Z
- Candidate: f8f7f4cfdb29adac9147cd15b60adf10947465d6
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 31
- Digest: 2755d4be8480bb2e

1. **closed.** Browser acceptance covers all three archives.  
   Class: archive-browser-coverage  
   `tools/browser/product.mjs:48-59` exercises all twelve browser, viewport and theme combinations and compares downloaded filenames and bytes. The passing run and negative control are recorded at `docs/reviews/01-icons/D01-T01-s2.md:202-207`.

2. **closed.** Individual archive verification is documented and tested.  
   Class: single-archive-verification  
   `docs/use.md:39-61` explicitly qualifies the immutable 1.0.0 instructions and provides commands for individual and complete downloads. `tests/test_release.py:185-193` exercises the corrected guidance. Both implementation records are present at `docs/reviews/01-icons/D01-T01-s2.md:203` and `docs/reviews/01-icons/D01-T01-s2.md:250`.

3. **closed.** The delivery checklist reflects the completed work.  
   Class: delivery-checklist-record  
   All ten substantive items are ticked at `todo/01-icons/TODO-01-icons.md:116-125`, supported by `docs/reviews/01-icons/D01-T01-s2.md:129-136` and `docs/reviews/01-icons/D01-T01-s2.md:204`. The Commit item and Implementation Order row remain correctly open under the stamp rule.

4. **closed.** Native checksum guidance covers all three operating systems.  
   Class: native-checksum-guidance  
   `tests/opened.py:32-49` exercises the documented commands against intact and damaged downloads. `.github/workflows/release.yml:91-92` runs the check on each platform. The passing rehearsal is recorded at `docs/reviews/01-icons/D01-T01-s2.md:205`.

5. **closed.** The original section contract is restored.  
   Class: delivery-checklist-record  
   Comparing the failed completion candidate with the repaired candidate after normalizing checkbox states produced no differences in `todo/01-icons/TODO-01-icons.md:116-125`. The resolving commit and passing validation are recorded at `docs/reviews/01-icons/D01-T01-s2.md:251`.

6. **P3.** The future release-note regression test rejects valid checksum guidance.  
   Class: checksum-guidance-overrestriction  
   `tests/test_release.py:190-191` rejects every subsequent release entry containing `sha256sum`, including the correct command documented at `docs/use.md:58`. Restrict the assertion to the misleading instruction so future versions can include working verification commands.

LENS adversarial: clean  
LENS integration: clean  
LENS plan-delivery: findings  
LENS record: clean  
HIGHEST: P3  
RECURRING: none  
RECONCILIATION: gaps

- Implemented: gap 6, only the short command is kept out of later notes, and the right ones may stand there, in 0736f0b at tests/test_release.py:190; python3 -m pytest -q tests/test_release.py -k guide -> 1 passed
