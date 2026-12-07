"""Read-only DXF checks for architectural drawings."""
import argparse
import json
import math
from collections import Counter
from pathlib import Path

import ezdxf
from blockcheck import inspect_blocks


def inspect(path, expected_units=5, tolerance=1e-6):
    """Inspect modelspace; tolerance is in native drawing units."""
    if not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError("tolerance must be finite and nonnegative")
    doc = ezdxf.readfile(path)
    units = int(doc.header.get("$INSUNITS", 0))
    layers = Counter()
    types = Counter()
    issues = []
    if units != expected_units:
        issues.append({"code": "units_mismatch", "actual": units, "expected": expected_units})
    known = {layer.dxf.name.casefold() for layer in doc.layers}
    for entity in doc.modelspace():
        kind = entity.dxftype()
        layer = entity.dxf.layer
        handle = entity.dxf.handle
        layers[layer] += 1
        types[kind] += 1
        if layer.casefold() not in known:
            issues.append({"code": "undefined_layer", "handle": handle, "layer": layer})
        if kind == "LINE" and entity.dxf.start.distance(entity.dxf.end) <= tolerance:
            issues.append({"code": "short_line", "handle": handle, "layer": layer})
        if kind in {"CIRCLE", "ARC"} and entity.dxf.radius <= tolerance:
            issues.append({"code": "small_radius", "handle": handle, "layer": layer})
    return {"file": str(path), "insunits": units, "expected_insunits": expected_units,
            "layer_counts": dict(sorted(layers.items())), "entity_counts": dict(sorted(types.items())),
            "issues": issues, "blocks": inspect_blocks(doc)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="DXF drawing (not DWG)")
    parser.add_argument("--units", choices=["mm", "cm", "m", "in", "ft"], default="cm")
    parser.add_argument("--tolerance", type=float, default=1e-6)
    args = parser.parse_args(argv)
    units = {"mm": 4, "cm": 5, "m": 6, "in": 1, "ft": 2}
    try:
        if args.file.suffix.lower() != ".dxf":
            raise ValueError("Only DXF files are supported")
        report = inspect(args.file, units[args.units], args.tolerance)
    except (OSError, ValueError, ezdxf.DXFError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    print(json.dumps(report, indent=2, ensure_ascii=True))
    return 1 if report["issues"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
