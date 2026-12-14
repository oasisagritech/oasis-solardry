// SolarDry: mount that holds one sample tray on a load cell, keeping the rest of the rack off it
// CAD drafted. Rendered to STL; not sliced or printed. Check every dimension against the real part first.
tray_w = 300;    // mm, sample tray width (measure yours)
cell_l = 80; cell_w = 13; cell_t = 13;   // mm, bar load cell (measure yours)
plate_t = 5;
module mount() {
  difference() {
    cube([cell_l + 40, 40, plate_t]);
    // two bolt holes
    translate([12, 20, -1]) cylinder(d=4.2, h=plate_t+2, $fn=24);
    translate([cell_l + 28, 20, -1]) cylinder(d=4.2, h=plate_t+2, $fn=24);
  }
}
mount();
