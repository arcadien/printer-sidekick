<!-- @req FUNC-LINK-001 -->
# Bench — FUNC-LINK-001 USB link to the Klipper host

**Requirement:** [FUNC-LINK-001](../../requirements/functional.md#func-link-001)

## Equipment

- Klipper host (Pi) with the printer config, one USB cable

## Setup

1. Nano flashed (PLAT-MCU-001) and plugged in the board. 12 V input disconnected.
2. `[mcu aux]` declared in the host config with its `/dev/serial/by-path` link (by-id can be the same name as a CH340 printer mainboard's), `restart_method: arduino`; printer
   mainboard config and firmware untouched.

## Steps

1. Plug the single USB cable from the Pi to the Nano. `FIRMWARE_RESTART`; read the state in Mainsail.
2. Read an `aux` sensor (e.g. `QUERY_ADC` or a `temperature_sensor` value) while the 12 V input is off.
3. `FIRMWARE_RESTART` again without touching the board; check `klippy.log` for the `aux` reconnect.
4. Unplug the USB cable while Klipper is ready.

## Pass criteria

- Klipper ready with `aux` connected over one USB cable, no printer mainboard change.
- `aux` runs with the 12 V input off (logic powered from USB).
- `FIRMWARE_RESTART` restarts `aux` with no button press.
- USB unplugged: Klipper stops with an error naming `aux` (lost communication).

## Results

| Date | Release (tag / commit) | measurements | Pass | By | Notes |
|------|------------------------|--------------|------|----|-------|
