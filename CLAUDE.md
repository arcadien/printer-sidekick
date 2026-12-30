# printer-sidekick

Arduino Nano (ATmega328P + CH340G) running Klipper as an aux MCU of a CR-10: 2 fan outputs on 4-pin PC fan headers
(2/3/4-wire fans, tach), 1 dimmable 12 V LED bar (1 A), 3 NTC inputs, 12 V on a screw terminal with a resettable fuse and
reverse-polarity protection. Hand-over
state of the current session: `status.md` (read it first when resuming).

## Map
- `tools/board.py`: **source of truth** for the board (nets, parts, buses, links, inter-board wires, keep-outs). `python3 -I tools/board.py`
  checks, then writes `renders/board.svg`, `renders/wiring.svg` (wiring path) + `renders/board_links.md` (never edit those by hand).
- `tools/kicad_pcb.py` -> `hardware/kicad/{main,panel}.kicad_pcb`: KiCad PCBs mirroring the perfboards (generated from
  `board.py`; run with KiCad's bundled python (AppImage or Windows), see its docstring), renders `renders/{main,panel}_{top,bottom}.png`.
- `mechanicals/enclosure.scad` -> `mechanicals/enclosure.3mf` via `python3 -I tools/enclosure_3mf.py [openscad]`. The 3MF
  is the user's OrcaSlicer project (plates, settings, lid without supports): the tool only refreshes its base and lid
  meshes; close the project in Orca first.
- `klipper/sidekick.cfg`: firmware pins (`aux:PDx` / `aux:PCx`).
- `README.md` (design, circuit, realisation photos), `hardware/assembly.md` (build guide, wiring table), `hardware/bom.md` (bill of materials), `hardware/shopping.md`.
- `hardware/review-checklist.md`: project review checklist (used by `/hardware-rbd-extension:hw-review`).
- `datasheets/`: part datasheets. `datasheets/carte.avif` stays untracked (vendor photo).
- Parts on hand: `~/SynologyDrive/claude/parts-inventory.md`.

## Conventions
- Hardware changes go through `/hardware-rbd-extension:hw-change`; docs in English.
- Wire colours (project convention, wins over the plugin defaults): red/black 12 V pairs, red with a white band 5 V,
  red/brown light cables (a light's "-" is switched: brown, never black), yellow fan tach (D4 / D8), brown other signals.
- Unknown dimensions are tagged `MEASURE` in the scad and written as open in the docs, never as facts.
- Requirement-based development (`/rbd`, `.rbd/config.yml`, `requirements/`): every change comes from a requirement
  ID (`FUNC-LIGHT-001`, levels: subsystem). Commits `plan: <ID>, <subject>` for the files of
  `.rbd/plan-files.yml` (requirements, `.rbd/`; the rbd plugin hook rejects `req(<ID>):` there, used before
  `6c3bc7f`), `test|feat|tech|perf|ui|conf|plat|arch(<ID>):`, `docs:` for docs. Checks are manual bench
  sheets in `tests/bench/<ID>.md`. Lint gate: `uvx ruff check tools && python3 -I tools/board.py`.
  Commits before `6b4274f` used `feat(<area>):` / `fix(<area>):`.
  No git hooks (only the rbd plugin's Claude Code hook). Push to `main` after asking.
