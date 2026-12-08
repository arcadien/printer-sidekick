<!-- @req FUNC-LIGHT-001 -->
# Bench — FUNC-LIGHT-001 LED bar output

**Requirement:** [FUNC-LIGHT-001](../../requirements/functional.md#func-light-001)

## Equipment

- Bench PSU 12 V, multimeter (ammeter in the LED line), scope or frequency meter
- LED bar; for the 1 A test a load drawing 1 A at 12 V (LED bar long enough, or 12 Ω ≥ 15 W resistor)

## Setup

1. LED bar on the light output, `[output_pin]` with `pwm: True`, `hardware_pwm: True`, `cycle_time: 0.001`.

## Steps

1. `SET_PIN PIN=<light> VALUE=` 0, 0.25, 0.5, 0.75, 1; look at the bar.
2. At 0.5: scope on the LED bar "-" (switched), read the frequency.
3. Swap in the 1 A load. 30 min at `VALUE=1`, then 30 min at `VALUE=0.5`; read the current at the start and touch-check
   the MOSFET and connector at the end.

## Pass criteria

- 0 = dark, 1 = full, brightness rises with the value.
- PWM frequency at least 3.5 kHz.
- 1 A (at 100 %) carried 30 min at each duty cycle; the output still dims and switches afterwards.

## Results

| Date | Release (tag / commit) | measurements | Pass | By | Notes |
|------|------------------------|--------------|------|----|-------|
