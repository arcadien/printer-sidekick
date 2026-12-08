# Functional Requirements

<!-- Requirements are added here during Phase 2 of the RBD workflow. -->
<!-- Format: req(ID): title -->

### FUNC-LINK-001

**Title:** Klipper drives the device as an auxiliary MCU over USB

**Status:** validated

**Dependencies:** none

**Description:** The device connects to the existing Klipper host (the printer's Raspberry Pi) with a single USB cable and is declared there as an additional MCU, so that its sensors and outputs are used from Klipper's configuration and commands without changing the printer mainboard. Its logic is powered from that USB cable. Klipper restarts the device over the link without a button press, and stops with an error when the link is lost.
