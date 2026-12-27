"""Try to smuggle altered or unreviewed data through the private atlas builder."""
import pytest

from chrononyc import expansion as ex


@pytest.mark.parametrize("patch", [
    {"allow_shader_windows": True}, {"color_1_a":1}, {"export_allowed_public_tiles":True},
    {"source":"doris"}, {"kind":"unknown"}, {"texture":"restricted.jpg"},
    {"bin":"1000000"}, {"bbl":"4006250108"}, {"height":-1}, {"geom":[]},
    {"name":"Unattributed arson"}, {"name":"https://example.org/image.jpg"},
])
def test_reject_invalid_feature(patch):
    area = ex.read("union_square")
    building = next(f for f in area["features"] if f["kind"]=="building")
    building.update(patch)
    with pytest.raises(ValueError):
        ex.validate(area)


def test_receipt_or_scope_change():
    for key, value in [("url","https://example.org"),("sha256","missing")]:
        area = ex.read("union_square")
        area["snapshots"]["5zhs-2jue"][key] = value
        with pytest.raises(ValueError):
            ex.validate(area)
    area = ex.read("union_square")
    area["features"].pop()
    with pytest.raises(ValueError):
        ex.validate(area)


def test_builder_calls_gate(monkeypatch):
    original = ex.read
    def altered(name):
        doc = original(name)
        if name == "astoria_33_31":
            doc["features"][0]["owner"] = "private"
        return doc
    monkeypatch.setattr(ex,"read",altered)
    with pytest.raises(ValueError):
        ex.build_atlas()
