<!-- @req FUNC-NTC-001 -->
# Bench — FUNC-NTC-001 NTC temperature inputs

**Requirement:** [FUNC-NTC-001](../../requirements/functional.md#func-ntc-001)

## Equipment

- Reference thermometer, warm water bath and hot plate (20-100 °C)
- NTC probes 100 kΩ and 50 kΩ, beta 3950 (one per input, or one moved across the inputs), a jumper wire

## Setup

1. Three `[temperature_sensor]` on the three NTC inputs, `pullup_resistor` as on the board. First run:
   `sensor_type: Generic 3950` (100k). Second run: a `[thermistor]` section, 50 kΩ at 25 °C, beta 3950.

## Steps

1. Per thermistor type: probes and reference thermometer together in the bath. Read Klipper and the reference at
   about 20, 40, 60, 80 and 100 °C (water near boiling for the last point), after 1 min to settle.
2. While the bath cools by 2-3 K, watch each Klipper reading.
3. Switch type: change only the Klipper config (`FIRMWARE_RESTART`), plug the other probes, repeat 1-2.
4. Unplug one probe (open), `FIRMWARE_RESTART`; then short its input with the jumper, `FIRMWARE_RESTART`. Repeat
   on each input.

## Pass criteria

- Each input, both types: every reading within ±2 K of the reference from 20 to 100 °C.
- Readings follow the cooling in steps of 1 K or finer.
- Type changed in the config only, no hardware change.
- Open: Klipper error, reading below the minimum. Shorted: Klipper error, reading above the maximum.

## Results

| Date | Release (tag / commit) | measurements | Pass | By | Notes |
|------|------------------------|--------------|------|----|-------|
