// printer-sidekick enclosure, prototype. Board plan: tools/board.py, hardware/assembly.md.
// Print file: python3 -I tools/enclosure_3mf.py -> mechanicals/enclosure.3mf (base and lid as two objects).
// Origin: centre of hole A1 on the main board's top face; x along the columns (A..V), y along the rows (1..30), z up.
// part = "base" | "lid" (each in print orientation) | "print" (both, side by side: preview) | "assembly"
// | "open" (base, lid off, parts inside: opaque walls) | "open_ghost" (same, see-through walls).
// The lid is flipped for printing with rotate([180, 0, 0]) (never mirror()).

part = "assembly";

P = 2.54;
cols = 22; rows = 30;
board = [cols * P, rows * P, 1.6];          // stripboard cut half a pitch beyond the outer holes
b0 = [-P / 2, -P / 2];                      // board corner

wall = 2;
floor_t = 2;
standoff = 4;                               // copper side clearance (trimmed leads)
above = 16;                                 // MEASURE. Nano top ~13 mm (USB, reset button); micro-USB plug axis ~11.5 mm

// XH panel at 90 degrees, standing on the main board between columns B and C, XH facing out; right-angle header
// with its plastic on the panel's outer face, legs down into column A. MEASURE on the real parts.
panel_x = 3.0;                              // MEASURE. panel outer face (column A = 0, B = 2.54, C = 5.08)
xh_depth = 7;                               // XH body out of the panel face
panel_t = 1.6;
leg_out = 1.0;                              // header long legs trimmed to this past the panel's inner face
panel_z0 = 1.2;                             // MEASURE. panel bottom edge above the main board top face
xh_z = panel_z0 + P / 2 + 2 * P;            // XH pins in the panel's 3rd row
xh_h = 5.75;                                // XH body across the pin line (vertical on the panel)
xh_first = 1; xh_last = 26;                 // panel positions of the first and last XH pin
cl = [0.5, 1.0, 1.5];                       // clearance beyond the board edge: left, right, y (J1 body overhangs 1.2 mm)

// Nano type board (ATmega328P + CH340G) on 15-pin female headers, columns L and R, rows 16-30, micro-USB at the top
// end on its upper face. Board 18.30 x 43.85 mm, USB 1.5 mm past it (parts-inventory, Nano, measured 2026-12-06).
// USB socket 7.65 x 5.9 x 2.8 mm: from the parts-inventory CH340G adapter entry (same socket assumed).
nano = [18.3, 43.85, 1.6];
nano_z = 8.5;                               // Nano PCB underside above the board top face (female header). MEASURE
nano_y0 = 22 * 2.54 - nano[1] / 2;          // pins centred on row 23
usb_out = 1.5;                              // micro-USB socket past the Nano edge
usb_open = [12, 8];                         // plug overmold, not the socket. MEASURE
usb_axis = 3.0;                             // socket axis above the Nano PCB underside (1.6 + 2.8 / 2). MEASURE
usb_x = 14 * P;                             // centre between Nano columns L and R (column O)

function hx(c) = c * P;                     // column index, A = 0
function hy(r) = (r - 1) * P;               // row number, 1 = bottom

zb = -board[2] - standoff - floor_t;        // outside bottom
in0 = [b0[0] - cl[0], b0[1] - cl[2]];
in1 = [b0[0] + board[0] + cl[1], max(b0[1] + board[1] + cl[2], nano_y0 + nano[1] + usb_out + 0.3)];
H = floor_t + standoff + board[2] + above;  // base height
o0 = in0 - [wall, wall];
o1 = in1 + [wall, wall];

module box(a, b, z0, z1) translate([a[0], a[1], z0]) cube([b[0] - a[0], b[1] - a[1], z1 - z0]);

module base() {
    difference() {
        union() {
            difference() {
                box(o0, o1, zb, zb + H);
                box(in0, in1, zb + floor_t, zb + H + 1);
            }
            // corner posts with a pocket holding the board corner
            for (c = [[0, 0], [1, 0], [0, 1], [1, 1]]) {
                p = [b0[0] + c[0] * board[0], b0[1] + c[1] * board[1]];
                intersection() {
                    box(o0, o1, zb, zb + H);
                    difference() {
                        translate([p[0] - 2.2, p[1] - 2.2, zb]) cube([4.4, 4.4, floor_t + standoff + board[2]]);
                        translate([p[0] - (c[0] ? 3 : 0.3), p[1] - (c[1] ? 3 : 0.3), -board[2]])
                            cube([3.3, 3.3, 5]);   // the board's corner quadrant
                        // relief under hole A1: J1 header leg, its solder joint and trimmed lead
                        if (c == [0, 0]) translate([0, 0, -board[2] - 3]) cylinder(d = 2.6, h = 3.1, $fn = 20);
                    }
                }
            }
        }
        // XH window in the left wall: the plugs go in from outside, the box stays closed
        box([o0[0] - 1, in0[1]], [in0[0] + 1, hy(xh_last) + 4.2], xh_z - xh_h / 2 - 0.5, xh_z + xh_h / 2 + 0.5);
        // USB plug: a notch open to the top (a closed hole would leave a 0.5 mm bridge under the lid), closed by the lid
        translate([usb_x - usb_open[0] / 2, in1[1] - 1, nano_z + usb_axis - usb_open[1] / 2])
            cube([usb_open[0], wall + 2, zb + H - (nano_z + usb_axis - usb_open[1] / 2) + 1]);
    }
}

// connector labels engraved in the lid top: [first panel position, pin count, text] (tools/board.py PANEL)
XH = [[1, 3, "12V IN"], [5, 2, "LIGHT 1  1A MAX"], [8, 2, "LIGHT 2  1A MAX"], [11, 4, "FAN"],
      [16, 2, "TEMP 1"], [19, 2, "TEMP 2"], [22, 2, "TEMP 3"], [25, 2, "TEMP 4"]];
label_depth = 0.6;
label_h = 3.6;                               // cap height; connectors are 7.6 mm apart at the closest

module labels() {
    z = zb + H + 2 - label_depth;
    for (j = XH) translate([o0[0], hy(j[0] + (j[1] - 1) / 2), z]) linear_extrude(label_depth + 1) {
        translate([1.5, 0]) polygon([[0, 0], [3.5, -2.2], [3.5, 2.2]]);   // arrow to the XH edge
        translate([6, 0]) text(j[2], size = label_h, font = "Liberation Sans:style=Bold", valign = "center");
    }
    translate([usb_x, o1[1] - 1.5, z]) linear_extrude(label_depth + 1) {
        translate([0, 0]) polygon([[0, 1], [-2.2, -2.5], [2.2, -2.5]]);   // arrow to the USB notch
        translate([0, -3]) text("USB", size = label_h, font = "Liberation Sans:style=Bold", halign = "center", valign = "top");
    }
}

module lid() {
    lip = 3;
    difference() { lid_body(lip); labels(); }
}

module lid_body(lip) {
    union() {
        box(o0, o1, zb + H, zb + H + 2);
        difference() {                           // locating lip inside the walls
            box(in0 + [0.3, 0.3], in1 - [0.3, 0.3], zb + H - lip, zb + H);
            box(in0 + [1.5, 1.5], in1 - [1.5, 1.5], zb + H - lip - 1, zb + H + 1);
            // gap in front of the USB opening
            box([usb_x - usb_open[0] / 2 - 1, in1[1] - 3], [usb_x + usb_open[0] / 2 + 1, in1[1] + 1], zb + H - lip - 1, zb + H + 1);
        }
        // hold-down pins on holes kept free on the board plan (D1, J30, V1, V30), clear of the panel and XH bodies
        for (h = [[3, 1], [9, rows], [cols - 1, 1], [cols - 1, rows]])
            translate([hx(h[0]), hy(h[1]), 0.2]) cylinder(d = 2, h = zb + H - 0.2, $fn = 16);
    }
}

// print orientation: top face on the bed
module lid_print() translate([0, 0, zb + H + 2]) rotate([180, 0, 0]) lid();

module ghosts() {
    color("tan", 0.6) translate([b0[0], b0[1], -board[2]]) cube(board);
    color("tan", 0.6) translate([panel_x, b0[1], panel_z0]) cube([panel_t, 26 * P, 4 * P]);   // 26 positions
    // J1..J8: [first panel position, pin count] (tools/board.py PANEL); XH body 2.5 mm per pin + 2.4 mm
    for (j = [[1, 3], [5, 2], [8, 2], [11, 4], [16, 2], [19, 2], [22, 2], [25, 2]]) let(w = 2.5 * j[1] + 2.4)
        color("white") translate([panel_x - xh_depth, hy(j[0] + (j[1] - 1) / 2) - w / 2, xh_z - xh_h / 2]) cube([xh_depth, w, xh_h]);
    // header long legs through the panel's 1st row, trimmed to leg_out past its inner face
    for (r = [1, 2, 3, 5, 6, 8, 9, 11, 12, 13, 14, 16, 17, 19, 20, 22, 23, 25, 26])
        color("gold") translate([-1, hy(r) - 0.32, panel_z0 + P / 2 - 0.32]) cube([panel_x + panel_t + leg_out + 1, 0.64, 0.64]);
    for (c = [11, 17])                       // Nano female headers, columns L and R, rows 16-30
        color("dimgray") translate([hx(c) - P / 2, hy(16) - P / 2, 0]) cube([P, 15 * P, nano_z]);
    color("steelblue", 0.6) translate([usb_x - nano[0] / 2, nano_y0, nano_z]) cube(nano);
    color("silver") translate([usb_x - 7.65 / 2, nano_y0 + nano[1] - 5.9 + usb_out, nano_z + nano[2]]) cube([7.65, 5.9, 2.8]);
}

echo(outside_mm = [o1[0] - o0[0], o1[1] - o0[1], H + 2]);

if (part == "base") translate([0, 0, -zb]) base();
else if (part == "lid") lid_print();
else if (part == "print") {                 // lid right of the base, same y range
    translate([0, 0, -zb]) base();
    translate([o1[0] - o0[0] + 5, o0[1] + o1[1], 0]) lid_print();
}
else if (part == "open") { color("lightgray") base(); ghosts(); }
else if (part == "open_ghost") { %base(); ghosts(); }
else { base(); lid(); ghosts(); }
