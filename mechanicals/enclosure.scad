// printer-sidekick enclosure, prototype. Board plan: tools/board.py, hardware/assembly.md.
// Print file: python3 -I tools/enclosure_3mf.py -> mechanicals/enclosure.3mf (base and lid as two objects).
// Origin: centre of hole A1 on the main board's top face; x along the columns (A..T), y along the rows (1..14), z up.
// The panel stands against the front wall (y min), its connectors out through windows.
// part = "base" | "lid" (each in print orientation) | "print" (both, side by side: preview) | "assembly"
// | "open" (base, lid off, parts inside: opaque walls) | "open_ghost" (same, see-through walls).
// The lid is flipped for printing with rotate([180, 0, 0]) (never mirror()).

part = "assembly";

P = 2.54;
// main board: pad-per-hole perfboard 60 x 40 mm, 20 x 14 holes, 1.0 mm holes. Grid measured 2026-12-08: column A
// 6.0 mm from its edge, column T 5.5 mm, rows 1 and 14 ~3.5 mm from theirs. Corner holes Ø2 mm, centres 3 mm from
// both edges at the A corners, 2.7 mm at the T corners: unused (the corner posts pocket the corners).
main0 = [-6.0, -3.5];                       // board corner (hole A1 at the origin)
main = [6.0 + 19 * P + 5.5, 3.5 + 13 * P + 3.5, 1.5];   // 59.76 x 40.02 from the margins; 1.5 mm thick (measured)

wall = 2;
floor_t = 2;
standoff = 4;                               // copper side clearance (trimmed leads, buses, wires leaving)
above = 19;                                 // MEASURE. IRLZ44N standing: leads ~2 mm + 15.24 mm body and tab
zf = -main[2] - standoff;                   // floor top
zb = zf - floor_t;                          // outside bottom

// Panel: perfboard 80 x 20 mm, 28 x 6 holes, standing on the floor between two rails, outer face toward the
// front wall. Position k (letter A..AB, A = 1, printed along the top long edge) at x = (20 - k) * P; row n (1..6,
// printed on the short edge, 6 next to A: 1 = bottom on the floor) at z = pz0 + (n - 1) * P. Printed on both faces, mirrored.
// Grid measured 2026-12-08: hole A 5.5 mm from its short edge, row 1 3.5 mm from its long edge (taken as the floor edge).
panel = [80, 1.6, 20];                      // 1.6 mm thick (measured); corner holes Ø2 mm, centres 2 mm from the edges: unused (rails and lid blocks hold it)
panel_y = -17.6;                            // outer face; F1 on the inner face reaches ~19 mm toward the main board, over Q3's side
panel_gap = 1.2;                            // MEASURE. outer face to the wall: solder joints, leads trimmed flush
px0 = 19 * P + 5.5 - panel[0];             // board corner (AB end): hole A (x = 19 P) 5.5 mm from the A edge
pz0 = zf + 3.5;                             // row 1
// outer-face parts (tools/board.py PANEL): [first position, last position, row of the pins, body along the
// panel, body across the pin line, body out of the panel face, room above the body in the window, lid label]
// J1 TE 282837-2 screw terminal 5.08 mm (datasheets/fiche-technique-1421684-...): 10.16 x 8.2 x 10.0 mm, pin line
// 3.30 mm from the back face, 4.90 from the wire-entry face (wire opening ~1.5-5 mm out of the panel face, read off the
// drawing). Screws on the front face, outside the box. Turned 90 deg: pins stacked at position 3 (+ row 3, - row 1),
// wire entry toward +x, so the body is 8.2 along x (centre 0.8 mm right of the pin line) and 10.16 across, centred on
// row 2. Its window runs on through the front-right corner of the box: the wires come in flat along +x.
J1 = [3, 3, 2, 8.2, 10.16, 10, 0, "12V IN +TOP"];
// Molex 47053-1000 (datasheets/470531000_sd.pdf): 10.20 x 5.84 x 7.50 mm, pin line 2.16 mm from the peg side,
// 3.68 mm from the lock side. Window centred on the pin line: across = 2 x 3.68.
FAN_HDR = [10.2, 2 * (5.84 - 2.16), 7.5, 0];
// JST-XH 2-pin, measured 2026-12-08: 7.4 x 5.9 x 7 mm, pins 0.62 mm square, pin line 2.25 mm from the latch side,
// 9.75 mm high with the plug in. The window is centred on the pin line: across = 2 x 3.65 fits the latch up or down.
XH2 = [7.4, 2 * (5.9 - 2.25), 7, 0];
CONN = [J1,
        concat([5, 8, 2], FAN_HDR, ["FAN 1"]), concat([10, 13, 2], FAN_HDR, ["FAN 2"]),
        concat([15, 16, 2], XH2, ["LIGHT 1A MAX"]),
        concat([18, 19, 2], XH2, ["TEMP 1"]), concat([21, 22, 2], XH2, ["TEMP 2"]), concat([24, 25, 2], XH2, ["TEMP 3"])];
function c_x(c) = (20 - (c[0] + c[1]) / 2) * P + (c == J1 ? (4.9 - 3.3) / 2 : 0);   // body centre along x
function c_z(c) = pz0 + (c[2] - 1) * P;               // pin line height

// Nano type board (ATmega328P + CH340G) on 15-pin female headers in rows 8 and 14, columns F..T, micro-USB toward
// the right wall. Board 18.30 x 43.85 x 1.50 mm, USB 1.5 mm past it (measured 2026-12-06 and 2026-12-08: ATmega328P,
// 16 MHz; CH340 1.68 mm below the PCB, nothing under it).
nano = [43.85, 18.3, 1.5];
nano_z = 8.5;                               // Nano PCB underside above the main board top face (female header, ~8.5 measured)
nano_c = [12 * P, 10 * P];                  // pin field centre: columns F..T, rows 8..14
usb_out = 1.5;                              // micro-USB socket past the Nano edge (measured)
usb_open = [15, 11];                        // plug overmold (cable-dependent, ~11 x 7 assumed) + >= 2 mm all round
usb_axis = nano[2] + 3.0 / 2;               // socket axis above the Nano PCB underside (socket 3.0 mm high, measured)

// F1 resettable fuse (RGEF300 class) standing on the panel inner face, leads in rows 4 and 6 at position 1 (x = 19 P),
// disc perpendicular to the panel: [thickness along x, width along z, height out of the inner face]. The height counts
// from the leads' seating kink (datasheet dimension B), so it includes the leads between the inner face and the disc.
ptc = [3.0, 11.4, 19.3];                    // MEASURE (datasheet FRU300 max 3.0 x 11.4 x 17.3; Conrad FRG300-16F listing 19.3 high). Its tip must stay clear of Q3 (front face y 5.27)

// IRLZ44N standing: Q4 leads B4 C4 D4 (reverse polarity), Q2 H4 I4 J4 (fan 1), Q1 M4 N4 O4 (light), Q3 R4 S4 T4 (fan 2)
to220 = [10.54, 4.69, 15.24];               // MEASURE (datasheet maximums; 10.5 wide measured)
to220_z = 2;                                // body bottom above the board
Q = [[2 * P, 3 * P], [8 * P, 3 * P], [13 * P, 3 * P], [18 * P, 3 * P]];

in0 = [px0 - 0.5, panel_y - panel_gap];
in1 = [max(main0[0] + main[0], px0 + panel[0]) + 0.5, main0[1] + main[1] + 0.5];
H = floor_t + standoff + main[2] + above;   // base height
o0 = in0 - [wall, wall];
o1 = in1 + [wall, wall];

// cable-tie guide for the PSU cable leaving J1's corner notch and turning back along the right wall: a vertical tunnel
// between the wall and a 2 mm bridge, open top and bottom (no overhang), for ties up to 3.6 mm wide; walls 2 mm
tie = [1.8, 4, 10];                         // tunnel across (x), tunnel along the wall (y), block height
tie_y = o0[1] + 12;                         // tunnel centre

// lid screws: M2.5 x 10 flat head (1 mm high), self-tapping into a pillar merged with the walls, head flush in a counterbore. Back-left corner, and
// the right wall in front of the main board: F1 fills the inside of the front-right corner, the main board and the
// Nano the back-right one, the panel's NTC parts the front-left one.
screw_d = [2.2, 2.8, 4.9];                  // pilot in the pillar, clearance in the lid, counterbore (head Ø4.5, user from memory: MEASURE)
screw_head = 1.0;                           // head height (user, 2026-12-09)
screw_r = 3;                                // pillar radius
SCREWS = [[in0[0] + 2, in1[1] - 2], [in1[0] - 1.3, -11]];

module box(a, b, z0, z1) translate([a[0], a[1], z0]) cube([b[0] - a[0], b[1] - a[1], z1 - z0]);

module base() {
    difference() {
        union() {
            difference() {
                box(o0, o1, zb, zb + H);
                box(in0, in1, zf, zb + H + 1);
            }
            // main board: corner posts with a pocket holding the board corner
            for (c = [[0, 0], [1, 0], [0, 1], [1, 1]]) {
                p = [main0[0] + c[0] * main[0], main0[1] + c[1] * main[1]];
                intersection() {
                    box(o0, o1, zb, zb + H);
                    difference() {
                        translate([p[0] - 2.2, p[1] - 2.2, zb]) cube([4.4, 4.4, floor_t + standoff + main[2]]);
                        translate([p[0] - (c[0] ? 3 : 0.3), p[1] - (c[1] ? 3 : 0.3), -main[2]])
                            cube([3.3, 3.3, 5]);   // the board's corner quadrant
                    }
                }
            }
            // panel: front rail fills the gap to the wall, back rail holds the inner face (below row 1)
            box([px0, in0[1]], [px0 + panel[0], panel_y], zf, zf + 2);
            box([px0, panel_y + panel[1] + 0.2], [px0 + panel[0], panel_y + panel[1] + 2.7], zf, zf + 2);   // 2.5 mm: >= 5 lines
            // cable-tie guide on the right wall's outer face, standing on the bed
            box([o1[0], tie_y - tie[1] / 2 - 2], [o1[0] + tie[0] + 2, tie_y + tie[1] / 2 + 2], zb, zb + tie[2]);
            for (s = SCREWS) intersection() {
                box(o0, o1, zb, zb + H);
                translate([s[0], s[1], zb]) cylinder(r = screw_r, h = H, $fn = 32);
            }
        }
        for (s = SCREWS) translate([s[0], s[1], zb + H - 12]) cylinder(d = screw_d[0], h = 13, $fn = 16);
        // one window per outer-face part: plugs and wires go in from outside, the box stays closed
        for (c = CONN) window(c);
        // a wall strip under 1 mm between two windows cannot print (0.4 mm lines): cut it over their common height
        for (i = [0 : len(CONN) - 2]) let(a = CONN[i], b = CONN[i + 1], gap = w_x0(a) - w_x1(b))
            if (gap > 0 && gap < 1)
                box([w_x1(b) - 0.1, o0[1] - 1], [w_x0(a) + 0.1, in0[1] + 0.1], max(w_z0(a), w_z0(b)), min(w_z1(a), w_z1(b)));
        box([o1[0], tie_y - tie[1] / 2], [o1[0] + tie[0], tie_y + tie[1] / 2], zb - 1, zb + tie[2] + 1);   // tie tunnel
        // USB plug: a notch in the right wall, open to the top, closed by the lid
        translate([in1[0] - 1, nano_c[1] - usb_open[0] / 2, nano_z + usb_axis - usb_open[1] / 2])
            cube([wall + 2, usb_open[0], zb + H - (nano_z + usb_axis - usb_open[1] / 2) + 1]);
    }
}

function w_x0(c) = c_x(c) - c[3] / 2 - 0.5;   // window extents (CONN runs toward -x)
function w_x1(c) = c == J1 ? o1[0] + 1 : c_x(c) + c[3] / 2 + 0.5;
function w_z0(c) = c_z(c) - c[4] / 2 - 0.5;
function w_z1(c) = c_z(c) + c[4] / 2 + 0.5 + c[6];
// J1's body reaches below the front rail's top: its window cuts the rail too, up to the panel face
module window(c) box([w_x0(c), o0[1] - 1], [w_x1(c), c == J1 ? panel_y : in0[1] + 0.1], w_z0(c), w_z1(c));

label_depth = 0.6;
label_h = 3.6;                              // cap height; connectors are 7.6 mm apart at the closest

module labels() {
    z = zb + H + 2 - label_depth;
    for (c = CONN) translate([c_x(c), o0[1], z]) linear_extrude(label_depth + 1) {
        translate([0, 1.5]) polygon([[0, 0], [-2.2, 3.5], [2.2, 3.5]]);   // arrow to the front wall
        translate([0, 6.5]) rotate(90)
            text(c[7], size = label_h, font = "Liberation Sans:style=Bold", valign = "center");
    }
    translate([o1[0], nano_c[1], z]) linear_extrude(label_depth + 1) {
        translate([-1.5, 0]) polygon([[0, 0], [-3.5, -2.2], [-3.5, 2.2]]);   // arrow to the USB notch
        translate([-6.5, 0]) text("USB", size = label_h, font = "Liberation Sans:style=Bold", halign = "right", valign = "center");
    }
}

module lid() {
    lip = 3;
    difference() {
        lid_body(lip);
        labels();
        for (s = SCREWS) translate([s[0], s[1], zb + H]) {
            translate([0, 0, -1]) cylinder(d = screw_d[1], h = 4, $fn = 16);
            translate([0, 0, 2 - screw_head - 0.1]) cylinder(d = screw_d[2], h = screw_head + 1, $fn = 32);   // head flush
        }
    }
}

module lid_body(lip) {
    top = zb + H;
    union() {
        box(o0, o1, top, top + 2);
        difference() {                           // locating lip inside the walls
            box(in0 + [0.3, 0.3], in1 - [0.3, 0.3], top - lip, top);
            box(in0 + [2.3, 2.3], in1 - [2.3, 2.3], top - lip - 1, top + 1);   // 2 mm wide: 1.2 sliced to 2 lines
            // gap in front of the USB notch
            box([in1[0] - 3, nano_c[1] - usb_open[0] / 2 - 1], [in1[0] + 1, nano_c[1] + usb_open[0] / 2 + 1], top - lip - 1, top + 1);
            for (s = SCREWS) translate([s[0], s[1], top - lip - 1]) cylinder(r = screw_r + 0.3, h = lip + 2, $fn = 32);
        }
        // hold-down pins on main-board holes kept free on the plan (A1, A14, T6)
        for (h = [[0, 1], [0, 14], [19, 6]])
            translate([h[0] * P, (h[1] - 1) * P, 0.2]) {
                cylinder(d = 2, h = top - 0.2, $fn = 16);
                // stiffening fin toward the bare board margin (R21 stands next to A1, Q3 below T6), clear of the
                // board's top 4 mm: a lone 19 mm Ø2 pin snaps off
                translate([h[0] ? 0 : -4, -0.8, 4]) cube([4, 1.6, top - 4.2]);
            }
        // slotted blocks capturing the panel's top edge; back wall 2 mm (0.7 sliced to 1 line), x = 42 keeps clear of F1
        for (x = [-18, 16, 42]) difference() {
            translate([x - 3, panel_y - 1.1, zf + panel[2] - 1.5]) cube([6, panel[1] + 3.2, top - zf - panel[2] + 1.5]);
            translate([x - 4, panel_y - 0.1, zf + panel[2] - 2]) cube([8, panel[1] + 0.2, 2]);
        }
    }
}

// print orientation: top face on the bed
module lid_print() translate([0, 0, zb + H + 2]) rotate([180, 0, 0]) lid();

module ghosts() {
    color("tan", 0.6) translate([main0[0], main0[1], -main[2]]) cube(main);
    color("tan", 0.6) translate([px0, panel_y, zf]) cube(panel);
    for (c = CONN)                           // connector bodies on the outer face
        color("white") translate([c_x(c) - c[3] / 2, panel_y - c[5], c_z(c) - c[4] / 2]) cube([c[3], c[5], c[4]]);
    color("orange") translate([19 * P - ptc[0] / 2, panel_y + panel[1], pz0 + 4 * P - ptc[1] / 2])
        cube([ptc[0], ptc[2], ptc[1]]);       // F1 on the inner face, centred on row 5
    for (r = [8, 14])                        // Nano female headers, columns F..T
        color("dimgray") translate([5 * P - P / 2, (r - 1) * P - P / 2, 0]) cube([15 * P, P, nano_z]);
    color("steelblue", 0.6) translate([nano_c[0] - nano[0] / 2, nano_c[1] - nano[1] / 2, nano_z]) cube(nano);
    color("silver") translate([nano_c[0] + nano[0] / 2 + usb_out - 5.9, nano_c[1] - 7.65 / 2, nano_z + nano[2]]) cube([5.9, 7.65, 3.0]);
    for (q = Q) color("black") translate([q[0] - to220[0] / 2, q[1] - to220[1] / 2, to220_z]) cube(to220);
}

ptc_tip_y = panel_y + panel[1] + ptc[2];
q3_front_y = Q[3][1] - to220[1] / 2;
echo(ptc_tip_y = ptc_tip_y, q3_front_y = q3_front_y);
assert(ptc_tip_y < q3_front_y - 1, "F1 tip within 1 mm of Q3: re-check ptc against the received part");
echo(outside_mm = [o1[0] - o0[0] + tie[0] + 2, o1[1] - o0[1], H + 2]);   // x includes the tie guide

if (part == "base") translate([0, 0, -zb]) base();
else if (part == "lid") lid_print();
else if (part == "print") {                 // lid right of the base, same y range
    translate([0, 0, -zb]) base();
    translate([o1[0] - o0[0] + 5, o0[1] + o1[1], 0]) lid_print();
}
else if (part == "open") { color("lightgray") base(); ghosts(); }
else if (part == "open_ghost") { %base(); ghosts(); }
else { base(); lid(); ghosts(); }
