# AZ-REGEN CAD Toolkit

Early prototype of a read-only DXF quality checker for architectural workflows. Its goal is to catch common drawing preparation problems before moving geometry between CAD and 3D tools.

## Quick start

Requires Python 3.10+.

    python -m pip install -r requirements.txt
    python cadcheck.py drawing.dxf

The default expected unit is centimeters (DXF INSUNITS=5). Use --units mm, cm, m, in or ft for other project standards. The tool never changes or rescales your source file.

## Output

JSON report: declared units, expected units, modelspace layer/entity counts, undefined layer references, short LINE entities and small CIRCLE/ARC radii. The tolerance defaults to 0.000001 in native drawing units; set --tolerance to change it.

Exit codes: 0 = no reported findings; 1 = findings; 2 = invalid input or read error.

## Tests

    python -m unittest -v

## Limitations

DXF only, not native DWG. Export a DXF copy first. Checks apply to top-level modelspace entities, not nested block geometry or paper space. INSUNITS is metadata and cannot prove actual physical scale. This is not a full CAD audit, repair tool, or building-code compliance checker. Test with non-confidential copies of drawings.

## Contributing

Bug reports, reproducible synthetic DXF examples and tested improvements are welcome. Do not submit client drawings or confidential material. This is an initial AI-assisted prototype; adoption and production readiness have not been established.

## License

Apache-2.0; see LICENSE.
