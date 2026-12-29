# Status (2026-12-29)

Hand-over note for the next session. Being built: Klipper flashed, three probes and the light work in Klipper; fan connectors not fitted yet.

- Design: `README.md` (circuit, open questions), `docs/architecture.md` (decisions), `hardware/assembly.md` (build),
  `tools/board.py` (source of truth for both boards).
- Review of 2026-12-08: `audits/review-2026-12-08.md`, a status per finding and its commits; changes since its
  baseline `6d3393e`: `git log 6d3393e..`. Pushed state: `git log origin/main`.
- Second review `audits/review-2026-12-08-2.md` (baseline `3531b3e`): all 5 findings closed (1 accepted, 2-5 fixed
  2026-12-25).
- 2026-12-09: J1 is the TE 282837-2, turned 90° (pins stacked, wire entry toward the right short side through a
  corner notch, cable-tie guide on the right wall); enclosure thin features thickened for slicing. 2026-12-25, as
  built: J1 moved from position C to A (+ A3, − A1, W1 on A1), its body over the panel's margin past A; it fits.
  F1's lead 1 soldered straight onto J1's + pin (no PB1 any more, hole A4 empty). The printed box and
  `enclosure.scad` / `enclosure.3mf` keep J1's window and `12V` label from position C: J1 at A still fits (window
  5 mm wider than needed, label 5 mm left of J1); move them to position 1 at the next reprint.
  Feedback-originated changes: `audits/feedback.md`.
- 2026-12-19, first power-up on USB alone, no 12 V: a throwaway sketch (not in the repo) read the three 100k 3950
  probes together, J5 (A3) 21.4 °C, J6 (A2) 20.5–20.7 °C, J7 (A1) 20.3–20.9 °C, no reference thermometer; inputs
  left empty read open. This is not the bench sheet FUNC-NTC-001 (accuracy 20–100 °C, short, Klipper errors), still
  to run.
- 2026-12-26, Klipper on a local PC (not the Pi; the Nano as its main `[mcu]`, `aux:` prefixes removed): firmware
  `v0.14.0-18-gf80637c2` built with every optional feature off except ADC, hardware PWM and pulse counter (the default
  set overflows the 328P by ~16 KB), flashed over USB with avrdude at 115200 baud (step 27). Step 28: J5 19.2 °C,
  J6 18.9–19.0 °C, J7 18.6–18.7 °C, stable, no reference thermometer. Light on 12 V (LED bar on J4): on at 100 %,
  dims from 5 % to 100 % and back, no flicker seen on a webcam. Not yet the bench sheets FUNC-NTC-001 /
  FUNC-LIGHT-001. Fan connectors J2 / J3 not fitted yet. On the Pi, rebuild from the Pi's own checkout.
- 2026-12-29 (feedback): panel GND bus PB9 shortened to Q1–X1 (24 mm, was D1–X1), panel holes D1–P1 freed; W13
  panel end moved I1 → Q1 (144 mm, was 121 mm); W5 now 133 mm (was 136 mm). **Open: the built panel still has the
  long PB9 (D1–X1) and W13 on I1**: cut PB9 just before Q1 (remove D1–P1), cut a new 144 mm W13 (black, 0.14–0.25 mm², W13 flag
  both ends; the built one is 121 mm, too short), solder its main end on N1 and its panel end on Q1, then redo the
  step 17 and step 21 GND checks. Regenerating changed the suggested floor-lane order in `renders/wiring.svg` (W5 also
  moved to the gap right of L); lengths other than W5 (133 mm) and W13 (144 mm) are unchanged; wires already laid can
  stay as they are.
- `datasheets/carte.avif`: vendor photo of the Nano, **keep untracked** (it lives on the Windows machine only, so it
  is absent from this checkout: not an error).

## To confirm on the real parts

- Measurements tagged `MEASURE` in `mechanicals/enclosure.scad` (list in `assembly.md`, *Enclosure*); the scad
  asserts F1's tip stays 1 mm clear of Q3.
- **Main risk:** the Nano PCB overhangs row 8 by ~1.5 mm, over the standing R2, R4, R17, CR1, CR2 (rows 6-7): clearance
  `nano_z` is ~8.5 mm (measured), so the PCB edge stops ~1 mm short of their row-7 leads: keep the loops between
  rows 6 and 7, check before soldering them. Nano measured 2026-12-08 (328P, 16 MHz, D13 corner as planned).
- Main board measured 2026-12-08 (grid margins, letters A..T only, 1.0 mm holes). Panel measured too (margins,
  printed letters and numbers). Thickness measured (main 1.5 mm, panel 1.6 mm);
  panel corner holes Ø2 mm, unused. Main board corner holes Ø2 mm
  (3 mm from the edges at A, 2.7 mm at T), unused. Nothing left to measure on the bare boards.
- 2026-12-11 (MECH-ENC-001): panel carried by the lid. New `MEASURE` values: `base_lip` 1.6, `floor_ridge` 1.5,
  `groove_clr` 0.3, `groove_depth` 2.5 (scad), `PANEL_WIRE_SLACK` 70 mm (`tools/board.py`, every W# +70 mm, 133–217
  mm). Front wall `wall_f` 2.8 mm (panel 0.8 mm inward, F1–Q3 margin now 0.175 mm). Check on the print: row-1 joints clear the floor slot's back ridge; the lid's 1.2 mm outer skin below
  the groove lip.
- 2026-12-25: J1 screw terminal, IRLZ44N, F1, LP300 strap and spare BS170 received; the Molex 47053-1000 fan headers
  (J2, J3) not yet. `parts-inventory.md` (Synology): add the received parts once measured.

## Open design points

- README *Open questions* (fan PWM at ~31 kHz, BS170 marking, fan control source).
- Light PWM at ~3.9 kHz below 100 %: no flicker on a webcam (2026-12-26); still to check on the printer camera.
- NTC wires W10-W12 are long (197-217 mm, lid-open slack included): the Nano's A row is on the far side from the panel. Accepted so far.
- A broken W14 (Q4 gate) after the bench check would go unnoticed (return current shifts onto the USB ground):
  accepted, bench TECH-PWR-001 catches it at build time.

## Next

Fit the fan connectors J2 / J3, then the rest of `assembly.md` (12 V side) and the bench sheets (`tests/bench/`); then
the Pi: build and flash from its checkout, `serial:` in `klipper/sidekick.cfg`.
