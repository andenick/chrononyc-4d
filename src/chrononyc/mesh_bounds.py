"""OGC 3D Tiles boxes for this project's static, multi-material GLB exports."""
from __future__ import annotations

import json
import math
from pathlib import Path
import struct
from typing import Iterable


def mesh_box(path: Path) -> list[float]:
    """Union all POSITION accessors, mapping glTF Y-up to tile east, north, up."""
    with path.open("rb") as stream:
        header = stream.read(20)
        if len(header) != 20:
            raise ValueError(f"Truncated GLB header in {path}")
        magic, version, size, n, kind = struct.unpack("<4sIII4s", header)
        if (magic, version, kind) != (b"glTF", 2, b"JSON") or size != path.stat().st_size or n > size - 20:
            raise ValueError(f"Invalid GLB header in {path}")
        doc = json.loads(stream.read(n))
    # Other node transforms, animation and morph targets would require a
    # different frame calculation. Do not silently use local bounds for them.
    if doc["nodes"] != [{"mesh": 0}] or len(doc["meshes"]) != 1 or doc.get("animations"):
        raise ValueError(f"Unsupported scene in {path}")
    extents = []
    for primitive in doc["meshes"][0]["primitives"]:
        pos = doc["accessors"][primitive["attributes"]["POSITION"]]
        if pos["type"] != "VEC3" or pos["componentType"] != 5126 or primitive.get("targets"):
            raise ValueError(f"Unsupported position data in {path}")
        x, y, z = pos["min"]
        X, Y, Z = pos["max"]
        if not all(math.isfinite(v) for v in (x, y, z, X, Y, Z)) or x > X or y > Y or z > Z:
            raise ValueError(f"Invalid position bounds in {path}")
        extents.append(((x, -Z, y), (X, -z, Y)))
    return _enclose(extents)


def _enclose(extents) -> list[float]:
    """Round the center, then round each half-axis outward to a millimeter."""
    if not extents:
        raise ValueError("Cannot bound an empty tile")
    lows, highs = zip(*extents)
    bounds = list(zip(map(min, zip(*lows)), map(max, zip(*highs))))
    mid = [round((a + b) / 2, 3) for a, b in bounds]
    dx, dy, dz = [max(1, math.ceil(1000 * max(c - a, b - c))) / 1000
                  for (a, b), c in zip(bounds, mid)]
    return [*mid, dx, 0., 0., 0., dy, 0., 0., 0., dz]


def union_box(boxes: Iterable[list[float]]) -> list[float]:
    """Enclose already-rounded axis-aligned children in the common ENU frame."""
    extents = []
    for box in boxes:
        if len(box) != 12 or any(box[i] for i in (4, 5, 6, 8, 9, 10)):
            raise ValueError("Expected axis-aligned OGC box")
        extents.append(([c - r for c, r in zip(box[:3], box[3::4])],
                        [c + r for c, r in zip(box[:3], box[3::4])]))
    return _enclose(extents)
