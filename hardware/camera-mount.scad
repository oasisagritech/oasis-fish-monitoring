// SPDX-License-Identifier: CERN-OHL-P-2.0
// Copyright (c) 2026 Hicham Haddad (Oasis Agritech)
// Fish monitor camera mount — parametric OpenSCAD model. Units mm.
// Holds a Raspberry Pi 4 and Camera Module 3 at a fixed distance from the tank glass,
// clamped to the tank rim so framing is identical in every session.
// Parts: "case" (Pi + camera box), "lid", "arm", "clamp", "all".
// For beds under 300 mm print "arm_a" and "arm_b" instead of "arm": a spigot joins them.
// Print in PETG, 0.2 mm, 4 walls, 30 % infill.

// ---------- material profile: https://oasisagritech.org/designs/print-guide/ ----------
// Starting values, not print-tested. Export mating parts with the same profile.
material_profile = "PLA_BENCH";  // "PLA_BENCH" (geometry as drawn) | "PETG_FIELD" | "ASA_FIELD"
shrink_comp = -1;                // added size in percent; -1 = profile value (ASA 0.3, others 0)
fit_clearance = -1;              // added radial clearance in mm on sliding and snap fits; -1 = profile value
mat_shrink = shrink_comp >= 0 ? shrink_comp : material_profile == "ASA_FIELD" ? 0.3 : 0;
mat_fit = fit_clearance >= 0 ? fit_clearance : material_profile == "ASA_FIELD" ? 0.2 : material_profile == "PETG_FIELD" ? 0.1 : 0;
assert(material_profile == "PLA_BENCH" || material_profile == "PETG_FIELD" || material_profile == "ASA_FIELD", "unknown material_profile");
module mat_scale() { scale((1 + mat_shrink / 100) * [1, 1, 1]) children(); }
part = "all";

glass_thickness = 10;    // tank wall; the clamp fits glass_thickness ± 2 mm with the thumb screw
standoff = 300;          // camera-to-glass distance (arm length). Keep it fixed for every session.
drop = 150;              // camera height below the rim
arm_split = 150;         // where "arm" is cut into "arm_a" (with the elbow) and "arm_b"
spigot = 30;             // length of the joint inside arm_a
pi = [85, 56];           // Raspberry Pi 4 board
pi_holes = [58, 49];
cam_holes = [21, 12.5];  // Camera Module 3, M2
wall = 2.5;
$fn = 40;

// ---- revision 3 helpers ----
// box with rounded vertical edges and a 0.6 mm chamfer on the bed edge (outer shells only)
module rbox_ch(size, r, ch = 0.6) {
  hull() for (x = [r, size[0] - r], y = [r, size[1] - r]) translate([x, y, 0]) {
    cylinder(r1 = r - ch, r2 = r, h = ch);
    translate([0, 0, ch]) cylinder(r = r, h = size[2] - ch);
  }
}
module rr2d(w, d, r) { hull() for (x = [r, w - r], y = [r, d - r]) translate([x, y]) circle(r = r); }

module case_body() {
  inner = [pi[0] + 6, pi[1] + 6, 30];
  difference() {
    union() {
      difference() {
        rbox_ch(inner + [2 * wall, 2 * wall, wall], wall);   // revision 3: rounded corners, bed chamfer
        translate([wall, wall, wall]) cube(inner + [0, 0, 1]);
      }
      // arm socket outside the back wall, clear of the board and the vents
      translate([75, inner[1] + 2 * wall - 0.5, 0]) linear_extrude(height = 30) rr2d(17, 16.5, 1.5);
      for (dx = [0, pi_holes[0]], dy = [0, pi_holes[1]])
        translate([wall + 3 + 3.5 + dx, wall + 3 + 3.5 + dy, wall]) { cylinder(d = 6, h = 5); cylinder(d1 = 9, d2 = 6, h = 1.5); }
    }
    // camera window on the front face (faces the glass)
    translate([inner[0] / 2 + wall, -1, wall + 16]) rotate([-90, 0, 0]) cylinder(d = 10, h = wall + 2);
    for (sx = [-1, 1], sy = [-1, 1])
      translate([inner[0] / 2 + wall + sx * cam_holes[0] / 2, -1, wall + 16 + 2.5 + sy * cam_holes[1] / 2]) rotate([-90, 0, 0]) cylinder(d = 2.2, h = wall + 2);
    // USB-C and probe lead slot on the side
    translate([-1, wall + 8, wall + 4]) cube([wall + 2, 14, 8]);
    translate([-1, wall + 30, wall + 4]) cube([wall + 2, 8, 6]);
    // arm socket bore (12.3 mm square, 27 mm deep) and M3 pinch screw
    translate([77.35, inner[1] + 2 * wall + 1.5, 3]) cube([12.3, 12.3, 30]);
    translate([83.5, inner[1] + 2 * wall + 12, 22]) rotate([-90, 0, 0]) cylinder(d = 2.6, h = 6);
    // ventilation (rounded slots, same openings)
    for (i = [0:5]) translate([20 + i * 9, inner[1] + wall - 1, wall + 12]) rotate([-90, 0, 0]) translate([0, -14, 0])
      linear_extrude(height = wall + 2) rr2d(4, 14, 1);
    for (dx = [0, pi_holes[0]], dy = [0, pi_holes[1]])
      translate([wall + 3 + 3.5 + dx, wall + 3 + 3.5 + dy, wall]) cylinder(d = 2.4, h = 6);
  }
}

module lid() {
  difference() {
    hull() {   // revision 3: rounded corners to match the case, 0.4 mm bed chamfer
      translate([0.4, 0.4, 0]) linear_extrude(height = 0.4) rr2d(pi[0] + 6 + 2 * wall - 0.8, pi[1] + 6 + 2 * wall - 0.8, wall - 0.4);
      translate([0, 0, 0.4]) linear_extrude(height = 1.6) rr2d(pi[0] + 6 + 2 * wall, pi[1] + 6 + 2 * wall, wall);
    }
  }
}

module arm() {
  // square tube: vertical drop then horizontal standoff (revision 3: 1 mm rounded outer edges; flats still key in the square sockets)
  difference() { linear_extrude(height = drop) rr2d(12, 12, 1); translate([2, 2, -1]) cube([8, 8, drop + 2]); }
  difference() {
    translate([0, 0, drop - 12]) rotate([-90, 0, 0]) translate([0, -12, 0]) linear_extrude(height = standoff) rr2d(12, 12, 1);
    translate([2, 2, drop - 10]) cube([8, standoff, 8]);    // bore joins the drop tube (no sealed pocket at the elbow)
    translate([2, 2, -1]) cube([8, 8, drop - 1]);
  }
}

// The arm in two pieces. arm_b carries a square spigot that slides into the bore of arm_a;
// an M3 screw through the top of arm_a pinches it, like the other joints.
module arm_a() {
  difference() {
    intersection() { arm(); translate([-1, -1, -1]) cube([14, arm_split + 1, drop + 2]); }
    translate([6, arm_split - spigot / 2, drop - 3]) cylinder(d = 2.6, h = 4);
  }
}
module arm_b() {
  side = 8 - 0.3 - 2 * mat_fit;   // sliding fit in the 8 mm bore
  intersection() { arm(); translate([-1, arm_split, drop - 13]) cube([14, standoff, 14]); }
  translate([6 - side / 2, arm_split - spigot, drop - 6 - side / 2]) cube([side, spigot + 0.1, side]);
  translate([1.9, arm_split, drop - 10.1]) cube([8.2, spigot, 8.2]);   // fills the bore behind the spigot
}

module clamp() {
  gap = glass_thickness + 4;
  // revision 3: jaws taper from 30 mm at the bridge to 20 mm at the tip, rounded tips
  module jaw_2d() {
    hull() {
      translate([0, 7]) square([30, 1]);
      for (x = [10, 20]) translate([x, -34]) circle(r = 5);
      translate([5, -40]) square([20, 0.01]);
    }
  }
  difference() {
    union() {
      cube([30, gap + 12, 8]);                 // top bridge over the rim
      for (y = [0, gap + 6]) translate([0, y + 6, 0]) rotate([90, 0, 0]) linear_extrude(height = 6) jaw_2d();
      translate([6.5, -20, 0]) linear_extrude(height = 17) rr2d(17, 20.01, 1);   // socket for the end of the arm
    }
    translate([15, gap + 2, -25]) rotate([-90, 0, 0]) cylinder(d = 4.4, h = 20); // M4 thumb screw
    translate([15, gap + 9.5, -25]) rotate([-90, 0, 0]) cylinder(d = 8.1, h = 3.4, $fn = 6); // nut trap
    translate([8.85, -21, 2.35]) cube([12.3, 19, 12.3]);                        // 12 mm arm, 18 mm engagement
    translate([15, -11, 12]) cylinder(d = 2.6, h = 8);                           // M3 pinch screw
    // lightening window in the outer jaw, above the screw line (pointed top: no bridging)
    translate([0, 7, 0]) rotate([90, 0, 0]) linear_extrude(height = 8)
      hull() { for (x = [11.5, 18.5]) translate([x, -15]) circle(r = 2.5); translate([15, -4]) circle(r = 0.5); }
  }
}

mat_scale() if (part == "case") case_body();
else if (part == "lid") lid();
else if (part == "arm") arm();
else if (part == "arm_a") arm_a();
else if (part == "arm_b") arm_b();
else if (part == "clamp") clamp();
else {
  color("#d9d2c3") case_body();
  color("#24203d") translate([0, 0, 33 + wall]) lid();
  color("#9a96a8") translate([120, 0, 0]) arm();
  color("#2b2559") translate([160, 0, 60]) clamp();
}
