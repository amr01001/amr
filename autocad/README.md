# AZ-REGEN — AutoCAD native preview

Read-only AutoLISP companion to the Python DXF checker, licensed Apache-2.0. Native runtime validation is pending.

## Install

1. Save azregen.lsp in a trusted local folder.
2. Open a disposable DWG copy in desktop AutoCAD with AutoLISP support.
3. Run APPLOAD, select azregen.lsp, and click Load. Do not disable SECURELOAD.
4. Run AZREGENTEST (expected 7/7), then AZREGEN.
5. In the Model tab, run AZREGENFIND to select flagged entities for review.

AZREGEN opens a summary dialog and prints layer/entity counts. It checks declared INSUNITS (expected centimeters), near-zero LINE length and ARC/CIRCLE radius, exact coincident LINE endpoints (including reversed endpoints), and unresolved layer/block names. Short geometry tolerance is 0.000001 native drawing units. Coincident lines are counted as extra copies regardless of appearance or layer and may be intentional.

## Optional button

Use CUI to add a command named AZ-REGEN, with macro ^C^CAZREGEN followed by a space, to a custom ribbon panel or toolbar. The LISP must already be loaded. APPLOAD Startup Suite can load it on startup. No ribbon package is automatically installed.

## Manual smoke test

On a disposable drawing, create a normal LINE and a coincident reversed copy. AZREGEN should report at least one coincident extra copy; AZREGENFIND should select both. Change INSUNITS manually from centimeters to meters and verify MISMATCH. Discard the drawing afterwards. Test empty and representative drawings. Confirm no source geometry or unit settings are changed by the routine.

## Scope

Top-level model-space objects only; no nested geometry audit, paper space, partial overlap detection, automatic deletion, layer remapping or 3ds Max export. Selection depends on AutoCAD visibility and selection settings. The seven helper tests are included for execution in AutoCAD, not yet executed. Static source delimiter review is not runtime testing.
