# Assembly: sidekick board

Two stripboards:
- **main board**, 22 × 30 holes (55.9 × 76.2 mm), strips along the rows: Nano, two MOSFETs, resistors, capacitors;
- **XH panel**, 4 × 26 holes (10.2 × 66.0 mm), strips across (vertical once standing): every outside connection is a
  JST-XH on its outer face, so nothing needs the box opened. It stands at 90° on the main board, between columns B
  and C, XH facing out; a right-angle header joins it to column A. Columns B (under the header plastic) and C (under
  the panel) of the main board stay free.

Hole plan of both boards: [`renders/board.svg`](../renders/board.svg) (the panel drawn unfolded next to the main
board, rows aligned; key under the drawing), link cut list: [`renders/board_links.md`](../renders/board_links.md).
Both generated and checked by `python3 -I tools/board.py`: no short, no split net, no shared hole, nothing under a
body (header plastic included), no link running under the Nano, same net on both ends of each header pin. Columns
`A..V` from the left of the component side, rows `1..30` from the bottom; the Nano's micro-USB end is at the top edge.

The MCU is an Arduino Nano type board (ATmega328P + CH340G, micro-USB; 18.30 × 43.85 mm), component side up, USB at
the top. Before cutting anything, check its silkscreen against the plan: left row (column L, top → bottom) `D13 3V3
REF A0 A1 A2 A3 A4 A5 A6 A7 5V RST GND VIN`, right row (column R) `D12 D11 D10 D9 D8 D7 D6 D5 D4 D3 D2 GND RST RX0
TX1`. A clone with another order needs the plan regenerated. Its CH340 and regulator are on the underside, over the
board: no link runs under it. The mounting hole past each row's bottom pin should sit over L15 / R15 (to check on the
real board), kept free for an optional standoff.

## Safety

- **12 V must never reach an analog pin.** J1 (12 V in) is an XH-3 with 12 V on pin 3: its plug cannot go into an
  XH-2 thermistor socket. Each analog pin also has a 10 kΩ series resistor (R11–R14) between it and the divider
  node, so 12 V on a node (wrong plug, or a thermistor's Kapton worn through on the MOSFET tab, which sits at drain
  potential) only pushes ~0.7 mA into the pin's clamp diode.
- An XH-3 plug can still be forced into the XH-4 fan socket (J4). J4 is ordered GND, PWM, 12V, tach: pushed over
  pins 1-3 the PSU plug's − meets GND and its + meets 12 V (harmless); over pins 2-4 they meet PWM through R5 (1 kΩ)
  and tach through R15 (4.7 kΩ), a few mA into the clamp diodes.
- **Mains**: unplug the printer from the wall before working on the PSU terminals (the 230 V input sits on the same
  terminal strip), and refit the PSU cover before switching it back on.
- Check the PSU cable's polarity at its plug before it ever meets the board (build step 7).
- The "−" of a light is switched, not ground: never tie it to the PSU −.
- The 3 A fuse (2 lights at 1 A max each, plus the fan) sits on the PSU side of the 12 V wire, before anything else.

## XH panel

Panel position k (counted from the main board's bottom edge, row 1) lands on main-board row k. XH headers in the
panel's 3rd row, one strip per position.

| Ref | Positions | Pin 1 → n | Use |
|---|---|---|---|
| J1 | 1–3 | GND, (unused), 12V | 12 V in, XH-3 for keying |
| J2 | 5–6 | 12V, L1- | light 1 (12 V LED strip) |
| J3 | 8–9 | 12V, L2- | light 2 (series resistor R10 on the board: 0 Ω link for a 12 V LED strip) |
| J4 | 11–14 | GND, FAN_PWM, 12V, TACH | fan, re-crimped to XH-4 in this order (not the PC fan order, see step 7) |
| J5 | 16–17 | GND, NTC1 | MOSFET heatsink |
| J6 | 19–20 | GND, NTC2 | housing |
| J7 | 22–23 | GND, NTC3 | bed "−" terminal |
| J8 | 25–26 | GND, NTC4 | spare |

Panel and main board are joined by a right-angle 2.54 mm header: plastic on the panel's outer face, long legs
through the panel's 1st row (soldered on its copper, inner face), short legs down into column A of the main board.
The header is snapped into pieces, one per XH (3, 2, 2, 4, 2, 2, 2, 2 pins), with no pin at the free positions 4, 7,
10, 15, 18, 21, 24. Each XH block is about 3 holes wide per 2 pins, so one hole between two blocks has no XH pin (it
sits in the 0.2 mm gap between the bodies). A header pin there would carry a main-board net (the MOSFET gates at 7 and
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
| — | 1 | stripboard 22 × 30 holes | main board |
| — | 1 | stripboard 4 × 26 holes | XH panel |
| U1 | 1 | Arduino Nano type, ATmega328P + CH340G, 5 V, micro-USB | check the chip marking and the crystal (16 MHz) |
| — | 2 | 15-pin female header, 2.54 mm | Nano socket |
| Q1, Q2 | 2 | IRLZ44N, TO-220 (logic-level, to order) | 1 A max per light: RDS(on) ≤ 25 mΩ at VGS 5 V, ~25 mW, no heatsink. Pins G D S, tab = drain. Too tall standing under the lid: laid flat, its placement comes with the perfboard redesign (the plan still shows the old TO-92 holes D G S). Datasheet in `datasheets/`. |
| R1, R3 | 2 | 10 kΩ | gate pull-downs (lights off at boot) |
| R2, R4 | 2 | 220 Ω | gate series (keeps the gate-charge peak under the pin's 40 mA; 100 Ω gave ~50 mA) |
| R5 | 1 | 1 kΩ | fan PWM series |
| R6–R9 | 4 | 47 kΩ | NTC pull-ups (not 4.7 kΩ, see README) |
| R10 | 1 | 0 Ω wire link for a 12 V LED strip; for bare IR LEDs, a resistor sized from their current and count | light 2 series resistor, at the board end |
| R11–R14 | 4 | 10 kΩ | analog pin series protection |
| R15 | 1 | 4.7 kΩ | tach series protection (D2's internal pull-up still reads the fan) |
| C1–C4 | 4 | 100 nF ceramic, 2.54 mm | NTC filter |
| P1 | 19 pins | right-angle male header, 2.54 mm | main board ↔ panel, snapped into 8 pieces |
| J1 | 1 | JST-XH 3-pin male, vertical (B3B-XH-A) | 12 V in |
| J2, J3, J5–J8 | 6 | JST-XH 2-pin male, vertical (B2B-XH-A) | lights, thermistors |
| J4 | 1 | JST-XH 4-pin male, vertical (B4B-XH-A) | fan |
| — | 1 + 2 + 1 | JST-XH female housings 3-, 2-, 4-pin, with crimp contacts | PSU cable, the two lights, the fan (the thermistors are already crimped) |
| — | — | red / black flexible wire, 0.5 mm²; red / brown flexible wire, 0.25–0.5 mm² | PSU cable (up to ~2.5 A); light cables, 1 A max (lengths `MEASURE`) |
| — | 1 | USB cable, micro-USB to the Pi's USB-A | length `MEASURE` |
| — | — | heat-shrink: white (5 V link band), thin rings (J3 cable) | markings |
| — | 1 | inline blade fuse holder + 3 A fuse | on the 12 V wire, at the PSU |
| — | 2 | ring or spade terminals | PSU end of the 12 V cable |
| — | — | insulated solid wire for the links: black, red, yellow, brown (5 V: red with white heat-shrink bands) | cut list: `renders/board_links.md` |
| — | 3 + 1 | NTC 100k 3950 thermistors, XH-2 crimped | J5–J7, J8 spare (on hand) |
| — | — | Kapton tape, thermal paste | thermistor mounting (README, *Sensor mounting*) |

The AKZ692 screw terminals ([drawing](../datasheets/Zeichnung_AKZ692_254_V.jpg)) are no longer used.

## Build order

Each step ends with its check; do not go on with a failed check. Tools: soldering iron, flush cutters, wire stripper,
strip cutter (or a 4 mm drill bit turned by hand), multimeter.

1. **Cuts**, main board (copper side, plan's right panel), with the strip cutter: H on rows 16–27, O on rows 16–30, J
   on rows 24–27, plus F8, F9, F12, F14, L7, L10. *Check:* no continuity across every cut (meter, both neighbours).
2. **Links** (component side), cut list and colours in `renders/board_links.md` (default convention of the
   `hardware-rbd-extension` plugin: black GND, red 12 V, red with a white band 5 V, yellow tach, brown PWM and
   analog). Keep the six holes circled in blue on the plan free: D1, J30, V1, V30 (the lid's pins rest there) and L15,
   R15 (Nano mounting holes, position to check). No link passes under the Nano: D2, D3, D5 and D6 run straight down
   beside its right row. *Check:* continuity from each link end to the strip the plan names (GND links all together,
   12 V links all together).
3. **Low parts**: resistors (standing), capacitors (Q1 and Q2 wait for the perfboard redesign, see the parts list). *Check:* R6–R9 read 47 kΩ from
   their NTC node to the 5 V strip; R11–R14 read 10 kΩ across each J cut.
4. **Nano female headers.** *Check:* no bridge between neighbouring pins.
5. **Panel**: XH headers, then the header pieces (plastic on the outer face, long legs through the 1st row); solder
   the long legs on the panel's copper and trim them to 1 mm (they would hit the lid pin at D1). Then solder the short
   legs into column A of the main board, panel square to the board. *Check:* continuity from each
   XH pin to its main-board row (table above); none from free positions 4, 7, 10, 15, 18, 21, 24.
6. **Before the Nano goes in**, with the meter:
   - 12 V to GND, 12 V to 5 V, 5 V to GND: open (with no thermistor plugged the 47 kΩ pull-ups end on an open node;
     about 37 kΩ from 5 V to GND with all four plugged);
   - no continuity from the 12 V strip to any Nano header hole;
   - each XH thermistor pin 2 reaches its analog hole through 10 kΩ (J5 → A3, J6 → A2, J7 → A1, J8 → A0).
7. **Cables**, printer unplugged from the wall while you work on the PSU terminals (Safety):
   - PSU cable: ring or spade terminals on the PSU's V+ / V−, fuse holder on +, near the PSU; XH-3 with + in pin 3,
     − in pin 1, pin 2 empty.
   - Light cables: red to pin 1 (+12 V), brown to pin 2 (−); the far ends soldered at the strip / the LEDs; 1
     heat-shrink ring at each end of the light 2 cable.
   - Fan: before cutting its plug, note which wire sits in which pin of its own connector (standard 4-wire fan:
     pin 1 GND, 2 +12 V, 3 tach, 4 PWM; colours vary). Re-crimp to XH-4 in the J4 order: **1 GND, 2 PWM, 3 +12 V,
     4 tach** (old pin 1 → 1, old 4 → 2, old 2 → 3, old 3 → 4).
   - *Check*, PSU cover back on, mains on, nothing plugged into the board: +12 V between pins 3 and 1 of the PSU plug
     (meter + on pin 3); the fan plug's wires in the J4 order.
8. **12 V alone** (no Nano, no USB): plug the PSU cable into J1, then mains on. *Check* 12 V on J1 pin 3, J2 pin 1, J3
   pin 1, J4 pin 3, nowhere else.
9. **Nano**: in its headers, USB toward the top edge. Plug the USB into the Pi, 12 V off. *Check:* `ls
   /dev/serial/by-id` shows the CH340; 5 V on the 5 V strip.
10. **Flash Klipper** (README, *Klipper config*), then set `serial:` in `klipper/sidekick.cfg`. *Check:* Klipper
   connects to `aux`.
11. **Channels**: 12 V off, plug the thermistors (J5–J7), the lights (J2, J3) and the fan (J4), then 12 V on. *Check*
    each thermistor reads room temperature in Klipper (J5–J7; J8 once `spare` is uncommented in the cfg). A configured
    thermistor left unplugged reads out of range and Klipper shuts down; `light_1` and `light_2` at 10 %, 50 %, 100 %
    (once Q1 and Q2 are fitted: their placement waits for the perfboard redesign); the fan follows `housing` and
    reports its speed.

## Off-board wires

All end in a JST-XH female housing at the box. Lengths are `MEASURE` until the box is placed in the base.

| From | To | Net | Colour | Ends | Length |
|---|---|---|---|---|---|
| PSU +12 V / − | J1 | 12V / GND | red / black | ring or spade at the PSU (fuse holder on +); XH-3, 12 V in pin 3 | MEASURE |
| LED strip + / − | J2 | 12V / L1- | red / brown | soldered at the strip, XH-2 (+ pin 1) | MEASURE |
| Light 2 + / − | J3 | 12V / L2- | red / brown, 1 ring at each end | soldered at the strip / LEDs, XH-2 (+ pin 1) | MEASURE |
| Fan | J4 | GND / FAN_PWM / 12V / TACH | its own cable | XH-4 re-crimped (1 GND, 2 PWM, 3 +12 V, 4 tach; step 7) | — |
| Thermistors | J5–J8 | GND / NTC1–NTC4 | as supplied | XH-2 (already crimped) | — |
| Nano micro-USB | Pi USB | USB | — | USB cable | MEASURE |

A light's "−" is switched, not ground: it is brown, never black. The ring tells the light 2 cable from light 1's.

## Klipper

Pins and settings: [`klipper/sidekick.cfg`](../klipper/sidekick.cfg). NTC1 = A3 = `PC3` (J5, MOSFET heatsink),
NTC2 = A2 = `PC2` (J6, housing), NTC3 = A1 = `PC1` (J7, bed "−" terminal), NTC4 = A0 = `PC0` (J8, spare); light 1 on
D6 = `PD6`, light 2 on D5 = `PD5` (orders chosen so the links do not cross). The
10 kΩ series resistors carry no current: no Klipper setting for them.

## Enclosure (prototype)

[`enclosure.scad`](../mechanicals/enclosure.scad), on the same hole grid as the board plan (origin: hole A1, main
board top face). Print file: [`enclosure.3mf`](../mechanicals/enclosure.3mf) (base and lid as two objects, lid upside
down), regenerated with `python3 -I tools/enclosure_3mf.py [path/to/openscad]`.

- Outside 61.4 × 86.4 × 25.6 mm: the board, the Nano's USB end just past its top edge.
- Left wall: one window along the XH row; plugs go in from outside, the box stays closed.
- End wall: a notch for the Nano's micro-USB plug, closed on top by the lid (its lip has a gap there).
- Board held at its corners: posts under (copper side 4 mm above the floor), lid pins on top (holes D1, J30, V1,
  V30, kept free on the plan), relief under hole A1 for the J1 header leg.
- Lid: friction fit on a locating lip; each XH connector and the USB notch named on its top (engraved 0.6 mm, arrow
  to the edge).

`MEASURE` before printing: the Nano height on its headers (`nano_z`) and its USB axis (`usb_axis`), the plug
overmold (`usb_open`), the panel position once soldered (`panel_x`, `panel_z0`), the tallest part (`above`).
