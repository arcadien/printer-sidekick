<!-- @req TECH-PWR-002 -->
# Bench — TECH-PWR-002 reverse polarity

**Requirement:** [TECH-PWR-002](../../requirements/technical.md#tech-pwr-002)

## Equipment

- Bench PSU with current limit, multimeter

## Setup

1. Bare board, Nano not plugged, no load on the outputs. PSU 12 V, current limit 0.1 A, output off.
2. A wire from the PSU "-" to the Nano GND socket on the front row (main hole I8; the top-row GND socket is on no
   bus while the Nano is out): it stands in for the USB ground, which the Pi ties to the
   printer PSU's V− (the real case with the USB plugged in).

## Steps

1. Wire the PSU reversed (PSU "+" to the board "-"), first without, then with the setup-2 wire (USB ground stand-in);
   each time switch on for 10 s. Read the PSU current and the voltage at each
   output 12 V pin (fan 12 V pins, LED bar "+") against board GND. Switch off.
2. Wire the PSU the right way round, set it to 12.6 V, switch on. Read the Q4 gate-source voltage (VGS, main board holes
   B4 to D4) and the 12 V at each output 12 V pin.
3. Repeat step 1 (both cases) at 12.6 V reversed and read the Q4 VGS.

## Pass criteria

- Reversed, with and without the setup-2 wire: no output 12 V pin powered (output pins near 0 V), PSU stays out of current limit, nothing heats.
- Then the right way round: 12 V present at every output 12 V pin (nothing damaged).
- Q4 VGS at 12.6 V: 5 to 7 V the right way round (divider: ~6.3 V expected), under 0.5 V reversed.

## Results

| Date | Release (tag / commit) | measurements | Pass | By | Notes |
|------|------------------------|--------------|------|----|-------|
