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

### FUNC-FAN-001

**Title:** Two 12 V fan outputs on 4-pin fan connectors

**Status:** validated

**Dependencies:** [FUNC-LINK-001](#func-link-001), [TECH-PWR-001](technical.md#tech-pwr-001)

**Description:** The device has two independent fan outputs, each on a 4-pin fan connector with the common PC fan pinout (ground, 12 V, speed signal, PWM control), so that any common 12 V fan can be used for cooling: a 2- or 3-wire fan uses the first 2 or 3 pins. Klipper sets each output from 0 % to 100 %, through the control wire of a 4-wire fan or by switching the 12 V of a 2- or 3-wire fan; the fan type is chosen in Klipper's configuration, with no hardware change. 0 % stops the fan. Each output supplies up to 0.5 A.

### FUNC-FAN-002

**Title:** Fan speed reported when the fan has a speed signal

**Status:** validated

**Dependencies:** [FUNC-FAN-001](#func-fan-001)

**Description:** When a fan has a speed signal, Klipper reports its speed in RPM so that a stalled fan can be detected: at any setting for a 4-wire fan, and at 100 % for a 3-wire fan, whose switched supply makes the signal unreliable below that. A fan without a speed signal reports 0 RPM and works normally.

### FUNC-LIGHT-001

**Title:** Dimmable 12 V LED bar output, 1 A max

**Status:** validated

**Dependencies:** [FUNC-LINK-001](#func-link-001), [TECH-PWR-001](technical.md#tech-pwr-001)

**Description:** The device has one output for a 12 V LED bar, supplied from the 12 V input. Klipper dims it from 0 % to 100 % by PWM, so that the print area is lit for the user and the camera. The output carries 1 A continuous at any duty cycle. Its PWM frequency is at least 3.5 kHz, to limit banding on the camera image.

### FUNC-SAFE-001

**Title:** Power outputs off without host control

**Status:** validated

**Dependencies:** [FUNC-FAN-001](#func-fan-001), [FUNC-LIGHT-001](#func-light-001)

**Description:** The fan and LED outputs stay off from power-up, during a reset and while the firmware is not running, and go off when Klipper shuts the device down or loses the USB link. Reason: no load runs without host control.
