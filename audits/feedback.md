# Feedback log

Feedback (user remarks, measurements, bench results) that started a change, newest first. Each commit cites it as
`Origin: feedback: ...`; reviews have their own reports in this folder.

| Date | Feedback | Change | Commits |
|------|----------|--------|---------|
| 2026-12-25 | J1 moved from panel position C to A on the board: the panel has a margin past A (`datasheets/plaquettes.jpg`), the terminal fits | J1 + on A3, − on A1, body over positions A–B and the margin; W1 panel end A1 (164 mm); KiCad panel and renders regenerated; printed box kept (J1's old window still fits, label 5 mm off until the next reprint) | 1e939de, 3caca60, this docs commit |
| 2026-12-25 | F1: one lead bent and soldered directly onto a J1 pin | F1 lead 1 on J1 +'s pin (lap joint, hole A4 empty), lead 2 in A6; bus PB1 removed, the other PB# keep their numbers; F1 fitted right after J1 (step 16); KiCad fuse footprint at 7.5 mm pitch | 1e939de, 3caca60, this docs commit |
| 2026-12-12 | Engraved labels on the lid's bed face print as dots: the first layer does not extrude them, even with strokes +0.3 mm | Labels moved to the lid front wall outer face (vertical in print), short: 12V F1 F2 LED T1 T2 T3; none on the bed face, no USB label | e48bcb7, c0de444, 24d2acd |
| 2026-12-11 | Sliced lid (Orca screenshot): one-layer strip bridging the connector windows, tree supports under it; notched wall OK if rigid | Lid windows open as one notch through the wall's free edge, the base lip (1.6 mm) closes their bottom; fingers under 3 mm merged; nothing under 3 layers (assert) | 39f7772, 95377ed, d96c122 |
| 2026-12-11 | Lid front wall too thin: move the connectors and terminal into the box | Front wall 2.8 mm (`wall_f`), 1.2 mm skin over the lip; panel 0.8 mm inward (F1–Q3 margin 0.175 mm) | 9dc4c5a, 160a2f9, fea1766 |
| 2026-12-11 | The box does not fit the build: soldering the JST headers and the screw terminal with the panel in place is too hard, especially on perfboard; print the wall covering the panel with the lid, slide the finished panel into its groove | MECH-ENC-001: front wall and panel groove on the lid, base lip and floor slot, rails and slotted blocks removed, W# +70 mm slack, build order with the panel finished on the bench | 3421f34, ac9e630, 98d35ee, af5dfaf, 0e2dbec, 69c520a, 6cf6461, d9e970d, dee5c67 |
| 2026-12-11 | Give the minimum wire section to use: several AWG in stock | Minimum section and AWG per wire use in the assembly guide | 360063d |
| 2026-12-11 | Build the temperature sensors first, for the Spit measurements (TP4060 charge heating) | Build order in two stages: stage 1 main board complete, panel NTC section + F1/Q5/Q6 (outer-face trim), J5–J7 in the box, Nano, Klipper, thermistors on USB alone; stage 2 the 12 V side in the box | 3cbae64 |
| 2026-12-09 | Printed box: fits, both bare boards well held; with the lid pillar in place the panel cannot go in once the JST headers or the screw terminal are soldered | Build order: J1–J7 soldered last, panel in its rails, from inside; connector holes kept open until then | 244957f |
| 2026-12-09 | Lid screw heads Ø4.5 mm (from memory) | Counterbores Ø5.4 → Ø4.9, still `MEASURE` | 4bdbdff, 4922028 |
| 2026-12-09 | Regenerate the meshes inside the Orca project, as in Spit | `enclosure_3mf.py` refreshes the base and lid meshes in the OrcaSlicer project, keeping plates, positions and settings | 69a6345, 5d65efd |
| 2026-12-09 | The M2.5 lid screws have 1 mm flat heads | Countersinks replaced by Ø5.4 × 1.1 mm counterbores (head diameter `MEASURE`) | fd3c678, 804f5b3 |
| 2026-12-09 | Two or four pillars and M2.5 flat-head screw holes to lock the lid | Two pillars (back-left corner, right wall in front of the main board: the other corners are full), countersunk lid holes | bbb0179, 871c84b |
| 2026-12-09 | J1 turned 90° on the panel, pins stacked, side wire entry toward the right short side; PSU wires come in flat, held by a cable tie | J1 + on panel C3, − on C1; PB1 A4 – A3 – C3; W1 panel end C1, W13 I1; J1 window through the front-right corner, cable-tie guide on the right wall, lid label `12V IN +TOP`; outside 88.8 mm | b00ecd2, 02b89a8, 1908754, a69170d |
| 2026-12-09 | The 0.25 mm strip between the J1 and FAN 1 windows cannot print (0.4 mm minimum line) | Any front-wall strip under 1 mm between two windows is cut over their common height (J1 / FAN 1, FAN 2 / LIGHT) | 63f80d9 |
| 2026-12-09 | J1 is the TE 282837-2 (drawing, 10.16 × 8.2 × 10 mm); no hole in the lid for its screws | J1 window from the drawing; screws face the front (outside), so no lid hole; pins need Ø1.1 holes | 24c7b74 |
| 2026-12-09 | Sliced, the lid hold-down pins, the panel groove and the lid lip were only two lines wide: fragile | Lid lip 1.2 → 2 mm, lid-block back wall 0.7 → 2 mm, base back rail 1.5 → 2.5 mm, a 1.6 × 4 mm fin on each lid pin; third lid block moved off F1 (x 50 → 42). Rule kept: a printed wall that holds something is ≥ 2 mm (≥ 4 lines) | 68bce1a |
| 2026-12-08 | Molex 47053-1000 ordered for J2, J3; its drawing and size | Part number, size, pin-line offset, peg cut off, orientation | 106b0fe, ce26a0f, 3de34a0, f41ea88 |
| 2026-12-08 | JST-XH 2 and Nano measured | Enclosure windows, USB notch, Nano height | 5a19ef0, 84ef493 |
| 2026-12-08 | Both perfboards printed on both faces, mirrored | No printed-face constraint | 447a289 |
| 2026-12-08 | Main and panel perfboards measured (grid margins, thicknesses, corner holes) | Board grid, KiCad, renders, 3MF | 6b37005, b41a939, 3488c1e, 18c068f, e8a0fae, 281ddf7, 6aeb1e2, ac79bdb |
| 2026-12-08 | Resettable ESKA LP300 strap at the PSU end instead of a 5 A blade (review 2026-12-08, finding 5) | Architecture, README, assembly guide, shopping list | ac4a559, 31091cb, 56e02a3 |
| 2026-12-08 | Side-agent note: a broken W14 leaves Q4 off and silently moves the return current onto the USB ground | Bench check of the Q4 gate voltage and the loaded drain-source drop | 17254b4, 254103d |
