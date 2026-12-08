<!-- @req FUNC-SAFE-001 -->
# Bench — FUNC-SAFE-001 outputs off without host control

**Requirement:** [FUNC-SAFE-001](../../requirements/functional.md#func-safe-001)

## Equipment

- Bench PSU 12 V, multimeter, scope, LED bar, a 4-wire and a 2-wire 12 V fan

## Setup

1. LED bar on the light output, 4-wire fan on fan 1, 2-wire fan on fan 2; config as in FUNC-FAN-001.
2. Scope on the LED bar "-" (switched) and on a fan supply switch, triggered on any edge.

## Steps

1. USB unplugged, switch the 12 V on.
2. Plug the USB (Nano powers up, bootloader, then firmware), host Klipper service stopped.
3. Start Klipper; set the LED bar and both fans to 100 % (`SET_PIN`, `SET_FAN_SPEED`). `FIRMWARE_RESTART`.
4. Set all to 100 % again. `M112` (emergency stop, Klipper shuts the device down).
5. `FIRMWARE_RESTART`, set all to 100 % again. Unplug the USB cable.

## Pass criteria

- Steps 1-2: LED bar dark, both fans still, no on pulse on the scope.
- Step 3: outputs go off at the restart and stay off (no on pulse) until Klipper sets them again.
- Steps 4 and 5: LED bar goes dark and both fans stop (the 4-wire fan included).

## Results

| Date | Release (tag / commit) | measurements | Pass | By | Notes |
|------|------------------------|--------------|------|----|-------|
