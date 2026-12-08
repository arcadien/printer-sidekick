# Platform Requirements

<!-- Requirements are added here during Phase 2 of the RBD workflow. -->
<!-- Format: req(ID): title -->

### PLAT-MCU-001

**Title:** Device runs Klipper MCU firmware on the existing Nano board

**Status:** validated

**Dependencies:** [FUNC-LINK-001](functional.md#func-link-001)

derives_from: [FUNC-LINK-001](functional.md#func-link-001)

**Description:** The control board is the existing Arduino Nano type board (ATmega328P, 16 MHz, CH340G USB-serial). It is flashed over its USB port with Klipper MCU firmware built from the host's own Klipper version, so that the host accepts it (Klipper refuses a version mismatch). No board-specific firmware is written.
