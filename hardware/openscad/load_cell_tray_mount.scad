// SolarDry: mount that holds one sample tray on a load cell, keeping the rest of the rack off it
// CAD drafted. Rendered to STL; not sliced or printed. Check every dimension against the real part first.
// Revision 3 (2026-12-18): 2.4 mm web with a full-height rim, bolt bosses and a diamond of ribs
// (the underside stays flat); rounded corners and chamfered edges. Same size, bolt holes and
// 5 mm height at the bolts.
tray_w = 300;    // mm, sample tray width (measure yours)
cell_l = 80; cell_w = 13; cell_t = 13;   // mm, bar load cell (measure yours)
plate_t = 5;
web_t = 2.4;
eps = 0.05;
L = cell_l + 40; W = 40;
bolts = [[12, 20], [cell_l + 28, 20]];
module rr2d(w, d, r) {   // rounded rectangle, centred (hull of four circles)
  rr = min(r, w/2, d/2);
  hull() for (sx = [-1, 1], sy = [-1, 1]) translate([sx*(w/2 - rr), sy*(d/2 - rr)]) circle(r = rr, $fn=32);
}
module outline(k=0) { translate([L/2, W/2]) rr2d(L - 2*k, W - 2*k, 5 - k); }
module rib(a, b) { hull() for (p = [a, b]) translate(p) cylinder(d=2.4, h=plate_t, $fn=16); }
module mount() {
  difference() {
    union() {
      // web: 0.6 mm chamfer on the bed edge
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
          // rim
          difference() { linear_extrude(height=plate_t) outline(); translate([0,0,-1]) linear_extrude(height=plate_t+2) outline(2.4); }
          // bolt bosses (the clamping faces)
          for (p = bolts) translate(p) cylinder(d=12, h=plate_t, $fn=48);
          // ribs: bolt to bolt, and a diamond to the middle of each long side
          rib(bolts[0], bolts[1]);
          for (p = bolts, y = [2, W - 2]) rib(p, [L/2, y]);
        }
      }
    }
    // two bolt holes
    translate([12, 20, -1]) cylinder(d=4.2, h=plate_t+2, $fn=24);
    translate([cell_l + 28, 20, -1]) cylinder(d=4.2, h=plate_t+2, $fn=24);
  }
}
mount();
