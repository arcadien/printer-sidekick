<!-- @req FUNC-FAN-001 -->
# Bench — FUNC-FAN-001 fan outputs

**Requirement:** [FUNC-FAN-001](../../requirements/functional.md#func-fan-001)

## Equipment

- Bench PSU 12 V, multimeter (ammeter in the fan line)
- 12 V fans: 2-wire, 3-wire, 4-wire; a load drawing 0.5 A at 12 V (fan, or 24 Ω ≥ 6 W resistor)

## Setup

1. Two `[fan_generic]`, one per output. 4-wire: `pin` = control-wire pin, `enable_pin` = supply switch.
   2/3-wire: `pin` = supply switch. Pins: `klipper/sidekick.cfg` (fan 1: switch D2, PWM D3, tach D4; fan 2: switch D10, PWM D11, tach D8).

## Steps

1. Unpowered: 12 V off, USB unplugged, Nano out of its socket, no fan. On each connector: pin 3 to the tach socket
   (D4 / D8) reads as a diode (diode mode, red probe on the socket: ~0.6 V; reversed: open); pin 4 continuous with the
   BS170 drain (panel hole I2 / N2); pin 4 to the D3 / D11 socket: no continuity.
2. Powered: Nano in its socket, USB to the Pi, Klipper running, then 12 V on. First with no fan, on each connector,
   volts from pin 1 to pin 2: 12 V at `SPEED=1`, close to 0 V at 0. Then for each output and each fan type (config
   change only, `FIRMWARE_RESTART`): `SET_FAN_SPEED FAN=<fan> SPEED=` 0, 0.25, 0.5, 1.
3. 4-wire fan on fan 1 at 1, 2-wire fan on fan 2: set fan 2 to 0, then 1, and watch fan 1.
4. 0.5 A load on each output in turn, at 1 for 10 min; read the current; then 0.
5. 4-wire fan on each output in turn, 4-wire variant: `SET_FAN_SPEED` 1, then 0; watch and listen to the fan for
   1 min; then 12 V on with Klipper stopped (Nano powered, pins undriven), watch it again. With the fan at 0, pin 1
   to pin 2 reads close to 0 V (no supply through the PWM wire).

## Pass criteria

- Step 1: tach diode in the right direction, pin 4 on the BS170 drain only.
- Step 2, no fan: pin 1 to pin 2 at 12 V when on, close to 0 V when off.
- Pinout GND, 12 V, speed signal, PWM control on pins 1-4; 2- and 3-wire plugs fit the first pins.
- Each output, each fan type: 0 stops the fan, speed rises with the setting, 1 = full speed.
- Fan type changed in the config only, no hardware change.
- Outputs independent: setting one leaves the other unchanged.
- 0.5 A carried 10 min per output; the output still switches off at 0.
- Step 5: the 4-wire fan at 0 (control wire held low by the BS170) and with the pins undriven stays fully still: no
  turning, no twitch, no hum.

## Results

| Date | Release (tag / commit) | measurements | Pass | By | Notes |
|------|------------------------|--------------|------|----|-------|
