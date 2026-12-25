# Shopping list

For the parts of [`bom.md`](bom.md). Stock checked against `parts-inventory.md` (2026-12-08), parts received since
then dated in their row (2026-12-25);
"check" = not listed there, or a detail to confirm before ordering.

| Part | Spec | Qty | Used for | Status |
|---|---|---|---|---|
| Screw terminal | TE 282837-2, 2-pole, 5.08 mm pitch, side wire entry, PCB | 1 | J1, 12 V in | received 2026-12-25 (drawing in `datasheets/`) |
| IRLZ44N | N-MOSFET, logic-level, TO-220 | 4 | Q1 light, Q2 / Q3 fans, Q4 reverse polarity | received 2026-12-25 |
| Resettable fuse | PTC, 16 V, hold 3 A, radial, 5.08 mm lead pitch: ESKA FRG300-16F (`datasheets/fiche-technique-524788-eska-frg300-16f-ptc-3a-16v.pdf`) | 1 + spare | F1 | received 2026-12-25 |
| PTC strap fuse | ESKA LP300: hold 3 A, trip 6.3 A, 24 V, nickel tabs | 1 + spare | PSU cable, at the PSU's V+ | received 2026-12-25 |
| Adhesive-lined heat-shrink | Ø 12 mm, 3:1 (the strap is 13.3 mm wide) | ~5 cm | PSU cable | check |
| PC fan header | 4-pin, 2.54 mm, vertical, keyed (Molex 47053 style): Molex 47053-1000, KK 254 vertical header with friction lock, 4 circuits, 3.50 mm PC tail, €3.20 for 5 | 2 (pack of 5) | J2, J3 | **not received yet** (drawing in `datasheets/470531000_sd.pdf`) |
| JST-XH 2-pin | male vertical (B2B-XH-A) + 1 female housing with contacts | 4 + 1 | J4–J7, light cable | check |
| Female header | 15-pin, 2.54 mm | 2 | Nano socket | check |
| Resistors | 10 kΩ ×6, 47 kΩ ×5, 220 Ω ×3 | 14 | gates, NTC, Q4 divider | check |
| 1N4148 | small-signal diode | 2 | CR1, CR2 tach inputs | in stock (old stock) |
| BS170 | N-MOSFET, TO-92, 60 V | 2 | Q5, Q6 fan control wires | in stock (old stock) |
| BS170 | N-MOSFET, TO-92, spares | 5 | spares for Q5, Q6 | received 2026-12-25 |
| Ceramic capacitor | 100 nF, 2.54 mm | 3 | C1–C3 | check |
| Perfboards | 60 × 40 mm and 80 × 20 mm, pad per hole, double-sided: from a common 4-board set (2 × 8, 3 × 7, 4 × 6, 5 × 7 cm, Amazon for example; `datasheets/plaquettes.jpg`) | 1 + 1 | main board, panel | in stock |
| Arduino Nano type | ATmega328P + CH340G | 1 | U1 | in stock |
| LED strip | 12 V, 0.48 A/m | ~2 m | light | in stock (length to check) |
| NTC thermistors | 100k 3950, XH-2 crimped | 3 | J5–J7 | in stock |
| Wire, heat-shrink, ring terminals, USB cable | as in [`bom.md`](bom.md) | — | wiring | check |
| Cable ties (serflex) | ≤ 3.6 mm wide | 1 + spare | PSU cable, guide on the box's right wall | check |
| Lid screws | M2.5 × 10, flat head 1 mm high, self-tapping into the printed pillars | 2 | enclosure lid | check |

Old-stock MOSFETs (IRFZ44N, IRF540N, IRF520) are not usable here: they need a 10 V gate.
