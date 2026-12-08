<!-- @req TECH-PWR-002 -->
# Bench — TECH-PWR-002 reverse polarity

**Requirement:** [TECH-PWR-002](../../requirements/technical.md#tech-pwr-002)

## Equipment

- Bench PSU with current limit, multimeter

## Setup

1. Bare board, Nano not plugged, no load on the outputs. PSU 12 V, current limit 0.1 A, output off.

## Steps

1. Wire the PSU reversed (PSU "+" to the board "-"), switch on for 10 s. Read the PSU current and the voltage at each
   output 12 V pin (fan 12 V pins, LED bar "+") against board GND. Switch off.
2. Wire the PSU the right way round, set it to 12.6 V, switch on. Read the AO3401A gate-source voltage (VGS) and the
   12 V at each output 12 V pin.
3. Repeat step 1 at 12.6 V reversed and read the AO3401A VGS.

## Pass criteria

- Reversed: no output 12 V pin powered (output pins near 0 V), PSU stays out of current limit, nothing heats.
- Then the right way round: 12 V present at every output 12 V pin (nothing damaged).
- |VGS| of the AO3401A is 7 V or less (divider: ~6.3 V expected), both polarities, at 12.6 V input.

## Results

| Date | Release (tag / commit) | measurements | Pass | By | Notes |
|------|------------------------|--------------|------|----|-------|
