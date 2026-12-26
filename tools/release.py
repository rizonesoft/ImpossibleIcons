"""A release of the icons, made and published as tools/common/release.py says (--check, --out, --publish, --newest),
and announced to Impossible OS: python3 tools/release.py <tag> <what changed>"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

import website
from common import drift, release
from common.shell import ROOT
from pack_inputs import UNSHIPPED, shipped

ORIGIN = re.compile(r'(?:https://github[.]com/|git@github[.]com:|ssh://git@github[.]com/)'
                    r'rizonesoft/impossibleicons(?:[.]git)?', re.IGNORECASE)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, env={**os.environ, 'GIT_NO_REPLACE_OBJECTS': '1'})


def contents():
    """The files and folders that a release holds. The list lives where the hook can read it without Pillow."""
    return shipped()


def archives(root, version):
    """{name: ZIP} of a release: what the website of the same commit offers, with the version in the name."""
    made = website.archives(root, website.drawn(root, website.rows(root)))
    return {f'impossible-icons-{kind and kind + "-"}{version}.zip': content for kind, content in made.items()}


def verify_archive(commit, required=None):
    from pack import pack, read     # this needs Pillow; what release.yml and drift.yml ask for does not
    commit = git('rev-parse', '--verify', f'{commit}^{{commit}}').decode().strip()
    with tempfile.TemporaryDirectory() as directory:
        archive = Path(directory) / 'release.tar'
        git('archive', '--format=tar', f'--output={archive}', commit, *contents(), f':(exclude){UNSHIPPED}')
        with tarfile.open(archive) as files:
            if any(not (entry.isfile() or entry.isdir()) for entry in files):
                raise ValueError('release assets must be regular files')
            files.extractall(directory, filter='data')
        root = Path(directory)
        pack(root)
        if required:
            assets = read(root / 'pack/manifest.json')['assets']
            if not any((a['kind'], a['name']) == required for a in assets):
                raise ValueError(f'missing requested {required[0]} {required[1]} in {commit}')


def verify_asset(kind, name, revision):
    if revision != 'HEAD' and not re.fullmatch('[0-9a-f]{40}', revision):
        raise ValueError('expected HEAD or full commit SHA')
    head = git('rev-parse', '--verify', 'HEAD^{commit}').decode().strip()
    commit = head if revision == 'HEAD' else revision
    git('merge-base', '--is-ancestor', commit, head)
    verify_archive(commit, (kind, name))
    print(f'Archive verified for {kind} {name} at {commit}')


def public(tag):
    """A version is announced when everybody can take it: GitHub shows no draft here. An older tag, which begins with a word, has no release."""
    if not re.match(r'v?\d', tag):
        return
    if not release.VERSION.fullmatch(tag.removeprefix('v')):
        raise ValueError(f'{tag} is no version such as v1.0.0')
    try:
        there = json.loads(drift.get(f'https://api.github.com/repos/rizonesoft/ImpossibleIcons/releases/tags/{tag}') or b'{}')
    except (drift.Unreachable, ValueError) as error:
        raise ValueError(f'nobody can say now whether {tag} is public: {error}') from None
    if not isinstance(there, dict) or there.get('tag_name') != tag or there.get('draft') is not False or there.get('prerelease') is not False:
        raise ValueError(f'{tag} is no public release')


def announce(tag, changes):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', tag) or not changes.strip() or len(changes.splitlines()) != 1:
        raise ValueError('expected a release tag and one line describing the changes')
    url = git('remote', 'get-url', 'origin').decode().strip()
    if not ORIGIN.fullmatch(url):
        raise ValueError('origin must point to github.com/rizonesoft/ImpossibleIcons')
    subject = f'Icons release {tag}: {changes}'
    if len(subject.encode()) > 120:
        subject = subject.encode()[:117].decode('utf8', 'ignore') + '...'
    ref = 'refs/tags/' + tag
    commit = git('rev-parse', '--verify', ref + '^{commit}').decode().strip()
    body = f'{tag} {commit}\n{changes}\n'
    if len(body.encode()) > 16384:
        raise ValueError('release description exceeds Heliograph body limit')
    git('fetch', '--no-tags', 'origin', 'refs/heads/main')
    main = git('rev-parse', 'FETCH_HEAD').decode().strip()
    git('merge-base', '--is-ancestor', commit, main)
    verify_archive(commit)
    refs = {key: value for value, key in (line.split() for line in
            git('ls-remote', 'origin', ref, ref + '^{}', 'refs/heads/main').decode().splitlines())}
    if refs.get('refs/heads/main') != main or refs.get(ref + '^{}', refs.get(ref)) != commit:
        raise ValueError('remote main changed or remote tag missing or different')
    public(tag)
    subprocess.run(['helio', '--as', 'impossible/icons', 'tell', 'impossible/main',
                    subject, '--key', 'icons-release-' + hashlib.sha256(tag.encode()).hexdigest()],
                   input=body, text=True, check=True, cwd=ROOT)
    print(f'Announced {tag} {commit}')


if __name__ == '__main__':
    if sys.argv[1:] and sys.argv[1].partition('=')[0] in ('--check', '--out', '--publish', '--newest'):
        sys.exit(release.main(archives))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tag', nargs='?')
    parser.add_argument('changes', nargs='?')
    parser.add_argument('--verify-asset', nargs=3, metavar=('KIND', 'NAME', 'REVISION'),
                        help='check a committed archive without announcing it')
    args = parser.parse_args()
    try:
        if args.verify_asset and args.tag is None:
            verify_asset(*args.verify_asset)
        elif not args.verify_asset and args.changes is not None:
            announce(args.tag, args.changes)
        else:
            parser.error('provide tag and changes or --verify-asset KIND NAME REVISION')
    except (ValueError, OSError, KeyError, TypeError, tarfile.TarError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'release: {error}\n')
