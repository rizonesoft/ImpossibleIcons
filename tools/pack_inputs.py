"""Pack paths shared by verification and staged change detection, without renderer imports."""

DIRECTORIES = ('icons', 'contract', 'pack', 'design')
FILES = ('CREDITS.md', 'LICENSE', 'palette.json')
INPUTS = DIRECTORIES + FILES
SIZES = (16, 20, 24, 32, 40, 48, 60, 64, 72, 80, 96, 128, 256)  # of the PNG files that are shipped; contract/os.json names those that Impossible OS packs


ICONS = ('apps', 'approved', 'color', 'defs', 'exceptions.json', 'fingerprints.json', 'src', 'status.json')


def shipped():
    """The files and folders that a release holds: what tools/release.py archives and tools/limits.py weighs.

    icons/polish stays in the repository: how each drawing was judged, about 100 KB an icon, which nobody can use."""
    return [*(f'icons/{name}' for name in ICONS), 'contract', 'palette.json', 'pack/manifest.json', 'design/apps.json', 'design/system-icons.json',
            'LICENSE', 'CREDITS.md']


def category(name, record):
    value = record.get('category')
    if value not in ('folder', 'drive', 'file', 'system', 'app'):
        raise ValueError(f'icons/status.json: {name}: missing or invalid category')
    if name.startswith('app_') and value != 'app':
        raise ValueError(f'icons/status.json: {name}: application category must be app')
    return value
