"""Join bounded R1C follow-ups to the original camera checks without granting approval."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'research/r1/third'


def checked(rows, receipts, expected, area):
    sources = {}
    results = {}
    for row in receipts:
        key = row['id']
        sha = row['sha256']
        if (not key or key in sources or not row.get('note')
                or (sha is not None and not re.fullmatch(r'[0-9a-f]{64}', sha))
                or row.get('export_allowed_public_tiles') or row.get('historical_approval')):
            raise ValueError(f"Invalid receipt {key}")
        sources[key] = {k: row[k] for k in ('id','url','sha256','note')}
    for row in rows:
        key = row['id']
        if (key in results or key not in expected or not row.get('evidence')
                or row.get('historical_approval') or row.get('export_allowed_public_tiles')
                or not all(row[k].strip() for k in ('finding','limitation','next'))
                or set(row['evidence']) - set(sources)):
            raise ValueError(f"Invalid finding {key}")
        results[key] = dict(result='investigated · open', finding=row['finding'],
                            limit=row['limitation'], next=row['next'], report=f'R1C_{area}.md',
                            sources=[sources[k] for k in row['evidence']], historical_approval=False)
    if set(results) != expected:
        raise ValueError(f"Unaccounted follow-ups in {area}")
    return results


def investigations(todo):
    results = {}
    for code in ('BX','BK','MN','QN'):
        expected = {r['id'] for r in todo if r['id'].startswith('F-'+code)
                    and r['priority'] in ('P1','P2')}
        folder = ROOT / code.lower()
        results.update(checked(json.loads((folder/'decisions.json').read_text()),
                               json.loads((folder/'receipts.json').read_text()), expected, code))
    if len(results) != 48:
        raise ValueError("Expected all 48 assigned P1 and P2 follow-ups")
    return results
