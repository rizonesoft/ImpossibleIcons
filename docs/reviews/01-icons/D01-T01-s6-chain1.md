# D01 T01 §6: icons for high contrast

## Plan self-check:

1. The contrast is measured in the rendered pixels at each size, and an outside reader names the icons without a name beside them. A calculated ratio of the palette alone would miss a soft edge.
2. `tools/contrast.py --check` names the key, the size and the rule. Each file is written whole.
3. The section comes after the drawings of §7 and §8, so their icons get a contrast version in the same pass.
4. The colours are written by one tool from three words, so a change of a colour is one line and not 254 files.
5. 127 icons, 254 drawings, and for each ground two drawings and four pictures: 1,524 small files. Their bytes are weighed by `tools/limits.py` like the others.
6. No name and no file that exists changes. The files are new and stand in folders of their own, and `catalogue.json` stays as it is.
7. A key without a drawing, a drawing without a key, a wrong word for a colour, an opacity, a gradient, a grey edge and a file that is not what the drawings make are refused, each with a test.
8. `tools/contrast.py` takes the lock of `tools/render.py`.
9. Linux with one version of the renderer, as before.
10. The drawings pass the SVG profile before they are rendered, and are read through the readers of `tools/reconcile.py`, which refuse a link.
11. Yes for each item.
12. An icon that the reader does not recognise is drawn again. When Impossible OS wants other colours, the two values in the tool change and the files are made again.
13. The line names the system, the one writer and where the drawings come from.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-26T20:50:38Z
- Candidate: 0b33f006e070527a6b02f10ffd82501eecf56bc3
- Effort: medium
- Lenses: plan
- Lines: 30
- Digest: 3fc59f44841d0939

1. **P1.** The threat model promises crash recovery without specifying how to achieve it. Path: A regeneration is killed or runs out of disk space after replacing some black variants but before replacing their white counterparts. Evidence: traced `todo/01-icons/TODO-01-icons.md:238,242,246-247`. Require staged generation, validation before publication, recovery from interrupted publication, actionable write errors and fault-injection tests proving the previous complete set survives.

2. **P1.** The contrast check can accept an illegible drawing. Path: A designer uses cyan on white ink or places a distinguishing black mark directly on dark blue. Both foreground colours independently pass against the prescribed ground while the distinguishing detail disappears. Evidence: traced `todo/01-icons/TODO-01-icons.md:233,245-247` and `docs/icons.md:33,77`. Define essential adjacent colour pairs, rendered coverage, compositing and antialiasing rules. Test disappearing internal details, empty drawings and insufficient coverage on both grounds at every required size.

3. **P1.** The operating system can receive a pack with no usable high-contrast mapping. Path: Impossible OS imports the generated manifest to resolve an icon and its variants. Evidence: traced `tools/pack.py:88-129` and `todo/01-icons/TODO-01-icons.md:246,251`. Specify the variant names, sizes, paths, integrity records and consumer lookup contract. Verify the built pack resolves every eligible key on both grounds. A reply containing a plan section proves no file can actually be loaded. Name the receiving implementation section and its end-to-end acceptance test.

4. **P1.** Ground selection can leave the wrong artwork on screen. Path: A visitor selects high contrast, changes size, changes browser zoom, moves between screens or reloads a shared address. Evidence: traced `site/icons.js:26-41,62,128-129` and `todo/01-icons/TODO-01-icons.md:248-249`. Ground currently changes the grid background while resizing selects colour PNGs. Require a shared selection rule for initial rendering and every transition, including switching back to ordinary grounds. Assert decoded artwork, correct ground, URL read-back and the documented programme exception.

5. **P1.** The scaling test accepts the wrong SVG. Path: A visitor views a 16-pixel icon at a scale requiring vector fallback and receives its 24-pixel drawing, a colour drawing or the wrong contrast variant. Evidence: traced `todo/01-icons/TODO-01-icons.md:233,249`, `tools/website.py:53-54` and `tools/pack_inputs.py:6`. Define which source drawing serves each logical size, including 20 pixels and sizes exceeding the largest PNG. Verify the exact selected asset, successful decoding and rendered dimensions across both contrast grounds and the ordinary views. Checking for any SVG is insufficient.

6. **P2.** The panel and download workflow can still deliver the colour original. Path: A visitor opens a high-contrast result, navigates with the arrow keys, copies its SVG or downloads it from its standalone page. Evidence: traced `tools/website.py:59-71`, `site/icons.js:79-95`, `design/SPEC.md:12-13,18,21` and `todo/01-icons/TODO-01-icons.md:248`. Specify the panel previews, pixel views, clearly labelled variant downloads, copy target, programme exception and script-free links. Test keyboard navigation, failure and retry, copied contents and downloaded bytes.

7. **P2.** Bulk downloads have no contrast coverage requirement. Path: A visitor takes the complete archive or drawings-only archive expecting the high-contrast set. Evidence: traced `tools/website.py:84-99,105-110`, `design/SPEC.md:14` and `todo/01-icons/TODO-01-icons.md:248`. Require both generated variants in the applicable archives and verify extracted names, counts and contents against the checked assets.

8. **P2.** The recognition and distinctness checks allow confusing icons to ship. Path: A user encounters two nearly identical icons from different categories, or an unrecognisable icon among the 106 outside the §8 review. Evidence: traced `todo/01-icons/TODO-01-icons.md:247,250`, `docs/icons.md:78` and `design/SPEC.md:26`. Apply the existing quantified distance rule across categories on both grounds. Require recognition evidence for every contrast design and a successful repeat after redrawing. The current wording permits an unsuccessful redraw to finish the task.

9. **P2.** The generated palette can drift from the governing theme. Path: Impossible OS publishes or updates its high-contrast tokens. Evidence: traced `docs/icons.md:33,74` and `todo/01-icons/TODO-01-icons.md:233,247`. Specify how the generator consumes the authoritative palette, when the fallback colours apply, and how invalid or insufficiently contrasting token changes are refused. Test regeneration and stale-output detection after a token change.

10. **P2.** The checkpoint cannot establish website completion. Path: The generator passes while the site still serves ordinary artwork or its contrast downloads return errors. Evidence: traced `todo/01-icons/TODO-01-icons.md:248-249,254,445`. Require a fresh website build and executable browser and site tests, including both grounds, keyboard operation, narrow and wide layouts, script-free access and deliberately broken asset selection. Include the staged verification path and prove missing generated variants are refused.

11. **P3.** The dependency declaration contradicts the intended build order. Lines 42-44 and 246 say different things about §7 and §8. The candidate already contains 169 catalogue entries, including 42 programmes and 127 eligible icons. Reconcile the dependency declaration with that actual inventory and derive coverage from catalogue categories so later additions cannot silently escape.

12. **P3.** The section declares no user surface despite adding website controls. Lines 237 and 248-249 should identify the website surface and require accessible ground names, visible keyboard focus, selected-state feedback and usable controls under forced colours.

13. **P3.** The strongest alternative is Microsoft Fluent UI System Icons. To beat it within this surface, lines 248-249 should provide an immediate, accurately rendered black-and-white comparison at the selected size and one-action access to the corresponding SVG or PNG, with the selected view preserved in a shareable address.

LENS plan: findings
HIGHEST: P1
PLAN: gaps
OVERALL: needs-attention

## Answers to the plan review

1. The threat model stays as it was reviewed, and "How it is made" says what a killed run leaves: whole files, a check that names the old ones, and a next run that finishes. That is the way of the other generated files here, and a test stops a run halfway.
2. The third item measures the pixels: the covered share, the soft edge, and that ink and accent never stand side by side, which would be 1.3:1 on black.
3. `icons/contrast/index.json` is the contract: key, ground, size, path and checksum. A test resolves every key through it alone, and the answer of Impossible OS has to name the test that loads an icon.
4. One function chooses the file, and the check goes through each change that may call it.
5. The sixth item names the drawing for each size, and "How it is made" does for the contrast set.
6. The page of an icon and the panel show and hand out the contrast files, with a script and without.
7. The set goes into the archive of everything and into one of its own.
8. The distance is measured across all keys, and the reader sees all of them, not only the 21 of §8.
9. The values on black are read from `BRAND_CONTRAST`, which `tools/palette.py lint` holds against Impossible OS. A changed value makes the files old, and the check says so.
10. The browser check and the tests of the archives are named with each item.
11. The order holds as it is written in the plan: §7 and §8 are drawn, and the coverage is read from `catalogue.json`, so a later key without a drawing is refused.
12. The section names the website as its surface. The grounds are the radio buttons that are there, with their names, and the check goes through them with the keyboard.
13. The address keeps the ground and the size, so a shared link shows the same view.

## Blind reading

An outside reader (`gpt-6.3-astra` via `codex`) saw every icon numbered, without a name, at 16 and at 24 pixels, on black and on white, at its true size and enlarged beside it, and gave two guesses for each. All 127 were read twice, first as drawn from the shapes of the colour icons and again after the signs had been drawn by hand; what was missed was drawn again and read in four smaller rounds. An icon counts as named at a size when one of its two versions, which have the same drawing, is named with the first or second guess in the last picture that shows it.

- Named at both sizes: 109 of 127, and of the 21 icons of §8 all but phone storage at 16 pixels.
- Not named at one or both sizes: 18, with the last guesses below. They go to §15, which draws the small ones again in colour too.

| Icon | Size | The last guesses, on black and on white |
| --- | --- | --- |
| `computer_management` | 16 | display settings, system settings; desktop preferences |
| `device_phone_storage` | 16 | backup drive, removable storage; phone backup |
| `dll_default` | 16 | settings file, configuration file; document search |
| `drive_removable` | 16 | battery, power supply; video camera, projector |
| `drive_system` | 16 | taskbar, start menu; applications menu |
| `event_viewer` | 16 | warning report, checklist; list document |
| `file_3d` | 16 | scales, legal document; gift file, software package |
| `file_icon` | 16, 24 | archive, program file; deleted items, picture |
| `file_package` | 16, 24 | archive file, compressed file; spinning top, joystick |
| `file_presentation` | 16 | picture, screenshot |
| `file_subtitle` | 16, 24 | archive file; form, web page |
| `obbrowse` | 16 | network folder, linked folder |
| `optimize_drives` | 16, 24 | command prompt, terminal |
| `registry_editor` | 16, 24 | installer package, extensions; software package, components |
| `services` | 16 | advanced settings, system tools; system settings, processes |
| `settings_apps` | 24 | system settings, control panel |
| `settings_devices` | 16, 24 | desktop computer, workstation |
| `start` | 16, 24 | game controller, directional pad; fan, clock |

The projects, the archives and the phone storage were drawn again on 27 December, with the colour icons, and read among ten others: "briefcase folder, work folder", "ZIP folder, compressed folder" and, at 24 pixels, "phone storage".

The Start button is the sign of Impossible OS, which nobody outside it can name. `command`, `narrator` and `settings` count as named by "terminal", "text to speech" and "settings, configuration".

## The answer of Impossible OS

Asked on 27 December 2026 with helio 1798331033225065-357572, with the index, the rule for the sizes, the colours and the names. Answered the same day with helio 1798332034936150-d36087: section 13 of `todo/08-graphics-ui/TODO-01-graphics-asset-foundation.md` pins release 1.2.0 or later and puts the 127 icons into a pack of their own. Its test turns high contrast on and reads the folder for a black ground on a black window, the one for a white ground on a white window, and the colour icon again when it is off.

## Seen after the first push

- Tests were green on GitHub at b94f698. Site was red there in WebKit alone: at a width of 390 the second row of grounds lay under the edge of the screen. Safari's engine leaves a ground that an arrow key chooses where it is, so the page brings it into sight since 6614b4b, and the check asks for that after each key.

## Round 1: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-27T01:24:48Z
- Candidate: 194e13b1d3bf945e6a6094dea1e7ebd8f816ee6b
- Effort: medium
- Lenses: adversarial, integration, source-defect, consistency, quality, optimization
- Lines: 64
- Digest: 11e23ec07b592efc

## Adversarial: needs-attention

1. **P2.** Regeneration deletes unrelated files. `tools/contrast.py:156-157` unlinks everything returned by `strays()`, including files the generator never created or recorded.

   Path: An artist saves a working drawing or backup inside `icons/contrast/black/` and runs the generator.

   Evidence: traced. `tools/contrast.py:170-174` recursively collects every non-directory outside the expected filename set. Reproduce with `black/16/backup.svg` and run `python3 tools/contrast.py`. The backup is deleted without checking ownership.

2. **P2.** A converter timeout escapes the command's error handling. `tools/contrast.py:237` omits `subprocess.TimeoutExpired`.

   Path: A regeneration runs under heavy system load and conversion exceeds 30 seconds.

   Evidence: traced. `tools/contrast.py:148` calls `tools/render.py:99-100`, which delegates to `tools/supervised.py:39-40`. The timeout propagates through the executor at `tools/contrast.py:155` and produces a traceback without identifying the affected icon and size.

## Integration: needs-attention

3. **P1.** Forced colours can erase the contrast that the previews promise. `site/icons.css:17` specifies black and white backgrounds without preserving them under forced-colour rendering.

   Path: A visitor using a white Windows high-contrast theme selects the black preview, or a visitor using a black theme selects white.

   Evidence: traced. `tools/website.py:71` and `site/icons.js:49` assign the preview grounds. The browser can replace those CSS backgrounds with its system canvas colour while retaining the transparent images' original pixels. Reproduce by emulating `forced-colors: active` with a light colour scheme and inspecting the black preview. White ink loses its intended black background.

4. **P3.** The archive helper silently loses executable permissions with iterator input. `tools/common/shell.py:70` consumes `runs` before membership is tested at line 76.

   Evidence: ran `archive({'a': b'a'}, iter(['a']))` and inspected the resulting ZIP entry. Its mode was `0o644`, although `a` was explicitly designated executable.

## Source-defect: needs-attention

5. **P2.** Initial rendering scales images at screen densities outside the hardcoded buckets. `tools/website.py:61` contradicts `design/SPEC.md:11`, which requires a real file at the displayed size.

   Path: A visitor opens the website at 175% scaling, with the default 64-pixel grid.

   Evidence: ran `website.picture("settings", 64)` and `website.address("settings", 64 * 1.75)`. The first selects `/png/128/settings.png` for a 112-pixel display. The second selects `/svg/settings.svg`. Changing the ground or moving the slider therefore changes the rendering rule for the same physical size.

## Consistency: needs-attention

6. **P3.** The high-contrast drawing guide and consumer guide disagree about intermediate sizes. `docs/icons.md:74` assigns the small drawing to 16, 20 and 32 pixels and every other size to the large drawing. `docs/use.md:76` and `site/icons.js:31` use the small drawing throughout the range up to 20 pixels. Reproduce with an 18-pixel target. The two guides prescribe different drawings.

## Quality: needs-attention

7. **P2.** The no-script browser check never exercises a contrast icon. `tools/browser/panel.mjs:194-197` selects `mail`, which belongs to `programs`.

   Path: A regression removes the contrast downloads from standalone icon pages while leaving the scripted panel functional.

   Evidence: ran `python3 -c "import json; print(json.load(open('catalogue.json'))['icons']['mail']['category'])"` and obtained `programs`. The expected contrast download set for `mail` is empty. Removing every standalone contrast download would leave this check satisfied.

8. **P2.** The copy-button check accepts missing buttons and incorrect source assignments. `tools/browser/panel.mjs:305-307` iterates whichever buttons exist and obtains its expected content from each button's own `data-copy` value.

   Path: A template change removes a contrast copy button or assigns the ordinary SVG to the small-drawing button.

   Evidence: traced. Remove both `copy()` calls at `tools/website.py:73`. The browser loop executes zero times without reporting a failure. Assigning the same valid SVG to both buttons also satisfies its self-derived expectation.

## Optimization: advisory

9. **P3.** Ordinary ground changes repeat image selection across the entire catalogue. `site/icons.js:70` calls `size()` on every ground change, and `site/icons.js:38-40` traverses all cells and assigns their image sources again. Switching between page, light, dark and Silk requires no image change once the physical size is unchanged. This adds avoidable DOM work, although no measured performance threshold violation was established.

LENS adversarial: findings
LENS integration: findings
LENS source-defect: findings
LENS consistency: findings
LENS quality: findings
LENS optimization: findings
HIGHEST: P1
OVERALL: needs-attention

## Answers to the round

- Implemented: gap 1, `make` removes only a file that its own index names with the same SHA-256, and any other file is named by `--check`, in cdb116e at tools/contrast.py:160; `python3 -m pytest -q tests/test_contrast.py` -> passed
- Implemented: gap 2, a converter that takes too long ends the command with the icon, the size and the ground, in cdb116e at tools/contrast.py:151; `python3 -m pytest -q tests/test_contrast.py` -> passed
- Implemented: gap 3, every ground that shows an icon keeps its colour in a theme with few colours, in cdb116e at site/icons.css:17; the browser check reads the grounds of the grid and the panel in such a theme, light and dark -> passed
- Implemented: gap 4, `archive` reads the names of the programs once, in cdb116e at tools/common/shell.py:70; the kit test gives it an iterator -> passed
- Implemented: gap 5, a page as it is sent names a PNG for the zooms where one has just the pixels and the drawing for every other, in cdb116e at tools/website.py:58; the browser check looks at the own page of an icon at 110 and 175 percent -> passed
- Implemented: gap 6, both guides give the drawing for 16 to every size up to 20 pixels, in cdb116e at docs/icons.md:75; read beside docs/use.md and `address` -> passed
- Implemented: gap 7, the check without scripts opens an icon that has files for high contrast and asks for its 30 files, in cdb116e at tools/browser/panel.mjs:198; Chromium and Firefox -> passed
- Implemented: gap 8, the check asks for the four copy buttons of the panel by their own list before it presses them, in cdb116e at tools/browser/panel.mjs:318; Chromium and Firefox -> passed
- Implemented: gap 9, another ordinary ground changes no picture, in cdb116e at site/icons.js:41; the browser check changes the grounds at six zooms -> passed

The browser check of this repair found one more: a picture of the bar was wider on a phone, because each source counted as an item of the row. `source` shows nothing since the same commit.

## Completion review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-27T02:32:56Z
- Candidate: a0b110a6be7c7b95a259efcb81ca10cfc6087ade
- Effort: low
- Lenses: plan-delivery, record, excellence
- Lines: 54
- Digest: d6be145422a6fa42

## Part 1. Completeness

The feature is **incomplete**. The generated set passes its contrast check, but the website has a file-selection discrepancy and the acceptance record is incomplete.

1. `present` Drawing rules and consumer guidance. `docs/icons.md:67-79`, `docs/use.md:69-100`.
2. `present` Both drawings, both grounds, all four PNG sizes and indexed hashes. `tests/test_contrast.py:56-68`. I ran `python3 tools/contrast.py --check` and it reported 127 icons clear on both grounds.
3. `present` Pixel measurements, separation, similarity and theme validation. `tools/contrast.py:101-128,184-231`, `tests/test_contrast.py:71-98,136-143`.
4. `present` Missing files, interrupted generation, recovery and converter failure. `tests/test_contrast.py:100-161`.
5. `present` Ground controls, keyboard navigation, shared addresses, program fallback and ordinary-ground restoration. `site/index.html:8`, `site/icons.js:26-48`, `tools/browser/panel.mjs:285-307`.
6. `missing-in-scope` Exact physical-pixel file selection across static and interactive views. `tools/website.py:58-68` omits valid screen ratios.
7. `present` Individual previews, downloads, SVG copying and panel navigation. `tools/website.py:72-80`, `tools/browser/panel.mjs:308-322`.
8. `present` Script-free downloads and both archives. `tools/browser/panel.mjs:198-202`, `tests/test_release.py:51-52`.
9. `missing-in-scope` Complete verification of both grounds through every required navigation transition. `tools/browser/panel.mjs:296-307` exercises live zoom only on white and restoration only from black.
10. `present` Blind reading and owned exceptions. `docs/reviews/01-icons/D01-T01-s6.md:77-106` records 108 successful readings and 19 exceptions. `todo/01-icons/TODO-01-icons.md:495` assigns the redraw work to §15, with an explicit exception for Start.
11. `present` Impossible OS adoption answer and planned loading test. `docs/reviews/01-icons/D01-T01-s6.md:108-110`.
12. `missing-in-scope` Evidence that the final website candidate passed the required browser checkpoint, including WebKit. `docs/reviews/01-icons/D01-T01-s6.md:112-114,192-202` records an earlier WebKit failure and subsequent Chromium and Firefox results.
13. `missing-in-scope` Earned implementation checklist updates. All eight substantive items remain unchecked at `todo/01-icons/TODO-01-icons.md:250-257`. The commit checkbox and implementation-order row are excluded as instructed.

## Part 2. Excellence

COMPETITOR: Microsoft Windows 11 24H2 Contrast Themes

Windows provides system-wide contrast themes, selectable colours and persistent application of the chosen theme. [Microsoft's contrast-theme guidance](https://support.microsoft.com/en-us/accessibility/windows/magnifier/appendix-d-set-up-your-device-for-screen-comfort) describes its preview and customisation controls.

1. **P3.** Automatic contrast selection is absent. `out-of-scope` A visitor already using a contrast theme must explicitly select a ground. Target zero additional selections when the browser exposes a compatible preference, while preserving explicit shared addresses and manual overrides.
2. **P3.** Recognition remains weak for 19 icons. `out-of-scope` The recorded guesses include removable storage mistaken for a battery and Registry Editor mistaken for an installer. Target recognition within two guesses at both sizes, measured against equivalent Windows icons under identical blind conditions. §15 owns the redraws.
3. **P3.** Individual download and copy controls depend on their surrounding group for ground identification. `in-scope` `tools/website.py:75-79` repeats names such as “Copy the SVG” for both grounds. Target an independently distinguishable accessible name for every contrast download and copy action, including in a screen reader's controls list.

Comparative rendering speed, large-set performance, crash recovery and actual screen-reader behaviour could not be established from the candidate. The competitor also lacks a directly equivalent public archive workflow, so a download click-count advantage cannot be established.

## Gap list

1. **P2.** Static pages omit exact PNG matches at valid display ratios. `missing-in-scope`  
   Class: incomplete-screen-ratios  
   Path: A visitor views the 20-pixel ordinary icon at 120% scaling, requiring 24 physical pixels.  
   Evidence: ran `python3 -c "import sys;sys.path.insert(0,'tools');import website as w;print(w.address('settings',24));print(w.picture('settings',20))"`. The selector returned `/png/24/settings.png`, while the generated picture omitted that PNG and selected `/svg/settings.24.svg` at 1.2 dppx. Derive exact ratios from available sizes and verify equivalent static and interactive selection.
2. **P2.** Required ground-transition coverage is incomplete. `missing-in-scope`  
   Class: contrast-transition-coverage  
   Path: A visitor changes zoom while viewing black or returns from white to an ordinary ground.  
   Evidence: traced `tools/browser/panel.mjs:296-307`. Live zoom is asserted only for white, and restoration only from black. Exercise both transitions on both grounds at both viewport widths.
3. **P2.** Final browser acceptance lacks recorded WebKit success. `missing-in-scope`  
   Class: browser-acceptance-evidence  
   Path: A Safari visitor uses the narrow ground controls that previously failed the website check.  
   Evidence: traced `docs/reviews/01-icons/D01-T01-s6.md:112-114,192-202`. The record identifies the earlier WebKit failure but supplies no corresponding successful final WebKit result. Record the complete browser checkpoint against the delivered implementation.
4. **P3.** Substantive implementation checkboxes remain unearned in the record. `missing-in-scope` `todo/01-icons/TODO-01-icons.md:250-257`. Tick demonstrated items and retain unresolved items until verified.
5. **P3.** Existing contrast preferences require manual ground selection. `out-of-scope` Website accessibility owns automatic selection with zero additional actions.
6. **P3.** Nineteen icons remain unrecognised at one or both sizes. `out-of-scope` §15 owns the documented redraws. Target two-guess recognition and a matched Windows comparison.
7. **P3.** Repeated download and copy names omit ground context. `in-scope` `tools/website.py:75-79`. Give each action a distinguishable accessible name.

LENS plan-delivery: findings  
LENS record: findings  
LENS excellence: findings  
HIGHEST: P2  
COMPLETION: gaps

## Answers to the completion review

- Implemented: gap 1, a page as it is sent names a PNG for every zoom that gives just the pixels of one of the thirteen, and the script takes the same with the same margin, in 9cf8971 at tools/website.py:67; the browser check reads 20 pixels at 120 percent, where the PNG of 24 fits -> passed
- Implemented: gap 2, both grounds go through another zoom, back to the first and to an ordinary ground, narrow and wide, in 9cf8971 at tools/browser/panel.mjs:307; Chromium and Firefox -> passed
- Implemented: gap 3, WebKit answered on GitHub beside Chromium and Firefox, in 9cf8971 at tools/browser/panel.mjs:286; the Site runs 52037994854 at 6614b4b, 52047228513 at 681b7a5 and 52050860930 at 13375de, all engines -> passed
- Implemented: gap 4, the items are ticked as they were shown to hold, in 96b109d at todo/01-icons/TODO-01-icons.md:227; read one by one beside this record -> passed
- Filed: D01 T01 §15 (gap 5, the ground for a visitor whose system has a theme with few colours) because it changes what a shared address says
- Filed: D01 T01 §15 (gap 6, the 18 icons that are missed at one or both sizes) because that section draws the small icons again
- Implemented: gap 7, each download and each copy for high contrast says its ground in its name, in 9cf8971 at tools/website.py:72; the browser check asks for sixteen different names -> passed

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-27T03:42:14Z
- Candidate: 6dca95be47a0f1f064a7dbb6fc54cc5798116954
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 28
- Digest: debd288644f48fd1

1. **open, P2.** Static and interactive file selection still disagree at fractional display ratios. (recurring: completion, reconciliation 1)  
Class: incomplete-screen-ratios  
Path: A visitor uses fractional display scaling and views a 48-pixel icon on its individual page and in the interactive grid.  
Evidence: ran `python3 -c "import sys;sys.path.insert(0,'tools');import website as w;print(w.address('settings',48*1.00103));print(w.picture('settings',48).split('/png/48')[0][-95:])"`. The selector returned the 48-pixel PNG, while the static media query ends at 1.0010 dppx. `tools/website.py:67` rounds the boundaries independently of `site/icons.js:29`. Both selectors also accept non-exact matches contrary to `design/SPEC.md:11`. The repair recorded at `docs/reviews/01-icons/D01-T01-s6.md:275` covers 120% but leaves the general discrepancy.

2. **closed.** Both contrast grounds now exercise zoom changes, zoom restoration and ordinary-ground restoration at both widths. `tools/browser/panel.mjs:287` and `tools/browser/panel.mjs:300` through `tools/browser/panel.mjs:308` implement the coverage recorded at `docs/reviews/01-icons/D01-T01-s6.md:276`.  
Class: contrast-transition-coverage

3. **closed.** The supplied successful three-engine Site run at `13375de` covers the delivered website implementation. Subsequent changes are confined to documentation. The resolving commit and successful checkpoints are recorded at `docs/reviews/01-icons/D01-T01-s6.md:277`.  
Class: browser-acceptance-evidence

4. **open, P3.** The implementation checklist is ticked, but the exact-file-selection item at `todo/01-icons/TODO-01-icons.md:255` remains unearned because gap 1 persists. The implementation record is at `docs/reviews/01-icons/D01-T01-s6.md:278`.

5. **closed.** Automatic contrast selection is filed at `docs/reviews/01-icons/D01-T01-s6.md:279`. D01 T01 §15 resolves successfully and owns system preference detection and explicit address preservation at `todo/01-icons/TODO-01-icons.md:498`.

6. **open, P3.** The recognition filing at `docs/reviews/01-icons/D01-T01-s6.md:280` covers the remaining redraws, but the matched Windows comparison is narrower than the original finding at `docs/reviews/01-icons/D01-T01-s6.md:243`. `todo/01-icons/TODO-01-icons.md:496` compares only the 21 icons of §8 at 16 pixels. The remaining contrast exceptions at `docs/reviews/01-icons/D01-T01-s6.md:86` through `docs/reviews/01-icons/D01-T01-s6.md:103` include other icons and 24-pixel failures.

7. **closed.** Ground-specific accessible names are implemented at `tools/website.py:76` and `tools/website.py:77`, with the sixteen-name regression check at `tools/browser/panel.mjs:322` and the implementation record at `docs/reviews/01-icons/D01-T01-s6.md:281`.

The §6 contract is unchanged after normalizing checkbox marks. No additional independent regression was established.

LENS adversarial: findings  
LENS integration: findings  
LENS plan-delivery: findings  
LENS record: findings  
HIGHEST: P2  
RECURRING: 2  
RECONCILIATION: gaps

## Redesign: incomplete-screen-ratios

- Mechanism: the page as it is sent and the slider each worked out for themselves which file fits a screen, one with limits that were rounded and one with a distance in pixels, so beside every limit they could part. Now `fits()` in `tools/website.py` writes the rules once, as media queries. The pictures of each page are made from them, the list carries the same ones, and `site/icons.js` asks the browser which of them holds. There is no second calculation left.
- Regression: the browser check opens screens with 1.00103 and 0.99897 pixels for one, where the limits are, and compares the list with the page of the icon at three sizes, in colour and in high contrast. With the pages of 13375de it finds four faults in Chromium.

A picture that differs from its place by less than a twentieth of a pixel is not scaled: a browser puts both edges on whole pixels, so 64.002 pixels are 64. That is why a zoom of 106.67 percent gets the PNG with 64 for an icon of 60.

## Answers to the first reconciliation

- Implemented: gap 1, one list of rules serves the page and the slider, in b3418a9 at tools/website.py:62; ten comparisons at 1.00103 and 0.99897 pixels for one in Chromium, four of them wrong before and none now -> passed
- Implemented: gap 4, the item about the exact file holds with that, in b3418a9 at site/icons.js:27; the same comparisons -> passed
- Filed: D01 T01 §15 (gap 6, the comparison with Windows 11, which now names the 18 icons for high contrast at 16 and 24 pixels too) because that section reads the small icons again

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-27T05:48:03Z
- Candidate: 1f3db2accf75fc4a6e582b98bc8248cd54a91df6
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 28
- Digest: 94b1b2d9942a4909

1. **open, P2.** Fractional screen ratios still select non-exact PNGs. (recurring: completion, reconciliation 1, reconciliation 2)  
Class: incomplete-screen-ratios  
Path: A visitor uses fractional display scaling at 1.00103 dppx, a ratio exercised by the repair itself.  
Evidence: ran `python3 -c "import sys;sys.path.insert(0,'tools');import website as w;print(w.fits(24,'black')[1],24*1.00103)"`. The generated rule selects the 24-pixel PNG from 0.9979 through 1.0021 dppx, including 24.02472 physical pixels. `tools/website.py:59` and `tools/website.py:66` retain the tolerance. The shared selector repairs disagreement, but `tools/browser/panel.mjs:256` checks agreement without independently establishing exactness. The implementation at `docs/reviews/01-icons/D01-T01-s6.md:332` leaves the exact-file obligation at `todo/01-icons/TODO-01-icons.md:255` unresolved.

2. **closed.** Both contrast grounds exercise zoom, restoration and ordinary-ground transitions at both viewport widths. `tools/browser/panel.mjs:301` and `tools/browser/panel.mjs:314` through `tools/browser/panel.mjs:322` support the implementation record at `docs/reviews/01-icons/D01-T01-s6.md:276`.  
Class: contrast-transition-coverage

3. **closed.** The supplied successful three-engine Site run at `cac4de8` covers the delivered website code. I verified subsequent changes are confined to documentation and TODO records. The original implementation record is at `docs/reviews/01-icons/D01-T01-s6.md:277`.  
Class: browser-acceptance-evidence

4. **open, P3.** The exact-file checklist item at `todo/01-icons/TODO-01-icons.md:255` remains unearned because gap 1 persists. The implementation record at `docs/reviews/01-icons/D01-T01-s6.md:333` establishes selector agreement only.

5. **closed.** D01 T01 §15 resolves successfully and owns system contrast preferences and explicit address preservation at `todo/01-icons/TODO-01-icons.md:505`. Filing recorded at `docs/reviews/01-icons/D01-T01-s6.md:279`.

6. **closed.** The updated filing at `docs/reviews/01-icons/D01-T01-s6.md:334` resolves to §15. `todo/01-icons/TODO-01-icons.md:503` explicitly includes the 18 remaining contrast icons at their recorded sizes in the Windows comparison, with redraw work at `todo/01-icons/TODO-01-icons.md:504`.

7. **closed.** Ground-specific accessible names are implemented at `tools/website.py:83` and `tools/website.py:84`, with the sixteen-name regression check at `tools/browser/panel.mjs:336` and implementation record at `docs/reviews/01-icons/D01-T01-s6.md:281`.

The §6 contract is unchanged after normalizing checkbox marks. I found no additional independent regression in the reviewed selection and browser changes.

LENS adversarial: findings  
LENS integration: findings  
LENS plan-delivery: findings  
LENS record: findings  
HIGHEST: P2  
RECURRING: 3  
RECONCILIATION: gaps

## Redesign: incomplete-screen-ratios

- Mechanism: a PNG was taken when it was up to a twentieth of a pixel off, because I held that a browser puts such a picture on whole pixels. It rounds each edge by itself, so at some places of a page 24.02 pixels are 25, and the PNG for 24 is stretched there. Now only the rounding of a browser is allowed, a thousandth of a pixel, in `fits()` of `tools/website.py`. Chromium and Firefox tell two ratios apart that differ by a millionth.
- Regression: `test_a_png_is_for_a_screen_with_just_its_pixels` in `tests/test_site.py` asks the rules at nine sizes and ratios. The browser check holds every picture of a page against its own pixels at 1.00103 and 0.99897, not only against the slider.

The sentence above that 64.002 pixels are 64 is wrong for that reason. A zoom of two thirds as browsers have it, 1.0666667, still gives 64 pixels for an icon of 60, and there the PNG is shown.

## Answers to the second reconciliation

- Implemented: gap 1, a PNG is taken only where the screen has just its pixels, in e012c25 at tools/website.py:59; `python3 -m unittest tests.test_site.Site` -> passed
- Implemented: gap 4, the item holds with that, each picture against its own pixels in Chromium and Firefox, in e012c25 at tools/browser/panel.mjs:262; 8 pages in both browsers -> passed

## Reconciliation review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-27T06:37:58Z
- Candidate: ed2eb911afe7b0d37b6bcf9595f0d6d20527bb53
- Effort: low
- Lenses: adversarial, integration, plan-delivery, record
- Lines: 30
- Digest: 66dd7080092a7077

1. **open, P2.** Fractional screen ratios still select non-exact PNGs. (recurring: completion, reconciliation 1, reconciliation 2, reconciliation 3)  
Class: incomplete-screen-ratios  
Path: A visitor uses fractional display scaling of 1.00003 dppx with a 24-pixel icon on black.  
Evidence: ran `python3 -c "import sys;sys.path.insert(0,'tools');import website as w;print(w.fits(24,'black')[1],24*1.00003)"`. The rule accepts 0.9999583 through 1.0000417 dppx, selecting a 24-pixel PNG for 24.00072 physical pixels. `tools/website.py:59` and `tools/website.py:66` reduce the tolerance without eliminating the cause. The browser expectation at `tools/browser/panel.mjs:230` also rounds to hundredths, concealing this discrepancy. The implementation record at `docs/reviews/01-icons/D01-T01-s6.md:385` therefore does not establish the exactness promised at `todo/01-icons/TODO-01-icons.md:255`.

2. **closed.** Both grounds exercise zoom changes, restoration and ordinary-ground transitions at both widths. `tools/browser/panel.mjs:314` through `tools/browser/panel.mjs:322` support the implementation record at `docs/reviews/01-icons/D01-T01-s6.md:276`.  
Class: contrast-transition-coverage

3. **open, P2.** Browser acceptance remains unverified for the revised selector. (recurring: completion, reconciliation 3)  
Class: browser-acceptance-evidence  
Path: The website release uses the revised media queries in WebKit.  
Evidence: traced `tools/website.py:66` and `tools/browser/panel.mjs:262`, both changed since the supplied green `cac4de8` run. The required three-engine checkpoint is at `.github/workflows/pages.yml:77` through `.github/workflows/pages.yml:81`. The GitHub push-run lookup for `e24b8bf` returned Tests and pre-commit commits, with no successful Site result. The earlier acceptance record at `docs/reviews/01-icons/D01-T01-s6.md:277` predates this implementation.

4. **open, P3.** The exact-file checklist item remains unearned at `todo/01-icons/TODO-01-icons.md:255` because gap 1 persists. The implementation record at `docs/reviews/01-icons/D01-T01-s6.md:386` does not establish exact selection across fractional ratios.

5. **closed.** The filing at `docs/reviews/01-icons/D01-T01-s6.md:279` resolves to §15, which owns automatic contrast selection and preservation of explicit choices at `todo/01-icons/TODO-01-icons.md:505`.

6. **closed.** The revised filing at `docs/reviews/01-icons/D01-T01-s6.md:334` resolves to §15. `todo/01-icons/TODO-01-icons.md:503` through `todo/01-icons/TODO-01-icons.md:504` cover the remaining contrast exceptions, matched Windows comparison and redraws.

7. **closed.** Ground-specific download and copy names remain implemented at `tools/website.py:83` and `tools/website.py:84`, with the sixteen-name regression check at `tools/browser/panel.mjs:336` and implementation record at `docs/reviews/01-icons/D01-T01-s6.md:281`.

The section's substantive promises are unchanged. Only checkbox states changed within §6.

LENS adversarial: findings
LENS integration: findings
LENS plan-delivery: findings
LENS record: findings
HIGHEST: P2
RECURRING: 4
RECONCILIATION: gaps

## Redesign: incomplete-screen-ratios

- Mechanism: the three tries before this one each allowed a tolerance, a smaller one each time, and every tolerance lets a ratio through that is not the right one. There is none now. A rule names one ratio, `(resolution:…dppx)`, with the nine digits that tell each number of 32 bits from the next, which is how a browser keeps the ratio of a screen. Every other ratio gets the drawing.
- Regression: `test_a_png_is_for_a_screen_with_just_its_pixels` in `tests/test_site.py` asks every pair of the 13 sizes and the PNG files, on the page and on both grounds for high contrast: the PNG at its own ratio, the drawing at the nearest number on either side and at 1.00003 times the ratio. The browser check does the same with real pages at 1.00103, 0.99897, 1.00003 and the two nearest numbers beside 1, and it no longer rounds what it expects.

Measured before the change was written: Chromium 153 gave 117 right answers of 117 for 39 ratios and their two neighbours, and Firefox 155 gave 33 of 33 for 11 ratios.

## Answers to the third reconciliation

- Implemented: gap 1, a PNG is for one ratio alone and the check asks at the nearest numbers beside it, in 9f9d4ab at tools/website.py:65; `python3 -m unittest tests.test_site` -> passed
- Implemented: gap 3, the changed rules ran in Chromium, Firefox and WebKit on GitHub, in 9f9d4ab at tools/browser/panel.mjs:253; https://github.com/rizonesoft/ImpossibleIcons/actions/runs/52076500124 -> passed
- Implemented: gap 4, the item holds with gap 1, each picture against its own pixels without a rounding, in 9f9d4ab at tools/browser/panel.mjs:262; the same run -> passed
