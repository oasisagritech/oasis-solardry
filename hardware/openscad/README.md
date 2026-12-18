# SolarDry: 3D-printable parts

Load-cell mount for one sample tray.

**Status:** CAD available: drafted in OpenSCAD and rendered to STL. Not sliced, printed or fit-checked.

Source: `load_cell_tray_mount.scad` (OpenSCAD 2021.01 or later). Board and sensor sizes are nominal: measure yours and edit the source before printing.

| File | Size X × Y × Z (mm) | Solid volume, before (cm³) | Revision 3 (cm³) | Saved |
|---|---|---|---|---|
| `stl/load_cell_tray_mount.stl` | 120 × 40 × 5 | 23.9 | 15.4 | 36% |

**Revision 3 (2026-12-18):** a 2.4 mm web with a full-height rim, raised bolt bosses (now the only clamping faces on top) and a diamond of ribs, instead of a solid 5 mm plate; the underside stays flat. Rounded corners, chamfered bed edge, softened top edge. The outside size, both bolt holes and the 5 mm height at the bolts are unchanged. Volumes are solid volumes; actual filament depends on infill. Checks: `parts_check.json` with the Oasis parts checker (`tools/parts_check/parts_check.py` in the oasisagritech-site repo).

3D view: https://oasisagritech.org/designs/solardry/

Licence: CERN-OHL-P-2.0 (hardware).
