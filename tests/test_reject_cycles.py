"""A family that is rejected twice, from its draft to its promotion. It takes long, so it has a file of its own."""

import json
from datetime import UTC, datetime

import part_new
import score
from test_polish import GUIDE, polish, prepare
from test_promote import STATUS, promote
from test_reject import KEY, LEDGER, reject, result, targets
from test_reject import brand as rejected
from test_reject import built as finished
from test_validate import CHECK, ENGINE, command

brand = rejected
built = finished


def test_cycles(brand):
    original = result(brand, STATUS)[KEY]
    assert not (brand / f'icons/polish/{KEY}.json').exists()
    reasons = ['Top edge too bright', 'Unreadable | `small` <img> ' + 'long ' * 30]
    report = f'build/icons/{KEY}.score.json'
    history = f'icons/polish/{KEY}.json'
    for n, reason in enumerate(reasons, 1):
        previous = result(brand, history)['rounds'] if n > 1 else []
        when = datetime.now(UTC).date().isoformat()
        reject(brand, reason)
        assert result(brand, LEDGER)[KEY] == reasons[:n]
        assert result(brand, STATUS)[KEY] == {**original, 'status': 'draft'}
        guide = (brand / GUIDE).read_bytes()
        _, rows, ids, _ = part_new.draft_rows(guide)
        row = rows[ids[KEY, False]]
        assert len(row.rstrip()) <= 120 and f'R{n}' in row and when in row
        assert f'| + | {KEY} | Score' not in guide.decode()
        if n == 1:
            assert reason in row
        fresh = result(brand, report)
        command(brand, ENGINE, 'score', KEY)
        assert result(brand, report) == fresh
        for i, text in enumerate(reasons[:n], 1):
            assert fresh['points'][f'rejection_{i}'] == {'status': 'pending', 'reason': text}
        before = targets(brand)
        reject(brand, reason, error='finished')
        promote(brand, KEY, f'rejection_{n}')
        assert targets(brand) == before
        command(brand, 'tools/gallery.py')
        command(brand, CHECK)
        doc = prepare(brand, key=KEY, fail=None)
        judgement = brand / f'build/icons/{KEY}.judgement.json'
        plain = {name: doc['judged'][name] for name in score.JUDGED}
        judgement.write_text(json.dumps({**doc, 'judged': plain}))
        polish(brand, 'rejection_1', KEY)
        judgement.write_text(json.dumps(doc))
        assert 'pass' in polish(brand, key=KEY)
        rounds = result(brand, history)['rounds']
        assert rounds[:-1] == previous and rounds[-1]['round'] == 1
        promote(brand, KEY)
        guide = (brand / GUIDE).read_bytes()
        assert (KEY, False) not in part_new.draft_rows(guide)[2]
        assert f'| + | {KEY} | Score {13 + n}/{13 + n}' in guide.decode()
        assert result(brand, STATUS)[KEY] == original
