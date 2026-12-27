"""Sanity checks on the local, bounded R1G atlas evidence tables."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(name):
    with (HERE / (name + '.csv')).open() as stream:
        return list(csv.DictReader(stream))


if __name__ == '__main__':
    beds = rows('planting')
    by_id = {r['order']:r for r in beds}
    assert len(by_id) == len(beds)
    for order, tree in [('9468158', '13026761'), ('9468159', '13026762')]:
        row = by_id[order]
        assert row['matched_tp'] == tree and row['matched_date'] == '2022-05-18'
        assert float(row['order_conflict_m']) > 15
    assert by_id['9621934']['site'] == 'Street'
    assert by_id['9621934']['matched_tp'] == '13502437'
    assert all(not r['matched_tp'] for r in beds if r['status'] == 'Cancel')
    roads = rows('paving')
    assert {r['pave_end'] for r in roads if r['node']=='41670'} == {'2009-09-23','2024-08-09'}
    assert len({r['pave_end'] for r in roads if r['project']=='Q202501001'}) >= 2
    print('Planting order, coordinate conflict, cancellation and paving checks passed.')
    reuse = rows('reuse')
    assert len(reuse)==51 and len({r['census'] for r in reuse})==44
    assert all(float(r['separation_m']) < .1 and r['planted']>r['recorded'] for r in reuse)
    assert {r['tp'] for r in reuse if r['census']=='81403'}=={'6491691','14756877'}
    assert len({r['census'] for r in reuse if r['flag'].startswith('different')})==33
    removals = {r['order']:r for r in rows('removals')}
    for key, tp in [('8615733','2112107'),('20770234','2505245')]:
        assert removals[key]['inspected_tp']==tp and removals[key]['status']=='Closed'
        assert not removals[key]['actual_finish']
    print('Coordinate reuse and removal history checks passed.')
