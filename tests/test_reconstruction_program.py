"""Planning invariants. Passing these tests never accepts a reconstruction."""
import csv
import runpy
from collections import Counter
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
program = runpy.run_path(str(ROOT / 'scripts/plan_reconstruction.py'))


def test_account_for_each_record():
    records, instances = program['census']()
    assert Counter((r['area'], r['route']) for r in records) == {
        ('charlotte_st', 'tile'): 183, ('charlotte_st', 'reconcile'): 414,
        ('eastern_pkwy', 'tile'): 96, ('eastern_pkwy', 'reconcile'): 101,
        ('union_square', 'atlas'): 467, ('astoria_33_31', 'atlas'): 840}
    assert len(instances) == 514 + 57 + 1797
    for group in (records, instances):
        assert len({r['id'] for r in group}) == len(group)
        assert all(r['review'] == 'unassessed' for r in group)


@pytest.mark.parametrize('kind', ['search_queue', 'camera_plan', 'charters'])
def test_no_silent_loss_or_promotion(kind):
    with (ROOT / 'research/program' / (kind + '.csv')).open() as f:
        rows = list(csv.DictReader(f))
    validate = program['validate']
    validate(kind, rows)
    for invalid in (rows + rows[:1], rows[1:], [dict(rows[0], area='other')] + rows[1:],
                    [dict(rows[0], status='approved')] + rows[1:]):
        with pytest.raises(ValueError):
            validate(kind, invalid)


def test_offline_pack(tmp_path):
    program['build'](tmp_path)
    for name, count in [('coverage', 480), ('catalog', 116)]:
        with (tmp_path / (name + '.csv')).open() as f:
            rows = list(csv.DictReader(f))
        assert len({r['id'] for r in rows}) == len(rows) == count
    html = (tmp_path / 'Workboard.html').read_text()
    assert '0 of 6 rounds accepted' in html and '/*DATA*/' not in html
    assert html.count('</script>') == 1
    with (tmp_path / 'files.csv').open() as f:
        files = list(csv.DictReader(f))
    assert files and all(len(r['sha256']) == 64 for r in files)
    example = program['read'](ROOT / 'research/program/review_case.example.json')
    assert example['template_only'] and example['status'] == 'blocked'
    assert example['decision_receipt'] is None and example['publication'] == 'HELD'
