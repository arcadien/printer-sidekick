# Status (2026-12-08)

Hand-over note for the next session. Last pushed commit: `56e02a3`. Open review findings: `audits/review-2026-12-08.md`.

## Design change 2026-12-08: reverse-polarity switch in the 12 V return (review findings 2, 3)

The high-side AO3401A could not stop a reversed J1 with the USB plugged in (PSU shorted through the board GND and
the USB ground), and the PTC was too slow to save it on a short. Q4 is now an IRLZ44N on the main board (holes B4 C4
D4), drain on J1 − (wire W1, net GND_IN), source on GND, gate divider R20 / R21 (main B6-B7, B2-B1) from 12 V (wire
W14); the panel GND reaches the main board through wire W13. AO3401A and SOT-23 adapter dropped; IRLZ44N quantity 4.
TECH-PWR-001 / -002 bench sheets updated (diode-mode GND check; reversed test with the PSU "-" on the board GND).

## Design change 2026-12-08: BS170 sources on the fan's switched ground

From the full review of 2026-12-08 (finding 1): with the BS170 source on GND, a 4-wire fan at 0 % / shutdown (BS170
on, supply switch off) could take its ground through its PWM pin. Q5 / Q6 now D G S in panel holes I2-I4 / N2-N4,
source to header pin 1 via buses PB21-PB24 and brown links PL3 / PL4 over the 12 V branches; R20 moved to C4-C5 (superseded: R20 is now on the main board, buses renumbered PB19-PB22).
FUNC-FAN-001 bench step 5 checks a 4-wire fan stays still at 0 %. Other review findings: see `audits/review-2026-12-08.md`.

## Design change 2026-12-08: PTC fuse, tach diodes, BS170 (pushed)

Same requirements (TECH-PWR-001, FUNC-FAN-001, FUNC-FAN-002), user-approved:
- F1: resettable PTC 16 V / hold 3 A (RGEF300 class) standing on the panel inner face at position A (holes A4, A6);
  Q4 moved to D4-D6, R20 E4-E5, R21 D2-D1; 12 V runs along panel row 5. Fuse window and `FUSE 3A` label gone.
- Tach: 1N4148 CR1 / CR2 replace R15 / R19 (same holes, cathode on row 6), `^` kept.
- PWM: BS170 Q5 / Q6 open-drain on the panel (holes I1-I3, N1-N3 = S G D), gates on W4 / W7 (D3 / D11 direct),
  R5 / R18 gone; cfg PWM pins inverted (`!PD3`, `!PB3`).
- Open: PTC body size and its ~2 mm clearance to Q3 (`ptc` in the scad, estimate); BS170 stock pinout to check;
  bench sheets TECH-PWR-001 (fuse holder / "fuse intact") and FUNC-FAN-001 step 1 (pins 3-4 "continuity to the
  Nano") no longer match: to update through the test workflow.

## Hardware change for the 9 validated requirements: DONE 2026-12-08 (local commits, not pushed)

- Sources implement `docs/architecture.md`: 2 fans (PC fan headers J2/J3, IRLZ44N Q2/Q3 low side, D2/D3/D4 and
  D10/D11/D8), 1 light (Q1, D5, ~3.9 kHz), 3 NTC (A3-A1; the 4th is dropped, no room on the panel), 12 V on a 5.08 mm
  screw terminal J1 -> 3 A blade fuse F1 (panel outer face, above fan 1, window) -> AO3401A Q4 high side on a SOT-23
  adapter, 47k/47k gate divider.
- Shopping list: `hardware/shopping.md`. IRLZ44N quantity now 3.
- Open (fuse items superseded by the PTC above): outer-face part sizes `J1`, `FAN_HDR`, `XH2` (`MEASURE` in the
  scad); `renders/board.svg` label overlaps not checked visually.
- Next: buy, measure, then the bench sheets (`tests/bench/bring-up.md`).

The sections below describe the previous design (4 NTC, 1 fan, 2 lights, XH-3 power input), kept for reference.

## Working tree

- `datasheets/carte.avif`: vendor photo of the Nano, **keep untracked** (the user will take their own photo, both
  faces). It lives on the Windows machine only, so it is absent from this checkout: not an error.

## Decisions taken (implemented 2026-12-08)

- **Lights: 1 A max each.** The user's 12 V LED strip draws 5.76 W/m = 0.48 A/m, so ~2 m per output. Lid shows
  `LIGHT 1` / `LIGHT 2` plus `1A MAX`.
- **Q1 / Q2 -> IRLZ44N** (to order; the old stock only has 10 V-gate MOSFETs: IRFZ44N, IRF540N, IRF520, 5N60).
  - Datasheet: RDS(on) <= 25 mΩ at VGS 5.0 V (35 mΩ at 4 V), VGS(th) 1-2 V, Qg 48 nC, Qgd 25 nC.
  - Pins G D S, tab = drain. Body 10.5 mm wide (user measured), 15.2 mm long, 4.7 mm thick.
  - At 1 A: 25 mW, no heatsink.
  - Standing (the box is >= 24 mm tall anyway because of the panel); standing height still `MEASURE`.
  - Driven straight from the pin, 10k gate pull-down kept.
  - **R2 / R4: 100 Ω -> 220 Ω.** Gate charge peak current: 100 Ω gives ~50 mA, above the ATmega's 40 mA max.
  - **Light PWM `cycle_time: 0.001`**: Klipper's phase-correct AVR PWM gives ~3.9 kHz (prescaler 8), loss ~60 mW.
    The old `0.0001` gave ~31 kHz, not 10 kHz.
- **Fuse 3 A** (2 x 1 A + fan). The user orders 3 A and 5 A blade fuses and 2-pole screw terminals (5.08 mm pitch
  suggested). J1 may become a screw terminal (comfort; XH-3 is still within its 3 A rating).
- **BS170 / BC337 are dropped for the lights**: BS170 ~0.2 A at 5 V gate; BC337 from a pin (IB ≈ 16 mA) only
  ~0.16 A.
- **R10** (light 2 series resistor): depends on what light 2 drives; 0 Ω (wire link) for a 12 V LED strip. Docs to
  say so.

## Board redesign (proposal of 2026-12-07, superseded by the layout at the end)

No stripboard: the user has double-sided epoxy pad-per-hole perfboards, 2.54 mm pitch:
- 20 x 80 mm = 28 x 6 holes, 5 pieces;
- 60 x 40 mm = 20 x 14 holes, 6 pieces.

The current 22 x 30 plan does not fit either. Proposed split:
- **XH panel on 28 x 6:**
  - J1-J8 (26 positions of 28);
  - the NTC front end: R6-R9 47k, C1-C4 100n, R11-R14 10k;
  - only A0-A3 (already protected) go to the main board.
- **Main board on 20 x 14:**
  - the Nano along the long side (15 pins of 20 holes);
  - 2 x IRLZ44N flat;
  - R1-R5, R10, R15.
  - Low parts may go under the Nano (raised ~8.5 mm on its headers) only as a last resort.
- **Connections without strips:** bare tinned bus wires (~0.6 mm) soldered along each used segment. `board.py` keeps
  its strip-segment model and emits the bus-wire list (row, column from -> to); its checker stays valid.
  Double-sided: links and bus wires can go on either side.
- **Enclosure:**
  - it shrinks to ~50 x 85 mm (the panel length sets it);
  - redo `enclosure.scad` (board sizes, posts, lid pins, ghosts, XH window, USB notch);
  - lid labels: add `1A MAX` to the lights.
- **Workflow:** run it with `/hardware-rbd-extension:hw-change` (sources -> renders -> docs -> doc-reviewer loop ->
  commits by area). The project checklist is `hardware/review-checklist.md`.

## Doc review 2026-12-08 (`/hw-review`, scope all): 13 findings, ALL FIXED 2026-12-08

Fixed via the hw-change workflow (1 reviewer round + fixes). Also: to220 dims set to the datasheet maximums
10.54 x 4.69 x 15.24; panel buses were drawn mirrored on the inner-face view (fixed); Q1/Q2 refs moved off the wire
ends. Still to confirm on the real boards: panel row numbering and printed face, main-board silkscreen naming.
The notes below are kept for reference.

**Panel silkscreen (user, 2026-12-08):** the 80 x 20 perfboard has its LETTERS along the LONG edge: A..Z, AA, AB =
the 28 positions, A at the J1 end (= current position 1, AB = position 28). Numbers 1-6 run across the short edge.
`board.py` and the docs do the opposite (cols A-F across, rows 1-28 along). Mapping: doc `<col><pos>` -> silkscreen
`<letter(pos)><num(col)>`, e.g. doc B4 -> D2 or D5. Most doc names are also real silkscreen names of other holes.

**Questions for the user (block findings 1-4, 6):**
- Panel numbers 1-6: is 1 on the floor edge (col A -> 1) or the top edge (col A -> 6)?
- Panel silkscreen face: outer (XH bodies), inner (NTC parts, buses) or both? Same letter order from the solder side?
- Main 60 x 40: letters A..T along the 20 side, numbers 1..14 along the 14 side, 1 at the front (panel) edge?

**Findings (fix at the source, then regenerate):**
1. error: `assembly.md` panel hole names (lines 8-9, 46-64, 133-140, 162, J table positions) -> `board.py` panel naming.
2. error: `renders/board_links.md` panel paths / W# panel ends -> regenerate after 1.
3. error: `renders/board.svg` panel axes and caption -> `board.py` `panel()` / `render()`.
4. error: `enclosure.scad:23-30` "XH pins in column B" = row 2 or 5 depending on the number direction; write as open.
5. warning: `px0` / `pz0` (panel grid centring) not tagged `MEASURE`, missing from MEASURE lists (assembly.md
   212-215, README:69).
6. warning: main-board naming not checked against its silkscreen (`assembly.md:5`, `board.py:9`).
7. warning: size order mismatch: assembly "28 x 6 holes (80 x 20 mm)" vs board.py `size='6 x 28 holes on an 80 x 20'`.
8. warning: `assembly.md` step 1: say the Nano overhang clearance over R2/R4/R5/R15 depends on unmeasured `nano_z`,
   check before soldering.
9. warning: 7 brown inter-board wires: marking only "W number flag" in step 5; add a marking column in the cut list
   and a check at the panel end (step 7).
10. warning: `board.svg` label overlaps (R15/R5, TACH/FAN_PWM, NTC refs over 5V/GND labels, diamonds over Nano
    I14, N14-Q14) -> `board.py` label offsets.
11. nit: `assembly.md` step 4: give holes (M6-L1, R2-R1) instead of L2G/L1G-GND.
12. nit: `assembly.md` step 7: "J4 pin 2 to R5": name the lead (main K6 / J6).
13. nit: `board_links.md` units "mm2" -> "mm²", "0.14-0.25" -> en dash (`board.py` `WIRES`).

**Answers (user, 2026-12-08, boards not at hand: confirm later):**
- Panel 80 x 20: only letters A..AB are printed, no numbers. Our own convention: 1 = floor edge (doc col A),
  6 = top edge; XH pins on row 2. Hole name = `<letter(pos)><row>`, e.g. doc B4 -> D2.
- Panel printed face: to confirm.
- Main 60 x 40: as assumed (letters A..T along the 20 side, numbers 1..14 along the 14 side, A1 corner = front-left,
  panel side; the letter line runs along row 1). To confirm on the board.

Next: per finding choose fix / accepted / false positive (accepted -> project checklist
`hardware/review-checklist.md`), fixes via `/hardware-rbd-extension:hw-change`.

## Still open (questions for the user, 2026-12-08)

- Pushed 2026-12-08: `50039cc`, `cc2c856`, `36d19ee` (perfboard redesign); `fd2ba90`, `7a5391b`, `8a0f4c6` (doc review).
- **Measure on the real parts** (tagged `MEASURE` in `mechanicals/enclosure.scad`):
  - hole grid centring on the 60 x 40 and 80 x 20 perfboards (`main0`, `px0`, `pz0`);
  - IRLZ44N standing height, leads + body + tab (`to220`, `above` = 19 mm under the lid);
  - XH body: pin line centred or offset across its 5.75 mm (`xh_h`, sets the window);
  - Nano on its female headers: PCB underside height (`nano_z`), USB socket axis (`usb_axis`), plug overmold
    (`usb_open`);
  - panel outer face to the front wall (`panel_gap` = 1.2 mm: panel leads trimmed flush).
- **Main risk:** the Nano PCB overhangs row 8 by ~1.5 mm, over the standing R2, R4, R5, R15 (rows 6-7, bodies on
  row 6). Clearance depends on `nano_z`: check before soldering them.
- **Nano:** do its mounting holes land on the main-board grid (no keep-out in `board.py` yet)? 16 MHz crystal and
  silkscreen pin order to confirm.
- **Wires A0-A3** are long (112-142 mm): the Nano's A row is on the far side from the panel. Acceptable, or flip the
  layout?
- **Fan:** does it accept Klipper's ~31 kHz AVR PWM?
- **Camera banding** with the lights at ~3.9 kHz below 100 % duty: to watch.
- `parts-inventory.md` (Synology) holds the old stock, the LED strip and the perfboards; add the IRLZ44N and the
  screw terminals once received and measured.

## Perfboard redesign: DONE 2026-12-08 (commits 50039cc, cc2c856, 36d19ee; IRLZ44N standing). Notes below kept for reference

User chose: panel standing, XH out through the front-wall window; J1 stays XH-3.
Pad-per-hole PTH boards: model `buses` (net, polyline of holes, bare tinned wire) instead of strip `cuts`; links
(insulated) and inter-board `wires` count as hole ends (max 2 per hole with a lead).

Panel hole names in these notes are the INTERNAL `board.py` names `<col A-F><pos 1-28>`
(`panel_name()` converts: B4 -> D2).

**Main 20 x 14 (cols A-T, rows 1-14), real board 60 x 40 (grid centred: margins 5.87 x, 3.49 y).**
- Nano rotated (USB +x, no mirror): NANO_RIGHT[i] at col T-i row 8 (D6 N8, D5 M8, D3 K8, D2 J8, GND I8);
  NANO_LEFT[i] at col T-i row 14 (A0 Q14, A1 P14, A2 O14, A3 N14, 5V I14, GND G14). Body keep-out cols E-T rows 8-14.
- IRLZ44N **standing** (box is >= 24 mm tall anyway because of the panel): Q2 G M4 / D N4 (L2D) / S O4, body L-P
  rows 3-5; Q1 G R4 / D S4 (L1-) / S T4, body Q-U rows 3-5.
- R4 220R M7-M6, R3 10k L2-L1, R2 220R N7-N6, R1 10k R2-R1 (holes), R5 1k K7-K6, R15 4.7k J7-J6.
- Buses: D2 J8-J7, D3 K8-K7, D5 M8-M7, D6 N8-N7, L2G M6-M2-L2, L1G N6-R6-R2, GND I8-I1-T1, GND O4-O1, GND T4-T1.
- Lid pins on A1, A14, T6.
**Panel 28 x 6 (drawn cols A-F = bottom->top, rows 1-28 = positions), 80 x 20 mm.**
- XH shifted +1: J1 2-4, J2 6-7, J3 9-10, J4 12-15, J5 17-18, J6 20-21, J7 23-24, J8 26-27; pins col B,
  bodies cols A-C (outer face). Inner-face parts only in cols D-F.
- 12V: B4-F4-F14-B14, F6-B6, F9-B9. GND: A2-A26, A2-B2, A12-B12, A(g)-E(g) for g = 17, 20, 23, 26.
- L2-: B10-D10, R10 0R D10-E10 (L2D). NTC k (g = 17, 20, 23, 26): node bus B(g+1)-F(g+1); Ck E(g+1)-E(g);
  47k D(g+1)-D(g+2); 10k F(g+1)-F(g+2) = A(4-k) pad; 5V bus C(g+2)-E(g+2); 5V links C19-C22-C25-C28.
- Inter-board wires (main -> panel): GND N1-A5 (0.5 mm²), L1- S4-B7, L2D N4-E10, FAN_PWM K6-B13, TACH J6-B15,
  5V I14-E19, A3 N14-F19, A2 O14-F22, A1 P14-F25, A0 Q14-F28. Length = Manhattan + 20 mm.
**Box geometry (origin main A1 top face):** panel position k at x = (20 - k) * 2.54, outer face y = -17.6, bottom on
floor top z = -5.6 (col A z = -1.95, XH line col B z = 0.59); floor rails both sides of the panel; inner x
[-26.5, 54.6], y [-18.8, 37.0]; above = 19 (TO-220 top ~17.2, MEASURE); outside ~85 x 60 x 28.6. USB notch right wall
at y 25.4, z 11.5. Lid labels rotated 90 deg along y at each XH x, arrows to the front wall.
Then: docs via a subagent (assembly.md rewrite, README), doc-reviewer, commits.
