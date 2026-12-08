<!-- @req FUNC-FAN-002 -->
# Bench — FUNC-FAN-002 fan speed

**Requirement:** [FUNC-FAN-002](../../requirements/functional.md#func-fan-002)

## Equipment

- Bench PSU 12 V, scope or frequency meter
- 12 V fans: 2-wire, 3-wire, 4-wire

## Setup

1. Fan outputs configured as in FUNC-FAN-001, with `tachometer_pin` on each output's tach pin (pull-up `^`).
2. RPM read in Mainsail, or `curl 'localhost:7125/printer/objects/query?fan_generic%20<fan>'` (`rpm` field).

## Steps

1. 4-wire fan: `SET_FAN_SPEED` 0.25, 0.5, 1; at each, read the RPM and the tach frequency on the scope.
2. 4-wire fan at 0.5: hold the hub still with a finger (fan stalled); read the RPM.
3. 3-wire fan at 1: read the RPM and the tach frequency; stall it, read the RPM.
4. 2-wire fan at 1: read the RPM; check the fan runs.
5. Repeat 1-4 on the other output.

## Pass criteria

- 4-wire, each setting, and 3-wire at 100 %: RPM reported, consistent with the tach frequency (2 pulses per turn:
  RPM = 30 x f).
- Stalled fan: reported RPM drops to 0.
- 2-wire fan: 0 RPM reported, fan runs normally.

## Results

| Date | Release (tag / commit) | measurements | Pass | By | Notes |
|------|------------------------|--------------|------|----|-------|
