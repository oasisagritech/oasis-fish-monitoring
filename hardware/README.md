# Fish activity monitor: 3D-printable parts

Camera and computer case, tank-rim clamp and arm. The arm is 300 mm long. On a bed under 300 mm print it in two pieces, `arm_a` and `arm_b` (or use aluminium tube).

**Status:** CAD available: drafted in OpenSCAD and rendered to STL. Not sliced, printed or fit-checked.

Source: `camera-mount.scad` (OpenSCAD 2021.01 or later). Board and sensor sizes are nominal: measure yours and edit the source before printing.

| File | Size X × Y × Z (mm) | Solid volume, before (cm³) | Revision 3 (cm³) | Saved |
|---|---|---|---|---|
| `stl/case.stl` | 96 × 83 × 32.5 | 38.4 | 42.7 | see fix note |
| `stl/lid.stl` | 96 × 67 × 2 | 12.6 | 12.8 | see fix note |
| `stl/arm.stl` | 12 × 300 × 150 | 35.3 | 34.8 | 1% |
| `stl/arm_a.stl` (two-piece arm, elbow end) | 12 × 150 × 150 | new | 22.9 | |
| `stl/arm_b.stl` (two-piece arm, far end) | 12 × 180 × 12 | new | 15.6 | |
| `stl/clamp.stl` | 30 × 46 × 57 | 21.1 | 20.1 | see fix note |
| **All** | | 107.4 | 110.4 | see fix note |

**Revision 3 (2026-12-18):** the clamp jaws taper from 30 mm at the bridge to 20 mm at the tip with rounded tips, and the outer jaw has a pointed window above the thumb-screw line. The case and lid get rounded corners and a bed chamfer, the case has rounded vent slots and filleted Pi standoffs, and the arm tube has 1 mm rounded outer edges (the flats still key in the square sockets) and its bore now runs through the elbow (before, a sealed 8 mm pocket sat there). The case, lid and arm are already thin-walled, so they save little. Every hole, the camera window, slots, sockets, standoffs, the glass gap and the thumb-screw and nut trap are unchanged (checked by `parts_check.json` with `tools/parts_check/parts_check.py` from the website repo). The arm prints best on its side (print axis x). Volumes are solid volumes; actual filament depends on infill.

**Two-piece arm (2026-12-27):** print `arm_a` and `arm_b` in place of `arm`. Lay both on their side. The square spigot on `arm_b` (7.7 mm, 30 mm long) slides into `arm_a`; drive an M3 screw into the hole on top of `arm_a` to pinch it. The joined arm has the same 300 mm length. Checked in CAD only, not printed.

## Printing

- Stage 1, bench and demo: PLA+, indoors only. It softens at about 55–60 °C: never outdoors or in a barn, and never left in a parked vehicle or closed trunk in a warm climate.
- Stage 2, field trial, once the geometry is settled: ASA for sun and barns, or PETG for shade. Set `material_profile` to `ASA_FIELD` or `PETG_FIELD` and export again; the STL files are `PLA_BENCH`.
- Guide: https://oasisagritech.org/designs/print-guide/

3D view: https://oasisagritech.org/designs/fish/

Licence: CERN-OHL-P-2.0 (hardware).

**Fix (2026-12-22):** the parts could not be put together: the clamp's arm hole was 8 mm for a 12 mm arm, and the case socket ran through the board. The clamp now takes the end of the arm in a 12.3 mm horizontal socket, and the case has its socket outside the back wall; each has an M3 pinch-screw hole. In this layout the camera sits about 23 cm from the glass, not the 30 cm the source states for the arm. Checked in CAD only.
