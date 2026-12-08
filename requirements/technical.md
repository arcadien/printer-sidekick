# Technical Requirements

<!-- Requirements are added here during Phase 2 of the RBD workflow. -->
<!-- Format: req(ID): title -->

### TECH-PWR-001

**Title:** 12 V power input on a fused screw terminal

**Status:** validated

**Dependencies:** none

**Description:** The fans and the LED bar are supplied from an external 12 V source through a 2-pole screw terminal on the device, separate from the USB supply of the logic, so that the power wiring needs no crimping and the USB port never carries load current. A 3 A fuse on the device protects the input (1 A LED + 2 × 0.5 A fans, with margin). The 12 V ground is shared with the logic ground.

### TECH-PWR-002

**Title:** 12 V input protected against reverse polarity

**Status:** validated

**Dependencies:** [TECH-PWR-001](#tech-pwr-001)

**Description:** 12 V wired the wrong way round on the power input damages nothing on the device and powers no output, so that a wiring mistake on the screw terminal is harmless.
