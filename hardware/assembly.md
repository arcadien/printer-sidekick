# Assembly: sidekick board

Two double-sided pad-per-hole perfboards (2.54 mm pitch, plated through), joined by ten insulated wires:
- **main board**, 20 × 14 holes (60 × 40 mm), flat on four corner posts: Nano, the two light MOSFETs, gate and fan
  resistors. Columns `A..T` from the left of the component side, rows `1..14` from the front edge (the panel side);
  believed to match its silkscreen, to confirm on the board.
- **XH panel**, 28 × 6 holes (80 × 20 mm), standing on the box floor between two rails, against the front wall: J1–J8
  on its outer face, out through a window in the wall, so nothing needs the box opened; the NTC front end and R10 on
  its inner face. Hole name = `<position><row>`: positions `A..Z, AA, AB` along the long edge (the printed letters, A
  at the J1 end = right end seen from the front), rows `1..6` across, 1 on the floor edge, 6 on the top edge (our
  convention, numbers not printed; the printed face is to confirm on the board). Example: J1 pin 1 is hole B2.

No copper joins the pads: every connection is a bare tinned bus wire (~0.6 mm) soldered on each pad it crosses
(copper side of the main board, inner face of the panel), an insulated link (three 5 V links on the panel, none on
the main board) or an inter-board wire W1–W10.

Hole plan of both boards: [`renders/board.svg`](../renders/board.svg) (component sides on the left, copper sides
mirrored on the right; panel: inner face left, outer face right, position A at the top; key under the drawing). Cut list of the main buses MB#, panel buses PB#, panel links PL#
and wires W#:
[`renders/board_links.md`](../renders/board_links.md). Both generated and checked by `python3 -I tools/board.py`: no
short, no split net, no shared hole, at most two leads / wire ends per hole, nothing under a body (Nano, TO-220, XH),
no link under a raised body, kept-free holes empty.

The MCU is an Arduino Nano type board (ATmega328P + CH340G, micro-USB; 18.30 × 43.85 mm) on two 15-pin female
headers, lying along the rows, component side up, micro-USB at column T toward the right wall. Before soldering
anything, check its silkscreen against the plan: row 14, columns T → F: `D13 3V3 REF A0 A1 A2 A3 A4 A5 A6 A7 5V RST
GND VIN`; row 8, columns T → F: `D12 D11 D10 D9 D8 D7 D6 D5 D4 D3 D2 GND RST RX0 TX1`. A clone with another order
needs the plan regenerated. Its CH340 and regulator are on its underside, over the main board: nothing is placed
under it (columns E–T, rows 8–14).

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
- Check the PSU cable's polarity at its plug before it ever meets the board (build step 10).
- The "−" of a light is switched, not ground: never tie it to the PSU −.
- The 3 A fuse (2 lights at 1 A max each, plus the fan) sits on the PSU side of the 12 V wire, before anything else.

## XH panel

JST-XH vertical male headers on the outer face, pins in panel row 2; their bodies cover rows 1–3, so the
inner-face parts sit in rows 4–6 only. One free position between connectors (an XH body is about 3 holes wide
per 2 pins). XH pitch is 2.50 mm on a 2.54 mm grid: fine up to 4 pins.

| Ref | Positions | Pin 1 → n | Use |
|---|---|---|---|
| J1 | B–D | GND, (unused), 12V | 12 V in, XH-3 for keying |
| J2 | F–G | 12V, L1- | light 1 (12 V LED strip, 1 A max) |
| J3 | I–J | 12V, L2- | light 2 (1 A max; series resistor R10 on the panel: 0 Ω link for a 12 V LED strip) |
| J4 | L–O | GND, FAN_PWM, 12V, TACH | fan, re-crimped to XH-4 in this order (not the PC fan order, see step 10) |
| J5 | Q–R | GND, NTC1 | MOSFET heatsink |
| J6 | T–U | GND, NTC2 | housing |
| J7 | W–X | GND, NTC3 | bed "−" terminal |
| J8 | Z–AA | GND, NTC4 | spare |

NTC channels J5–J8: GND at position Q, T, W, Z, node at the next position (R, U, X, AA), 5 V at the one after
(S, V, Y, AB). Panel holes for J5 (J6–J8 the same, three positions further each): node bus R2–R6; Ck 100 nF in holes
R5–Q5, to the GND bus Q1–Q5; 47 kΩ pull-up in holes R4–S4, to the 5 V bus S3–S5; 10 kΩ in holes R6–S6, whose S6 end
takes the analog wire. The four 5 V buses are joined by the insulated links PL1–PL3 (panel holes S3–V3–Y3–AB3); W6
brings 5 V in at panel hole S5.

## Kept-free holes

Main board **A1, A14, T6** (circled in blue on the plan): the lid's hold-down pins rest there. Nothing in them, no
bus across them. The panel has none: three slotted blocks of the lid capture its top edge.

## Parts

| Ref | Qty | Part | Note |
|---|---|---|---|
| — | 1 | perfboard 20 × 14 holes (60 × 40 mm), double-sided, pad per hole | main board (on hand) |
| — | 1 | perfboard 28 × 6 holes (80 × 20 mm), double-sided, pad per hole | XH panel (on hand) |
| U1 | 1 | Arduino Nano type, ATmega328P + CH340G, 5 V, micro-USB | check the chip marking and the crystal (16 MHz) |
| — | 2 | 15-pin female header, 2.54 mm | Nano socket, rows 8 and 14, columns F–T |
| Q1, Q2 | 2 | IRLZ44N, TO-220 (logic-level, to order) | 1 A max per light: RDS(on) ≤ 25 mΩ at VGS 5 V, ~25 mW, no heatsink. Pins G D S, tab = drain. Standing, leads ~2 mm above the board, tab toward the back. Datasheet in `datasheets/`. |
| R1, R3 | 2 | 10 kΩ | gate pull-downs (lights off at boot) |
| R2, R4 | 2 | 220 Ω | gate series (keeps the gate-charge peak under the pin's 40 mA; 100 Ω gave ~50 mA) |
| R5 | 1 | 1 kΩ | fan PWM series |
| R6–R9 | 4 | 47 kΩ | NTC pull-ups (not 4.7 kΩ, see README) |
| R10 | 1 | 0 Ω wire link for a 12 V LED strip; for bare IR LEDs, a resistor sized from their current and count | light 2 series resistor, on the panel |
| R11–R14 | 4 | 10 kΩ | analog pin series protection |
| R15 | 1 | 4.7 kΩ | tach series protection (D2's internal pull-up still reads the fan) |
| C1–C4 | 4 | 100 nF ceramic, 2.54 mm | NTC filter |
| J1 | 1 | JST-XH 3-pin male, vertical (B3B-XH-A) | 12 V in |
| J2, J3, J5–J8 | 6 | JST-XH 2-pin male, vertical (B2B-XH-A) | lights, thermistors |
| J4 | 1 | JST-XH 4-pin male, vertical (B4B-XH-A) | fan |
| — | 1 + 2 + 1 | JST-XH female housings 3-, 2-, 4-pin, with crimp contacts | PSU cable, the two lights, the fan (the thermistors are already crimped) |
| — | ~0.6 m | bare tinned copper wire, ~0.6 mm | buses MB#, PB# (cut list) |
| — | — | insulated stranded wire: black and brown 0.5 mm²; brown, yellow, red 0.14–0.25 mm² | inter-board wires W1–W10 (cut list) |
| — | — | insulated solid wire, red | 5 V links PL1–PL3 on the panel |
| — | — | red / black flexible wire, 0.5 mm²; red / brown flexible wire, 0.25–0.5 mm² | PSU cable (up to ~2.5 A); light cables, 1 A max (lengths `MEASURE`) |
| — | 1 | USB cable, micro-USB to the Pi's USB-A | length `MEASURE` |
| — | — | heat-shrink: white (5 V band), thin rings (J3 cable); label tape or heat-shrink flags W2, W3, W4, W7–W10 | markings |
| — | 1 | inline blade fuse holder + 3 A fuse | on the 12 V wire, at the PSU |
| — | 2 | ring or spade terminals | PSU end of the 12 V cable |
| — | 3 + 1 | NTC 100k 3950 thermistors, XH-2 crimped | J5–J7, J8 spare (on hand) |
| — | — | Kapton tape, thermal paste | thermistor mounting (README, *Sensor mounting*) |

Wire colours (default convention of the `hardware-rbd-extension` plugin): black GND, red 12 V, red with a white band
5 V, yellow tach, brown PWM, light "−" and analog. The AKZ692 screw terminals
([drawing](../datasheets/Zeichnung_AKZ692_254_V.jpg)) are not used.

## Build order

Each step ends with its check; do not go on with a failed check. Unpowered checks are continuity / resistance with
the meter. Tools: soldering iron, flush cutters, wire stripper, multimeter.

1. **Main board, resistors** (standing, component side): R1 in holes R2–R1, R3 in holes L2–L1; R2 in holes N7–N6,
   R4 in holes M7–M6, R5 in holes K7–K6, R15 in holes J7–J6, for these four the body on the row-6 hole and the bent
   lead on row 7 (the Nano PCB overhangs row 8 by ~1.5 mm: their clearance under it depends on the Nano height on its
   headers, `nano_z`, not measured yet; check it with the Nano on its headers before soldering these four). Keep
   holes A1, A14 and T6 free. *Check:* each reads its value (10 kΩ, 220 Ω, 1 kΩ, 4.7 kΩ).
2. **Q1, Q2** standing, leads ~2 mm above the board, tab (drain) toward the back (row 5): Q2 G D S in holes M4 N4 O4,
   Q1 in holes R4 S4 T4. *Check:* gate to source open; drain to source open with the meter + on the drain, a diode
   drop (~0.5 V in diode mode) with + on the source (body diode).
3. **Nano female headers**, rows 8 and 14, columns F–T, soldered as usual (the Nano itself goes in at step 12).
   *Check:* no continuity between neighbouring pins.
4. **Main buses MB1–MB9** on the copper side (paths and lengths in `renders/board_links.md`), soldered on every pad
   they cross, onto the existing joints at the leads and header pins. *Check:* continuity along each bus; continuity
   between all GND holes (I8, L1, R1, N1, O4, T4); 10 kΩ from hole M6 to L1 (R3) and from N6 to R1 (R1): the
   pull-downs, not a short; no continuity between neighbouring buses.
5. **Main-board ends of W1–W10**, on the copper side, onto the joints of their pads, cut to the lengths of
   `renders/board_links.md`, colours as in the list; flag the seven brown wires (W2, W3, W4, W7–W10) with their W
   number at both ends. These joints sit under the board once it is in the box: make them now. *Check:* continuity
   from each wire end to its hole (W1 hole N1 GND, W2 hole S4 Q1 drain, W3 hole N4 Q2 drain, W4 hole K6, W5 hole J6,
   W6 hole I14 5V, W7–W10 holes N14–Q14).
6. **Panel, XH headers** on the outer face, pins in row 2 (table above), soldered on the inner face. *Check:* no
   continuity between neighbouring pins.
7. **Panel, inner-face parts** (standing, rows 4–6 only): R6–R9, C1–C4, R11–R14 (NTC section above), R10 in panel
   holes J4–J5; trim their leads flush on the outer face (≤ 1 mm: only 1.2 mm to the front wall, `panel_gap`,
   `MEASURE`). Then **buses PB1–PB19** (inner face) and the **5 V links PL1–PL3** (red with white bands, insulated:
   they cross the GND and node buses). Then the **panel ends of W1–W10** on the inner face (panel holes E1, G2, J5,
   M2, O2, S5, S6, V6, Y6, AB6), before the panel stands in its rails. *Check:* each brown wire's W flag matches its
   panel hole (wire W2 → hole G2, W3 → J5, W4 → M2, W7 → S6, W8 → V6, W9 → Y6, W10 → AB6); continuity between panel holes D2, F2, I2, N2
   (12V); continuity between panel holes B2, L2, Q2, T2, W2, Z2 (GND); no continuity 12V to GND; each thermistor
   pin 2 reads 47 kΩ to panel hole S3 and 10 kΩ to its panel hole S6, V6, Y6, AB6; continuity J2 pin 2 to main hole
   S4, J3 pin 2 to main hole N4 (through R10, 0 Ω), J4 pin 2 to main hole K6 (R5's lead), J4 pin 4 to main hole J6
   (R15's lead), J1 pin 1 to main hole I8.
8. **Before the Nano goes in**, with the meter on the header sockets:
   - 12 V to GND, 12 V to 5 V, 5 V to GND: no continuity (with no thermistor plugged the 47 kΩ pull-ups end on an
     open node; about 37 kΩ from 5 V to GND with all four plugged);
   - no continuity from J1 pin 3 (12 V) to any Nano header socket;
   - each XH thermistor pin 2 reaches its analog socket through 10 kΩ (J5 → A3, J6 → A2, J7 → A1, J8 → A0);
   - D6 socket → 220 Ω → Q1 gate (hole R4), D5 socket → 220 Ω → Q2 gate (hole M4).
9. **Into the box**: the panel in its rails, outer face to the front wall, XH through the window; then the main board
   on its corner posts, wires folded under it. *Check:* the boards sit flat, no wire pinched under a corner.
10. **Cables**, printer unplugged from the wall while you work on the PSU terminals (Safety):
    - PSU cable: ring or spade terminals on the PSU's V+ / V−, fuse holder on +, near the PSU; XH-3 with + in pin 3,
      − in pin 1, pin 2 empty.
    - Light cables: red to pin 1 (+12 V), brown to pin 2 (−); the far ends soldered at the strip / the LEDs; 1
      heat-shrink ring at each end of the light 2 cable.
    - Fan: before cutting its plug, note which wire sits in which pin of its own connector (standard 4-wire fan:
      pin 1 GND, 2 +12 V, 3 tach, 4 PWM; colours vary). Re-crimp to XH-4 in the J4 order: **1 GND, 2 PWM, 3 +12 V,
      4 tach** (old pin 1 → 1, old 4 → 2, old 2 → 3, old 3 → 4).
    - *Check*, PSU cover back on, mains on, nothing plugged into the board: +12 V between pins 3 and 1 of the PSU
      plug (meter + on pin 3); the fan plug's wires in the J4 order.
11. **12 V alone** (no Nano, no USB): plug the PSU cable into J1, then mains on. *Check:* 12 V on J1 pin 3, J2 pin 1,
    J3 pin 1, J4 pin 3, nowhere else.
12. **Nano**: in its headers, USB toward the right wall. Plug the USB into the Pi, 12 V off. *Check:* `ls
    /dev/serial/by-id` shows the CH340; 5 V on the panel's 5 V buses (hole S3).
13. **Flash Klipper** (README, *Klipper config*), then set `serial:` in `klipper/sidekick.cfg`. *Check:* Klipper
    connects to `aux`.
14. **Channels**: 12 V off, plug the thermistors (J5–J7), the lights (J2, J3) and the fan (J4), then 12 V on.
    *Check:* each thermistor reads room temperature in Klipper (J5–J7; J8 once `spare` is uncommented in the cfg; a
    configured thermistor left unplugged reads out of range and Klipper shuts down); `light_1` and `light_2` at
    10 %, 50 %, 100 %; the fan follows `housing` and reports its speed.
15. **Lid** on: its pins rest on A1, A14, T6, its blocks capture the panel's top edge.

## Off-board wires

All end in a JST-XH female housing at the box. Lengths are `MEASURE` until the box is placed in the base.

| From | To | Net | Colour | Ends | Length |
|---|---|---|---|---|---|
| PSU +12 V / − | J1 | 12V / GND | red / black | ring or spade at the PSU (fuse holder on +); XH-3, 12 V in pin 3 | MEASURE |
| LED strip + / − | J2 | 12V / L1- | red / brown | soldered at the strip, XH-2 (+ pin 1) | MEASURE |
| Light 2 + / − | J3 | 12V / L2- | red / brown, 1 ring at each end | soldered at the strip / LEDs, XH-2 (+ pin 1) | MEASURE |
| Fan | J4 | GND / FAN_PWM / 12V / TACH | its own cable | XH-4 re-crimped (1 GND, 2 PWM, 3 +12 V, 4 tach; step 10) | — |
| Thermistors | J5–J8 | GND / NTC1–NTC4 | as supplied | XH-2 (already crimped) | — |
| Nano micro-USB | Pi USB | USB | — | USB cable | MEASURE |

A light's "−" is switched, not ground: it is brown, never black. The ring tells the light 2 cable from light 1's.

## Klipper

Pins and settings: [`klipper/sidekick.cfg`](../klipper/sidekick.cfg). NTC1 = A3 = `PC3` (J5, MOSFET heatsink),
NTC2 = A2 = `PC2` (J6, housing), NTC3 = A1 = `PC1` (J7, bed "−" terminal), NTC4 = A0 = `PC0` (J8, spare); light 1
(Q1) on D6 = `PD6`, light 2 (Q2) on D5 = `PD5`; fan PWM D3 = `PD3`, tach D2 = `^PD2`. The 10 kΩ series resistors
carry no current: no Klipper setting for them.

## Enclosure (prototype)

[`enclosure.scad`](../mechanicals/enclosure.scad), on the same hole grid as the board plan (origin: hole A1, main
board top face). Print file: [`enclosure.3mf`](../mechanicals/enclosure.3mf) (base and lid as two objects, lid upside
down), regenerated with `python3 -I tools/enclosure_3mf.py [path/to/openscad]`.

- Outside ~85.2 × 59.8 × 28.6 mm.
- Main board on four corner posts that pocket its corners, copper side 4 mm above the floor (room for the buses and
  the wires leaving under it).
- XH panel standing on the floor between two rails, against the front wall; a window in that wall along the XH row:
  plugs go in from outside, the box stays closed.
- Right wall: a notch for the Nano's micro-USB plug, open to the top, closed by the lid (its lip has a gap there).
- Lid: friction fit on a locating lip; hold-down pins on main holes A1, A14, T6; three slotted blocks capturing the
  panel's top edge; each XH connector named along its axis on the top (engraved 0.6 mm, arrow to the front wall),
  `USB` with an arrow to the notch.

Open: the Nano's mounting holes, whether they land on the main-board grid (no keep-out for them in `board.py`
yet).

`MEASURE` before printing: the main board's grid centring on the board (`main0`), the panel's (`px0`, `pz0`), the
tallest part (`above`, IRLZ44N standing), the XH body height (`xh_h`), the gap from the panel's outer face to the
front wall (`panel_gap`), the Nano height on its headers (`nano_z`), the plug overmold (`usb_open`), the USB axis
(`usb_axis`), the TO-220 size (`to220`).
