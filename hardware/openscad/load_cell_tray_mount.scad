// SolarDry: mount that holds one sample tray on a load cell, keeping the rest of the rack off it
// CAD drafted. Rendered to STL; not sliced or printed. Check every dimension against the real part first.
// Revision 3 (2026-12-18): 2.4 mm web with a full-height rim, bolt bosses and a diamond of ribs
// (the underside stays flat); rounded corners and chamfered edges. Same size, bolt holes and
// 5 mm height at the bolts.

// ---------- material profile: https://oasisagritech.org/designs/print-guide/ ----------
// Starting values, not print-tested. Export mating parts with the same profile.
material_profile = "PLA_BENCH";  // "PLA_BENCH" (geometry as drawn) | "PETG_FIELD" | "ASA_FIELD"
shrink_comp = -1;                // added size in percent; -1 = profile value (ASA 0.3, others 0)
fit_clearance = -1;              // added radial clearance in mm on sliding and snap fits; -1 = profile value
mat_shrink = shrink_comp >= 0 ? shrink_comp : material_profile == "ASA_FIELD" ? 0.3 : 0;
mat_fit = fit_clearance >= 0 ? fit_clearance : material_profile == "ASA_FIELD" ? 0.2 : material_profile == "PETG_FIELD" ? 0.1 : 0;
assert(material_profile == "PLA_BENCH" || material_profile == "PETG_FIELD" || material_profile == "ASA_FIELD", "unknown material_profile");
module mat_scale() { scale((1 + mat_shrink / 100) * [1, 1, 1]) children(); }
tray_w = 300;    // mm, sample tray width (measure yours)
cell_l = 75; cell_w = 12.7; cell_t = 12.7;   // mm, bar load cell (measure yours)
plate_t = 5;
web_t = 2.4;
eps = 0.05;
L = 120; W = 40;                        // plate, centred over the load cell
// Adafruit 4541 (75 x 12.7 x 12.7, four M4 holes; maker's drawing): the two holes of one end are 10 mm apart,
// 22 and 32 mm from the cell's centre. The plate bolts to that free end only.
bolts = [[L/2 + 22, W/2], [L/2 + 32, W/2]];
rib_h = 4;                              // 1 mm below the pad, so only the pad touches the cell
module rr2d(w, d, r) {   // rounded rectangle, centred (hull of four circles)
  rr = min(r, w/2, d/2);
  hull() for (sx = [-1, 1], sy = [-1, 1]) translate([sx*(w/2 - rr), sy*(d/2 - rr)]) circle(r = rr, $fn=32);
}
module outline(k=0) { translate([L/2, W/2]) rr2d(L - 2*k, W - 2*k, 5 - k); }
module rib(a, b) { hull() for (p = [a, b]) translate(p) cylinder(d=2.4, h=rib_h, $fn=16); }
module mount() {
  difference() {
    union() {
      // web: 0.6 mm chamfer on the bed edge (the flat face holds the tray)
      hull() {
        linear_extrude(height=eps) outline(0.6);
        translate([0,0,0.6]) linear_extrude(height=web_t-0.6) outline();
      }
      intersection() {
        hull() {   // everything above the web stays inside a softened top edge
          linear_extrude(height=plate_t-0.6) outline();
          linear_extrude(height=plate_t) outline(0.6);
        }
        union() {
          // rim (clear of the 12.7 mm wide cell)
          difference() { linear_extrude(height=plate_t) outline(); translate([0,0,-1]) linear_extrude(height=plate_t+2) outline(2.4); }
          // clamping pad on the cell's free end
          hull() for (p = bolts) translate(p) cylinder(d=12, h=plate_t, $fn=48);
          // ribs: along the middle, and a diamond to the middle of each long side
          rib([2, W/2], bolts[1]);
          rib(bolts[1], [L - 2, W/2]);
          for (y = [2, W - 2]) { rib([2, W/2], [L/2, y]); rib([L/2, y], bolts[0]); }
        }
      }
    }
    // two M4 clearance holes, heads sunk into the tray face
    for (p = bolts) translate(p) {
      translate([0, 0, -1]) cylinder(d=4.5, h=plate_t+2, $fn=32);
      translate([0, 0, -1]) cylinder(d=8, h=3.6, $fn=48);
    }
  }
}
mat_scale() mount();
