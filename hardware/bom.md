# Bill of materials

Parts for one printer-sidekick, from the board source (`tools/board.py`) and the enclosure (`mechanicals/enclosure.scad`).
Build steps and wire cut list: [`assembly.md`](assembly.md); what is on hand or to buy: [`shopping.md`](shopping.md).

## Electronics and wiring

| Ref | Qty | Part | Note |
|---|---|---|---|
| — | 1 | perfboard 20 × 14 holes (60 × 40 mm), double-sided, pad per hole | main board (on hand); the 4 × 6 cm board of a common 4-board set (2 × 8, 3 × 7, 4 × 6, 5 × 7 cm, sold on Amazon for example; photo `datasheets/plaquettes.jpg`) |
| — | 1 | perfboard 28 × 6 holes (80 × 20 mm), double-sided, pad per hole | panel (on hand); the 2 × 8 cm board of the same set: a ~5.5 mm margin past position A, which carries J1's body |
| U1 | 1 | Arduino Nano type, ATmega328P + CH340G, 5 V, micro-USB | ATmega328P and 16 MHz crystal checked on the received board |
| — | 2 | 15-pin female header, 2.54 mm | Nano socket, rows 8 and 14, columns F–T |
| Q1, Q2, Q3, Q4 | 4 | IRLZ44N, TO-220 (logic-level) | light (1 A), fan 1, fan 2 (0.5 A), Q4 reverse-polarity switch in the 12 V return (2 A): RDS(on) ≤ 25 mΩ at VGS 5 V, ≤ 25 mW (Q1–Q3), ≤ 0.1 W (Q4), no heatsink. Pins G D S, tab = drain. Standing, leads ~2 mm above the board. Datasheet in `datasheets/`. |
| F1 | 1 | resettable PTC fuse, 16 V, hold 3 A, radial, 5.08 mm lead pitch: ESKA FRG300-16F ([datasheet](../datasheets/fiche-technique-524788-eska-frg300-16f-ptc-3a-16v.pdf), FRU300 rows) | inner face, standing; body size `MEASURE` |
| Q5, Q6 | 2 | BS170, N-MOSFET, TO-92, 60 V (old stock) | fan control wires, open drain; pins D G S (check the datasheet) |
| J1 | 1 | TE 282837-2 screw terminal, 2-pole, 5.08 mm pitch, side wire entry, PCB (`datasheets/fiche-technique-1421684-...pdf`) | 12 V in; 10.16 × 8.2 × 10.0 mm; flat pins 0.9 × 0.5 mm (~1.03 mm diagonal), TE asks for Ø1.1 holes: drill its two holes to 1.1–1.2 mm |
| J2, J3 | 2 | 4-pin PC fan header, 2.54 mm, vertical (Molex 47053-1000, KK 254 with friction lock) | fans; 0.65 mm square pins (Molex asks Ø1.02 holes: the 1.0 mm holes fit); polarizing peg cut off (step 16) |
| J4–J7 | 4 | JST-XH 2-pin male, vertical (B2B-XH-A) | light, thermistors |
| R1, R3, R16 | 3 | 10 kΩ | gate pull-downs (outputs off at boot) |
| R2, R4, R17 | 3 | 220 Ω | gate series (gate-charge peak under the pin's 40 mA) |
| CR1, CR2 | 2 | 1N4148 (old stock) | tach inputs: anode on D4 / D8 (internal pull-up), cathode band toward the fan wire |
| R6–R8 | 3 | 47 kΩ | NTC pull-ups (not 4.7 kΩ, see README) |
| R11–R13 | 3 | 10 kΩ | analog pin series protection |
| R20, R21 | 2 | 47 kΩ | Q4 gate divider (VGS ≈ 6 V at 12 V), main board |
| C1–C3 | 3 | 100 nF ceramic, 2.54 mm | NTC filter |
| — | 1 | JST-XH 2-pin female housing with crimp contacts | light cable (the thermistors are already crimped; fans plug in as they come) |
| — | ~1 m | bare tinned copper wire, ~0.6 mm | buses MB#, PB# (cut list: 0.56 m, plus margin) |
| — | — | insulated stranded wire: black and brown 0.5 mm²; black, brown, yellow, red (W9, 5 V: add white heat-shrink bands) 0.14–0.25 mm² | inter-board wires W1–W14 (cut list) |
| — | — | insulated solid wire, red and brown | 5 V links PL1–PL2 (red, add white heat-shrink bands), fan "−" links PL3–PL4 (brown) on the panel |
| — | — | red / black flexible wire, 0.5 mm²; red / brown flexible wire, 0.25–0.5 mm² | PSU cable (2 A); light cable, 1 A max (lengths `MEASURE`) |
| — | 1 | USB cable, micro-USB to the Pi's USB-A | length `MEASURE` |
| — | — | heat-shrink: white (5 V band); label tape or heat-shrink flags for the W# wires flagged in the cut list | markings |
| — | 2 | ring or spade terminals | PSU end of the 12 V cable |
| — | 1 | cable tie (serflex), ≤ 3.6 mm wide | PSU cable, through the guide on the box's right wall |
| — | 1 + 1 spare | glass fuse 5×20 mm, fast-blow F 3.15 A, 250 V, breaking capacity L (35 A); not T (time-lag) | PSU cable, red wire, at the PSU's V+ end |
| — | 1 | inline fuse holder 5×20 mm, for 0.5 mm² (20 AWG) wire | holds the PSU cable fuse |
| — | 2 × ~3 cm | heat-shrink, sized for the holder lead joints on 0.5 mm² wire | PSU cable, fuse holder joints |
| — | 2 | M2.5 × 10 flat-head screw (1 mm head), self-tapping into the printed pillars | lid |
| — | 3 | NTC 100k 3950 thermistors, XH-2 crimped | J5–J7 (on hand) |
| — | — | Kapton tape, thermal paste | thermistor mounting (README, *Sensor mounting*) |

Ref numbers R5, R9, R10, R14, R15, R18, R19 are unused (parts of previous designs); diodes are CR# because D# names Nano pins.

## Printed parts

| Part | Qty | Source | Note |
|---|---|---|---|
| Base | 1 | `mechanicals/enclosure.scad` (`part="base"`), plate in `mechanicals/enclosure.3mf` | floor, main board posts, side and back walls, front lip, floor slot for the panel |
| Lid | 1 | `mechanicals/enclosure.scad` (`part="lid"`), plate in `mechanicals/enclosure.3mf` | prints outer face down, no supports; carries the front wall, the connector notch and the panel groove |
