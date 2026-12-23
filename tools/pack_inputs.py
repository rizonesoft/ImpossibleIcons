"""Pack paths shared by verification and staged change detection, without renderer imports."""

DIRECTORIES = ('icons', 'contract', 'pack', 'design')
FILES = ('CREDITS.md', 'LICENSE', 'palette.json')
INPUTS = DIRECTORIES + FILES


def shipped():
    """The files and folders that a release holds: what tools/release.py archives and tools/limits.py weighs."""
    return ['icons', 'contract', 'palette.json', 'pack/manifest.json', 'design/apps.json', 'design/system-icons.json',
            'LICENSE', 'CREDITS.md']


def category(name, record):
    value = record.get('category')
    if value not in ('folder', 'drive', 'file', 'system', 'app'):
        raise ValueError(f'icons/status.json: {name}: missing or invalid category')
    if name.startswith('app_') and value != 'app':
        raise ValueError(f'icons/status.json: {name}: application category must be app')
    return value
