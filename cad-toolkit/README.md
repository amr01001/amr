# AZ-REGEN CAD Toolkit

**Version 0.1.0 — initial prototype**

An open-source, read-only CAD quality-control utility for architectural workflows.
The initial tool checks declared insertion units in ASCII DXF drawings before
transfer between CAD and visualization software.

## Quick start

Requires Python 3.9 or newer. No third-party dependencies.

Export an ASCII DXF from your CAD software, then run:

```sh
python cad_units.py drawing.dxf
python cad_units.py first.dxf second.dxf --expected cm
python cad_units.py --self-test
```

The default project standard is centimeters. Other supported units may be selected
using --expected. Output is JSON, with a status for each drawing:
pass, mismatch, unknown, or error.

Exit codes: 0 = all pass; 1 = mismatch or unknown; 2 = file/format error.

## Limitations

This prototype reads the $INSUNITS header variable; it does not prove the
geometry was drawn to scale. It does not rescale or write to source drawings.
DWG and binary DXF are not supported. Real-world CAD compatibility is not yet
established. Layer audits and geometry checks are future work, not implemented.

## Validation and contributions

Six automated self-tests passed locally using synthetic DXF fixtures.
Please report reproducible issues with anonymized example drawings.
Do not upload confidential client drawings. Contributions should include
tests and an explanation of the problem solved.

Initial implementation was AI-assisted. No adoption, download or external
contributor claims are made.

Licensed under Apache-2.0; see the repository LICENSE.
