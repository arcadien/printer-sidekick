# Assembly: sidekick board

Two double-sided pad-per-hole perfboards (2.54 mm pitch, plated through), joined by twelve insulated wires:
- **main board**, 20 × 14 holes (60 × 40 mm), flat on four corner posts: the Nano, the three IRLZ44N (fan 1, light,
  fan 2), their gate resistors, the fan control-wire and tach resistors. Columns `A..T` from the left of the component
  side, rows `1..14` from the front edge (the panel side); believed to match its silkscreen, to confirm on the board.
- **panel**, 28 × 6 holes (80 × 20 mm), standing on the box floor between two rails, against the front wall. Outer
  face: the 12 V screw terminal J1, the fan headers J2 and J3, the light J4 and the thermistor JST-XH J5–J7, out
  through windows in the wall, and the fuse holder F1 above J2, its fuse pulled out through a window. Inner face: the
  reverse-polarity switch Q4 (AO3401A) with R20 / R21, and the NTC front end. Hole name = `<position><row>`:
  positions `A..Z, AA, AB` along the long edge (the printed letters, A at the J1 end = right end seen from the
  front), rows `1..6` across, 1 on the floor edge, 6 on the top edge (our convention, numbers not printed; the
  printed face is to confirm on the board). Example: J1 pin 1 is hole A2.

No copper joins the pads: every connection is a bare tinned bus wire (~0.6 mm) soldered on each pad it crosses
(copper side of the main board, inner face of the panel), an insulated link (two 5 V links on the panel, none on
the main board) or an inter-board wire W1–W12.

Hole plan of both boards: [`renders/board.svg`](../renders/board.svg) (component sides on the left, copper sides
mirrored on the right; panel: inner face left, outer face right, position A at the top; key under the drawing). Cut
list of the main buses MB#, panel buses PB#, panel links PL# and wires W#:
[`renders/board_links.md`](../renders/board_links.md). Both generated and checked by `python3 -I tools/board.py`: no
short, no split net, no shared hole, at most two leads / wire ends per hole, nothing under a body (Nano, TO-220,
panel connectors, fuse holder), no link under a raised body, kept-free holes empty.

The MCU is an Arduino Nano type board (ATmega328P + CH340G, micro-USB; 18.30 × 43.85 mm) on two 15-pin female
headers, lying along the rows, component side up, micro-USB at column T toward the right wall. Before soldering
anything, check its silkscreen against the plan: row 14, columns T → F: `D13 3V3 REF A0 A1 A2 A3 A4 A5 A6 A7 5V RST
GND VIN`; row 8, columns T → F: `D12 D11 D10 D9 D8 D7 D6 D5 D4 D3 D2 GND RST RX0 TX1`. A clone with another order
needs the plan regenerated. Its CH340 and regulator are on its underside, over the main board: nothing is placed
under it (columns E–T, rows 8–14).

## Safety

- **12 V must never reach an analog pin.** 12 V comes in on a screw terminal, which no plug fits. Each analog pin
  also has a 10 kΩ series resistor (R11–R13) between it and the divider node, so 12 V on a node (a thermistor's
  Kapton worn through on a part at 12 V or drain potential) only pushes ~0.7 mA into the pin's clamp diode.
- **Reverse polarity** on J1 powers nothing: Q4 (AO3401A, high side) stays off and its body diode blocks. Still check
  the PSU cable's polarity before it meets the board (build step 10).
- **Fuse**: 3 A blade fuse F1 on the panel, right after J1 (1 A light + 2 × 0.5 A fans, with margin). Pull it out
  through its window in the front wall; replace it only with a 3 A one.
- **Mains**: unplug the printer from the wall before working on the PSU terminals (the 230 V input sits on the same
  terminal strip), and refit the PSU cover before switching it back on.
- The "−" of the light and pin 1 of each fan header are switched, not ground: never tie them to the PSU −.

## Panel

Outer face, pins on panel row 2 (the fuse holder on row 5); connector bodies cover rows 1–3, so the inner-face parts
sit in rows 4–6 only, except under the fuse holder (positions E–H, rows 4–6: buses only). One free position between
connectors.

| Ref | Positions | Pin 1 → n | Use |
|---|---|---|---|
| J1 | A–C (pins A, C) | 12V_IN (+), GND (−) | 12 V in, 2-pole screw terminal, 5.08 mm, wire entry up |
| J2 | E–H | FAN1-, 12V, TACH1, FAN1_PWM | fan 1, 4-pin PC fan header (2- and 3-pin plugs use pins 1–2 / 1–3) |
| J3 | J–M | FAN2-, 12V, TACH2, FAN2_PWM | fan 2, same |
| J4 | O–P | 12V, L1- | light (12 V LED bar, 1 A max), JST-XH 2 |
| J5 | R–S | GND, NTC1 | thermistor 1 (TEMP 1), JST-XH 2 |
| J6 | U–V | GND, NTC2 | thermistor 2 (TEMP 2) |
| J7 | X–Y | GND, NTC3 | thermistor 3 (TEMP 3) |
| F1 | E–H (pins E5, H5) | 12V_IN, 12V_F | fuse holder, outer face, row 5; pin spacing `MEASURE` on the holder |

12 V path: J1 + (hole A2) → bus PB1 → F1 (holes E5 → H5) → bus PB2 → Q4 drain (hole K4); Q4 source (hole K5) → buses
PB3–PB5 → the 12 V pins of J2, J3, J4 (holes F2, K2, O2). Q4 standing on its SOT-23 adapter, G S D in holes K6 K5 K4;
R20 47 kΩ gate–source in holes L6–L5; R21 47 kΩ gate–ground in holes P6–Q6 (gate bus PB6 from K6 to P6, GND bus PB9
from Q6 to R5).

NTC channels J5–J7: GND at position R, U, X, node at the next position (S, V, Y), 5 V at the one after (T, W, Z).
Panel holes for J5 (J6, J7 the same, three positions further each): node bus S2–S6; C1 100 nF in holes S5–R5, to
the GND bus R1–R5; 47 kΩ pull-up in holes S4–T4, to the 5 V bus T3–T5; 10 kΩ in holes S6–T6, whose T6 end takes the
analog wire. The three 5 V buses are joined by the insulated links PL1–PL2 (panel holes T3–W3–Z3); wire W9 brings
5 V in at panel hole T5.

## Kept-free holes

Main board **A1, A14, T6** (circled in blue on the plan): the lid's hold-down pins rest there. Nothing in them, no
bus across them. The panel has none: three slotted blocks of the lid capture its top edge.

## Parts

Shopping status: [`shopping.md`](shopping.md).

| Ref | Qty | Part | Note |
|---|---|---|---|
| — | 1 | perfboard 20 × 14 holes (60 × 40 mm), double-sided, pad per hole | main board (on hand) |
| — | 1 | perfboard 28 × 6 holes (80 × 20 mm), double-sided, pad per hole | panel (on hand) |
| U1 | 1 | Arduino Nano type, ATmega328P + CH340G, 5 V, micro-USB | check the chip marking and the crystal (16 MHz) |
| — | 2 | 15-pin female header, 2.54 mm | Nano socket, rows 8 and 14, columns F–T |
| Q1, Q2, Q3 | 3 | IRLZ44N, TO-220 (logic-level) | light (1 A), fan 1, fan 2 (0.5 A): RDS(on) ≤ 25 mΩ at VGS 5 V, ≤ 25 mW, no heatsink. Pins G D S, tab = drain. Standing, leads ~2 mm above the board. Datasheet in `datasheets/`. |
| Q4 | 1 | AO3401A, P-channel, SOT-23, on a SOT-23 to 3-pin SIL adapter (2.54 mm) | reverse-polarity switch, ~0.2 W at 2 A |
| F1 | 1 | PCB holder for blade fuses (mini ATM assumed) + 3 A blade fuse | size and pin spacing `MEASURE` on the received holder |
| J1 | 1 | screw terminal 2-pole, 5.08 mm pitch, PCB | 12 V in; size `MEASURE` |
| J2, J3 | 2 | 4-pin PC fan header, 2.54 mm, vertical (Molex 47053 style, keyed) | fans; size `MEASURE` |
| J4–J7 | 4 | JST-XH 2-pin male, vertical (B2B-XH-A) | light, thermistors |
| R1, R3, R16 | 3 | 10 kΩ | gate pull-downs (outputs off at boot) |
| R2, R4, R17 | 3 | 220 Ω | gate series (gate-charge peak under the pin's 40 mA) |
| R5, R18 | 2 | 1 kΩ | fan control-wire series |
| R15, R19 | 2 | 4.7 kΩ | tach series protection (the pin's internal pull-up reads the fan) |
| R6–R8 | 3 | 47 kΩ | NTC pull-ups (not 4.7 kΩ, see README) |
| R11–R13 | 3 | 10 kΩ | analog pin series protection |
| R20, R21 | 2 | 47 kΩ | Q4 gate divider (VGS ≈ −6 V at 12 V) |
| C1–C3 | 3 | 100 nF ceramic, 2.54 mm | NTC filter |
| — | 1 | JST-XH 2-pin female housing with crimp contacts | light cable (the thermistors are already crimped; fans plug in as they come) |
| — | ~0.6 m | bare tinned copper wire, ~0.6 mm | buses MB#, PB# (cut list) |
| — | — | insulated stranded wire: black and brown 0.5 mm²; brown, yellow, red 0.14–0.25 mm² | inter-board wires W1–W12 (cut list) |
| — | — | insulated solid wire, red | 5 V links PL1–PL2 on the panel |
| — | — | red / black flexible wire, 0.5 mm²; red / brown flexible wire, 0.25–0.5 mm² | PSU cable (2 A); light cable, 1 A max (lengths `MEASURE`) |
| — | 1 | USB cable, micro-USB to the Pi's USB-A | length `MEASURE` |
| — | — | heat-shrink: white (5 V band); label tape or heat-shrink flags for the W# wires flagged in the cut list | markings |
| — | 2 | ring or spade terminals | PSU end of the 12 V cable |
| — | 3 | NTC 100k 3950 thermistors, XH-2 crimped | J5–J7 (on hand) |
| — | — | Kapton tape, thermal paste | thermistor mounting (README, *Sensor mounting*) |

Ref numbers R9, R10, R14 are unused (parts of the previous design).

Wire colours (default convention of the `hardware-rbd-extension` plugin): black GND, red 12 V, red with a white band
5 V, yellow tach, brown PWM, switched "−" (light, fans) and analog. The AKZ692 screw terminals
([drawing](../datasheets/Zeichnung_AKZ692_254_V.jpg), 2.54 mm) are not used.

## Build order

Each step ends with its check; do not go on with a failed check. Unpowered checks are continuity / resistance with
the meter. Tools: soldering iron, flush cutters, wire stripper, multimeter.

1. **Main board, resistors** (standing, component side). Rows 6–7, body on the row-6 hole, bent lead on row 7: R4
   in holes J7–J6, R5 K7–K6, R15 L7–L6, R2 M7–M6, R19 P7–P6, R17 R7–R6, R18 S7–S6. The Nano PCB overhangs row 8 by
   ~1.5 mm: their clearance under it depends on the Nano height on its headers, `nano_z`, not measured yet; check
   it with the Nano on its headers before soldering these. Rows 1–2: R3 in holes J2–J1, R1 M2–M1, R16 R2–R1. Keep
   holes A1, A14 and T6 free. *Check:* each reads its value (220 Ω, 1 kΩ, 4.7 kΩ, 10 kΩ).
2. **Q1, Q2, Q3** standing, leads ~2 mm above the board: Q1 (light) G D S in holes M4 N4 O4 and Q3 (fan 2) in holes
   R4 S4 T4, tab (drain) toward the back (row 5); Q2 (fan 1) turned round, tab toward the front (row 3), G D S in
   holes J4 I4 H4. *Check:* gate to source open; drain to source open with the meter + on the drain, a diode drop
   (~0.5 V in diode mode) with + on the source (body diode).
3. **Nano female headers**, rows 8 and 14, columns F–T, soldered as usual (the Nano itself goes in at step 12).
   *Check:* no continuity between neighbouring pins.
4. **Main buses MB1–MB14** on the copper side (paths and lengths in `renders/board_links.md`), soldered on every pad
   they cross, onto the existing joints at the leads and header pins. *Check:* continuity along each bus; continuity
   between the GND holes I8, H1, H4, J1, M1, N1, O4, R1, T4; 10 kΩ from hole J6 to J1 (R3), M6 to M1 (R1), R6 to R1
   (R16): the pull-downs, not a short; no continuity between neighbouring buses.
5. **Main-board ends of W1–W12**, on the copper side, onto the joints of their pads, cut to the lengths of
   `renders/board_links.md`, colours as in the list; flag the wires marked "flag" there (all brown and both yellow
   wires) with their W number at both ends. These joints sit under the board once it is in the box: make them now.
   *Check:* continuity from each wire end to its hole (W1 N1 GND, W2 N4 Q1 drain, W3 I4 Q2 drain, W4 K6, W5 L6,
   W6 S4 Q3 drain, W7 S6, W8 P6, W9 I14 5V, W10–W12 N14–P14).
6. **Panel, outer face**: J1–J7 with their pins on row 2, F1 with its pins in holes E5 and H5 (table above), all
   soldered on the inner face. *Check:* no continuity between neighbouring pins.
7. **Panel, inner face** (standing, rows 4–6 only): Q4 on its adapter (holes K6 K5 K4 = G S D), R20, R21, then
   R6–R8, C1–C3, R11–R13 (NTC section above); trim their leads flush on the outer face (≤ 1 mm: only 1.2 mm to the
   front wall, `panel_gap`, `MEASURE`). Then **buses PB1–PB18** (inner face) and the **5 V links PL1–PL2** (red with
   white bands, insulated: they cross the GND and node buses). Then the **panel ends of W1–W12** on the inner face
   (panel holes D1, P2, E2, H2, G2, J2, M2, L2, T5, T6, W6, Z6), before the panel stands in its rails. *Check:* each
   flagged wire's W number matches its panel hole (`renders/board_links.md`); continuity J1 + (hole A2) to F1 (hole
   E5); continuity between panel holes K5, F2, K2, O2 (12V after Q4); continuity between panel holes C2, R2, U2,
   X2, D1 (GND); in diode mode ~0.6 V from hole K4 (+, Q4 drain) to K5 (Q4 source, body diode), open the other way;
   47 kΩ from K6 to K5 and 47 kΩ from K6 to C2; ~94 kΩ (R20 + R21) from K5 to GND, not a short; each thermistor pin 2 reads
   47 kΩ to panel hole T3 and 10 kΩ to its panel hole T6, W6, Z6; continuity J4 pin 2 to main hole N4, J2 pin 1 to
   I4, J3 pin 1 to S4, J2 pin 4 to K6, J2 pin 3 to L6, J3 pin 4 to S6, J3 pin 3 to P6, J1 − to main hole I8.
8. **Before the Nano goes in**, with the meter on the header sockets:
   - 12V to 5 V, 5 V to GND: no continuity (with no thermistor plugged the 47 kΩ pull-ups end on an open node);
     12V to GND: ~94 kΩ (R20 + R21), not a short;
   - no continuity from J1 + to any Nano header socket;
   - each XH thermistor pin 2 reaches its analog socket through 10 kΩ (J5 → A3, J6 → A2, J7 → A1);
   - D2 socket → 220 Ω → Q2 gate (hole J4), D5 socket → 220 Ω → Q1 gate (hole M4), D10 socket → 220 Ω → Q3 gate
     (hole R4); D3 → 1 kΩ → J2 pin 4, D11 → 1 kΩ → J3 pin 4; D4 → 4.7 kΩ → J2 pin 3, D8 → 4.7 kΩ → J3 pin 3.
9. **Into the box**: the panel in its rails, outer face to the front wall, connectors and fuse holder through their
   windows; then the main board on its corner posts, wires folded under it. *Check:* the boards sit flat, no wire
   pinched under a corner.
10. **Cables**, printer unplugged from the wall while you work on the PSU terminals (Safety):
    - PSU cable, red / black 0.5 mm²: ring or spade terminals on the PSU's V+ / V−; the board end stripped ~6 mm,
      red into J1 + (the `+` on the lid), black into J1 −.
    - Light cable: red to J4 pin 1 (+12 V), brown to pin 2 (−); the far end soldered at the LED bar.
    - Fans: their own plugs, no change (4-pin, or 3-pin / 2-pin on the first pins, keyed by the header).
    - *Check*, PSU cover back on, mains on, nothing on the board: +12 V on the red wire against the black one.
11. **12 V alone** (no Nano, no USB): 3 A fuse in F1, PSU cable into J1, then mains on. *Check:* 12 V on J2 pin 2,
    J3 pin 2, J4 pin 1 against J1 −, nowhere else.
12. **Nano**: in its headers, USB toward the right wall. Plug the USB into the Pi, 12 V off. *Check:* `ls
    /dev/serial/by-id` shows the CH340; 5 V on the panel's 5 V buses (hole T3).
13. **Flash Klipper** (README, *Klipper config*), then set `serial:` in `klipper/sidekick.cfg`. *Check:* Klipper
    connects to `aux`.
14. **Channels**: 12 V off, plug the thermistors (J5–J7), the light (J4) and the fans (J2, J3), pick each fan's
    variant in the cfg, then 12 V on. *Check:* each thermistor reads room temperature in Klipper (a configured
    thermistor left unplugged reads out of range and Klipper shuts down); `light` at 10 %, 50 %, 100 %; each fan at
    0, 50 %, 100 % and its RPM. Then the bench sheets ([`tests/bench/bring-up.md`](../tests/bench/bring-up.md)).
15. **Lid** on: its pins rest on A1, A14, T6, its blocks capture the panel's top edge.

## Off-board wires

Lengths are `MEASURE` until the box is placed in the base.

| From | To | Net | Colour | Ends | Length |
|---|---|---|---|---|---|
| PSU +12 V / − | J1 | 12V_IN / GND | red / black, 0.5 mm² | ring or spade at the PSU; stripped ends in the screw terminal | MEASURE |
| LED bar + / − | J4 | 12V / L1- | red / brown | soldered at the bar, XH-2 (+ pin 1) | MEASURE |
| Fan 1, fan 2 | J2, J3 | FANn- / 12V / TACHn / FANn_PWM | their own cables | their own plugs | — |
| Thermistors | J5–J7 | GND / NTC1–NTC3 | as supplied | XH-2 (already crimped) | — |
| Nano micro-USB | Pi USB | USB | — | USB cable | MEASURE |

The light's "−" is switched, not ground: it is brown, never black.

## Klipper

Pins and settings: [`klipper/sidekick.cfg`](../klipper/sidekick.cfg). NTC1 = A3 = `PC3` (J5), NTC2 = A2 = `PC2` (J6),
NTC3 = A1 = `PC1` (J7); light (Q1) D5 = `PD5`; fan 1: switch (Q2) D2 = `PD2`, control wire D3 = `PD3`, tach D4 =
`^PD4`; fan 2: switch (Q3) D10 = `PB2`, control wire D11 = `PB3`, tach D8 = `^PB0`. Each fan has a 4-wire and a
2/3-wire variant in the cfg. The 10 kΩ series resistors carry no current: no Klipper setting for them.

## Enclosure (prototype)

[`enclosure.scad`](../mechanicals/enclosure.scad), on the same hole grid as the board plan (origin: hole A1, main
board top face). Print file: [`enclosure.3mf`](../mechanicals/enclosure.3mf) (base and lid as two objects, lid upside
down), regenerated with `python3 -I tools/enclosure_3mf.py [path/to/openscad]`.

- Outside ~85.2 × 59.8 × 28.6 mm.
- Main board on four corner posts that pocket its corners, copper side 4 mm above the floor (room for the buses and
  the wires leaving under it).
- Panel standing on the floor between two rails, against the front wall; one window per connector in that wall
  (plugs go in from outside, the box stays closed). Above J1 the window leaves room for the wires entering the
  terminal from above; the fuse window above J2 runs down into J2's.
- Right wall: a notch for the Nano's micro-USB plug, open to the top, closed by the lid (its lip has a gap there).
- Lid: friction fit on a locating lip; hold-down pins on main holes A1, A14, T6; three slotted blocks capturing the
  panel's top edge; engraved 0.6 mm along each connector's axis: `12V IN` with `+` / `-` at the terminal pins,
  `FAN 1  FUSE 3A`, `FAN 2`, `LIGHT 1A MAX`, `TEMP 1`–`TEMP 3`, arrows to the front wall; `USB` with an arrow to the
  notch.

Open: the Nano's mounting holes, whether they land on the main-board grid (no keep-out for them in `board.py`
yet).

`MEASURE` before printing: the main board's grid centring on the board (`main0`), the panel's (`px0`, `pz0`), the
tallest part (`above`, IRLZ44N standing), the outer-face part sizes (`J1` screw terminal, `FAN_HDR` fan header, `XH2`
JST-XH, `F1` fuse holder; also F1's pin spacing in `tools/board.py`, drawn 7.62 mm), the gap from the panel's outer
face to the front wall (`panel_gap`), the Nano height on its headers (`nano_z`), the plug overmold (`usb_open`), the
USB axis (`usb_axis`), the TO-220 size (`to220`).
