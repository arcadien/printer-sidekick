<!-- @req MECH-ENC-001 -->
# Bench — MECH-ENC-001 front panel carried by the lid

**Requirement:** [MECH-ENC-001](../../requirements/mechanical.md#mech-enc-001)

## Equipment

- Printed base and lid (`mechanicals/enclosure.3mf`), front-panel perfboard, main board, panel-to-main wires
- Soldering iron, flashlight

## Setup

1. Base and lid sliced from `mechanicals/enclosure.3mf` as shipped, printed, support material off.

## Steps

Run during the build, stage 1 (`hardware/assembly.md`; section and step numbers as of this sheet's commit).

1. Given the bare front-panel perfboard out of the enclosure (section C, *Panel, on the bench*, steps 13-21), when all its parts are soldered (connectors and screw
   terminal included), then nothing on the panel is left to solder.
2. Given the soldered panel (section D, *Into the box*, step 22), when it is slid into the lid's groove, then it seats fully behind the connector windows.
3. Given the panel in the lid, wired to the main board in the base (section D, step 23), when the lid is laid open beside the base, then
   no wire is strained or unplugged.
4. Given the lid laid open, when it is closed onto the base and its two M2.5 screws are fitted (section D, step 25), then the panel is held in place (shake the closed box, lid screws fitted:
   no rattle, no movement) and the lid's wall section meets the base with no visible gap (check under a flashlight).
5. Given the printed parts, when they are inspected, then neither shows support material or support scars.

## Pass criteria

- Step 1: the panel is complete before it goes into the enclosure.
- Step 2: the panel slides into the lid groove without force and stays there; every connector lines up with its window.
- Step 3: the lid lies open beside the base with the panel connected.
- Step 4: closed lid: panel held, no visible gap between the lid wall section and the base.
- Step 5: base and lid printed without supports.

## Results

| Date | Release (tag / commit) | measurements | Pass | By | Notes |
|------|------------------------|--------------|------|----|-------|
