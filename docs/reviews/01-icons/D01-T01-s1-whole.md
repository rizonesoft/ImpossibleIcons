# The first version read as a whole (D01 T01 §1)

An outside reviewer (GPT-6.3 Astra, medium, read only, 2026-12-25) read the website, the README and the drift check with the promises of `README.md`, `design/SPEC.md` and `AGENTS.md`, and not a diff. What it read is commit 7b36708 with the site kit of this section laid over it; the repairs are in ac6d959. Every finding was checked here before it was taken.

1. True, P1: `site/icons.js` and `tools/common/site/frame.js` both named a function `show`, so the menu and the choice of light or dark were dead on the home page. The browser check named it as well. It came in with this section and was never published. The frame keeps its names to itself now; `check.test.mjs` puts it beside a script that uses the same names.
2. True, P1: a build removed a folder `.site.building` beside its place whoever had made it. Each build makes a new folder of its own; `test_a_build_leaves_what_stands_beside_it`.
3. True, P1: a folder that cannot be read did not count, so a website with one was still taken for ours. `test_a_folder_that_cannot_be_read_is_not_taken_for_ours`.
4. True, P1: a list of GitHub whose kind and mode contradict each other could delete a good copy. `test_a_list_that_contradicts_itself_deletes_nothing`.
5. Not taken, P2: a copy that breaks off between two files leaves some old and some new. The promise is that each file is whole and that the next look completes the set, and a test proves both. A repair is committed only after its tests.
6. True, P2: a copy was written behind a folder that is a link. `test_nothing_is_written_behind_a_link`.
7. True, P2: the issue could close after a repair whose website nobody had read back. `test_an_issue_stays_while_nobody_can_say`.
8. True, P2: the README said that a check every six hours finds a copy elsewhere that differs. Each repository checks its own copies, so the README no longer says it.
9. Not a fault, P2: the rule that a change of the kit passes the website tests of the others is for the one who changes it. The run of this section is recorded below.
10. True, P2: the README and `docs/use.md` sent people to SVG files whose colours are names of the palette, which no browser shows. Both now name the website for the SVG and `icons/color/` for the PNG.
11. True, P2: the slider had eight of the nine sizes. One list in `tools/website.py` now makes the files, the slider, the true sizes and the count.
12. True, P3: the table of all icons in the README had rows of up to 6,560 characters. It is a paragraph for each category now.

The new tests of 2, 3, 4, 6 and 7 fail with the code as it was before the repair and pass with it.

## Each promise of family.json broken on purpose

`tools/drift.py` in a scratch clone, 2026-12-25. Before: all rows in step. Planted: a changed wallpaper, a deleted icon file, a file too many, an old number in the README, an old page, a changed colour, another text for the box on GitHub, a member taken out and an address that is not there. Each was named. `--repair` put back the wallpaper, the icon file, the member and the README and took the file too many away (since the request of Cursors below, one that git does not know stays and is named). The second look had these in step and left the colour, the box and the address to a person.

## The pictures of all pages

`check.mjs build/site --every --pictures build/pictures` on the build of ac6d959, Chromium, 2026-12-25: 136 pages at 390 and 1280 pixels, light and dark, no fault in 544 looks. The pictures were looked at: the front page, the guides, the missing page and the icon pages. No visible fault; the picture of the open panel at 390 pixels belongs to §13.

## What Impossible Cursors asked for (e38e7b)

Its outside review named eight faults of the kit as it was at 5b13f03. Points 1, 3, 4, 5, 6 and 7 are repaired in ac6d959. Two were new:

- Point 2, true: a repair deleted a file in a copied folder that nobody had committed yet. Only a file that git has is taken away now; `test_a_new_file_that_git_does_not_know_is_kept`.
- Point 8, true: the check had no screen to touch and none with two pixels to one. The look at 390 pixels is one now; `check.test.mjs`, "the small screen is one to touch".
- Point 9 (6b3113), true: the server of the check answered a folder without its last stroke with the missing page, and GitHub Pages leads on to the folder. `serve.mjs` does so too; `check.test.mjs`, "a folder leads on".

## The kit in the other repositories

The kit of ac15655 was copied into a scratch clone of `main` of each; `diff -r` found it equal. The whole module `python3 -m unittest tests.test_site` ran in each, and each was asked through Heliograph to copy exactly this commit, after it was on `main`.

| Repository | Commit | Result | Request to copy ac15655 |
| --- | --- | --- | --- |
| Impossible Cursors | ab54389 | 57 passed | 1798176656154813-a963f5 |
| Impossible Sounds | 1942935 | 46 passed | 1798176656045251-536953 |
| Impossible Wallpapers | 42ffd77 | 46 passed | 1798176656110149-8969cd |
| Impossible Screensavers | 638e000 | 59 passed, `Engine` with them | 1798176656224804-338d1f |

These requests replace the ones for 2f8b515. One test of Cursors failed before with the kit of 2f8b515, at their 89be292, also with the kit they had there. They repaired it in between.

Impossible Sounds measured that whole JSON of GitHub which is no answer said "changed" (405e4b): true for the box, repaired in 76a49cb. A list of the family or of values that is whole JSON and lacks something was committed like that, so a person looks at once; only its words were wrong and are right now.

## The workflows on GitHub

| Run | Commit | What happened |
| --- | --- | --- |
| [51717158759](https://github.com/rizonesoft/ImpossibleIcons/actions/runs/51717158759) | 2eee1b2 | `pages.yml` by hand while the tests ran: `which` failed, the rest was skipped |
| [51717379818](https://github.com/rizonesoft/ImpossibleIcons/actions/runs/51717379818) | b3cb3aa | Planted drift: a part of the tests failed, `land` and `site` skipped, issue 2 opened |
| [51718139344](https://github.com/rizonesoft/ImpossibleIcons/actions/runs/51718139344) | 2f8b515 | The same drift: every job passed, the repair is fa6a8ff, issue 2 closed |

The test that failed in the second run asks for `jq`, which the container did not have: 2f8b515 adds it. So a red test held the repair and the website back for real, not only in a test.

`identity/png/icon-20.png` had the SHA-256 aff9aec28ea7eb29... before b3cb3aa and has it again in fa6a8ff. `proven` read the website of that commit back.

The second look, [51721651690](https://github.com/rizonesoft/ImpossibleIcons/actions/runs/51721651690) at fa6a8ff, found all in step: `look` and `issue` passed, the other jobs had nothing to do. `tools/common/browser/all.sh --test` ran here at fa6a8ff in Chromium, Firefox and WebKit: 12 passed.

## The tests of the completion review's gaps

With the code of 2322649 the three tests named under that review were run against the new `test_common.py`: each failed. With bb6f038 each passes.
