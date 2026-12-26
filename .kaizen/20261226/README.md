# chrononyc-4d · Kaizen cycle 2026-12-26

Keep historical reconstruction tiles spatially consistent across renderers. Work from `kaizen/2026-12-26` on `main` at `55f82318959ba3549483713366ca0d55c6616741`. Keep all cycle records under `.kaizen/20261226`. Read the native project instructions before changing inputs.

## Measured scope

**Checkout PASS** on 927 tracked inputs, including 169 inspected blobs. Ten corruption controls, four malformed measurements and one clean control passed. Remaining flags by class — none. Flags can include intentional fixtures or templates. Inspect them before drawing conclusions.

**Project check PASS**. 46 passed, 4 seeded database checks deselected. Two research validators passed. Cold and warm builds contained 94,012 independently decoded vertices from 1,091 primitives in 279 leaves. Use the local GEOID18 grid before replay. Run python scripts/check_mesh_bounds.py for direct inspection.

10 new tests failed on the original implementation. 278 of 279 leaf volumes excluded vertices by more than 2 mm.

## Reproduce

Run at the Git root on a disposable copy with the project dependencies. Use Python 3.12 for a matching checkout audit. Stage only reviewed product edits. The script checks the index, refuses unstaged tracked edits and leaves untracked inputs outside the count.

```sh
python3 .kaizen/20261226/verify.py --self-test
python3 .kaizen/20261226/verify.py --snapshot 55f82318959ba3549483713366ca0d55c6616741 --measure-only
python3 .kaizen/20261226/verify.py --details
```

Project entry check in its own environment

```sh
PROJ_NETWORK=OFF PYTHONPATH=src python -m pytest -q tests -k 'not postgis and not validate_reconstruction_policy_cli_strict and not enriched_pilot_audit_and_evidence_counts'
```

The entry check alone cannot close the acceptance gate. Keep community review and publication holds intact. Do not infer missing vertical grids or elevations.

## First decision

Leaf bounds can exclude material primitives and a warm cache can bypass datum changes. Run the seeded PostGIS checks with the pinned grid and record a GPU tile traversal with no clipping.

**Acceptance** — Every emitted vertex inside its leaf and parent to 2 mm, zero stale-policy hits, four seeded spatial checks pass. Start with `r2_dist/pilot_zone_a_charlotte_st/tileset.json` · `r2_dist/pilot_zone_b_eastern_pkwy/tileset.json` · `scripts/build_clipped_lidar_terrain.py`. Read [ADR-021](ADR-021.md), [the metric changes](kaizen_delta.md) and [the paired briefs](briefs.md). The machine-readable work queue and result are in [evidence.json](evidence.json).

## Continuous improvement register

| ID | Domain | Current Gap / Defect | Systematized Specification | Rail | ADR / Track | Wave | Quantitative Pass Gate |
|---|---|---|---|---|---|---|---|
| CIR-001 | Reproduction | Leaf bounds can exclude material primitives and a warm cache can bypass datum changes. | Record the original behavior with the smallest discriminating input. | RAIL-11 | ADR-021 / T1 | W2 | 1 expected failure and 1 unaffected control, or document the unavailable prerequisite. |
| CIR-002 | Contract | A green checkout cannot establish domain correctness. | Run the seeded PostGIS checks with the pinned grid and record a GPU tile traversal with no clipping. | RAIL-11 | ADR-021 / T1 | W2 | Every emitted vertex inside its leaf and parent to 2 mm, zero stale-policy hits, four seeded spatial checks pass |
| CIR-003 | Negative control | A test can ignore the wrong output. | Mutate the specific value or condition under test. Check its reason for rejection. | RAIL-12 | ADR-021 / T1 | W2 | 1 targeted rejection, 0 changed protected files. |
| CIR-004 | Preservation | Source or state drift could mask a regression. | Keep community review and publication holds intact. Do not infer missing vertical grids or elevations. | RAIL-13 | ADR-021 / T1 | W2 | 0 unauthorized changes against pinned inputs. |
| CIR-005 | Repeatability | A cached run may hide a missing dependency. | Repeat the entry check in two fresh roots and compare output identity and counts. | RAIL-14 | ADR-021 / T2 | W3 | 2 equal semantic results, 0 unexplained differences. |
| CIR-006 | Performance | Runtime and working set need a reference. | Record cold cost, then five identical warm runs on one host. Log elapsed time, peak RSS, workload and versions. | RAIL-15 | ADR-021 / T2 | W3 | 5 samples per candidate. Triage median time or memory growth over 10% before accepting. |
| CIR-007 | Independent review | Shared implementation can reproduce the same error twice. | Have a second reviewer derive the expected result from source or a scalar oracle. | RAIL-16 | ADR-021 / T2 | W3 | 2 independent results, 0 unresolved disagreements. |
| CIR-008 | Recovery | A failed rebuild could replace the last accepted result. | Interrupt one run on a copy and rerun from the recorded parent. | RAIL-17 | ADR-021 / T2 | W3 | 1 forced failure, 0 changed accepted outputs, 1 clean recovery. |
| CIR-009 | Handoff | A report can omit a skip, a build or its revision. | Record exact SHA, commands, dependency versions, input digests, counts and exceptions. | RAIL-18 | ADR-021 / T2 | W4 | 100% of claimed checks traceable, 0 unreported skips. |

## Iteration policy

W0 anchors the parent in `before.json` and `baseline.json`. W1 records the candidate in `live.json` and ratchets checkout counts only. W2–W4 are queued. The nine product rails are specifications until supported by executable checks and passing evidence. Never count an unrun or skipped test as a pass.

Choose one item, demonstrate the defect on a disposable base and test an unaffected case. Make the smallest reversible change, then run the full native suite and the checkout gate. Record failed attempts and skips. Tighten a floor only after a repeat pass. Use a new checkpoint and retain prior results. On failure keep the prior limit and record the next discriminating test. Do not merge or publish a release from this workflow.

## Product paths in this candidate

- `r2_dist/pilot_zone_a_charlotte_st/tileset.json`
- `r2_dist/pilot_zone_b_eastern_pkwy/tileset.json`
- `scripts/build_clipped_lidar_terrain.py`
- `scripts/build_dual_slice_tilesets.py`
- `scripts/check_mesh_bounds.py`
- `src/chrononyc/dual_slice_pipeline.py`
- `src/chrononyc/geodesy.py`
- `src/chrononyc/mesh_bounds.py`
- `tests/test_public_tile_integrity.py`
- `viewer/public/tilesets/pilot_zone_a_charlotte_st/tileset.json`
- `viewer/public/tilesets/pilot_zone_b_eastern_pkwy/tileset.json`
