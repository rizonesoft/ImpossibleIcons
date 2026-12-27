# Contributing

## Is an icon wrong or missing?

Open an issue with its name, or with what you need and where you would use it. A picture or a recording of the fault helps more than a long description.

## Do you want to improve something?

Open an issue first when the change is large. Then send a pull request:

- Keep one subject in one pull request, and say what a visitor or user notices.
- Send your own work only. Nothing may be traced, sampled or copied from another set, also not from one that allows it.
- Add a test that fails without your change.
- Files that a tool makes are made by that tool, never by hand.

## How do I run it?

```
git config core.hooksPath .githooks
python3 -m pip install -r requirements.txt pytest pillow numpy markdown-it-py
python3 -m pytest -q tests
python3 tools/website.py --out build/site
python3 -m http.server --directory build/site
```

By contributing you agree that your work is under the [MIT licence](LICENSE), and to the [code of conduct](CODE_OF_CONDUCT.md).

## Who asks for which icon?

`python3 tools/asked.py` reads what Impossible OS and the programs of the family ask for and names each icon that is not here, with the place that asks. It runs every six hours, and what it finds becomes an issue. Answer a missing icon by drawing it, or by its owner in `design/asked.json` when another repository keeps it. `python3 tools/asked.py --unused` lists the icons that nobody asks for and why each stays; a new icon that nobody asks for yet needs its reason in the same file.

## How do I make a release?

A release is a version with its archives (everything, the drawings, the ICO files, the set for high contrast, and a pack for Windows, the Mac and Linux) and their checksums. An icon that is new, redrawn or taken away gets one.

1. Raise `version` in [`family.json`](family.json), and write what changed at the top of [`CHANGELOG.md`](CHANGELOG.md).
2. Look at it: `python3 tools/release.py --check` and `python3 tools/release.py --out build/release`.
3. Commit and push. When `release.yml`, `tools/release.py` or `tools/common/release.py` changed since the last release, rehearse first: `gh workflow run release.yml --ref main` does everything but the publication.
4. Tag the commit and push the tag:

```
git tag v1.0.0
git push --atomic origin main v1.0.0
```

GitHub then checks the tag, tests its commit, opens the archives on Linux, a Mac and Windows, puts them into a draft, reads every file back and only then makes the release public. The website and the README name it soon after.

5. When it is public, tell Impossible OS: `python3 tools/release.py v1.0.0 "<what changed, in one line>"`. It refuses a version that is not public, and ends with `Announced`. When its answer is lost, run it again: a message that arrived is not sent twice.

**What do I do when it fails?** Look at [the releases](https://github.com/rizonesoft/ImpossibleIcons/releases) first.

- The version is not there: nothing is public. After a fault of the network, start the failed run again: it takes its own draft away and begins anew. After a fault in the files, repair it, raise the version and tag that.
- The run names a draft of a person: whoever made it takes it away, then start the run again.
- The version is there: it became public, and only the last answer was lost. Start the run again: it reads the release back, changes nothing and says whether it is what was built.

Never move a tag, and never change a release that is public. Only the run itself takes a version back into a draft: when the tag moved while it was published, or a file is still not what was tested half a minute later. When the last look finds a difference, raise the version and release that.
