"""Importable resource pairs and separate document rules for OS reconciliation."""
import json
from pathlib import Path

from markdown_it import MarkdownIt


def unique(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f'duplicate mapping: {key}')
        result[key] = value
    return result


def checked(name):
    if not isinstance(name, str) or '\\' in name or '\0' in name or any(
            part in ('', '.', '..', '.git') for part in name.split('/')):
        raise ValueError(f'invalid repository path: {name!r}')
    return name


def disjoint(names):
    seen = set()
    for name in sorted(checked(name) for name in names):
        if name in seen or any(str(parent) in seen for parent in Path(name).parents):
            raise ValueError(f'overlapping mapping: {name}')
        seen.add(name)


class PathMap:
    @classmethod
    def load(cls, path):
        return cls(json.loads(Path(path).read_bytes(), object_pairs_hook=unique))

    def __init__(self, data):
        self.seed = data['os_seed']
        self.document = data['document']
        self.pairs = list(data['trees'].items())
        disjoint([self.document['brand'], *(a for a, _ in self.pairs)])
        disjoint([self.document['os'], *(b for _, b in self.pairs)])
        for brand, os_path in self.pairs:
            if not os_path.startswith('resources/icons/') or brand.split('/')[0] != 'icons':
                raise ValueError(f'expected an art pair: {brand}, {os_path}')

    def translate(self, name, *, reverse):
        checked(name)
        for brand, os_path in self.pairs:
            source, target = (os_path, brand) if reverse else (brand, os_path)
            if name.startswith(source + '/'):
                return target + name[len(source):]
            if name == source or source.startswith(name + '/'):
                raise ValueError(f'file and tree collision: {name}')
        return None

    def to_brand(self, name):
        return self.translate(name, reverse=True)

    def to_os(self, name):
        return self.translate(name, reverse=False)

    def engine(self, text):
        """Only the engine paragraph in the mixed OS section belongs in manual review."""
        rule = self.document['manual']
        tokens = MarkdownIt().parse(text)
        lines = text.splitlines()
        inside = False
        count = 0
        matches = []
        for i, token in enumerate(tokens):
            if token.type == 'heading_open' and token.level == 0 and token.tag in ('h1', 'h2'):
                inside = token.tag == 'h2' and tokens[i + 1].content == rule['heading']
                count += inside
            if inside and token.type == 'list_item_open' and token.level == 1:
                start, end = token.map
                item = '\n'.join(lines[start:end]).strip()
                if item.startswith(rule['paragraph']):
                    matches.append(item)
        if count != 1 or len(matches) != 1:
            raise ValueError('missing or ambiguous OS icon engine paragraph')
        return matches[0]
