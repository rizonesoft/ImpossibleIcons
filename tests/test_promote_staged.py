"""The table of drafts through the staged check, version after version. It takes long, so it has a file of its own."""

from gitfixtures import REPO, git
from test_hooks import make_repo
from test_polish import GUIDE
from test_promote import PACK, STATUS, add_row, unpack
from test_validate import CHECK, command


def test_staged_tables(tmp_path):
    root = make_repo(tmp_path, REPO)
    guide = root / GUIDE
    clean = guide.read_bytes()
    add_row(root, 'computer', 'computer')
    bad = guide.read_bytes()
    git(root, 'add', GUIDE)
    guide.write_bytes(clean)
    command(root, CHECK, '--staged', error='non-draft: computer')
    guide.write_bytes(bad)
    command(root, CHECK, error='non-draft: computer')
    guide.write_bytes(clean + b'\n')
    git(root, 'add', GUIDE)
    assert 'Icons pack verified' in command(root, CHECK, '--staged')
    unpack(root, 'folder_closed', 'folder_closed')
    command(root, 'tools/gallery.py')
    git(root, 'add', STATUS, PACK, GUIDE, 'gallery')
    git(root, 'commit', '-m', 'Valid draft')
    valid = guide.read_bytes()
    guide.write_bytes(clean)
    git(root, 'add', GUIDE)
    guide.write_bytes(valid)
    command(root, CHECK, '--staged', error='missing draft row: folder_closed')
    guide.write_bytes(clean)
    command(root, CHECK, error='missing draft row: folder_closed')
    guide.write_bytes(valid + b'\n')
    git(root, 'add', GUIDE)
    assert 'Icons pack verified' in command(root, CHECK, '--staged')
