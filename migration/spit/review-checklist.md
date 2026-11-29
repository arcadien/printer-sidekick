# Hardware documentation checklist (SPIT)

Project part of the review; the generic checks come from the `hardware` plugin (`/hardware:doc-review`). Grow it
after each review.

## Sources of truth

- Wires, ends, lengths, build steps: `tools/boards.py` (board wires, nets, connectors) and `tools/harness.py`
  (`EXTRA` wires, `STEPS`, `PIGTAIL`, `TOL`).
- Nets: `tools/kicad_sch_gen.py` → `hardware/kicad/spit.kicad_sch`.
- Conventions: `CLAUDE.md` (*Hardware Conventions*, *Colour code*) and `hardware/design_notes.md` (*Colour code*).
- Values and limits: `requirements/*.md`; measured values: `hardware/measurements.md`.
- Parts in stock: `hardware/shopping_list.md`, *already in stock*.

## Documents in scope

`hardware/spit_harness.html` + `.pdf`, `hardware/spit_wiring.html` (+ its SVG), `hardware/kicad/spit_schematic.pdf`,
`hardware/design_notes.md` (*Wiring*, *Placement*, *Colour code*, boards, connectors), `hardware/bom.md`,
`hardware/shopping_list.md`, `hardware/power_budget.md`, `tests/bench/bring-up.md`, `tests/bench/*.md`,
README parts table.

## Project checks

- Each fact is written once (TECH-BUILD-DOCS-001): a doc links to the requirement or measurement instead of copying
  the value.
- Red / black rails carry the band colour of their rail (none B±, white TP4056 OUT±, yellow VPATH, orange VSYS,
  purple VUSB) on both wires and both ends.
- 30 AWG signals use the role colour of the table and the ring count of their bus (none SPI/local, 1 I2S/PIR,
  2 I2C, 3 microSD); grey is analog sense.
- Charging goes through J1 in the left foot; the TP4056's own micro-USB is shown desoldered.
- `tests/bench/bring-up.md` owns the test order, the bench sheets own the procedures; a harness step ends with links
  to its bring-up steps and sheets, never with a test written again in the guide.
- A reference to a bring-up step, an open question (E-Mx) or a requirement is a link, not plain text.
- Docs in English, generated drawings included; decimal point, not comma (`1.2k`, not `1,2k`).

## Accepted exceptions

Format: `- <file / item>: <deviation> — <why it is intended> (<date>)`.

- `hardware/kicad/spit_schematic.pdf`: one A2 page, unreadable printed on A4 — read on screen or printed A3 / A2;
  the workshop document is the A4 harness guide. A 4-tile A4 export (1:1) is the option if ever needed (2026-11-28).
- `hardware/spit_wiring.html` sketch: no wire end types or lengths — overview of the routes; it links to
  `spit_harness.html`, where every end is typed with its length (2026-11-28; the link is required).
