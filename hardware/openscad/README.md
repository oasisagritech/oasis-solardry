# SolarDry: 3D-printable parts

Load-cell mount for one sample tray.

**Status:** CAD available: drafted in OpenSCAD and rendered to STL. Not sliced, printed or fit-checked.

Source: `load_cell_tray_mount.scad` (OpenSCAD 2021.01 or later). Board and sensor sizes are nominal: measure yours and edit the source before printing.

| File | Size X × Y × Z (mm) | Solid volume, before (cm³) | Revision 3 (cm³) | Saved |
|---|---|---|---|---|
| `stl/load_cell_tray_mount.stl` | 120 × 40 × 5 | 23.9 | 14.5 | 36% |

**Revision 3 (2026-12-18):** a 2.4 mm web with a full-height rim, raised bolt bosses (now the only clamping faces on top) and a diamond of ribs, instead of a solid 5 mm plate; the underside stays flat. Rounded corners, chamfered bed edge, softened top edge. The outside size, both bolt holes and the 5 mm height at the bolts are unchanged. Volumes are solid volumes; actual filament depends on infill. Checks: `parts_check.json` with the Oasis parts checker (`tools/parts_check/parts_check.py` in the oasisagritech-site repo).

## Printing

- Stage 1, bench and demo: PLA+, indoors only. It softens at about 55–60 °C: never outdoors or in a barn, and never left in a parked vehicle or closed trunk in a warm climate.
- Stage 2, field trial, once the geometry is settled: ASA for sun and barns, or PETG for shade. Set `material_profile` to `ASA_FIELD` or `PETG_FIELD` and export again; the STL files are `PLA_BENCH`.
- Guide: https://oasisagritech.org/designs/print-guide/

3D view: https://oasisagritech.org/designs/solardry/

Licence: CERN-OHL-P-2.0 (hardware).

**Fixed 2026-12-22 (CAD only, not printed):** the old bolt holes were 96 mm apart and could not fit the 75 mm Adafruit 4541 load cell in the parts list. The plate now bolts to the cell's free end with two M4 screws 10 mm apart, sits centred over the cell, and has its flat face toward the tray. The other end of the cell still needs its own spacer and fixing to the rack. No screw length is given: use the depth your cell's thread allows.
