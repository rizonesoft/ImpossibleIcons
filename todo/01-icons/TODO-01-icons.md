---
schema_version: 1
id: icons
domain: 01-icons
status: active
title: "TODO-01 -- Impossible Icons"
---

# TODO-01 -- Impossible Icons

> **Goal:** Every program, file, folder, setting and device of Impossible OS has an icon that is known at a glance and sharp at every size, and anyone may take it.

> **Current state:** Measured 2026-12-23. 129 icons in eight categories, each with a main, a 24 and a 16 pixel drawing (`icons/apps/`, `icons/src/`), nine PNG sizes in `icons/color/`, titles and search words in `catalogue.json`, and tests for contrast, edges, consistency and likeness in `tools/`. The website (`site/`, `tools/website.py`), the guides, the README, the drift check and its workflows are there. The history came with them from Impossible Brand, which still holds its copy until every importer has switched. Impossible OS and the programs take the icons from Impossible Brand today.

## Inputs

- Operator, 2026-12-23: a public repository for the icons with the treatment of the other repositories, an interactive website, drift protection, and imports by Impossible OS and every program.
- `design/SPEC.md`: the page and when an icon is ready.
- `docs/icons.md`: the art rules.
- Impossible Brand's logo and palette (`palette.json`).
- Impossible Brand D04 T01 §12, taken over on 2026-12-24 with every point it had (Heliograph 1798079691645069-bd5114): the consumer of §12.

## Outcome

- Nothing in Impossible OS or a program shows a stand-in, at any scale of the screen, also in high contrast.
- Anyone finds an icon on `icons.impossibleos.co` by the word they use for it, and takes it in the form they need.
- What Impossible OS, the programs and the websites show is the file that is here.

**Adjacency:** all=not-applicable (pictures and a website; nobody keeps records in it)

**Adjacency rationale:** No user data is kept here. Which icon a person sets for a folder is kept by Impossible OS and is planned there.

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| ----- | ------- | ----------- | ---------- | ------ |
| 1 | §1 | Outside review of the first version | -- | [x] |
| 2 | §2 | Releases with a version and checksums | §1 | [x] |
| 3 | §3 | Everything Impossible OS and the programs ask for | §1 | [x] |
| 4 | §4 | Sizes for screens at 125 and 250 percent | §1 | [x] |
| 5 | §5 | Rows of the family list and proof of every importer | §1 | [ ] |
| 6 | §6 | Icons for high contrast | §3 | [x] |
| 7 | §7 | Files of every kind | §3 | [x] |
| 8 | §8 | Devices and places people have | §3 | [x] |
| 9 | §9 | Folder of your own | §8 | [ ] |
| 10 | §10 | Icon theme for Linux, Mac files and a Windows pack | §4 | [x] |
| 11 | §11 | Picture for shared links on GitHub | -- | [ ] |
| 12 | §12 | App icons embedded by the SDK build | §1 | [x] |
| 13 | §13 | Panel, copying and downloads that hold | §1 | [x] |
| 14 | §14 | Large copies that go on where they stopped | §1 | [x] |
| 15 | §15 | Icons that people still mix up when they are small | §7 | [ ] |
| 16 | §16 | A look before, and a way back without the download, in the Windows pack | §10 | [ ] |

## 1. Outside review of the first version

> **Started:** 2026-12-25T02:07Z

**Corrected 2026-12-25:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-25T02:07:56Z; its review chain is kept as `docs/reviews/01-icons/D01-T01-s1-chain1.md`.

The first version (2026-12-23) was built in one go: the website, the guides, the drift check, the workflows and the copy of the site kit in `tools/common/`. This section has it read by the pinned reviewer and repairs what it finds, before anything is built on it. Codex read all four new repositories once on 2026-12-23 (40 findings); the true ones about the code were repaired the same day and those about the plan are in the sections below, so this section reads the state after that.

**Corrected 2026-12-25:** two plan reviews found the gaps that the items below answer; what they found in the panel, the copying and the downloads of the website is §13. `git/trees/main` answers with the id of the commit (measured on two repositories against `git ls-remote`), and every file is compared with the digest of that list wherever it came from.

**Corrected 2026-12-25:** the outside reviews of Sounds and Wallpapers read the same kit and asked for repairs here (Heliograph 1798078785818285-a05278, 1798079822149108-db1341, 1798088641796309-bc03b7, 1798128430702616-6df4a3, 1798143274864256-ea7fc1, 1798143274925900-6cae63, 1798143274963978-173098, 1798143275025030-bb5a54, 1798145094070929-90e63d). They are the first items below, grouped by cause. Two points were already so: a member without a website is not in the README (`tools/common/readme.py`, `family` takes members with a `site`), and GitHub answers `git/trees/main` with the id of the commit, so files are asked for at that commit.

**Phase:** 0
**Needs:** none
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point, a full disk, a refused right and a file system that cannot change two folders in one step leave the old files whole, are said, and the next run completes. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Review `tools/`, `site/`, `tests/` and `.github/workflows/` with `scripts/review-dispatch.py`. Done when: the findings stand in `docs/reviews/`.
2. Repair in `tools/common/` what Impossible Sounds and Impossible Wallpapers found there. Done when: each point of their requests has a test that failed first, or evidence that it is not so.
3. Repair each true finding of the review at its source. Done when: every blocking finding has a test that failed first.

- [x] Write every kept file whole through one `save()` in `tools/common/shell.py`: `README.md`, `family.json`, a copied file and a report. Done when: a test makes each write step raise and (full disk, no right, failed replace) each old file is whole, the error is said, nothing stays beside it and the next run completes, also when a copy of many files breaks off between two of them (the set is whole again after that run, and each file is whole all the time); a left part file is never counted as the owner's. Cheaper substitute: `write_text` over the old file. Shipped: `tools/common/shell.py` in b5d0585; `python3 -m pytest -q tests/test_site.py` -> 45 passed.
- [x] Swap the built website for the old one in one step (`RENAME_EXCHANGE`) in `write()` of `tools/common/shell.py`. Done when: a test kills the build at each step and a whole website stands at its place each time, each failed operation keeps the old one and the next build completes, and a folder that is not this repository's built website, or holds a link, a file its `site.json` does not name or one whose content is not the recorded digest, is refused untouched. Cheaper substitute: two renames. Shipped: `write()` in b5d0585; the test kills a build before each of its calls to the system.
- [x] Check every answer from outside in `tools/common/drift.py` before it is used. Done when: HTML, a list, an empty object, a path that leads away, a link, a cut-off list, an endless or cut-off answer and a list of members that is not whole each give a named state, change no file, and the other rows are still looked at. Cheaper substitute: one broad `except` that says in step. Shipped: b5d0585; the tests of `Drift` in `tools/common/test_common.py`.
- [x] Let no check of `tools/common/` pass without looking. Done when: `--live-only` without `--built` or without a live row is refused, a website passes only when all its files are right in one round, a `made` check that exits 75 is unreachable, `links()` sees scripts and relative addresses and no `data-id`, and `renew()` refuses marks that are missing, twice or crossed. Cheaper substitute: a longer regular expression. Shipped: b5d0585; the tests of `Drift` and `Pages`.
- [x] Say in the issue of `tools/common/issue.py` what lasts. The reports of the last three finished runs of `drift.yml` are the memory (their artifact `drift`, read with `gh run download`); a run without a report, or one that reached the source, ends the row of misses. Done when: a source that four looks in a row could not reach is named, three or a broken row are not, a memory that cannot be read names nothing, closes nothing and is said as a warning, one that answers again closes the issue, a website that differed closes the issue only when `needs.site.outputs.proven` says that this commit was read back (tested for superseded, skipped, failed and proven, and the way of that word from the step to the issue in `tests/test_workflows.py`), and `main()` is tested with a made-up `gh` for create, edit, close and nobody could look. Cheaper substitute: a test of `settle()` alone. Shipped: b5d0585; `test_the_one_issue`, `test_an_issue_stays_while_nobody_can_say`, `test_what_was_read_back_reaches_the_issue`.
- [x] Hold a repair of `.github/workflows/drift.yml` to the paths of its rows with the program of the commit it started from (`tools/common/repairs.py`, taken from Impossible Wallpapers). Done when: a test runs the steps of the job `propose` as they stand in `drift.yml` in a scratch repository, and a patch that widens its own rows, a mixed one and a link are refused before a commit, and a right one is committed. Cheaper substitute: the list that the copied program writes itself. Shipped: b5d0585; `python3 -m pytest -q tests/test_workflows.py` -> 5 passed.
- [x] Make `tools/common/browser/check.mjs` and `serve.mjs` hold: two pages at a time, all closed after a fault, lazy pictures loaded, `/%` answers 400, a missing `tools/browser/product.mjs` is a fault, one trace for each engine that found a fault, each fault with its engine, page, width and theme, and WebKit in a container by `tools/common/browser/all.sh`. Done when: `node --test tools/common/browser/check.test.mjs` proves each in every engine of `ENGINES` (Chromium alone without it), `pages.yml` runs it in all three and keeps the traces of a red run, and `all.sh` ran here. Cheaper substitute: a reading of the code. Shipped: 9115319; `tools/common/browser/all.sh --test` -> 12 passed in Chromium, Firefox and WebKit.
- [x] Close the menu of a phone with Escape in `tools/common/site/frame.js` and give the focus back to its button. Done when: `check.test.mjs` opens it, moves the focus inside, presses Escape and finds it hidden, `aria-expanded` false and the focus on the button, opens it again, and Escape with a closed menu moves no focus. Cheaper substitute: a click outside alone. Shipped: da8bcd5; `check.test.mjs` in three engines.
- [x] Prove the kit on Cursors, Wallpapers, Sounds and Screensavers in scratch clones before it is offered. Done when: the kit is copied into each clone, `diff -r` finds it equal to the candidate, `python3 -m unittest tests.test_site` passes there, the record names both commits, and `helio ask` names the commit to copy. Cheaper substitute: the tests of this repository alone. Shipped: 2f8b515; `docs/reviews/01-icons/D01-T01-s1-whole.md`, The kit in the other repositories.
- [x] Give the reviewer the whole of `tools/website.py`, `tools/readme.py` and `tools/drift.py` with this repository's promises from `README.md`. Done when: each finding is recorded with the commit it was read at, as true or false with its evidence, and the repair of each true one. Cheaper substitute: a review of the last diff alone. Shipped: `docs/reviews/01-icons/D01-T01-s1-whole.md`, 12 findings, the repairs in ac6d959.
- [x] Do the same for `site/` in a browser at 390 and 1280 pixels, light and dark, with `node tools/common/browser/check.mjs build/site --every --pictures build/pictures`. Done when: the pictures of all pages are looked at and each visible fault is a finding. Cheaper substitute: the check alone, without looking. Shipped: the same record: 136 pages, 544 pictures, no visible fault.
- [x] Break each promise of `family.json` on purpose in a scratch clone: a changed copy, a deleted one, an old README, an old page, a colour, the box on GitHub, a member and an address. Done when: `tools/drift.py` names each, repairs what it may, leaves the rest to a person, and a second look finds the repaired ones in step. Cheaper substitute: reading the code. Shipped: the same record: each named, and in step at the second look where a machine repairs.
- [x] Prove the workflows of `.github/workflows/` on GitHub: a red test holds the site back, also when `pages.yml` is started by hand (`tests/test_workflows.py` runs that step for failed, pending, absent and passed tests), and a planted drift is repaired by `drift.yml`. Done when: the record names each run with its commit, the result of each job, the content after the repair and a clean second look. Cheaper substitute: a run on this computer. Shipped: runs 51717158759, 51717379818, 51718139344 and 51721651690 (the clean second look, fa6a8ff); the same record, The workflows on GitHub.
- [x] Commit: `review: faults of the first version repaired`

**Test checkpoint:** `python3 -m pytest -q tests`, `tools/common/browser/all.sh --test` and `tools/common/browser/all.sh build/site` on a fresh build exit 0, and the new tests fail when their production change is reverted.

> **Verified:** 2026-12-25 | §1 | 8cb437913a96d27f29421d3bb7972b8071d1d6ef
> **Review:** `docs/reviews/d01-t01-s1.json`

## 2. Releases with a version and checksums

> **Started:** 2026-12-25T10:47Z

**Corrected 2026-12-25:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-25T06:51Z; its review chain is kept as `docs/reviews/01-icons/D01-T01-s2-chain2.md`.

Who installs or imports the icons by hand needs one file with a version. A release on GitHub holds the archives, `SHA256SUMS` and the notes; the website offers the newest one. Importers go on naming a commit.

**Phase:** 1
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md`
**Job:** A visitor takes everything, the drawings or the ICO files of today in one click, and finds the version that never changes when a version has to be named.
**Treatment:** a third card beside the two archives, and one line under them that names the newest version.
**Chrome:** the cards of `tools/common/site/` and the section of downloads in `site/index.html`.
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip. A disk may be full, a write or a rename refused; what a killed build left beside its place is passed over by the next one. The archives are opened on Windows (Explorer's own `Expand-Archive`), on a Mac (`ditto`) and on Linux (`unzip`), where names may not differ by capitals alone. The answer of GitHub that names the newest release is used for its version and date only, and its address is put together here.

**Corrected 2026-12-25:** `tools/release.py` exists already and announces a tag to Impossible OS; this section adds the archives and their publication to it. The part that is the same for every repository goes into the site kit, taken from Impossible Sounds, where it has published its releases since 1.0.0.

**Build order:**

1. Build the archives with `tools/release.py`. Done when: two builds give the same bytes.
2. Publish with `.github/workflows/release.yml` on a version tag. Done when: the release holds the very files that the three systems opened, and they are what `--out` makes of the tagged commit.
3. Commit and push, get the tests green, then tag 1.0.0. Done when: the live release, the website and the message to Impossible OS are there and the record names them. This is done: 1.0.0 was made from c43d649 and is never made again.
4. Rehearse what changed in `release.yml` after 1.0.0. Done when: `gh workflow run release.yml --ref main` passes on the three systems; the next version uses it.

- [x] Make one list of the files that people take in `drawn()` and `archives()` of `tools/website.py`, used by the website and by a release. Done when: `tests/test_release.py` finds in each of the three archives (everything, the drawings, the ICO files) exactly the files of `catalogue.json`, the licence, no name that Windows or a Mac refuses or cannot keep apart, each PNG byte for byte the one of `icons/color/`, each ICO made of them and read by Pillow, each drawing its source with the light colours of `palette.json`, and the website offers the same three with a link each, and `tools/browser/product.mjs` presses each in the three browsers of `all.sh build/site`, at 390 and 1280 pixels, light and dark, and gets that file; each address holds the archive that a release of the same commit has, and the card of the catalogue leads to `catalogue.json`. Cheaper substitute: a second list for releases.
- [x] Build a release with `python3 tools/release.py --out build/release` through `tools/common/release.py`: the archives, `SHA256SUMS` over them, and `notes.md`. Done when: two builds are equal byte by byte, also on another day and in another time zone, `notes.md` is the entry of `CHANGELOG.md`, a full disk and a refused rename leave no folder, a killed build does not stop the next one, a folder that exists is refused with exit 1, and each fault is one sentence that starts with `release:`. Cheaper substitute: an archive GitHub makes of the whole repository.
- [x] Keep the version in `family.json` and the notes in `CHANGELOG.md`; hold a tag against both in `python3 tools/release.py --check v1.0.0`. Done when: a wrong tag, a version that is not three numbers, an entry without a real date, without text, twice there or out of order each end with exit 1 in a test, and the right tag with 0. Cheaper substitute: a version typed by hand in three places.
- [x] Open every archive on Linux, a Mac and Windows in the job `opens` of `.github/workflows/release.yml` with what the system brings, and compare each file with `tests/opened.py`. Done when: the job passes on the three for the tag, and a test finds one changed byte and a list of checksums that lacks a file, has one twice, a strange one or a wrong digest, and the words of `docs/use.md` for each system tell a whole archive from a damaged one, one archive alone too. Cheaper substitute: Python's own reader.
- [x] Publish in the job `publish`, which needs `check`, `tests` and `opens` of the same commit: a draft, read back, then public. Done when: `gh workflow run release.yml --ref main` rehearses all of it and publishes nothing; a test holds the order, the rights and the commit of each job; with a made-up GitHub, a lost upload, a changed, missing, doubled or strange file, a changed text, a tag that moved, another id, tag or state in the answer and a lost answer each leave nothing wrong public, and the next run ends with one right release; a draft of a person is named and stays until that person takes it away, and a public release that differs is named; the token goes to no other host; a public release is never changed. Cheaper substitute: an upload that is not read back.
- [x] Name the newest release in `release.json` (a row of `family.json`, renewed by `.github/workflows/drift.yml` when the workflow Release ends), on the front page and in `README.md`. Done when: a test runs the real `tools/drift.py` with an answer from a file: a newer release is a fault and is repaired, a broken answer changes nothing, a shorter list than the one known is a fault for a person and changes nothing, and `tests/test_site.py` finds the line on the page with a release and no line without. Cheaper substitute: a link to the list of releases.
- [x] Say in `CONTRIBUTING.md` how a release is made and announced and what to do when it fails. Done when: 1.0.0 was made with these words alone. Cheaper substitute: a comment in the workflow.
- [x] Prove the kit with `python3 tests/sisters.py --run`. Done when: `--check` ends with 0 for the final kit. Cheaper substitute: the tests of this repository alone.
- [x] Announce only what is public: `public()` in `tools/release.py`. Done when: a test runs the command with a made-up Heliograph and finds no message for a draft, an early version, another tag, no answer and a broken one, one message for the public version also after a lost answer, and an older tag without a version is announced as before. Cheaper substitute: the tag in git alone.
- [x] Publish 1.0.0 and announce it with `python3 tools/release.py v1.0.0 "<what>"`. Done when: it is downloaded without an account, `sha256sum -c SHA256SUMS` passes on it, the live website and the README name it through `drift.yml` without a hand, and Impossible OS has the message. Cheaper substitute: a draft.
- [x] Commit: `release: archives with a version and checksums`

**Test checkpoint:** `python3 -m unittest tests.test_release` exits 0 and fails when one byte of an archive is changed.

> **Verified:** 2026-12-25 | §2 | 9c4c83fe84dff9c1c2fcfe0dcc80083b9c7c2919
> **Review:** `docs/reviews/d01-t01-s2.json`

## 3. Everything Impossible OS and the programs ask for

> **Started:** 2026-12-25T15:32:07Z

Impossible OS and each program name the icons they show. This section holds that list against `catalogue.json`, so that no window shows a stand-in.

Read on 2026-12-25 at `origin/main`: Impossible OS (`rizonesoft/impossible-os`) asks by the table `accepted_icons[]` in `tools/irespack.c` and by the pictures in `resources/icons/color/<size>/`; the one-colour signs in `src/kernel/icon_store.c` are no icons of this repository. A program asks by the `copy` rows of `site/family.json` in Impossible SDK whose owner is `ImpossibleIcons`; the other programs stand in `consumers.json` here and take the file of their own name (`tools/consumers.py`, `art`). Heliograph has no such row, because it keeps its own icon in its own repository (`design/apps.json`, `docs/icons.md`).

**Phase:** 1
**Needs:** none
**Surface:** no
**Threat model:** Linux with Python 3.13, Pillow and `rsvg-convert`. What the other repositories say comes from GitHub over the network and is text to compare, never run and never a path to write to: an answer that is late, cut off or no answer changes nothing and is told apart from a fault, and a table that cannot be read is a fault with its place. Drawings are read from this repository only and pass the SVG profile before they are rendered. `tools/asked.py` writes nothing.

**Build order:**

1. Read what is asked for with `tools/asked.py`. Done when: the list names the repository and file of each request.
2. Answer what is missing. Done when: the list is empty.

- [x] Write `tools/asked.py`: read the names from Impossible OS (`accepted_icons[]` in `tools/irespack.c`, the pictures in `resources/icons/color/`), the `copy` rows of each program in Impossible SDK's `site/family.json`, each at the commit on `main` with `tools/common/drift.py`, and the programs of `consumers.json`. A program of the family list with neither a row nor an owner in `design/asked.json`, and a table or row that cannot be read, is named as such and never skipped. Done when: a name that only one of the four places asks for is named with that place, one that several ask for with all of them, and each ends with 1; one bad entry among good ones is named and the good ones are still read; an answer that does not come, or is not the file of the commit, ends with 75, and with 1 when a fault is known all the same; a list of this repository that is missing or broken is named and ends with 1. Cheaper substitute: a list typed by hand.
- [x] Record in `design/asked.json` which icon another repository owns, with its files, and let `tools/asked.py` look for them there. Done when: Heliograph is answered by `brand/icon/icon.svg`, `icon-16.svg` and `icon-24.svg` of its own repository; a file that is gone there, an owner of an icon that is here or that nobody asks for, and an owner beside a row that takes the icon from here each end with 1. Cheaper substitute: a name that is passed over.
- [x] Write in `design/asked.json` why each icon stays that nobody asks for, and list them with their reasons in `python3 tools/asked.py --unused`. Done when: a test reads the names and reasons of that list, and each run, also the one of `tools/drift.py`, ends with 1 for an icon without a reason, for a reason of an icon that is asked for by now, for an empty reason and for a name that is not in `catalogue.json`. Cheaper substitute: leaving them unnamed.
- [x] Answer every name that `tools/asked.py` calls missing: by a drawing with its 24 and 16 in `icons/apps/` or `icons/src/` that `python3 tools/check.py` passes, or by its owner in `design/asked.json`. Done when: `python3 tools/asked.py` exits 0, and a test in which one of the three drawings is gone while the name stays in `catalogue.json` ends with 1. Cheaper substitute: an icon that stands for two things.
- [x] Run `tools/asked.py` as the row `asked for` of `family.json`, which `tools/drift.py` looks at every six hours. Done when: a test of `tools/drift.py` with an icon taken out shows the row as changed and with the missing name, and with no answer as unreachable. Cheaper substitute: a run by hand.
- [x] Commit: `icons: everything that is asked for is drawn`

**Test checkpoint:** `python3 tools/asked.py` exits 0, `python3 -m pytest tests/test_asked.py` passes, and the program exits 1 with the name and each place when `calculator` is taken out of `catalogue.json`.

> **Verified:** 2026-12-25 | §3 | f535139ef94a2c11bce0c483e41c2f01f8178a2c
> **Review:** `docs/reviews/d01-t01-s3.json`

## 4. Sizes for screens at 125 and 250 percent

> **Started:** 2026-12-25T17:19:32Z

Windows at 125 percent asks for 20 and 40 pixels, and at 150 and 250 percent for 60 and 80. Today the nearest file is scaled, which blurs it.

Measured on 2026-12-25 with `blur_share` of `tools/check_icons.py`: at 20 pixels an edge runs through 23 percent of the painted pixels in the middle icon, whether the drawing for 24, for 16 or the main one is taken, because the edges of none of them lie on that grid. The main drawing at 40, 60 and 80 has 15, 8 and 8 percent, as it has 15 at 32 and 11 at 64, which are shipped. So 20 needs a drawing of its own for every icon, and 40, 60 and 80 come from the main drawing. A first try moved each edge of the 24 to the next whole pixel of the 20 grid by rule, and all 129 icons got one without a soft edge.

**Phase:** 1
**Needs:** none
**Surface:** no
**Threat model:** Linux with Python 3.13, Pillow and `rsvg-convert`. Drawings are read from this repository only and pass the SVG profile before they are rendered or moved to another grid. A written drawing is read back by the same checks as one drawn by hand. One run writes at a time and a killed run leaves the old files, each file whole.

**Build order:**

1. Make a drawing for 20 pixels of each icon with `tools/snap.py`. Done when: each edge lies on a whole pixel.
2. Make 20, 40, 60 and 80 pixels. Done when: each PNG is the render of its drawing.
3. Put 20 and 40 into the ICO files. Done when: Windows takes them.

- [x] Write `tools/snap.py`: it makes `<name>.20.svg` from the drawing for 24, or from the one for 16 where `design/twenty.json` says so, by moving every straight edge to a whole pixel of 20 while a gap, a line, a letter stem and a margin keep at least one pixel, and what was equal or centred stays so. Everything is made and judged before the first file changes, each file is replaced whole and the record last, so a run that was cut off is run again. Without `--write` it changes nothing and ends with 1 for a 20 that is missing or is not what its source gives. `--sheet` puts both ways and the stored 20 beside the 24. Done when: it makes all 129, a second run writes none, and `tests/test_snap.py` passes with cases for gaps, thin lines, strokes, equal parts, shared middles, parts that do not fit, a killed run and a full disk. Cheaper substitute: the 24 scaled for all.
- [x] Let a 20 be drawn by hand: `design/twenty.json` names it with its reason and the digest of the 24 that it was drawn after. A record with a double, unknown or malformed line is refused before anything is written, and a file that a person changed is never written over: `--hand` records it and `--from` gives it up. Done when: `tools/snap.py` leaves it alone, and ends with 1 when the 24 changed since or when the entry has no reason. Cheaper substitute: a hand drawing that the next run writes over.
- [x] Let `tools/check_icons.py`, `tools/validate.py`, `tools/render.py`, `tools/score.py`, `tools/sheet.py`, `tools/consistency.py`, `tools/limits.py`, `tools/gallery.py` and `tools/icon_quality.py` take `<name>.20.svg`, held to the same edges, stroke, contrast, likeness and names as the 24 and the 16, and judge the 20 itself where they judged the 24 at that size. `docs/drawing.md`, `docs/icons.md`, `docs/sizes.md`, `docs/use.md` and `design/SPEC.md` say so. Done when: a test passes with one, one with an edge between two pixels is refused, `<name>.21.svg` is still refused, and an approval ends when the 20 changes. Cheaper substitute: a name that the hook lets through unread.
- [x] Look at all 129 at 20 beside their 24 and 16, on light and on dark, and take the 16 or draw by hand where the sign cannot be read. Done when: `design/twenty.json` holds each choice that is not the 24, and `docs/quality/apps.md`, `docs/quality/system-24.md` and `docs/quality/later.md`, which judge 20 pixels already, say when each was looked at and which notes changed. Cheaper substitute: a number in place of a look.
- [x] Make `icons/color/{20,40,60,80}` with `tools/render.py`, 20 from its own drawing and the others from the main one. Done when: `python3 tools/check.py`, which the hook runs on what is staged, exits 0 and ends with 1 for a 20 that is older than its source and for a picture that is not the listed one, and a test compares every PNG with a fresh render of its drawing. The manifest for Impossible OS keeps the sizes of `contract/os.json`, and `tools/pack.py` checks the other files beside it. Cheaper substitute: pictures that no check compares.
- [x] Put 20 and 40 into each ICO of `tools/website.py` and all four into the slider, the panel and the article, and the drawing for 20 into the downloads. 60 and 80 are PNG alone, for a program that names its files, such as one of Impossible SDK. The page shows the file with just the pixels of the screen from the first load, after an address with a size, and when the window goes to another screen. Done when: the browser check finds 16, 20, 24, 32, 40, 48, 64, 128 and 256 in an ICO, the PNG files of 60 and 80 on the page and in `impossible-icons.zip`, `<name>.20.svg` in `impossible-icons-svg.zip`, and the right file at 125, 150, 200 and 250 percent; every ICO entry equals its PNG; Windows takes 20 and 40 out of one. Cheaper substitute: the PNG alone.
- [x] Draw the 16 of the PDF file again so that its record leaves `icons/exceptions.json`. Done when: `python3 tools/consistency.py` exits 0 with 0 exceptions. Cheaper substitute: a wider limit for all.
- [x] Tell Impossible OS and Impossible SDK with `helio ask`, after the commit and with its number, that the sizes are there. Done when: both answered with a commit that takes them or with a section of their plan, and the record says which. Cheaper substitute: waiting until they notice.
- [x] Commit: `icons: sharp at 125 and 250 percent`

**Test checkpoint:** `python3 tools/snap.py`, `python3 tools/check.py` and `python3 -m pytest tests/test_snap.py` exit 0; the third fails when a 20, a 40, a 60 or an 80 is replaced by a scaled 256, and the first when one edge of a 20 is moved.

> **Verified:** 2026-12-26 | §4 | a50bff7db9b0a841ddbc2d369b2daadfcaad0cfa
> **Review:** `docs/reviews/d01-t01-s4.json`

## 5. Rows of the family list and proof of every importer

Impossible SDK keeps the list of what every repository of the family takes from the others (`tools/family_sync.py`, `site/family.json`). This repository has its rows there, and here the website says who uses it and at which commit. It waits until Impossible OS and the programs have switched their imports from Impossible Brand to this repository.

**Phase:** 1
**Needs:** third-party
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Read the rows of this repository in Impossible SDK's `site/family.json`. Done when: each row is answered here.
2. Show the importers on the website. Done when: the page names each with its commit.

- [ ] Compare the rows of `../SDK/site/family.json` about this repository with `family.json` here. Done when: a row that names a file which is not here is a fault of `tools/drift.py`. Cheaper substitute: a list kept twice by hand.
- [ ] Read in each importer which commit of the icons it has, and compare its files with that commit in `tools/drift.py`. Done when: a changed copy in an importer is found in a test and sent to its owner with `helio ask`. Cheaper substitute: trusting the commit it names.
- [ ] Write the page `docs/who-uses-them.md` with the importers, made by `tools/readme.py`. Done when: each stands there with its commit and how far it is behind. Cheaper substitute: a list written once.
- [ ] Ask Impossible Brand with `helio ask impossible/brand` whether its old copy is gone. Done when: the icons are in one place only and `docs/who-uses-them.md` says so. Cheaper substitute: two places that may differ.
- [ ] Give every program its rows in the family list: `identity/icon-256.png`, `identity/icon-64.png` and `identity/icon.ico`. Done when: `site/family.json` of Impossible SDK has them for each program with an `identity/` folder, asked for with `helio ask impossible/apps`; four programs had the two pictures on 2026-12-24. Cheaper substitute: the programs that have rows today.
- [ ] Have `identity/README.md` of every program name this repository as the source of its icon, the way Impossible Sudoku's does; Impossible Brand counted 34 on 2026-12-24 that still name Impossible Brand. Done when: a check over the `main` of every program finds none, after one `helio ask` to each lane that owns one. Cheaper substitute: correct it when an icon changes.
- [ ] Commit: `family: every importer named and proven`

**Test checkpoint:** `python3 tools/drift.py` exits 0 and names each importer; a planted change in a copy makes it fail.

## 6. Icons for high contrast

> **Started:** 2026-12-27T08:03Z

**Corrected 2026-12-27:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-26T20:40Z; its review chain is kept as `docs/reviews/01-icons/D01-T01-s6-chain1.md`. The one round of that chain ran without the `design` lens, which a section with a surface must have, so it cannot be stamped and the whole review runs again. Nothing of the section is taken away: a PNG is for a screen with exactly its pixels, and every other screen gets the drawing.

With high contrast on, a person sees few colours and needs clear edges. Soft gradients disappear there. The system icons get a version for it.

How it is made: each icon has two flat drawings, `icons/contrast/drawings/<key>.svg` on the grid of 24 pixels and `icons/contrast/drawings/<key>.16.svg` on the grid of 16, with three words for a colour: `ink`, `accent` and `ground`. `tools/contrast.py` writes both versions from them, so black and white cannot drift apart. On black the values are the ground, the text and the accent of `BRAND_CONTRAST` in `tools/palette.py`, which follows Impossible OS, and on white they are `#000000` and `#0000C0`. The tool refuses a value under 7:1 against its ground. Sizes 16, 20 and 32 come from the drawing on 16, every other size from the one on 24, so 32 and 48 are exact doubles. A killed run or a full disk leaves each file whole, also when it stops in the middle of one: a file is written in `build/contrast/` and only then takes its place. `tools/contrast.py --check` then names what is old, and the next run finishes it, because the record of the sources is written last. A file that somebody else put there is named and stays. A visitor changes the address of the website only for themselves. The set covers each key of the categories system, tools, settings, access, files, folders and devices in `catalogue.json`, 127 today. The programs keep their colour icon, which a person knows them by, and the website says so.

Where it has to work on the website: the newest Chromium, Firefox and WebKit, with the keyboard, with a theme of few colours, at any ratio of the screen and without scripts. A request that fails and a clipboard that refuses are answered by the panel of §13, whose rules hold for these buttons too.

**Phase:** 2
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md`
**Job:** A person who needs high contrast sees every system icon on black and on white at the size they use, and takes the files of one or of all in one click.
**Treatment:** two more grounds beside the four that are there, and one more part on the page of an icon, in its look.
**Chrome:** the bar of grounds and sizes, the panel and the cards of downloads, as they are.
**Threat model:** Linux with Python 3.13, Pillow and `rsvg-convert`. Drawings are read from this repository only and pass the SVG profile before they are rendered. One run writes at a time and a killed run leaves the old files.

**Build order:**

1. Write `tools/contrast.py` and settle the look with five icons, each as a pair: one for a black ground, one for a white. Done when: each passes 7:1 on its own ground.
2. Make the others. Done when: every key of the seven categories has its two drawings.
3. Put them into the website, the archives and the guides. Done when: the browser check passes.

- [x] Write the rules for high contrast in `docs/icons.md` and the guide for whoever takes the files in `docs/use.md`: the three words for a colour, which drawing serves which size, no opacity, no gradient, and a piece of ground between ink and accent. Done when: `python3 tools/check.py` exits 0 with both pages, and a test holds the table of `docs/use.md` against the file that the website shows for every number of pixels from 8 to 256, and the sentence of `docs/icons.md` against the drawing each size is made from. Cheaper substitute: the colour icon in grey.
- [x] Make the drawings in `icons/contrast/drawings/` and from them the files in `icons/contrast/black/` and `icons/contrast/white/`: two SVG files and PNG files of 16, 24, 32 and 48 for each key, with `icons/contrast/index.json`, which gives for each key and ground the path, the size and the SHA-256 of each file. Done when: `python3 tools/contrast.py --check` exits 0, and a test reads every key on both grounds through the index alone. Cheaper substitute: one large size.
- [x] Measure the pixels in `tools/contrast.py --check`, which `tools/check.py` runs: at 16, 24, 32 and 48 on both grounds at least 10 percent of the picture has 7:1 against the ground, no pixel of ink stands beside a pixel of accent, soft pixels are at most a third of the drawn ones, and no two icons are closer at 16 than the limit in `docs/icons.md`. Done when: a test breaks each rule, takes a file away, changes a value of the theme and stops a run halfway, and reads the key, the size and the rule in the answer. Cheaper substitute: a calculated ratio of the two colours.
- [x] Add the grounds "High contrast, black" and "High contrast, white" to the website. One function chooses the file for a key, a size, a ground and the pixels of the screen, and every change goes through it: the first look, the size, the ground, the zoom and a shared address. A program keeps its colour icon there. Done when: the browser check reads the address of the shown file and that it is decoded, for each ground, after each of these changes and back on an ordinary ground, with the keyboard, narrow and wide, and it fails when the function gives the colour file or a picture that cannot be decoded. Cheaper substitute: the colour icon on black.
- [x] Show the contrast version on the page of each icon that has one, on both grounds at 16, 24, 32 and 48, with its downloads and a copy of each SVG, in the panel too, put the set into the archive of everything and into one of its own, and give each icon one archive with its two drawings and four pictures on both grounds, `download/contrast/<key>.zip`, as the first button of that part. Done when: the browser check takes and compares the files from the panel after a step with the arrow key, Tab and Return alone take the archive of the icon after that step, a test reads the names and the bytes from all archives, and the page shows eight decoded pictures and leads to every file without a script. Cheaper substitute: a folder on GitHub.
- [x] Show the drawing itself on the website where no PNG has the pixels of the screen, such as 24 at 125 percent, in place of a larger PNG scaled down: in colour the drawing for 16 up to 16 pixels, for 20 up to 20, for 24 up to 24 and the main one above that, and for high contrast, which has two drawings, the one for 16 up to 20 pixels and the other above that. Done when: the browser check finds at each of the 13 sizes and at 100, 125, 150 and 250 percent a PNG of just those pixels or the SVG that this rule names, decoded, on an ordinary and on a contrast ground. Cheaper substitute: the next larger PNG, as today.
- [x] Show an outside reader every contrast icon, numbered, without a name, in both versions at 16 and 24 pixels, and draw again what is not named. Done when: each is named with the first or second guess in the last picture that shows it, and the 21 of §8 are among them; what three drawings did not solve is written down with its guesses in the record and in §15. Cheaper substitute: a measured contrast.
- [x] Give Impossible OS the set with `helio ask impossible/watcher`, with the index, the rule for the sizes and the names. Done when: the request is answered with a plan section that names the test which loads an icon in high contrast. Cheaper substitute: files that nobody loads.
- [x] Commit: `icons: a set for high contrast`

**Test checkpoint:** `python3 tools/check.py` exits 0 and fails when one contrast drawing gets a grey edge, and when a key of the seven categories has no contrast drawing.

> **Verified:** 2026-12-27 | §6 | ec845b5b658fdbf67597359c20da83fa7387bef7
> **Review:** `docs/reviews/d01-t01-s6.json`

## 7. Files of every kind

> **Started:** 2026-12-26T05:30Z

A folder full of files is read by its icons. These kinds are common and have the plain page today. The operator sees every new icon on the page "Impossible Icons progress" as soon as it is finished.

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** Linux with Python 3.13, Pillow and `rsvg-convert`. Drawings are read from this repository only and pass the SVG profile before they are rendered. One run writes at a time and a killed run leaves the old files.

**Build order:**

1. Draw the main drawings from `parts/`, and give each its state `draft` in `icons/status.json` and its words in `catalogue.json`, which the checks read. Done when: each passes `docs/icons.md`.
2. Draw the 24 and the 16 of each, and make the 20 with `tools/snap.py`. Done when: `python3 tools/consistency.py` exits 0.
3. Build the PNG files and the pack, judge each icon and promote it, and make the gallery, the README and the website again. Done when: the website finds each by its file name endings.

- [x] Draw spreadsheet, presentation, database, plain data (CSV, JSON), web page and vector drawing in `icons/src/`, each with its 24 and 16. Done when: `python3 tools/check.py` exits 0, and an outside reviewer who sees them numbered, without a name and among others, names the kind with the first or second guess, at the large size and at 16. Cheaper substitute: the main drawing scaled down.
- [x] Draw e-book, subtitle, playlist, 3D model, icon file and cursor file in `icons/src/`, each with its 24 and 16. Done when: `python3 tools/check.py` exits 0, and an outside reviewer who sees them numbered, without a name and among others, names the kind with the first or second guess, at the large size and at 16. Cheaper substitute: the main drawing scaled down.
- [x] Draw script, settings file, log, certificate, key file, shortcut and torrent in `icons/src/`, each with its 24 and 16. Done when: `python3 tools/check.py` exits 0, and an outside reviewer who sees them numbered, without a name and among others, names the kind with the first or second guess, at the large size and at 16. Cheaper substitute: the main drawing scaled down.
- [x] Compare every new 16 with all others in `tools/score.py`. Done when: no two icons are closer than the limit in `docs/icons.md`. Cheaper substitute: a look at the new ones alone.
- [x] Record each new kind where every icon has its record: its row in `docs/icons.md`, its words in `catalogue.json`, its state in `icons/status.json`, its reason in `design/asked.json` while nobody asks for it, its judged round in `icons/polish/` with which `python3 tools/icon_engine.py promote` takes it in, and its note for each of the ten sizes in `docs/quality/later.md`, written after looking at it at that size on light and on dark. Done when: `python3 tools/check.py`, `python3 tools/asked.py` and `python3 tools/icon_quality.py later --check --release` exit 0, and a test counts nineteen new families with four drawings and thirteen PNG files each. Cheaper substitute: one note for all.
- [x] Make everything that is made from the drawings again: `python3 tools/icon_engine.py build`, `python3 tools/pack.py build`, `python3 tools/gallery.py`, `python3 tools/readme.py --write` and the website. Done when: the browser check passes and asks for each of the nineteen by its endings, `json` and `csv` both, with the right kind first, and the page "Impossible Icons progress" shows all nineteen large on light and on dark with their commit. Cheaper substitute: the drawings alone.
- [x] Tell Impossible OS with `helio ask impossible/main` which icon belongs to which file name ending, after the commit and with its number. Done when: it answered with a commit or with a section of its plan. Cheaper substitute: waiting until it notices.
- [x] Commit: `icons: nineteen more kinds of file`

**Test checkpoint:** `python3 tools/check.py` exits 0 with the new kinds in `catalogue.json`, and `python3 tools/consistency.py` fails when the 16 of the shortcut and the 16 of the spreadsheet are exchanged, and passes when they are put back.

> **Verified:** 2026-12-27 | §7 | c1c7d49c272111363a713995cb1187feb139579c
> **Review:** `docs/reviews/d01-t01-s7.json`

## 8. Devices and places people have

> **Started:** 2026-12-26T07:55Z

The device list and the file manager show more than what is drawn so far. The operator sees every new icon on the page "Impossible Icons progress" as soon as it is finished.

**Phase:** 2
**Needs:** none
**Surface:** no
**Threat model:** Linux with Python 3.13, Pillow and `rsvg-convert`. Drawings are read from this repository only and pass the SVG profile before they are rendered. One run writes at a time. A killed run leaves each file whole, and the next run finishes what is missing, because the records are written last. `tools/asked.py` reads GitHub and ends with 75 when no answer comes.

**Build order:**

1. Draw the main drawings from `parts/`, and give each its state `draft` in `icons/status.json` its words in `catalogue.json`, its row in the drafts table and its lasting row in `docs/icons.md`, and its reason in `design/asked.json`, which the checks and the promotion read. Done when: each passes `docs/icons.md`.
2. Draw the 24 and the 16 of each, and make the 20 with `tools/snap.py`. Done when: `python3 tools/consistency.py` exits 0.
3. Build the PNG files and the pack, judge each icon and promote it, look again at each older icon whose comparison sheet has a new neighbour, and make the gallery, the README and the website again. Done when: the website finds each by three words a person would type, and the gallery shows no icon as Pending.

- [x] Draw phone, tablet, laptop, monitor, headphones, microphone, game controller and battery in `icons/src/`, each with its 24 and 16. Done when: `python3 tools/check.py` exits 0, and an outside reviewer who sees them numbered, without a name and among others, names each with the first or second guess, at the large size and at 16. Cheaper substitute: the main drawing scaled down.
- [x] Draw router, media server, television, watch, memory card, phone storage and Bluetooth in `icons/src/`, each with its 24 and 16. Done when: `python3 tools/check.py` exits 0, and an outside reviewer who sees them numbered, without a name and among others, names each with the first or second guess, at the large size and at 16. Cheaper substitute: the main drawing scaled down.
- [x] Draw folders for projects, games, code, archives, shared and favourites, on the folder of `parts/` in `icons/src/`, each with its 24 and 16. Done when: `python3 tools/check.py` exits 0, and an outside reviewer who sees them numbered, without a name and among others, names each with the first or second guess, at the large size and at 16. Cheaper substitute: the main drawing scaled down.
- [x] Compare every new 16 with all others in `tools/score.py`. Done when: no two icons are closer than the limit in `docs/icons.md`. Cheaper substitute: a look at the new ones alone.
- [x] Record each new icon where every icon has its record: its row in `docs/icons.md`, its words in `catalogue.json`, its state in `icons/status.json`, its reason in `design/asked.json` while nobody asks for it, its judged round in `icons/polish/` with which `python3 tools/icon_engine.py promote` takes it in, and its note for each of the ten sizes in `docs/quality/later.md`, written after looking at it at that size on light and on dark. Done when: `python3 tools/check.py`, `python3 tools/asked.py` and `python3 tools/icon_quality.py later --check --release` exit 0, a test names the twenty-one keys, `device_phone`, `device_tablet`, `device_laptop`, `device_monitor`, `device_headphones`, `device_microphone`, `device_gamepad`, `device_battery`, `device_router`, `device_media_server`, `device_television`, `device_watch`, `device_memory_card`, `device_phone_storage`, `device_bluetooth`, `folder_projects`, `folder_games`, `folder_code`, `folder_archives`, `folder_shared` and `folder_favorites`, with four drawings and thirteen PNG files each, and `contract/limits.json` gives each limit that rises its reason and its commit. Cheaper substitute: one note for all.
- [x] Make everything that is made from the drawings again: `python3 tools/icon_engine.py build`, `python3 tools/pack.py build`, `python3 tools/gallery.py`, `python3 tools/readme.py --write` and the website. Done when: the browser check passes and asks for each of the 21 by three words that a person types, with the right one first, and the page "Impossible Icons progress" shows all 21 large on light and on dark with their commit. Cheaper substitute: the drawings alone.
- [x] Tell Impossible OS with `helio ask impossible/main` the names of the 21 and what each is for, after the commit and with its number. Done when: it answered with a commit or with a section of its plan. Cheaper substitute: waiting until it notices.
- [x] Commit: `icons: devices and folders people have`

**Test checkpoint:** `python3 tools/check.py` exits 0 with the new icons in `catalogue.json`, and fails when one loses its 16 and passes when it is put back.

> **Verified:** 2026-12-27 | §8 | f764e3071a773594b76072b60ebc018ae97b55aa
> **Review:** `docs/reviews/d01-t01-s8.json`

## 9. Folder of your own

People want one folder that looks different from the rest. The folder is built from parts already, so the website can build one for them, by the art rules. The completion review of §13 (2026-12-25, gaps 8 and 11) held the list against Heroicons, where an icon is copied from the list itself and as code for a framework: both belong to the tools of this page and come here.

> **Started:** 2026-12-27T16:40Z

**Phase:** 3
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md`
**Job:** make a folder icon in any colour with any sign on it, and take it as ICO, SVG or PNG.
**Treatment:** the icons first, controls quiet, light and dark ground
**Chrome:** family header, first picture, tools, categories, icons, panel, downloads
**Threat model:** Everything runs in the visitor's browser: a picture the visitor chooses never leaves it, and is read as an image, never as a page or a script.

**Build order:**

1. Draw the page in `design/SPEC.md`. Done when: both widths and lights are there.
2. Build `/make/`. Done when: a folder made there works in Windows.

- [ ] Build `/make/` in `site/make.js` with twelve colours, every sign of Iodine at a named commit and every face of the folder icons. Done when: each tone of the folder keeps its place between light and dark in each colour, a yellow folder with a face is the icon of the set, and a sign stands out from each colour by 3 to 1. Cheaper substitute: a colour laid over the yellow folder.
- [ ] Let a visitor type one or two letters or choose a picture of their own as the sign. Done when: the picture is drawn into the face, is never sent anywhere, and a page or script given as a picture is refused. Cheaper substitute: an upload.
- [ ] Make the ICO, the SVG and the PNG files in the browser, with a simpler sign at 16 and 24. Done when: the ICO opens in Windows with all sizes and the browser check reads it back. Cheaper substitute: one PNG.
- [ ] Keep the folder in the address, so that it can be shared. Done when: `/make/?colour=violet&sign=heart` opens the same folder. Cheaper substitute: a page that forgets.
- [ ] Copy an icon from the list with one press, by a button that comes with the pointer or the focus, in `site/icons.js`. Done when: one press on it puts the drawing on the clipboard without the panel, a phone opens the panel as before, and the browser check proves both. Cheaper substitute: a key that nobody finds.
- [ ] Offer the drawing as code for React (JSX) and Vue beside `Copy the SVG`, made in `tools/website.py`. Done when: a test turns each icon back into its drawing, attribute for attribute. Cheaper substitute: the SVG with a word of advice.
- [ ] Commit: `site: a folder of your own`

**Test checkpoint:** `node tools/common/browser/check.mjs build/site --all` exits 0 and fails when the ICO of a made folder loses its 16.

## 10. Icon theme for Linux, Mac files and a Windows pack

> **Started:** 2026-12-27T05:30Z

Who likes the icons should be able to use them on the whole computer, not one file at a time. **Corrected 2026-12-27:** three reviews found one more case each of a note that is passed over or taken for another, so `design/SPEC.md`, What an installer survives, now lists what each script must survive on each system, the test of each row, and what is outside.

**Phase:** 3
**Needs:** none
**Surface:** no
**Threat model:** Windows 11 with PowerShell, macOS 14 or newer, GNOME 45 and Plasma 6; no administrator rights. What the user has now is remembered and can come back.

**Build order:**

1. Make the packs with `tools/packs.py`. Done when: each opens on its system.
2. Write the steps into `docs/use.md`. Done when: each was followed once as written.

- [x] Write a freedesktop theme in `tools/packs.py` with the standard names, light and dark, from a table in `design/names.json`. Done when: `gtk4-icon-browser` in a container shows folders, files, places and devices from this theme and no broken name. Cheaper substitute: a folder of files with our own names.
- [x] Make an `.icns` of each icon with sizes 16 to 512, the largest drawn from the SVG. Done when: read back, each holds every size. Cheaper substitute: the 256 enlarged.
- [x] Write one picture of all sizes that a file holds, side by side on light and on dark, for an `.icns`, an `.ico` and a program of Windows, with `tools/packs.py --look <file> <picture>`. Done when: a program that Impossible SDK built shows each of its frames. Cheaper substitute: the list of numbers that `tools/app_icon.py` of the SDK prints.
- [x] Write `install/windows.ps1` for the desktop icons, the drives and the user folders. Done when: `-Remove` brings back exactly what was there, in a test on a registry branch of its own. Cheaper substitute: changes that nobody can undo.
- [x] Put the packs into the release and on the website. Done when: each download is read back after publishing. Cheaper substitute: files that only the repository has.
- [x] Commit: `packs: the icons on every system`

**Test checkpoint:** `python3 -m unittest tests.test_packs` exits 0 and fails when the theme names a file that is not in it.

> **Verified:** 2026-12-27 | §10 | 3496c1bbcfd5376051bcdd0c509d529833f68ac0
> **Review:** `docs/reviews/d01-t01-s10.json`

## 11. Picture for shared links on GitHub

GitHub has no way for a program to set the picture that is shown when somebody shares the repository. The operator uploads it once.

**Phase:** 99
**Needs:** operator
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. Files of other repositories and answers of GitHub are input from outside and are checked before use. People who may push here are trusted, but slip.

**Build order:**

1. Open Settings, General, Social preview of the repository on GitHub and upload `identity/social-preview.png`. Done when: a shared link shows it.

- [ ] Upload `identity/social-preview.png` under Settings, General, Social preview. Done when: `https://github.com/rizonesoft/ImpossibleIcons` shows it as `og:image`.
- [ ] Commit: `notes: picture for shared links set`

**Test checkpoint:** `curl -s https://github.com/rizonesoft/ImpossibleIcons | grep -c 'repository-images'` prints 1 or more.

## 12. App icons embedded by the SDK build

> **Started:** 2026-12-26T03:00Z

A program's executable carries its app icon, `identity/icon.ico`, without a step of its own for it. The build of Impossible SDK (`tools/app_build.py` there) gains that step through one pull request. The point came from Impossible Brand when the icons moved here.

Decided on 2026-12-24 (Oliver Grant, on Impossible Brand's answer 1798085804977503-408651): no `brand.json` and no launcher `brand_run.py` in the programs. Every program has its icon as files in `identity/` already, and the family list of Impossible SDK says which file here each is a copy of; a second pin would be one more thing that can go stale. Brand D04 T01 §10 is withdrawn with this.

**Phase:** 1
**Needs:** none
**Surface:** no
**Threat model:** Windows 11 and Linux with Python 3.12 or newer, which is what builds with Impossible SDK. The icon file of a program is input of a build: a missing or damaged frame, or one that overlaps another, stops the build with the program, the file and the size. A program that already sets its icon itself stays as it is. The build writes only into its own output folder, each file whole, and refuses a link or a junction there. Two programs of one build have a folder each. Changes to Impossible SDK stay inside a temporary worktree of it until the pull request. People who may push here are trusted, but slip.

**Build order:**

1. Read how the SDK and the programs set the icon of an executable today (`identity/icon.ico`, `tools/make_resource.py` in Impossible Sudoku), and write the change in a temporary worktree of the SDK: `tools/app_build.py` embeds the `icon` that `app.json` names, `identity/icon.ico` without one, as the icon resource, into the program that CMake builds under that name. Done when: a sample program built with it shows its icon in Explorer.
2. Open the pull request. Done when: it is open with the evidence of the sample.

- [x] Embed the program's icon file as the icon resource in `tools/app_build.py` of Impossible SDK, for each executable that `app.json` names, also one that CMake gives another name than its target. Done when: a sample program built with it shows its icon in Explorer, and Windows takes the frames of 16 to 256 out of the executable equal to those of the file. A `.png` or `.bmp` in `icon`, which the pages use, leaves the choice to `identity/icon.ico`, and one build with several programs gives each its own. An icon that is replaced, taken away, refused and put right again is followed by the next build in the same folder. Cheaper substitute: a resource script copied into each program.
- [x] Refuse an icon file without the frames 16, 24, 32, 48, 64 and 256, and one with a damaged frame by the rules that `parts/ico` and `parts/png` of the SDK read by. Done when: a test reads the frames back from the built executable, and a file with any one of the six taken out and one with a changed byte each stop the build with the name of the file and the size. Cheaper substitute: one frame of 256.
- [x] Keep a program that has a resource script of its own, whatever it holds, and one that has no icon file, building unchanged. The manifest that the SDK gives each window is no such script. Done when: the executable of each is the same with and without the change, and the SDK's own tests pass in the worktree. Cheaper substitute: none.
- [x] Bring it to Impossible SDK as one pull request with `gh pr create --repo rizonesoft/ImpossibleSDK`. Done when: `gh pr list --repo rizonesoft/ImpossibleSDK --head impossible-icons/app-icon` shows it with the evidence and the commit that the evidence was taken from, `impossible/apps` is told with `helio`, and its Build on GitHub is green for the head of the branch. Merging it is for Impossible SDK. Cheaper substitute: a push to the SDK's `main`.
- [x] Say in `docs/icons.md` how a program gets its icon: the file to download, its place in the program, and that the build of the SDK does the rest once the pull request is merged. Done when: the page names `identity/icon.ico` and the six sizes, and `python3 tools/check.py` exits 0. Cheaper substitute: the guide of the SDK alone.
- [x] Commit: `consumers: app icons in the SDK build`

**Test checkpoint:** `gh pr view --repo rizonesoft/ImpossibleSDK impossible-icons/app-icon --json state -q .state` prints `OPEN` or `MERGED`.

> **Verified:** 2026-12-26 | §12 | 4236d2bfbef8645a98d816de13db1614deb8a01d
> **Review:** `docs/reviews/d01-t01-s12.json`

## 13. Panel, copying and downloads that hold

> **Started:** 2026-12-25T12:22Z

The two plan reviews of §1 (2026-12-25) read the website and found states nobody had planned: an answer that does not come, an address whose icon is not in the shown list, a clipboard that refuses, an archive that lacks files.

**Phase:** 0
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md`
**Job:** A visitor opens an icon, copies or takes it, and always knows what happened, also on a phone and on a bad line.
**Treatment:** the same page and panel, with a line that says what happens and a way on.
**Chrome:** the frame of `tools/common/site/`, the panel and the buttons of `site/icons.css`.
**Threat model:** Chromium, Firefox and WebKit as `tools/common/browser/package.json` names them, on Linux; one visitor, many quick presses; the network may be slow, broken or answer with another page; the clipboard and the storage may refuse; scripts may be off. `tools/common/drift.py` runs on Linux with Python 3.13 or newer, one run at a time; people edit the same files, a write may be refused or a run killed, a link may stand where a file is wanted, and what other repositories answer is input from outside.

**Build order:**

1. Repair `site/icons.js` and `site/copy.js`. Done when: the scenarios below pass in three browsers.
2. Prove the archives in `tests/test_site.py`. Done when: a dropped file fails it.
3. Repair the site kit, `tools/common/`, and commit it. Done when: its tests pass here and in three browsers.
4. Run the committed kit in the four sister projects. Done when: `python3 tests/sisters.py --check` ends with 0 for that commit.

- [x] Say in the panel of `site/icons.js` that an icon loads, and lead to its own page when it cannot be loaded. Done when: `tools/browser/product.mjs` holds back, breaks and garbles the answer, and cuts it off in the middle, and finds the status (`role=status`, after 200 ms), the link, `Try again` and a panel that works at the next click; an answer that has not come after 15 seconds counts as one that does not come. Cheaper substitute: a panel that stays empty.
- [x] Take only the answer to the last press in `site/icons.js`: end the one before (`AbortController`), and check that the page is of the icon asked for. Done when: `tools/browser/product.mjs` holds answers back so that they come in the wrong order (A, B, A), closes while one loads and answers with another icon's page, and the panel shows the last one asked or the fault. Cheaper substitute: a comparison of names.
- [x] Walk through all icons in `site/icons.js` when the open one is not among the shown, and give the focus to the search when its cell is not there. Done when: `/?q=folder&in=files&size=32&on=dark#folder_music` opens, both arrows lead to the icon that stands beside it among all, from one end to the other too, closing leaves the focus in the search, and the address keeps its view. Cheaper substitute: buttons that do nothing.
- [x] Say in `site/copy.js` what happened, to see and to hear: copied, refused by the browser, or not loaded, with the text selected to copy by hand when the clipboard refuses. Done when: `product.mjs` reads the clipboard after a copy of the SVG and of the code, on the page and in the panel, and finds each of the three words and a second try that works; half a drawing or another page never reaches the clipboard, only the last copy asked for counts, and a panel that is closed copies nothing. Cheaper substitute: a changed `aria-label`.
- [x] Compare the archives with `catalogue.json` in `tests/test_site.py`: every name, drawing, size and licence, byte for byte the single download. Done when: one file left out of `build()` in `tools/website.py`, one that is there twice and one with other bytes each fail the test. Cheaper substitute: the test for real colours alone.
- [x] Prove in `tools/browser/product.mjs` what `design/SPEC.md` promises: `/`, the arrows, categories with their counts, every size, the four grounds, an address that brings all of it back, light or dark after a reload and without storage, each single download on the page and in the panel, and pages and downloads without scripts, where no button stands that needs one. Done when: each has an assertion that fails when its code is taken out. Cheaper substitute: the ends of the slider alone.
- [x] Look at the open panel at 390 and 1280 pixels, light and dark: pictures by `product.mjs` in the folder of `--pictures`, and its buttons, `More like it`, own page and tools that stay on top while the icons scroll. Done when: each has an assertion on the icon that is asked for and the pictures are looked at. Cheaper substitute: the one picture at 1280.
- [x] Repair in `tools/common/drift.py` what Impossible Sounds and Impossible Cursors found (helio 1798176011206526-0dfbd2, 1798177394538198-baa2bb): a repair takes no file whose content git here cannot bring back, looked at again right before each write, a row of the kind `made` that is not repaired leaves its files as they were (also when the second look gets no answer; a copy that is broken off keeps the files it has whole, and the next run brings the rest), and `links()` tells the silent addresses beside the ones that are gone. Done when: `tools/common/test_common.py` fails without each. Cheaper substitute: a warning.
- [x] Repair in `tools/common/browser/check.mjs` and `check.test.mjs` what they found (1798174732049440-4ad4f6, 1798177394538198-baa2bb): a context that cannot be closed keeps its place and its trace, `ENGINES` names the browsers of both, and a browser that does not start leaves no server open. Done when: `tools/common/browser/all.sh --test` proves the three in three browsers. Cheaper substitute: none.
- [x] Prove the kit with `python3 tests/sisters.py --run`. Done when: `--check` ends with 0 for the final kit. Cheaper substitute: the tests of this repository alone.
- [x] Commit: `site: the panel, copying and the downloads hold`

**Test checkpoint:** `tools/common/browser/all.sh build/site --pictures build/pictures` on a fresh build with four pictures of the panel, `tools/common/browser/all.sh --test`, `python3 -m unittest tests.test_site` and `python3 tests/sisters.py --check` exit 0, and each scenario fails when its code in `site/` is taken out.

> **Verified:** 2026-12-25 | §13 | b16ba45cb5bd5a2cd148d2c684758a32a5a7a093
> **Review:** `docs/reviews/d01-t01-s13.json`

## 14. Large copies that go on where they stopped

> **Started:** 2026-12-27T03:33Z

The completion review of §1 (2026-12-25, gaps 5 and 6) held `tools/common/drift.py` against rsync: a repair that breaks off fetches all again, and says nothing while it works. The lists of the family are a few megabytes, so this costs seconds today.

**Phase:** 3
**Needs:** none
**Surface:** no
**Threat model:** Linux (WSL and GitHub's runner), Python 3.13 or newer. One run writes at a time; a run killed at any point leaves the old files whole. What an earlier run kept is checked like an answer from outside before it is used.

**Build order:**

1. Keep what was fetched and checked. Done when: a second run asks only for the rest.
2. Say what is being done. Done when: a line comes within a second.

- [x] Offer the kit of §2 and §13 once, when both are stamped, with one `helio ask` to each of the four sister projects. Done when: `python3 tests/sisters.py --offered` ends with 0. Cheaper substitute: a request for each repair.
- [x] Keep each fetched file under its Git digest in `build/drift/` in `copy()` of `tools/common/drift.py`, check it again before it is used, and take the folder away when the row is done. Done when: a test breaks off the third of five downloads, the next run asks only for the last three, and a kept file that was changed is fetched again. Cheaper substitute: writing half of a list.
- [x] Say on the error stream of `tools/common/drift.py` which row is looked at, and how many of its files have come. Done when: a test with slow answers reads the name of the row before the first answer and a count while files come. Cheaper substitute: a dot for each file.
- [x] Commit: `Site kit: a large copy goes on where it stopped`

**Test checkpoint:** `python3 -m unittest tests.test_site` exits 0 and the new tests fail with the old `copy()`.

> **Verified:** 2026-12-27 | §14 | 74dc2e03e81e601523e257f4e087f775446e91b5
> **Review:** `docs/reviews/d01-t01-s14.json`

## 15. Icons that people still mix up when they are small

> **Started:** 2026-12-27T08:57Z

**Corrected 2026-12-27:** re-planned with `todo-graph.py replan`; the build first began at 2026-12-27T07:13Z; its review chain is kept as `docs/reviews/01-icons/D01-T01-s15-chain1.md`. The item for the icon file asked for a picture without letters, and no such picture passes its own test: after the twelve of §7 came tiles in four and in nine, a heart on a grid, an image with handles and a group of signs, and nine tiles, the best to look at, were named in none of 16 pictures at 16 and 20 px. The item now asks for the ending ICO on a band, as the PDF file has had it since 1.0.0, and the test stays as strict as it was.

The completion review of §7 (2026-12-26, gaps 5 and 6) held the file icons against Material Icon Theme 5.41.0. An outside reader named 14 of 17 shared kinds of ours at 16 and at 20 px, and 11 of 17 of theirs. The icon file is the one that is still read as something else: twelve drawings of it were shown in fifteen pictures, and only one picture got the right answer, as the second guess. The others were a cartridge, a disk image, a program or a QR code. CSV and JSON wear the same page, so a folder of data shows them alike.

After a run that broke off, the command that broke off is run again, and then `python3 tools/check.py` says that the set is whole: the check names what is stale and does not write it.

**Phase:** 3
**Needs:** none
**Surface:** yes
**Fidelity:** `design/SPEC.md`
**Job:** A person sees at a glance, also at 16 pixels and in a theme with few colours, what kind of file or tool an icon stands for.
**Treatment:** the same list of icons; in a theme with few colours it opens on the black or the white ground for high contrast.
**Chrome:** the row of grounds above the list in `site/index.html` and the script `site/icons.js`.
**Threat model:** Linux with Python 3.13, Pillow and `rsvg-convert` for the drawings, and Chromium, Firefox and Safari in the versions of the browser check for the website. Drawings are read from this repository only and pass the SVG profile before they are rendered. One run writes at a time. A run that is killed, or finds the disk full or a file it cannot replace, leaves each file whole, old or new, but the set may be mixed: `python3 tools/check.py` then names what is stale, and the same command run again repairs it. The address of the website is written by anyone: a ground, a size, a category or an icon in it that does not exist is passed over, and nothing of it is shown as markup.

**Build order:**

1. Draw the icon file for 16, 20 and 24 again. Done when: an outside reader names it.
2. Give CSV a page of its own beside the plain data file. Done when: both are told apart at 16 px.
3. Draw the 17 for high contrast again. Done when: an outside reader names them.
4. Start on the ground that the system asks for. Done when: the pictures are those of that ground.
5. Compare the finished drawings with those of others, commit, and tell Impossible OS which commit. Done when: the counts stand in the record and Impossible OS has answered.

- [x] Draw `icons/src/file_icon.svg`, its 24, its 20 and its 16 with another picture of an icon: three small icons over the ending ICO on a band, in the form of the PDF file. Done when: an outside reader who sees it numbered among other kinds of file names an icon file, a collection of icons or a library of icons with the first or second guess in at least half of the pictures of two orders on each of the two grounds, at 16, at 20 and at 24 px, all made after the last change to the drawing. Cheaper substitute: one picture.
- [x] Draw `file_csv` in `icons/src/` with its 24, its 20 and its 16, and in `icons/contrast/drawings/` with its 16. Take `.csv` from the words of `file_data`, give `file_csv` the words `csv` and `tsv`, say in `design/asked.json` why it stays until Impossible OS asks for it, record the icon in `docs/icons.md`, `catalogue.json`, `icons/status.json`, `icons/polish/` and `docs/quality/later.md`, promote it, and build the PNG files, the ICO, the pack, the gallery, `README.md` and the website. Done when: `python3 tools/check.py` and `python3 tools/icon_quality.py later --check --release` exit 0, `python3 tools/asked.py` finds no fault with it, `python3 tools/icon_engine.py score file_csv` gives a distance above the limit to every icon, and each download of the website holds its files. Cheaper substitute: the table of the spreadsheet in another colour.
- [x] Let the search find it. Done when: the browser check finds `file_csv` first by `csv`, `.csv`, `report.csv`, `tsv`, `.tsv` and `report.tsv`, and `file_data` by `.json`. Cheaper substitute: the title alone.
- [x] Hold CSV, JSON, the spreadsheet and the icon file together against those of Material Icon Theme 5.41.0 at true 16 and 20 px. Done when: the record has the counts of both, and an outside reader names ours more often with the first guess, each kind counted for itself, and in high contrast CSV, JSON and the spreadsheet are each named in at least half of the pictures on each ground at 16 and at 24 px. Cheaper substitute: our own four alone.
- [x] Draw the 17 icons for high contrast again that `docs/reviews/01-icons/D01-T01-s6.md` lists under "Blind reading", without `start`, which is the sign of Impossible OS, in `icons/contrast/drawings/`. No sign is the logo of someone else, and an icon shows the same thing at 16 and at 24. Done when: an outside reader names each with the first or second guess in at least half of the pictures of two orders on each of the two grounds, at 16 and at 24 px, each picture made after the last change to the drawing. Cheaper substitute: the table as it is.
- [x] Compare the finished drawings with Windows 11 at true 16 and 24 px, in two orders on two grounds: the 21 of §8 in colour, and the 17 in high contrast, where Windows shows its colour icons. The record names each one for which the files of Windows have no counterpart, and no file of Windows comes into the repository. Done when: ours together are named more often with the first guess and more often within two, counted for colour and for high contrast apart, and each single one that is behind within two was drawn again. Cheaper substitute: our own icons alone.
- [x] Start the website on the ground for high contrast when the visitor's system has a theme with few colours: black for a dark theme, white for a light one. What the address names comes before that, also `page`; a name that does not exist counts as none; a choice of the visitor comes before both and is written into the address, which always names the ground in such a theme. Done when: the browser check with `forcedColors` finds, in both themes, the ground, the file that is shown and that it is decoded, at the first look at the size the page starts with, after a change of the size and after going back to the ordinary page, an address made in one theme opens the same in the other, with the ground it names, its search, category, size and icon, and an ordinary dark theme starts on the page. Cheaper substitute: the choice by hand, as today.
- [ ] Once the drawings are committed, put them on the page that shows the operator the progress, and ask Impossible OS with `helio ask impossible/main` to take that commit, which has `file_csv` and that `.csv` and `.tsv` belong to it. Done when: the page shows them on both grounds, and Impossible OS answered with a commit, or with a section of its plan that names the key and a test. Cheaper substitute: waiting until it notices.
- [x] Commit: `icons: the icon file is named when it is small, and CSV has its own page`

**Test checkpoint:** `python3 -m pytest tests/test_consistency.py` exits 0 with `file_csv` among the families, and its test that puts `file_data.16.svg` in the place of `file_csv.16.svg` ends with a fault that has both names and the size, and without that change finds none. `python3 -m unittest tests.test_site` and the browser check exit 0, and the record holds the readings.

## 16. A look before, and a way back without the download, in the Windows pack

Two ideas of the outside reviewer for doing better than other icon packs (`docs/reviews/01-icons/D01-T01-s10.md`, gaps 8 and 9). The pack works without them: `-List` says in words what would change, and whoever deleted the download can take the same one again. The operator says whether they are wanted.

**Phase:** 3
**Needs:** operator
**Surface:** no
**Threat model:** Windows 11 with Windows PowerShell 5.1 and without administrator rights. What the person has now is remembered and can come back. No picture of Windows comes into this repository or the pack.

**Build order:**

1. Show the icons of now beside those that come. Done when: the operator has seen it on Windows.
2. Keep the way back beside the icons. Done when: it works after the download is deleted.

- [ ] Let `install/windows.ps1 -List` open one page with each place, its icon of now, read on that PC, and the one that comes. Done when: each place of the list is on it and the keyboard reaches all. Cheaper substitute: the list in words.
- [ ] Copy `install/windows.ps1` and `install/Remove.cmd` beside the icons. Done when: `tests/packs_windows.ps1` deletes the pack, removes from there, and nothing of it is left. Cheaper substitute: a second download.
- [ ] Commit: `install: a look before, and a way back without the download`

**Test checkpoint:** `powershell -NoProfile -ExecutionPolicy Bypass -File tests/packs_windows.ps1` exits 0 and fails when the copy beside the icons is missing.

## Verification

- Every icon of `catalogue.json` can be found, seen and taken on the live website in every size.
- The live website equals a build of `main`, file by file (`python3 tools/drift.py --built build/site --live-only`).
- `python3 scripts/todo-graph.py validate` and `python3 scripts/todo-graph.py plan --check` pass.
