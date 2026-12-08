# Functional Requirements

<!-- Requirements are added here during Phase 2 of the RBD workflow. -->
<!-- Format: req(ID): title -->

### FUNC-LINK-001

**Title:** Klipper drives the device as an auxiliary MCU over USB

**Status:** validated

**Dependencies:** none

**Description:** The device connects to the existing Klipper host (the printer's Raspberry Pi) with a single USB cable and is declared there as an additional MCU, so that its sensors and outputs are used from Klipper's configuration and commands without changing the printer mainboard. Its logic is powered from that USB cable. Klipper restarts the device over the link without a button press, and stops with an error when the link is lost.

### FUNC-NTC-001

**Title:** Three NTC temperature inputs

**Status:** validated

**Dependencies:** [FUNC-LINK-001](#func-link-001)

**Description:** The device has three general-purpose temperature inputs, each for a 2-wire NTC thermistor of 100 kΩ or 50 kΩ at 25 °C (beta 3950), so that Klipper reports temperatures inside the printer. The thermistor type is chosen in Klipper's configuration, with no hardware change. Each input reads from 20 °C to 100 °C within ±2 K of a reference thermometer, with a resolution of 1 K or better. Klipper reports an open or shorted sensor as out of range.

**Examples:** open sensor → reading below the minimum → Klipper error; shorted sensor → reading above the maximum → Klipper error.
