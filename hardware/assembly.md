# Assembly: sidekick board

Two double-sided pad-per-hole perfboards (2.54 mm pitch, 1.0 mm holes, plated through), joined by fourteen insulated wires:
- **main board**, 20 × 14 holes (60 × 40 mm), flat on four corner posts: the Nano, the four IRLZ44N (fan 1, light,
  fan 2, and Q4, the reverse-polarity switch in the 12 V return), their gate resistors and the fan tach diodes. Columns `A..T` from the left of the component
  side (the letters printed along one 60 mm edge, on both faces: that edge is the front, the panel side), rows `1..14` from that
  edge (our convention, not printed: pen a `1` under the `A`). Column A sits 6.0 mm from its edge, column T 5.5 mm.
- **panel**, 28 × 6 holes (80 × 20 mm), standing on the box floor between two rails, against the front wall. Outer
  face: the 12 V screw terminal J1, the fan headers J2 and J3, the light J4 and the thermistor JST-XH J5–J7, out
  through windows in the wall. Inner face: the resettable fuse F1, the fan control-wire MOSFETs Q5 / Q6
  (BS170) and the NTC front end. Hole name = `<position><row>`:
  positions `A..Z, AA, AB` along the long edge (the printed letters, A at the J1 end = right end seen from the
  front), rows `1..6` across, 1 on the floor edge, 6 on the top edge (printed on the short edge, 6 next to A). Both
  faces are printed, mirrored: a hole has the same name from either face. Hole A sits 5.5 mm from its short edge,
  row 1 3.5 mm from the floor edge. Example: J1 + is hole C3.

No copper joins the pads: every connection is a bare tinned bus wire (~0.6 mm) soldered on each pad it crosses
(copper side of the main board, inner face of the panel), an insulated link (four on the panel: two 5 V, two fan "−"; none on
the main board) or an inter-board wire W1–W14.

Hole plan of both boards: [`renders/board.svg`](../renders/board.svg) (component sides on the left, copper sides
mirrored on the right; panel: inner face left, outer face right, position A at the top; key under the drawing). Cut
list of the main buses MB#, panel buses PB#, panel links PL# and wires W#:
[`renders/board_links.md`](../renders/board_links.md). Both generated and checked by `python3 -I tools/board.py`: no
short, no split net, no shared hole, at most two leads / wire ends per hole, nothing under a body (Nano, TO-220,
panel connectors, fuse), no link under a raised body, kept-free holes empty.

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
- **Reverse polarity** on J1 powers nothing and shorts nothing, USB plugged in or not: Q4 (IRLZ44N in the 12 V return,
  main board) stays off and its body diode blocks J1 −. Still check the PSU cable's polarity before it meets the board
  (build step 16).
- **Fuse**: resettable PTC fuse F1 (16 V, hold 3 A) on the panel's inner face, right after J1 (1 A light + 2 × 0.5 A
  fans, with margin). It trips on a short (~5–6 A) and resets once the 12 V is off and it has cooled; it does not trip
  on a 3–5 A overload (accepted: the wires and MOSFETs are rated above that). Nothing to replace. The PSU cable has
  its own resettable PTC strap (ESKA LP300) at the PSU's V+ end: the cable is upstream of F1. Same reset as F1.
- **Mains**: unplug the printer from the wall before working on the PSU terminals (the 230 V input sits on the same
  terminal strip), and refit the PSU cover before switching it back on.
- The "−" of the light and pin 1 of each fan header are switched, not ground: never tie them to the PSU −.

## Panel

Outer face, pins on panel row 2; connector bodies cover rows 1–3 (J1: rows 1–4), so the inner-face parts sit in rows 4–6, or in
rows 1–4 of a free position between connectors (Q5 at I and Q6 at N, rows 2–4). One free position between connectors.
J1 is turned 90°: pins stacked at position C (+ on row 3, − on row 1), its body over positions B–D, rows 1–4.

| Ref | Positions | Pin 1 → n | Use |
|---|---|---|---|
| J1 | B–D (pins C3, C1) | 12V_IN (+), GND_IN (−) | 12 V in, 2-pole screw terminal, 5.08 mm, turned 90°, pins stacked (+ on top), side wire entry toward the right short side, screws to the front |
| J2 | E–H | FAN1-, 12V, TACH1, FAN1_PWM | fan 1, 4-pin PC fan header (2- and 3-pin plugs use pins 1–2 / 1–3) |
| J3 | J–M | FAN2-, 12V, TACH2, FAN2_PWM | fan 2, same |
| J4 | O–P | 12V, L1- | light (12 V LED bar, 1 A max), JST-XH 2 |
| J5 | R–S | GND, NTC1 | thermistor 1 (TEMP 1), JST-XH 2 |
| J6 | U–V | GND, NTC2 | thermistor 2 (TEMP 2) |
| J7 | X–Y | GND, NTC3 | thermistor 3 (TEMP 3) |

12 V path: J1 + (hole C3) → bus PB1 (C3 – A3 – A4) → F1 (holes A4 → A6, resettable fuse standing on the inner face) → buses PB2–PB6
→ the 12 V pins of J2, J3, J4 (holes F2, K2, O2); wire W14 takes the 12 V from hole D5 to Q4's gate divider on the
main board. Return: J1 − (hole C1) is not on the panel GND: wire W1 (0.5 mm²) takes it to Q4's drain on the main
board; the panel GND bus PB9 (NTC grounds) reaches the main GND through wire W13 (hole I1). F1's disc stands at position A: keep holes B4–B6 free
of standing parts. Its body (~11 mm wide, `MEASURE`) sticks up to ~19 mm out of the inner face (seated on its leads' kink) toward Q3, ~2 mm clear by
estimate: check with the boards in the box before soldering it; if it touches, bend it on its leads away from Q3.

Fan control wires: Q5 (BS170, fan 1) standing in holes I2 I3 I4 = D G S, Q6 (fan 2) in holes N2 N3 N4; drain buses
PB7 / PB8 to J2 / J3 pin 4 (holes H2, M2); the gates take the wires W4 / W7 (D3 / D11). Each source goes to its
header's pin 1 (FAN1- / FAN2-, the fan's switched ground), never to GND: bus PB20 (I4–G4), brown insulated link PL3
(G4–E4) over the 12 V bus PB5, bus PB19 (E4–E2) to J2 pin 1; fan 2 the same with PB22, PL4, PB21 (N4–L4–J4–J2). BS170 pins D G S with the flat face toward you, leads down: check it on the datasheet of the stock part
before soldering (a 2N7000 is S G D).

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
| U1 | 1 | Arduino Nano type, ATmega328P + CH340G, 5 V, micro-USB | ATmega328P and 16 MHz crystal checked on the received board |
| — | 2 | 15-pin female header, 2.54 mm | Nano socket, rows 8 and 14, columns F–T |
| Q1, Q2, Q3, Q4 | 4 | IRLZ44N, TO-220 (logic-level) | light (1 A), fan 1, fan 2 (0.5 A), Q4 reverse-polarity switch in the 12 V return (2 A): RDS(on) ≤ 25 mΩ at VGS 5 V, ≤ 25 mW (Q1–Q3), ≤ 0.1 W (Q4), no heatsink. Pins G D S, tab = drain. Standing, leads ~2 mm above the board. Datasheet in `datasheets/`. |
| F1 | 1 | resettable PTC fuse, 16 V, hold 3 A, radial, 5.08 mm lead pitch (e.g. Littelfuse RGEF300) | inner face, standing; body size `MEASURE` |
| Q5, Q6 | 2 | BS170, N-MOSFET, TO-92, 60 V (old stock) | fan control wires, open drain; pins D G S (check the datasheet) |
| J1 | 1 | TE 282837-2 screw terminal, 2-pole, 5.08 mm pitch, side wire entry, PCB (`datasheets/fiche-technique-1421684-...pdf`) | 12 V in; 10.16 × 8.2 × 10.0 mm; flat pins 0.9 × 0.5 mm (~1.03 mm diagonal), TE asks for Ø1.1 holes: drill its two holes to 1.1–1.2 mm |
| J2, J3 | 2 | 4-pin PC fan header, 2.54 mm, vertical (Molex 47053-1000, KK 254 with friction lock) | fans; 0.65 mm square pins (Molex asks Ø1.02 holes: the 1.0 mm holes fit); polarizing peg cut off (step 6) |
| J4–J7 | 4 | JST-XH 2-pin male, vertical (B2B-XH-A) | light, thermistors |
| R1, R3, R16 | 3 | 10 kΩ | gate pull-downs (outputs off at boot) |
| R2, R4, R17 | 3 | 220 Ω | gate series (gate-charge peak under the pin's 40 mA) |
| CR1, CR2 | 2 | 1N4148 (old stock) | tach inputs: anode on D4 / D8 (internal pull-up), cathode band toward the fan wire |
| R6–R8 | 3 | 47 kΩ | NTC pull-ups (not 4.7 kΩ, see README) |
| R11–R13 | 3 | 10 kΩ | analog pin series protection |
| R20, R21 | 2 | 47 kΩ | Q4 gate divider (VGS ≈ 6 V at 12 V), main board |
| C1–C3 | 3 | 100 nF ceramic, 2.54 mm | NTC filter |
| — | 1 | JST-XH 2-pin female housing with crimp contacts | light cable (the thermistors are already crimped; fans plug in as they come) |
| — | ~0.6 m | bare tinned copper wire, ~0.6 mm | buses MB#, PB# (cut list) |
| — | — | insulated stranded wire: black and brown 0.5 mm²; black, brown, yellow, red 0.14–0.25 mm² | inter-board wires W1–W14 (cut list) |
| — | — | insulated solid wire, red and brown | 5 V links PL1–PL2 (red), fan "−" links PL3–PL4 (brown) on the panel |
| — | — | red / black flexible wire, 0.5 mm²; red / brown flexible wire, 0.25–0.5 mm² | PSU cable (2 A); light cable, 1 A max (lengths `MEASURE`) |
| — | 1 | USB cable, micro-USB to the Pi's USB-A | length `MEASURE` |
| — | — | heat-shrink: white (5 V band); label tape or heat-shrink flags for the W# wires flagged in the cut list | markings |
| — | 2 | ring or spade terminals | PSU end of the 12 V cable |
| — | 1 | cable tie (serflex), ≤ 3.6 mm wide | PSU cable, through the guide on the box's right wall |
| — | 2 | M2.5 × 10 flat-head screw (1 mm head), self-tapping into the printed pillars | lid |
| — | 1 | resettable PTC strap ESKA LP300 (hold 3 A, trip 6.3 A, 24 V, nickel tabs, 27 × 13.3 × 0.8 mm) | PSU cable, red wire, at the PSU's V+ end |
| — | ~4 cm | adhesive-lined heat-shrink, Ø 12 mm (3:1; the strap is 13.3 mm wide) | over the LP300 and its two joints |
| — | 3 | NTC 100k 3950 thermistors, XH-2 crimped | J5–J7 (on hand) |
| — | — | Kapton tape, thermal paste | thermistor mounting (README, *Sensor mounting*) |

Ref numbers R5, R9, R10, R14, R15, R18, R19 are unused (parts of previous designs); diodes are CR# because D# names Nano pins.

Wire colours (default convention of the `hardware-rbd-extension` plugin): black GND, red 12 V, red with a white band
5 V, yellow tach, brown PWM, switched "−" (light, fans) and analog. The AKZ692 screw terminals
([drawing](../datasheets/Zeichnung_AKZ692_254_V.jpg), 2.54 mm) are not used.

Minimum wire section per use (a thicker wire is fine; the AWG number goes up as the wire gets thinner):

| Wires | Current | Minimum | AWG (stranded) |
|-------|---------|---------|----------------|
| PSU cable; W1 (GND_IN, the whole 12 V return) | 2 A | 0.5 mm² | 20 AWG (22 AWG at a push: 0.33 mm², short runs only) |
| W2 (light "−"), light cable | 1 A | 0.25 mm² | 24 AWG (0.5 mm² / 20 AWG preferred, as listed) |
| W3, W6 (fan "−"); fan cables are the fans' own | 0.5 A | 0.25 mm² | 24 AWG (0.5 mm² / 20 AWG preferred, as listed) |
| W4, W5, W7–W14 (signals, 5 V, GND of the NTCs, Q4 gate divider) | < 25 mA | 0.14 mm² | 26 AWG (28 AWG works electrically but breaks easily at the joint) |

Equivalents: 20 AWG = 0.52 mm², 22 AWG = 0.33 mm², 24 AWG = 0.20 mm², 26 AWG = 0.13 mm², 28 AWG = 0.08 mm².

## Build order

Two stages. **Stage 1, temperatures**: the three NTC inputs J5–J7 working on USB alone, no 12 V (enough for bench
temperature measurements). **Stage 2, 12 V side**: fuse path, Q4 on the panel side, fans, light, J1–J4, PSU cable.
The main board is finished at stage 1: its copper side is out of reach once it sits in the box. The panel goes into
its rails at stage 1 (with J5–J7 on it, it no longer passes the lid pillar); its stage 2 work is done in the box, on
its inner face.

Each step ends with its check; do not go on with a failed check. Unpowered checks are continuity / resistance with
the meter. Tools: soldering iron, flush cutters, wire stripper, multimeter.

### Stage 1: temperatures

1. **Main board, resistors** (standing, component side). Rows 6–7, body on the row-6 hole, bent lead on row 7: R4
   in holes J7–J6, R2 M7–M6, R17 R7–R6, and the tach diodes CR1 in L7–L6, CR2 in P7–P6, cathode band on row 6 (the fan
   side). The Nano PCB overhangs row 8 by
   ~1.5 mm and sits ~8.5 mm up (`nano_z`, measured): its edge stops ~1 mm short of the row-7 leads, so keep each
   bent lead's loop between rows 6 and 7, not leaning toward row 8; check with the Nano on its headers before soldering these. Rows 1–2: R3 in holes J2–J1, R1 M2–M1, R16 R2–R1, R21 (47 kΩ) B2–B1; R20 (47 kΩ) in holes B6–B7. Keep
   holes A1, A14 and T6 free. *Check:* each resistor reads its value (220 Ω, 10 kΩ, 47 kΩ); each diode ~0.6 V in diode mode with + on row 7, open the
   other way.
2. **Q1–Q4** standing, leads ~2 mm above the board: Q4 (reverse polarity) G D S in holes B4 C4 D4, Q1 (light) in
   holes M4 N4 O4 and Q3 (fan 2) in holes R4 S4 T4, tab (drain) toward the back (row 5); Q2 (fan 1) turned round, tab toward the front (row 3), G D S in
   holes J4 I4 H4. *Check:* gate to source open; drain to source open with the meter + on the drain, a diode drop
   (~0.5 V in diode mode) with + on the source (body diode).
3. **Nano female headers**, rows 8 and 14, columns F–T, soldered as usual (the Nano itself goes in at step 10).
   *Check:* no continuity between neighbouring pins.
4. **Main buses MB1–MB17** on the copper side (paths and lengths in `renders/board_links.md`), soldered on every pad
   they cross, onto the existing joints at the leads and header pins. *Check:* continuity along each bus; continuity
   between the GND holes I8, H1, H4, J1, M1, N1, O4, R1, T4, B1, D4; 10 kΩ from hole J6 to J1 (R3), M6 to M1 (R1), R6 to
   R1 (R16): the pull-downs, not a short; 47 kΩ from B4 (Q4 gate) to B1 and to B7; no continuity between neighbouring buses.
5. **Main-board ends of W1–W14**, on the copper side, onto the joints of their pads, cut to the lengths of
   `renders/board_links.md`, colours as in the list; flag the wires marked "flag" there (all brown wires, both yellow and both
   black) with their W number at both ends. These joints sit under the board once it is in the box: make them now,
   all fourteen. W9–W13 (5 V, A3–A1, GND) reach the panel at step 7; W1–W8 and W14 stay loose until step 14.
   *Check:* continuity from each wire end to its hole (W1 C4 Q4 drain, W2 N4 Q1 drain, W3 I4 Q2 drain, W4 K6, W5 L6,
   W6 S4 Q3 drain, W7 S6, W8 P6, W9 I14 5V, W10–W12 N14–P14, W13 N1 GND, W14 B7 12V).
6. **Panel, outer face, prepare only**: J1–J7 are soldered with the panel in its rails (with a lid pillar in place,
   the panel does not go in with them on): J5–J7 at step 8, J1–J4 at step 14. Here, check each one fits its holes,
   then put it aside. J2–J7 with their pins on row 2 (table above). J1
   turned 90°, + in hole C3, − in hole C1, wire entry toward position A (the box's right short side), screws to the
   front: drill its two holes to 1.1–1.2 mm first (flat pins). J2, J3: cut
   the polarizing peg flush first (it sits 2.16 mm off the pin row, between two holes), lock wall up toward the lid:
   from outside, Molex circuit 1 then lands on the right, on hole E (J2) / J (J3), = pin 1, FANn-. From here on, keep the connector holes open: solder buses and wires on
   the pad beside the hole, not into it.
7. **Panel, inner face** (standing), out of the box: F1 (holes A4, A6), Q5 and Q6 (holes I2 I3 I4 and N2 N3 N4 = D G
   S), then R6–R8, C1–C3, R11–R13 (NTC section above). F1, Q5 and Q6 serve stage 2 but go in now: their leads are
   trimmed on the outer face, which faces the front wall once the panel is in. Trim every lead flush on the outer face
   (≤ 1 mm: only 1.2 mm to the front wall, `panel_gap`, `MEASURE`); J1's body corner covers the edge of hole A4's pad
   (~0.6 mm in): solder F1's A4 lead on the inner face, cut it flush on the outer face, no solder there (J1 must sit
   flat at step 14). Then the NTC section's buses: **PB9** (GND, D1–X1), **PB10–PB18**, and the **5 V links PL1–PL2**
   (red with white bands, insulated: they cross the GND and node buses). Then the **panel ends of W9–W13** on the
   inner face (panel holes T5, T6, W6, Z6, I1). *Check* (connectors not in yet: a connector pin means its hole's pad,
   table above): W10–W13's flagged numbers match their panel holes (`renders/board_links.md`); continuity between
   panel holes I1, R2, U2, X2 (GND) and to main hole N1; continuity between panel holes T3, W3, Z3, T5 (5 V) and to
   main hole I14; 5 V to GND open; each thermistor pin 2 (panel holes S2, V2, Y2) reads 47 kΩ to panel hole T3 and
   10 kΩ to its panel hole T6, W6, Z6; T6, W6, Z6 to main holes N14, O14, P14: continuity.
8. **Into the box**: the panel in its rails, outer face to the front wall. Then J5–J7 from outside, through their
   windows into their holes (step 6), soldered from inside on the inner face. *Check:* no continuity between
   neighbouring J5–J7 pins. Then the main board on its corner posts, wires folded under it, the loose ends of W1–W8
   and W14 kept apart. *Check:* the boards sit flat, no wire pinched under a corner.
9. **Before the Nano goes in**, with the meter on the header sockets: 5 V to GND open (no thermistor plugged: the
   47 kΩ pull-ups end on an open node); each XH thermistor pin 2 reaches its analog socket through 10 kΩ (J5 → A3,
   J6 → A2, J7 → A1); each XH pin 1 to a GND socket: continuity.
10. **Nano**: in its headers, USB toward the right wall. Plug the USB into the Pi; no 12 V at this stage. *Check:* `ls
    /dev/serial/by-id` shows the CH340; 5 V on the panel's 5 V buses (hole T3).
11. **Flash Klipper** (README, *Klipper config*), then set `serial:` in `klipper/sidekick.cfg`. *Check:* Klipper
    connects to `aux`. The light and fan sections can stay: their outputs drive nothing yet.
12. **Thermistors**: plug them into J5–J7, each `[temperature_sensor]` with its thermistor type in the cfg. *Check:*
    each one reads room temperature in Klipper (a configured thermistor left unplugged reads out of range and Klipper
    shuts down: comment out an input you do not use). Then the bench sheet
    [`tests/bench/FUNC-NTC-001.md`](../tests/bench/FUNC-NTC-001.md).

### Stage 2: 12 V side

13. **Unplug**: USB out, thermistors out, Nano out of its headers; lift the main board off its posts on its wires to
    reach the panel's inner face.
14. **Panel, 12 V side**, in the box: J1–J4 from outside, through their windows into their holes (step 6), soldered
    from inside on the inner face; J1 sits flat over F1's cut A4 lead. *Check:* no continuity between neighbouring
    connector pins. Then **buses PB1–PB8 and PB19–PB22** (inner face, onto the connector joints), the **fan "−"
    links PL3–PL4** (brown, insulated: they cross the 12 V buses PB5 / PB6), then the **panel ends of W1–W8 and W14**
    (panel holes C1, P2, E2, I3, G2, J2, N3, L2, D5). *Check:* each flagged wire's W number matches its panel hole
    (`renders/board_links.md`); continuity J1 + (hole C3) to F1 (hole
   A4); F1 under 0.1 Ω from A4 to A6; continuity between panel holes A6, D5, F2, K2, O2 (12V after F1) and to main hole B7; J1 − (hole C1) to main hole C4 (Q4 drain): continuity; J1 − to GND (I1):
   ~0.5 V in diode mode with + on GND (Q4 body diode), open with + on J1 −; ~94 kΩ (R20 + R21) from D5 to GND; Q5: open from H2 (J2 pin 4, +) to
   E2 (J2 pin 1), ~0.5 V with + on E2 (body diode), Q6 the same from panel hole M2 to panel hole J2 (J3 pin 1), not a short; J2 pin 1
   (panel hole E2) to Q5 source (panel hole I4) and J3 pin 1 (panel hole J2) to Q6 source (panel hole N4): continuity; I4 and N4 to GND (I1): open with
   + on I4 / N4, the Q2 / Q3 body diode (~0.5 V) with + on GND; continuity J4 pin 2 to main hole N4, J2 pin 1 to
   main hole I4, J3 pin 1 to S4, J2 pin 4 to Q5 drain (panel hole I2), J3 pin 4 to Q6
   drain (N2), main hole K6 to Q5 gate (I3), S6 to Q6 gate (N3), J2 pin 3 to L6, J3 pin 3 to P6.
15. **Before the Nano goes back in**, with the meter on the header sockets:
   - 12V to 5 V, 5 V to GND: no continuity; 12V to GND: ~94 kΩ (R20 + R21), not a short;
   - no continuity from J1 + to any Nano header socket;
   - D2 socket → 220 Ω → Q2 gate (hole J4), D5 socket → 220 Ω → Q1 gate (hole M4), D10 socket → 220 Ω → Q3 gate
     (hole R4); D3 socket to Q5 gate (panel hole I3) and D11 to Q6 gate (N3): continuity; D3 / D11 to J2 / J3 pin 4: open
     (the BS170 isolates them); D4 → J2 pin 3 and D8 → J3 pin 3: ~0.6 V in diode mode with + on the socket, open
     the other way (CR1, CR2).

   Then the main board back on its corner posts, wires folded under it. *Check:* it sits flat, no wire pinched.
16. **Cables**, printer unplugged from the wall while you work on the PSU terminals (Safety):
    - PSU cable, red / black 0.5 mm²: the LP300 strap soldered into the red wire a few cm from the PSU end (flux on the
      nickel tabs; slide the heat-shrink on first), adhesive-lined heat-shrink over the strap and both joints, no pull
      on the tabs; ring or spade terminals on the PSU's V+ (red, through the LP300) / V− (black); the board end
      stripped ~6 mm, red into J1 + (the top pin: `12V IN +TOP` on the lid), black into J1 − (bottom),
      both entering from the right side; the cable bent back along the right wall and held by a cable tie through
      the guide on that wall's outer face (tunnel ~12 mm behind the front corner). *Check*, unpowered: continuity from the red
      ring terminal to its board end (~0.03 Ω: the LP300 in series).
    - Light cable: red to J4 pin 1 (+12 V), brown to pin 2 (−); the far end soldered at the LED bar.
    - Fans: their own plugs, no change (4-pin, or 3-pin / 2-pin on the first pins, keyed by the header).
    - *Check*, PSU cover back on, mains on, nothing on the board: +12 V on the red wire against the black one.
17. **12 V alone** (no Nano, no USB): PSU cable into J1, then mains on. *Check:* 12 V on J2 pin 2,
    J3 pin 2, J4 pin 1 against J1 −, nowhere else; 5 to 7 V from main hole B4 to D4 (Q4 gate on: 0 V means W14 or the divider is open; with no load
    the drain–source drop proves nothing).
18. **Nano** back in its headers, USB into the Pi. *Check:* Klipper connects to `aux`.
19. **Channels**: 12 V off, plug the thermistors (J5–J7), the light (J4) and the fans (J2, J3), pick each fan's
    variant in the cfg, then 12 V on. *Check:* each thermistor reads room temperature in Klipper; `light` at 10 %,
    50 %, 100 %; each fan at 0, 50 %, 100 % and its RPM. Then the bench sheets
    ([`tests/bench/bring-up.md`](../tests/bench/bring-up.md)).
20. **Lid** on: its pins rest on A1, A14, T6, its blocks capture the panel's top edge; two M2.5 × 10 flat-head
    screws into the pillars (self-tapping in the plastic: snug, not tight).

## Off-board wires

Lengths are `MEASURE` until the box is placed in the base.

| From | To | Net | Colour | Ends | Length |
|---|---|---|---|---|---|
| PSU +12 V / − | J1 | 12V_IN / GND_IN | red / black, 0.5 mm²; LP300 PTC strap in the red wire at the PSU end | ring or spade at the PSU; stripped ends in the screw terminal | MEASURE |
| LED bar + / − | J4 | 12V / L1- | red / brown | soldered at the bar, XH-2 (+ pin 1) | MEASURE |
| Fan 1, fan 2 | J2, J3 | FANn- / 12V / TACHn / FANn_PWM | their own cables | their own plugs | — |
| Thermistors | J5–J7 | GND / NTC1–NTC3 | as supplied | XH-2 (already crimped) | — |
| Nano micro-USB | Pi USB | USB | — | USB cable | MEASURE |

The light's "−" is switched, not ground: it is brown, never black.

## Klipper

Pins and settings: [`klipper/sidekick.cfg`](../klipper/sidekick.cfg). NTC1 = A3 = `PC3` (J5), NTC2 = A2 = `PC2` (J6),
NTC3 = A1 = `PC1` (J7); light (Q1) D5 = `PD5`; fan 1: switch (Q2) D2 = `PD2`, control wire D3 = `!PD3`, tach D4 =
`^PD4`; fan 2: switch (Q3) D10 = `PB2`, control wire D11 = `!PB3`, tach D8 = `^PB0`; the control wires are
inverted (`!`: the BS170 pulls the wire low when the pin is high). Each fan has a 4-wire and a
2/3-wire variant in the cfg. The 10 kΩ series resistors carry no current: no Klipper setting for them.

## Enclosure (prototype)

[`enclosure.scad`](../mechanicals/enclosure.scad), on the same hole grid as the board plan (origin: hole A1, main
board top face). Print file: [`enclosure.3mf`](../mechanicals/enclosure.3mf) (base and lid as two objects, lid upside
down), regenerated with `python3 -I tools/enclosure_3mf.py [path/to/openscad]`.

- Outside ~88.8 × 59.8 × 28.5 mm (x includes the cable-tie guide).
- Main board on four corner posts that pocket its corners, copper side 4 mm above the floor (room for the buses and
  the wires leaving under it).
- Panel standing on the floor between two rails, against the front wall; one window per connector in that wall
  (plugs go in from outside, the box stays closed). J1's window (9.2 × 11.2 mm over the 8.2 × 10.16 mm body, cut through the front rail too) runs on
  through the box's front-right corner: a notch in the right wall, 3.2 mm along it, z −5.04 to 6.12, so the PSU wires
  come in flat from the right into the terminal's side entry. The terminal screws face the front, outside the box: no
  hole in the lid.
- Right wall, outer face, tunnel centre ~12 mm behind the front corner: a cable-tie guide (block 3.8 × 8 × 10 mm, vertical tunnel
  4 × 1.8 mm, ties up to 3.6 mm wide) holding the PSU cable.
- Right wall: a notch for the Nano's micro-USB plug, open to the top, closed by the lid (its lip has a gap there).
- Lid: locating lip, held by two M2.5 × 10 flat-head screws (1 mm head flush in a Ø4.9 × 1.1 mm counterbore for a Ø4.5 head, from memory: `MEASURE`, Ø2.8 through) into
  pillars merged with the walls (Ø6, Ø2.2 pilot 12 mm deep): back-left corner, and the right wall in front of the
  main board (F1, the main board and the panel's NTC parts fill the other corners); hold-down pins on main holes A1, A14, T6; three slotted blocks capturing the
  panel's top edge; engraved 0.6 mm along each connector's axis: `12V IN +TOP` (+ is J1's top pin), `FAN 1`, `FAN 2`,
  `LIGHT 1A MAX`, `TEMP 1`–`TEMP 3`, arrows to the front wall; `USB` with an arrow to the notch.

The Nano's mounting holes are not used: the female headers hold it.

`MEASURE` before printing (the grid margins `main0`, `px0`, `pz0` are measured): the
tallest part (`above`, IRLZ44N standing), the connector sizes are done (`J1` and `FAN_HDR` from the TE and Molex drawings, `XH2` JST-XH
measured), the resettable fuse's body and leads (`ptc`: its tip must clear Q3), the gap from the panel's outer
face to the front wall (`panel_gap`), the TO-220 size (`to220`). The Nano (1.50 mm PCB, ~8.5 mm up, socket
3.0 mm high and 1.5 mm past the edge) is measured; the USB notch (`usb_open`, 15 × 11 mm) leaves ≥ 2 mm around a
~11 × 7 mm plug overmold: check it against your cable.
