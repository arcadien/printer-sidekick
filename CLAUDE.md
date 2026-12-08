# printer-sidekick

Arduino Nano (ATmega328P + CH340G) running Klipper as an aux MCU of a CR-10: 2 PWM lights, 4-wire fan, 4 NTC. Hand-over
state of the current session: `status.md` (read it first when resuming).

## Map
- `tools/board.py`: **source of truth** for the board (nets, parts, buses, links, inter-board wires, keep-outs). `python3 -I tools/board.py`
  checks, then writes `renders/board.svg` + `renders/board_links.md` (never edit those by hand).
- `mechanicals/enclosure.scad` -> `mechanicals/enclosure.3mf` via `python3 -I tools/enclosure_3mf.py [openscad]`.
- `klipper/sidekick.cfg`: firmware pins (`aux:PDx` / `aux:PCx`).
- `README.md` (design, circuit, open points), `hardware/assembly.md` (build guide, BOM, wiring table).
- `hardware/review-checklist.md`: project review checklist (used by `/hardware-rbd-extension:hw-review`).
- `datasheets/`: part datasheets. `datasheets/carte.avif` stays untracked (vendor photo).
- Parts on hand: `~/SynologyDrive/claude/parts-inventory.md`.

## Conventions
- Hardware changes go through `/hardware-rbd-extension:hw-change`; docs in English.
- Wire colours: plugin defaults (red/black 12 V pairs, red/brown light cables: a light's "-" is switched, brown, never
  black; yellow D2 tach, brown other signals).
- Unknown dimensions are tagged `MEASURE` in the scad and written as open in the docs, never as facts.
- No git hooks. Commit prefixes in use: `feat(<area>):`, `fix(<area>):`, `docs:`. One commit per area; push to `main`
  after asking.
