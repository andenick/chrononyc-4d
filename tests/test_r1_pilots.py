"""R1 coverage must not silently collapse dropped parcels, periods or render proxies."""
from collections import Counter
import csv
import json
from pathlib import Path
import runpy

import pytest

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / 'research/r1/pilots'


def test_pilot_census_and_reasons():
    with (AUDIT / 'dossiers.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({r['uid'] for r in rows}) == 794
    assert Counter((r['area'], r['route']) for r in rows) == {
        ('BX', 'live'):180, ('BX', 'curated'):3, ('BX', 'cap'):414,
        ('BK', 'live'):91, ('BK', 'curated'):5, ('BK', 'rim'):85, ('BK', 'south'):16,
    }
    for row in rows:
        if row['route'] == 'cap':
            assert int(row['rank']) > 180
        if row['route'] in ('live', 'curated'):
            assert row['start'] and row['end_exclusive'] and row['mesh_sha256']
    report = json.loads((AUDIT / 'audit.json').read_text())
    assert report['BK']['replaced_live'] == ['bldg_bk_b1183_3029665']
    assert report['BX']['proxy_gap'] == ['1980-09-01', '1984-03-01']


def test_every_instance_accounts_for_proxies():
    with (AUDIT / 'instances.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({r['id'] for r in rows}) == 2368
    assert Counter(r['source'] for r in rows) == {
        'uvpi-gqnh':440, 'modeled_tree':74, 'procedural_lamp':57, 'procedural_ornament':1797}
    assert sum(r['species_difference'] == 'yes' for r in rows) == 320
    for row in rows:
        if row['source'] == 'procedural_ornament':
            assert row['host'] and row['parent_check'] != 'missing'
        if row['source'] == 'uvpi-gqnh':
            assert row['planting_verified'] == 'no'


def test_replay_and_mutations():
    audit = runpy.run_path(str(ROOT / 'scripts/r1_pilots.py'))
    assert audit['render']() == {f.name:f.read_text() for f in AUDIT.iterdir() if f.is_file()}
    for slug in ('charlotte_st', 'eastern_pkwy'):
        for missing in ('tile', 'mini', 'dossier'):
            snapshot = audit['load'](slug)
            del snapshot[missing][next(iter(snapshot[missing]))]
            with pytest.raises(ValueError):
                audit['check'](slug, snapshot)
        snapshot = audit['load'](slug)
        next(iter(snapshot['mini'].values()))['properties']['valid_to_iso'] = '1492-12-31'
        with pytest.raises(ValueError):
            audit['check'](slug, snapshot)


def test_placement_and_date_warnings_cannot_be_silenced():
    report = json.loads((AUDIT / 'audit.json').read_text())
    bx = report['BX']
    assert bx['holdout']['1924']['median_m'] > 2
    assert bx['holdout']['1951']['median_m'] > 2
    assert len(set(bx['holdout']['held_ids'])) == 3
    assert bx['curb_crossings']['bldg_bx_charlotte_1565_tenement_1924'] == {'14225005601':13.25}
    assert bx['curb_crossings']['bldg_bx_charlotte_1565_ranch_1985'] == {'14225005601':1.13}
    assert len(report['BK']['curb_crossings']['bldg_bk_gap_mckim_columns_1901']) == 4
    assert bx['terrain_conflicts'] == [1984]
    assert bx['defaulted_selected'] == ['bldg_bx_b2965_2127567']
    assert sum(p['species']['different_taxon'] for p in report.values()) == 209
    assert sum(p['species']['possible_alias'] for p in report.values()) == 111


def test_curb_input_and_parent_mutations():
    audit = runpy.run_path(str(ROOT / 'scripts/r1_pilots.py'))
    s = audit['load']('charlotte_st')
    del s['curbs']['14225005601']
    with pytest.raises(ValueError):
        audit['check']('charlotte_st', s)
    s['tile'].clear()
    with pytest.raises(ValueError):
        list(audit['instances']('charlotte_st', s))


def test_direct_address_and_sculpture_evidence():
    data = json.loads((AUDIT / 'audit.json').read_text())
    anchor = data['BX']['address']
    assert anchor['bin'] == '2010282' and anchor['bbl'] == '2029660032'
    assert anchor['wave6_bbl'] == '2029770020'
    assert sorted(d['radius_m'] for d in anchor['proxy_offsets'].values()) == [101.66,101.66,103.43]
    assert anchor['address_to_footprint_m'] == 0
    assert data['BK']['scenic_lp'] == 'LP-00901'
    assert data['BK']['dossier_lp'] == 'LP-00902'
    assert len(data['BK']['column_bases']) == 6


def test_colonnade_ground_triangles_and_bailey_image():
    plaza = json.loads((AUDIT / 'audit.json').read_text())['BK']
    assert [r['curbs'] for r in plaza['column_bases'] if r['curbs']] == [{'19225019084':3.01}]
    assert sum(r['outside_m2'] for r in plaza['column_bases']) == 26.48
    for value in plaza['fountain_check']['1951_dark_centers']:
        assert value['proxy_distance_m']>18
        assert value['parks_distance_m']<5


def test_real_terrain_and_mesh_coverage():
    data = json.loads((AUDIT/'audit.json').read_text())
    assert data['BX']['bounds_exceed_1cm'] == 182
    assert data['BK']['bounds_exceed_1cm'] == 95
    r = data['BK']['basin']
    assert 79 < r['terrain_to_proxy_m'] < 83
    assert all(60 < b['proxy_m'] < 75 and b['terrain_m'] > 85 for b in r['samples'])
    with (AUDIT/'dossiers.csv').open() as f:
        rows = list(csv.DictReader(f))
    reservoir = next(r for r in rows if r['uid']=='bldg_bk_mt_prospect_reservoir_1856')
    assert float(reservoir['outside_up_m'])==25.3


def test_ranch_bases_do_not_imply_footprint_fidelity():
    ranch = json.loads((AUDIT/'audit.json').read_text())['BX']['ranch_audit']
    assert len(ranch['base_checks']) == 144
    assert len(ranch['introduced_overlaps']) == 42
    assert ranch['median_iou'] == .5802
    assert ranch['base_checks']['bldg_bx_b2966_2010282'] == {
        'base_m2':202.59,'source_m2':118.17,'iou':.5833}
