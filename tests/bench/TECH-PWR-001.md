<!-- @req TECH-PWR-001 -->
# Bench — TECH-PWR-001 12 V power input

**Requirement:** [TECH-PWR-001](../../requirements/technical.md#tech-pwr-001)

## Equipment

- Bench PSU with current limit, multimeter
- For step 6: LED bar (or load) at 1 A, two fans or loads at 0.5 A

## Setup

1. Bare board, Nano not plugged. PSU set to 12 V, current limit 0.1 A, output off.

## Steps

1. Inspect the input: 2-pole screw terminal, resettable PTC fuse on the board, marked hold 3 A (ESKA FRG300-16F).
2. Meter in diode mode: input "-" terminal to the Nano GND socket on the front row (main hole I8), both ways (Q4
   body diode); input "+" to the Nano socket 5 V and VIN pins: no continuity.
3. Wire the PSU to the terminal with bare wire ends (no crimp), switch on. Read the PSU current, the 12 V at each
   output connector (fan 12 V pins, LED bar "+") and the Q4 gate voltage (main holes B4 to D4).
4. Switch off.
5. (Final install.) PSU cable, unpowered: inline 5×20 fuse holder in the red wire at the PSU end, fuse marked F 3.15 A;
   meter from the red ring / spade to the red board end: continuous.
6. (End of bring-up, Nano plugged and on USB.) Connect all loads, set the LED bar and both fans to 100 %
   (`SET_PIN`, `SET_FAN_SPEED`), current limit 3 A, run 10 min; at the end read the volts across Q4 (main holes C4 to D4).

## Pass criteria

- 2-pole screw terminal, takes bare wires; resettable fuse, hold 3 A, on the board.
- Input "-" joined to the logic GND through Q4: ~0.5 V with + on GND, open with + on input "-" (unpowered); with
  the PSU on, Q4 gate 5 to 7 V (0 V: wire W14 or the divider open); input "+" not continuous with the Nano 5 V or VIN (USB carries no load
  current).
- 12 V present at every output 12 V pin with the PSU on.
- Step 5: PSU cable fuse fast-blow (F, not T), 3.15 A, 5×20 mm, in the red wire at the PSU end; red wire continuous through it.
- Step 6: 2 A total load (1 A LED + 2 x 0.5 A fans) runs 10 min with the PTC not tripped (12 V still at every output at the end), and under 0.1 V across Q4 (~0.04 V expected; ~0.5 V means Q4 is off and
  the return runs through its body diode, pushing part of it onto the USB ground).

## Results

| Date | Release (tag / commit) | measurements | Pass | By | Notes |
|------|------------------------|--------------|------|----|-------|
