# Assembly: sidekick board

Two stripboards:
- **main board**, 22 × 27 holes (55.9 × 68.6 mm), strips along the rows: Pro Mini, two BS170, resistors, capacitors;
- **XH panel**, 26 × 4 holes (66.0 × 10.2 mm), strips across (vertical once standing): every outside connection is a
  JST-XH on its outer face, so nothing needs the box opened. It stands at 90° on the main board, between columns B
  and C, XH facing out; a right-angle header joins it to column A. Columns B (under the header plastic) and C (under
  the panel) of the main board stay free.

Hole plan of both boards: [`renders/board.svg`](../renders/board.svg) (the panel drawn unfolded next to the main
board, rows aligned; key under the drawing), link cut list: [`renders/board_links.md`](../renders/board_links.md).
Both generated and checked by `python3 -I tools/board.py`: no short, no split net, no shared hole, nothing under a
body (header plastic included), same net on both ends of each header pin. Columns `A..V` from the left of the
component side, rows `1..27` from the bottom; the FTDI end of the Pro Mini is at the top edge.

Before cutting anything, check the Pro Mini silkscreen against the plan: left row (column L, top → bottom) `TXO RXI
RST GND 2 3 4 5 6 7 8 9`, right row (column R) `RAW GND RST VCC A3 A2 A1 A0 13 12 11 10`. A clone with another order
needs the plan regenerated.

## Safety

- **12 V must never reach an analog pin.** J1 (12 V in) is an XH-3 with 12 V on pin 3: its plug cannot go into an
  XH-2 thermistor socket. Each analog pin also has a 10 kΩ series resistor (R11–R14) between it and the divider
  node, so 12 V on a node (wrong plug, or a thermistor's Kapton worn through on the MOSFET tab, which sits at drain
  potential) only pushes ~0.7 mA into the pin's clamp diode.
- The "−" of a light is switched, not ground: never tie it to the PSU −.
- The 1 A fuse sits on the PSU side of the 12 V wire, before anything else.

## XH panel

Panel position k (counted from the main board's bottom edge, row 1) lands on main-board row k. XH headers in the
panel's 3rd row, one strip per position.

| Ref | Positions | Pin 1 → n | Use |
|---|---|---|---|
| J1 | 1–3 | GND, (unused), 12V | 12 V in, XH-3 for keying |
| J2 | 5–6 | 12V, L1− | light 1 (LED strip) |
| J3 | 8–9 | 12V, L2− | light 2 (IR LEDs; their series resistor R10 is on the board) |
| J4 | 11–14 | GND, 12V, TACH, PWM | fan, re-crimped to XH-4 |
| J5 | 16–17 | GND, NTC1 | MOSFET heatsink |
| J6 | 19–20 | GND, NTC2 | housing |
| J7 | 22–23 | GND, NTC3 | bed "−" terminal |
| J8 | 25–26 | GND, NTC4 | spare |

Panel and main board are joined by a right-angle 2.54 mm header: plastic on the panel's outer face, long legs
through the panel's 1st row (soldered on its copper, inner face), short legs down into column A of the main board.
The header is snapped into pieces, one per XH (3, 2, 2, 4, 2, 2, 2, 2 pins), with no pin at the free positions 4, 7,
10, 15, 18, 21, 24. Each XH block is about 3 holes wide per 2 pins, so one hole between two blocks has no XH pin (it
sits in the 0.2 mm gap between the bodies). A header pin there would carry a main-board net (the BS170 gates at 7 and
10, 5 V at 18, 21 and 24) onto an unused panel strip next to an XH strip.

```
panel:   [ XH-3 J1 ]   [XH J2]   [XH J3]   [  XH J4  ]   [XH J5] ...   one closed block per connector
         1  2  3  .    5  6  .   8  9  .   11 12 13 14 .  16 17 .
header:  ■  ■  ■       ■  ■      ■  ■      ■  ■  ■  ■     ■  ■         one piece per XH
board:   column A, rows 1-3, 5-6, 8-9, 11-14, 16-17, ...
```

XH pitch is 2.50 mm on a 2.54 mm grid: fine up to 4 pins.

## Parts

| Ref | Qty | Part | Note |
|---|---|---|---|
| — | 1 | stripboard 22 × 27 holes | main board |
| — | 1 | stripboard 26 × 4 holes | XH panel |
| U1 | 1 | Arduino Pro Mini, ATmega328P, 5 V / 16 MHz | check the chip marking (an ATmega168 has too little flash) |
| — | 2 | 12-pin female header, 2.54 mm | Pro Mini socket |
| — | 1 | CH340 USB/serial breakout, jumper on 5 V, with DTR | plugs on the Pro Mini FTDI header; USB to the Pi |
| Q1, Q2 | 2 | BS170, TO-92 | pins D G S, flat face to the right. At 5 V gate, keep each under ~0.2 A (RDS(on) is specified at 10 V; TO-92 dissipation 350–830 mW). |
| (Q2) | (1) | BC337-25, TO-92 | instead of Q2 if the IR LEDs draw more than 0.2 A: pins C B E in the same holes, 800 mA; then R4 = 220 Ω |
| R1, R3 | 2 | 10 kΩ | gate pull-downs (lights off at boot) |
| R2, R4 | 2 | 100 Ω (R4: 220 Ω with a BC337) | gate / base series |
| R5 | 1 | 1 kΩ | fan PWM series |
| R6–R9 | 4 | 47 kΩ | NTC pull-ups (not 4.7 kΩ, see README) |
| R10 | 1 | R_IR, value from the IR LED current and count | IR LED series resistor, at the board end |
| R11–R14 | 4 | 10 kΩ | analog pin series protection |
| C1–C4 | 4 | 100 nF ceramic, 2.54 mm | NTC filter |
| P1 | 19 pins | right-angle male header, 2.54 mm | main board ↔ panel, snapped into 8 pieces |
| J1 | 1 | JST-XH 3-pin male, vertical (B3B-XH-A) | 12 V in |
| J2, J3, J5–J8 | 6 | JST-XH 2-pin male, vertical (B2B-XH-A) | lights, thermistors |
| J4 | 1 | JST-XH 4-pin male, vertical (B4B-XH-A) | fan |
| — | 1 + 2 + 1 | JST-XH female housings 3-, 2-, 4-pin, with crimp contacts | PSU cable, the two lights, the fan (the thermistors are already crimped) |
| — | 1 | inline blade fuse holder + 1 A fuse | on the 12 V wire, at the PSU |
| — | 2 | ring or spade terminals | PSU end of the 12 V cable |
| — | 2 | M3 screws | enclosure floor |
| — | — | insulated solid wire for the links | cut list: `renders/board_links.md` |

The AKZ692 screw terminals ([drawing](../datasheets/Zeichnung_AKZ692_254_V.jpg)) are no longer used.

## Build order

Each step ends with its check; do not go on with a failed check.

1. **Cuts**, main board (copper side, plan's right panel): G and O on rows 16–27, T on rows 20–23, plus F8, F9, L7,
   L10, F14. *Check:* no continuity across every cut (meter, both neighbours).
2. **Links** (component side), cut list and colours in `renders/board_links.md` (plugin default convention: black
   GND, red 12 V, red with a white band 5 V, yellow tach, brown PWM and analog). Several pass under the Pro Mini:
   solder them before its headers. *Check:* each link end reaches the strip the plan names (GND links all
   together, 12 V links all together).
3. **Low parts**: resistors (standing), capacitors, BS170 (flat face to the right). *Check:* R6–R9 read 47 kΩ from
   their NTC node to the 5 V strip; R11–R14 read 10 kΩ across each T cut.
4. **Pro Mini female headers.** *Check:* no bridge between neighbouring pins.
5. **Panel**: XH headers, then the header pieces (plastic on the outer face, long legs through the 1st row), then
   solder their short legs into column A of the main board, panel square to the board. *Check:* each XH pin reaches
   its main-board row (table above); free positions 4, 7, 10, 15, 18, 21, 24 reach nothing.
6. **Before the Pro Mini goes in**, with the meter:
   - 12 V to GND, 12 V to 5 V, 5 V to GND: open (with no thermistor plugged the 47 kΩ pull-ups end on an open node;
     about 37 kΩ from 5 V to GND with all four plugged);
   - 12 V on no Pro Mini header hole;
   - each XH thermistor pin 2 reaches its analog hole through 10 kΩ (J5 → A0, J6 → A1, J7 → A2, J8 → A3).
7. **12 V alone** (no Pro Mini, no USB): *check* 12 V on J1 pin 3, J2 pin 1, J3 pin 1, J4 pin 2, nowhere else.
8. **Pro Mini and breakout**: CH340 jumper on 5 V, breakout on the FTDI header (TX → RXI, RX ← TXO if its pin order
   differs), Pro Mini in its headers. Plug the USB into the Pi, 12 V off. *Check:* `ls /dev/serial/by-id` shows the
   CH340; 5 V on the 5 V strip.
9. **Flash Klipper** (README, *Klipper config*), then set `serial:` in `klipper/sidekick.cfg`. *Check:* Klipper
   connects to `aux`.
10. **Channels**, 12 V on: *check* each thermistor reads room temperature in Klipper (J5–J8, and an open socket reads
    as an error); `light_1` and `light_2` at 10 %, 50 %, 100 %; the fan follows `housing` and reports its speed.

## Off-board wires

All end in a JST-XH female housing at the box. Lengths are `MEASURE` until the box is placed in the base.

| From | To | Net | Colour | Ends | Length |
|---|---|---|---|---|---|
| PSU +12 V / − | J1 | 12V / GND | red / black | ring or spade at the PSU (fuse holder on +); XH-3, 12 V in pin 3 | MEASURE |
| LED strip + / − | J2 | 12V / L1- | red / black, white band on both | soldered at the strip, XH-2 | MEASURE |
| IR LEDs + / − | J3 | 12V / L2- | red / black, yellow band on both | soldered at the LEDs, XH-2 | MEASURE |
| Fan | J4 | fan | its own cable | XH-4 re-crimped (1 GND black, 2 +12 V, 3 tach, 4 PWM) | — |
| Thermistors | J5–J8 | NTC | as supplied | XH-2 (already crimped) | — |
| CH340 USB | Pi USB | USB | — | USB cable | MEASURE |

The light pairs follow the convention's banded red / black pair: the band marks the switched rail, the black wire
is the light's "−", not ground.

## Klipper

Pins and settings: [`klipper/sidekick.cfg`](../klipper/sidekick.cfg). NTC1 = A0 = `PC0` (J5, MOSFET heatsink),
NTC2 = A1 = `PC1` (J6, housing), NTC3 = A2 = `PC2` (J7, bed "−" terminal), NTC4 = A3 = `PC3` (J8, spare). The
10 kΩ series resistors carry no current: no Klipper setting for them.

## Enclosure (prototype)

[`enclosure.scad`](enclosure.scad), on the same hole grid as the board plan (origin: hole A1, main board top face).
Print file: [`enclosure.3mf`](enclosure.3mf) (base and lid side by side, lid upside down), regenerated with
`openscad -D 'part="print"' -o hardware/enclosure.3mf hardware/enclosure.scad` (it echoes the outside size).

- Outside 61.4 × 112.6 × 25.6 mm: the board, then the CH340 breakout past its top edge.
- Left wall: one window along the XH row; plugs go in from outside, the box stays closed.
- End wall: USB plug of the breakout (the lid's lip has a gap there). Two M3 holes in the floor, either side of the
  breakout.
- Board held at its corners: posts under (copper side 4 mm above the floor), lid pins on top (holes D1, E27, V1,
  V27, clear of the panel).
- Lid: friction fit on a locating lip.

`MEASURE` before printing: the breakout (`bo_len`, `bo_w`, `bo_bottom`, `usb_axis`, `usb_open`), the Pro Mini
overhang (`promini_over`), the panel position once soldered (`panel_x`, `panel_z0`), the tallest part (`above`).
