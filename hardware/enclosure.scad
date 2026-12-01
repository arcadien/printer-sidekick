// printer-sidekick enclosure, prototype. Board plan: tools/board.py, hardware/assembly.md.
// Origin: centre of hole A1 on the main board's top face; x along the columns (A..V), y along the rows (1..27), z up.
// part = "base" | "lid" | "print" (both, in print orientation: the 3MF) | "assembly".
// The lid is flipped for printing with rotate([180, 0, 0]) (never mirror()).

part = "assembly";

P = 2.54;
cols = 22; rows = 27;
board = [cols * P, rows * P, 1.6];          // stripboard cut half a pitch beyond the outer holes
b0 = [-P / 2, -P / 2];                      // board corner

wall = 2;
floor_t = 2;
standoff = 4;                               // copper side clearance (trimmed leads)
above = 16;                                 // USB plug of the breakout (axis ~11 mm, overmold 8 mm); Pro Mini ~12.5 mm

// XH panel at 90 degrees, standing on the main board between columns B and C, XH facing out; right-angle header
// with its plastic on the panel's outer face, legs down into column A. MEASURE on the real parts.
panel_x = 3.0;                              // panel outer face (column A = 0, B = 2.54, C = 5.08)
xh_depth = 7;                               // XH body out of the panel face
panel_t = 1.6;
leg_out = 1.0;                              // header long legs trimmed to this past the panel's inner face
panel_z0 = 1.2;                             // panel bottom edge above the main board top face
xh_z = panel_z0 + P / 2 + 2 * P;            // XH pins in the panel's 3rd row
xh_h = 5.75;                                // XH body across the pin line (vertical on the panel)
xh_first = 1; xh_last = 26;                 // panel positions of the first and last XH pin
cl = [0.5, 1.0, 1.5];                       // clearance beyond the board edge: left, right, y (J1 body overhangs 1.2 mm)

// CH340 breakout on the Pro Mini FTDI header, past the top edge. MEASURE on the real breakout.
promini_over = 2.5;                         // Pro Mini beyond the board edge
bo_len = 36;                                // header pins to the end of the USB connector
bo_w = 18;
bo_bottom = 8;                              // breakout PCB underside above the board top face
usb_open = [12, 8];                         // plug overmold, not the socket
usb_axis = 3.1;                             // socket axis above the breakout PCB underside
bo_x = 14 * P;                              // centre between Pro Mini columns L and R (column O)

function hx(c) = c * P;                     // column index, A = 0
function hy(r) = (r - 1) * P;               // row number, 1 = bottom

zb = -board[2] - standoff - floor_t;        // outside bottom
in0 = [b0[0] - cl[0], b0[1] - cl[2]];
in1 = [b0[0] + board[0] + cl[1], b0[1] + board[1] + promini_over + bo_len];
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
            // rest under the breakout (not a clamp: 0.5 mm gap)
            translate([bo_x - 4, b0[1] + board[1] + promini_over + 6, zb])
                cube([8, bo_len - 12, floor_t + standoff + board[2] + bo_bottom - 0.5]);
        }
        // XH window in the left wall: the plugs go in from outside, the box stays closed
        box([o0[0] - 1, in0[1]], [in0[0] + 1, hy(xh_last) + 4.2], xh_z - xh_h / 2 - 0.5, xh_z + xh_h / 2 + 0.5);
        // USB plug
        translate([bo_x - usb_open[0] / 2, in1[1] - 1, bo_bottom + usb_axis - usb_open[1] / 2]) cube([usb_open[0], wall + 2, usb_open[1]]);
        // mounting holes in the floor, either side of the breakout (M3)
        for (x = [bo_x - 15, bo_x + 15]) translate([x, in1[1] - 8, zb - 1]) cylinder(d = 3.4, h = floor_t + 2, $fn = 24);
    }
}

module lid() {
    lip = 3;
    union() {
        box(o0, o1, zb + H, zb + H + 2);
        difference() {                           // locating lip inside the walls
            box(in0 + [0.3, 0.3], in1 - [0.3, 0.3], zb + H - lip, zb + H);
            box(in0 + [1.5, 1.5], in1 - [1.5, 1.5], zb + H - lip - 1, zb + H + 1);
            // gap in front of the USB opening
            box([bo_x - usb_open[0] / 2 - 1, in1[1] - 3], [bo_x + usb_open[0] / 2 + 1, in1[1] + 1], zb + H - lip - 1, zb + H + 1);
        }
        // hold-down pins on holes kept free on the board plan (D1, J27, V1, V27), clear of the panel and XH bodies
        for (h = [[3, 1], [9, rows], [cols - 1, 1], [cols - 1, rows]])
            translate([hx(h[0]), hy(h[1]), 0.2]) cylinder(d = 2, h = zb + H - 0.2, $fn = 16);
    }
}

// print orientation: top face on the bed
module lid_print() translate([0, 0, zb + H + 2]) rotate([180, 0, 0]) lid();

module ghosts() {
    color("tan", 0.6) translate([b0[0], b0[1], -board[2]]) cube(board);
    color("tan", 0.6) translate([panel_x, b0[1], panel_z0]) cube([panel_t, board[1] - P, 4 * P]);
    for (c = [[hy(2), 9.9], [hy(25.5), 7.4]])   // J1 (XH-3) and J8 (XH-2), the panel ends
        color("white") translate([panel_x - xh_depth, c[0] - c[1] / 2, xh_z - xh_h / 2]) cube([xh_depth, c[1], xh_h]);
    // header long legs through the panel's 1st row, trimmed to leg_out past its inner face
    for (r = [1, 2, 3, 5, 6, 8, 9, 11, 12, 13, 14, 16, 17, 19, 20, 22, 23, 25, 26])
        color("gold") translate([-1, hy(r) - 0.32, panel_z0 + P / 2 - 0.32]) cube([panel_x + panel_t + leg_out + 1, 0.64, 0.64]);
    color("steelblue", 0.6) translate([hx(11) - 1.5, hy(16) - 1.5, 8.5]) cube([hx(17) - hx(11) + 3, hy(27) - hy(16) + 3 + promini_over, 1.6]);
    color("purple", 0.6) translate([bo_x - bo_w / 2, b0[1] + board[1] + promini_over, bo_bottom]) cube([bo_w, bo_len, 1.6]);
}

echo(outside_mm = [o1[0] - o0[0], o1[1] - o0[1], H + 2]);

if (part == "base") translate([0, 0, -zb]) base();
else if (part == "lid") lid_print();
else if (part == "print") { translate([0, 0, -zb]) base(); translate([o1[0] - o0[0] + 5, 0, 0]) lid_print(); }
else { base(); lid(); ghosts(); }
