# D01 T01 §15: icons that people still mix up when they are small

## Plan self-check:

1. An outside reader sees the icon file without a name among fifteen other kinds, in two pictures of two orders at 16 and at 20 px. One right answer in one picture was what the old drawing had.
2. `tools/check.py` names the icon and the rule, and `tools/score.py` says which icon is too close. Each file is written whole.
3. The section follows §7 and §8 with the same records, the search words and the message to Impossible OS.
4. The tools of §6, §7 and §8 are used again: `tools/snap.py`, `tools/promote.py`, `tools/score.py`, `tools/contrast.py` and `tools/icon_quality.py`.
5. 169 icons before this section, 170 after it. The limits of `contract/limits.json` hold them.
6. No name and no file that exists changes. `.csv` moves from `file_data` to `file_csv`, and Impossible OS is asked to follow.
7. A key without a drawing, and a drawing without its 16, are refused by tests that exist.
8. `tools/render.py` and `tools/contrast.py` hold one lock.
9. Linux with one version of the renderer, as before.
10. Files are read through the readers of `tools/reconcile.py`, which refuse a link.
11. Yes for each item.
12. The website starts on a ground for high contrast only when the system has a theme with few colours, and the visitor's own choice wins.
13. The line names the system, the one writer and where the drawings come from.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-27T07:17:05Z
- Candidate: 4a2b09613a3b187641868d28bb60cbaf5e27748c
- Effort: medium
- Lenses: plan
- Lines: 26
- Digest: 8610828b8f222e7f

1. **P1.** CSV lacks required drawings and deliverables. Lines 501, 504 and 511 must add the 20 px drawing, both high-contrast drawings, promotion, regenerated PNGs, ICO, pack, gallery, README and website, with verification of downloadable files. Path: A visitor downloads CSV or switches to high contrast. Evidence: traced `design/SPEC.md:11-14,26`, `docs/icons.md:69-75`, `tests/test_consistency.py:55-65` and the established build sequence at `todo/01-icons/TODO-01-icons.md:275-277`. The proposed drawing list cannot satisfy its own checkpoint.

2. **P1.** The proposed distance check silently does nothing. Line 504 must run `python3 tools/icon_engine.py score file_csv` and verify the distance result. Path: The builder runs the specified command against a CSV drawing indistinguishable from another file type. Evidence: traced `tools/score.py:305-322`, which defines `run()` without invoking it, and `tools/icon_engine.py:374-376`, which actually invokes it.

3. **P1.** The existing browser check requires the wrong CSV result. Line 504 must change the existing expectation and test `csv`, `.csv` and `report.csv` against `file_csv`, retaining JSON against `file_data`. Path: A visitor searches by an extension without its dot, or by a filename. Evidence: traced `tools/browser/product.mjs:11-14`, `catalogue.json:566` and `site/icons.js:17-20`. The current browser check explicitly requires `csv` to return `file_data`, and dotted queries follow a different ranking path.

4. **P1.** High-contrast startup can select the right control while displaying ordinary artwork. Lines 495-507 must acknowledge the website surface and require verification of the rendered ground, actual image source and pixels, including initial default size, subsequent size changes and ordinary-mode restoration. Path: A visitor using forced colours opens the default gallery. Evidence: traced `site/icons.js:29-38,134-135`. Initial image replacement currently depends on a nondefault size or an explicit URL selection. Checking the selected ground alone can pass with incorrect artwork.

5. **P2.** Explicit ground choices cannot reliably survive sharing or reopening. Line 507 must define precedence for automatic selection, explicit `page`, other manual choices and invalid URL values, then test reopening shared addresses under the opposite system theme while preserving search, category, size and panel. Path: A forced-colours visitor deliberately returns to the ordinary page ground and shares the view. Evidence: traced `site/icons.js:54-61,130-135` and `design/SPEC.md:17`. The serializer currently removes `on` for `page`, making that choice indistinguishable from automatic startup.

6. **P2.** The threat model promises stronger crash recovery than the writers provide and omits the browser surface. Line 496 must cover interrupted multi-file publication, disk-full and failed replacements, recovery by rerunning and checking the complete output, plus supported browser behaviour and externally supplied view parameters. Path: A pack rebuild stops after replacing some files, or a visitor opens a shared URL. Evidence: traced `tools/pack.py:133-141,164-172`, `tools/contrast.py:154-169` and `site/icons.js:130-135`. Individual replacements do not preserve the entire previous generation.

7. **P2.** Recognition can pass without fixing the reported confusion. Lines 500-506 must require blind identification of CSV alongside JSON and spreadsheets, identification of the redesigned icon file at 24 px, and successful retesting of final redraws on both grounds. Remove the alternatives that accept another drawing or a written explanation as success. Path: A user encounters the same ambiguous icon after three unsuccessful redraws or on the untested ground. Evidence: traced `design/SPEC.md:26`, `docs/icons.md:37-41,101` and `docs/reviews/01-icons/D01-T01-s6.md:79-103`. The current acceptance rules expressly allow unresolved failures.

8. **P2.** The comparison inventory and order are wrong. Lines 505-506 must specify the 17 eligible high-contrast icons after excluding `start`, define the comparison sizes for all 21 devices and folders, identify unmatched Windows equivalents, and compare the finished drawings after the redraws. Path: The reviewer prepares the reference sheets and computes recognition rates. Evidence: traced `docs/reviews/01-icons/D01-T01-s6.md:81-103` and `todo/01-icons/TODO-01-icons.md:310-312`. The cited table contains 18 entries including `start`, and does not give sizes for all 21 colour icons.

9. **P2.** The checkpoint can pass without exercising the new family’s distinguishing feature. Line 511 must add CSV to the explicit family inventory and a regression that substitutes the data drawing into CSV, runs the real check and asserts rejection for that specific mismatch. Include the browser and recognition checks in the checkpoint. Path: An artist accidentally reuses the JSON drawing while all expected files remain present. Evidence: traced `tests/test_consistency.py:44-65`. The existing substitution test covers shortcut and spreadsheet only, and the family inventory checks filenames and sizes.

10. **P2.** The adoption request precedes the commit it needs. Lines 508-509 must commit first, give Impossible OS the exact revision and key, require a named owner for CSV mapping and its verification, and publish the finished artwork to the required progress page. Path: Impossible OS attempts to adopt the new icon before the revision exists. Evidence: traced `AGENTS.md:12,19` and `todo/01-icons/TODO-01-icons.md:315-316`. A reply naming an unrelated or unspecified plan section would currently satisfy the condition.

11. **P3.** The competitive benchmark misses the primary file-icon improvement. Lines 491 and 503-505 should repeat the blind comparison against **Material Icon Theme**, the strongest directly evidenced alternative for this job, with CSV, JSON, spreadsheet and ICO together at true 16 and 20 px. Require better first-guess recognition without sacrificing the existing shared-kind results. The Windows comparison covers a different inventory.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention

## Answers to the plan review

All eleven are taken into §15 of `todo/01-icons/TODO-01-icons.md`.

1. The 20, both drawings for high contrast and everything that is built from the drawings are named, and the downloads are read.
2. The distance is measured with `python3 tools/icon_engine.py score file_csv`.
3. The search for `csv`, `.csv` and `report.csv` is a point of its own, and `.json` stays with the data file.
4. The section has a surface. The check reads the file that is shown and that it is decoded, at the size the page starts with, after a change and back on the ordinary page.
5. The order is written down: the visitor's choice, then the address, then the system. In a theme with few colours the address always names the ground, also `page`. An address made in one theme is opened in the other.
6. The threat model says what a broken run leaves and how it is repaired, and what an address may hold.
7. An icon counts as named in at least half of the pictures of two orders on two grounds. A written reason no longer counts.
8. 17 icons, their sizes, the ones without a counterpart in Windows, and the comparison after the last drawing.
9. The test of the families gains `file_csv`, and the test that puts one drawing in the place of another gains CSV and JSON.
10. Impossible OS is asked after the commit of the drawings and names a test. The line `Commit:` stays the last one, because the format of the plan wants it there; the commit it means comes before the message.
11. CSV, JSON, the spreadsheet and the icon file are held together against Material Icon Theme.
