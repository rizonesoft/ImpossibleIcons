# D01 T01 §1: outside review of the first version

## Plan self-check:

1. Each item names a test that breaks the thing on purpose (a write that raises, a killed build, a wrong answer, a planted fault in a page), so a stub fails it.
2. Failed writes leave the old file and remove the part; a killed build is cleared away by the next one; a refused repair or website ends with exit 1 or 2 and the text of the fault.
3. No contradiction found. The part of the kit that others copy keeps its function names, so their `tools/website.py`, `tools/readme.py` and `tools/drift.py` go on.
4. Asked live on 2026-12-25: `git/trees/main?recursive=1` answers with the id of the commit and `truncated`; the outputs of a called workflow come through `workflow_call.outputs`; `renameat2` is in glibc since 2.28.
5. Every path exists at the candidate but `repairs.py`, `all.sh`, `check.test.mjs`, which the items create.
6. `family.json`, `site.json` and the report keep their form; an old built website has the same `site.json`, so the next build replaces it. A sister repository whose `pages.yml` says nothing of `proven` keeps its issue open until the next look, six hours later.
7. Malformed JSON, missing keys, wrong types, duplicate and crossed marks, empty answers and paths that lead away are each refused by name.
8. One run writes at a time (threat model); the workflow has a concurrency group. The build works in one hidden folder beside its place.
9. Linux only, as the threat model says. A file system without `RENAME_EXCHANGE` refuses the build and leaves the old website.
10. A link in the owner's list is not taken; a part file that is a link is removed and never opened; the folder replaced must be this repository's own built website.
11. Yes for each item.
12. Yes: 1, 2 and 7 name them; the next run is the retry and is tested.
13. Yes: the four parts stand in the section's line.

## Plan review: astra (`gpt-6.3-astra` via `codex`)

- Writer: claude
- Writer model: claude-opus-5-6
- Run: 2026-12-25T02:07:07Z
- Candidate: 2a045f907575f676249d34ce118a1cf30b7648a8
- Effort: medium
- Lenses: plan
- Lines: 32
- Digest: d6e4516d3abba14a

1. **P1.** The threat model omits ordinary disk failures. §1 lines 59, 67-68 must cover disk exhaustion, permission failures, failed replacements, unsupported directory exchange and interrupted cleanup. Require preservation of the previous output, an actionable refusal and a successful retry. Path: A developer rebuilds the website on a full WSL filesystem. Evidence: traced `tools/common/shell.py:187-205`, where staging, replacement and cleanup are separate operations. Killing a process alone does not exercise failed filesystem operations.

2. **P1.** Directory ownership checks can destroy modified files. §1 line 68 requires refusal of unlisted files but permits replacement of a listed file whose contents have changed. Require verification of the existing manifest's repository, paths, file types and recorded digests before replacement, with refusal tests for modified files and links. Path: A developer edits a generated page while diagnosing a rendering problem and rebuilds into the same directory. Evidence: traced `tools/common/shell.py:167,187-205`, where the manifest records digests and the old directory is ultimately deleted.

3. **P1.** A failed test can still reach publication. §1 line 79 must cover manual publication as well as automatic and reusable workflow entry points. Require successful tests for the exact published commit and prove deployment is skipped on failure. Path: A maintainer manually dispatches Pages after a failed push. Evidence: traced `.github/workflows/pages.yml:3-15,26-47,71-83`, where manual dispatch explicitly bypasses the upstream test result.

4. **P1.** The repair test does not prove the privileged workflow enforces its restrictions. §1 line 72 must exercise the actual staged patch against the original commit's validator and row definitions before committing or pushing. Include a patch that changes its own permitted paths, a mixed valid and invalid patch, and a valid repair. Path: A copied program produces a repair containing unintended changes. Evidence: traced `.github/workflows/drift.yml:42-49,77-91`, where the writable job applies and pushes the supplied patch. The reference implementation is `../Wallpapers/tools/repairs.py:14-38`. A standalone validator test can pass while the workflow never invokes it.

5. **P1.** Publication success can be mistaken for verified publication. §1 line 71 must require explicit evidence that the affected commit was deployed and read back. Test a superseded commit, skipped deployment, missing report, failed read-back and successful read-back through the workflow-to-issue boundary. Path: Another push advances main while drift repair runs. Evidence: traced `.github/workflows/pages.yml:41-47,85-98` and `tools/common/issue.py:17-29`. A superseded publication can skip its jobs, while issue settlement currently treats only failure and cancellation as failures.

6. **P2.** Four consecutive unreachable checks have no persistence contract. §1 line 71 must define where per-source history survives independent runs, how it is read back, when successful checks reset it, and how missing observations and subsequent recovery affect the issue. Test four separate invocations, an interrupted sequence and recovery. Path: A family repository remains unavailable across scheduled six-hour runs. Evidence: traced `.github/workflows/drift.yml:7-10,132-152` and `tools/common/issue.py:32-45`. Each invocation currently receives only its own reports and the open issue's number and title.

7. **P2.** The browser checkpoint cannot establish the promised cross-engine behaviour. §1 lines 73 and 82 require Chromium to prove WebKit container execution and per-engine traces. Require actual Chromium, Firefox and containerised WebKit runs, injected failures in each, readable trace artifacts, bounded page concurrency and cleanup after failure. Path: CI encounters a WebKit-only rendering failure. Evidence: traced `tools/common/browser/check.mjs:25-50` and `.github/workflows/pages.yml:63-66`. The proposed Chromium test cannot establish what happens in either other engine.

8. **P2.** The phone menu test omits focus restoration. §1 line 74 must open the menu, move focus inside it, press Escape and assert that the menu is hidden, `aria-expanded` is false and focus returns to its button. Also verify reopening and that Escape leaves unrelated controls alone when the menu is closed. Path: A keyboard user navigates the narrow-screen menu. Evidence: traced `tools/common/site/frame.js:2-5`. The proposed closure assertion passes with focus stranded inside hidden navigation.

9. **P2.** The icon panel has no loading or failure recovery requirement. §1 lines 76-77 must cover delayed, failed and malformed detail responses, cancellation and retry, with an accessible status and a working route to the standalone icon page. Path: A visitor selects an icon during a network interruption. Evidence: traced `site/icons.js:50-64`, where ordinary navigation is prevented before an unchecked fetch and DOM lookup. Successful screenshots cannot expose this failure.

10. **P2.** The website review leaves required interactions and persisted settings unproved. §1 lines 77 and 82 must exercise `/`, both arrow directions, category results and counts, every size, complete URL restoration, theme persistence after reload, unavailable storage, and access to icon pages and downloads without JavaScript. Path: A visitor shares a filtered view, returns in dark mode or browses with scripts disabled. Evidence: traced `design/SPEC.md:9-21`, `tools/browser/product.mjs:17-44`, `site/icons.js:33-47,70-75` and `tools/common/site/page.html:23`. The existing browser assertions sample slider endpoints, omit several restored values and never disable scripts.

11. **P2.** The drift exercise omits four actual row types. §1 line 78 must deliberately break the colours, GitHub metadata, family membership and external-link promises, assert their specific dispositions, verify permitted repairs on disk and rerun to demonstrate convergence. Path: Brand changes a palette role or a family member changes its address. Evidence: traced `family.json:182-240` and `tools/common/drift.py:205-222`. The four listed exercises cover copies, generated README and live pages only.

12. **P2.** The consumer proof can pass against the old kit. §1 line 75 must install the exact candidate kit into each scratch clone, verify its contents against that candidate and run the consumer website tests after installation. Record the consumer and kit commits with the results. Path: A consumer checkout still contains its previously imported kit. Evidence: traced `AGENTS.md:15` and `tests/test_site.py:7-14`. The test imports the local copy, so an unchanged clone can pass without exercising the proposed repairs.

13. **P2.** The review and workflow evidence can pass without proving the repairs. §1 lines 63-65, 76, 79 and 82 must bind review records and workflow runs to the candidate, reconcile every finding with its disposition, and require observed deployment refusal, actual repaired content and a clean second comparison. Path: A reviewer records findings or links a completed workflow whose relevant jobs were skipped. Evidence: traced `scripts/review-dispatch.py:12-15` and `.github/workflows/drift.yml:67-69,94-104,121-130`. A successful review invocation can contain findings, and a run link alone proves no particular job executed.

14. **P3.** Browser failure diagnosis falls short of Playwright Test. §1 line 73 should make each retained trace directly accessible from the failed CI run and identify the engine, page, viewport, theme and failed assertion in its summary. [Playwright Trace Viewer](https://playwright.dev/docs/trace-viewer) is the strongest alternative for this job. Providing the exact failing view and reproduction command alongside its trace would reduce recovery steps.

LENS plan: findings  
HIGHEST: P1  
PLAN: gaps  
OVERALL: needs-attention

- Planned: gaps 1 to 14 in the commit that follows this review (the section's items and its threat model).
