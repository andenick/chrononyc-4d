# Validator Catalog Extension Note (`scripts/validate_wave6_schemas.py`)

In `fc04c02` / `4d6e243`, `scripts/validate_wave6_schemas.py` fails `--strict --check-findings <dir>` if any JSON file in `<dir>` does not match the 5 core schema filename patterns (`map_layers`, `buildings`, `extractions`, `seasonal_phenology`, `gemini_review_response`).

Accordingly:
1. `research/wave6_hyperplan/findings/` contains strictly the **8 Markdown reports (`WS11`..`WS18`) + 11 Draft 2020-12 JSON findings** across the 5 core schemas — passing **unmodified** `python3 scripts/validate_wave6_schemas.py --strict --check-findings research/wave6_hyperplan/findings` with **0 errors**.
2. `research/wave6_hyperplan/catalogs/` contains `WS12_material_swatches.json` and `WS16_iiif_mirrors_manifest.json` so they remain cleanly separated and validated by `tests/test_wave6_10_adversarial_deliverables.py`.
