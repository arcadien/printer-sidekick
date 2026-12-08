# Architecture

Last updated: 2026-12-08 — requirement: [FUNC-FAN-001](../requirements/functional.md#func-fan-001) (first set: [FUNC-LINK-001](../requirements/functional.md#func-link-001), [PLAT-MCU-001](../requirements/platform.md#plat-mcu-001), [TECH-PWR-001](../requirements/technical.md#tech-pwr-001),
[TECH-PWR-002](../requirements/technical.md#tech-pwr-002), [FUNC-NTC-001](../requirements/functional.md#func-ntc-001), [FUNC-FAN-001](../requirements/functional.md#func-fan-001), [FUNC-FAN-002](../requirements/functional.md#func-fan-002), [FUNC-LIGHT-001](../requirements/functional.md#func-light-001), [FUNC-SAFE-001](../requirements/functional.md#func-safe-001))

The hardware sources (`tools/board.py`, `klipper/sidekick.cfg`, `mechanicals/enclosure.scad`) implement this design;
`tools/board.py` is the source of truth for holes and nets.

## Component Diagram

```mermaid
graph TD
  Host["Klipper host (Pi 4, printer.cfg)"] -->|USB serial, Klipper protocol| MCU["Nano MCU (ATmega328P + CH340G, Klipper firmware)"]
  MCU -->|ADC pins| NTC["NTC front end x3"]
  MCU -->|PWM + digital pins| Fan["Fan stage x2"]
  MCU -->|hardware PWM pin| Light["Light stage"]
  Power["Power input (screw terminal, fuse, reverse-polarity switch)"] -->|protected 12 V| Fan
  Power -->|protected 12 V| Light
  Host -.->|USB 5 V| MCU
```

The only software is Klipper itself: the host config selects thermistor types, fan types and PWM settings. Every
other component is hardware; the interfaces are nets and pins.

## Component Responsibilities

| Component | Responsibility | Requirement(s) |
|-----------|----------------|----------------|
| Klipper host | Declares the device as MCU `aux`, reads temperatures and fan speeds, sets duty cycles, shuts down on link loss or out-of-range reading | [FUNC-LINK-001](../requirements/functional.md#func-link-001), [FUNC-NTC-001](../requirements/functional.md#func-ntc-001), [FUNC-FAN-001](../requirements/functional.md#func-fan-001), [FUNC-FAN-002](../requirements/functional.md#func-fan-002), [FUNC-SAFE-001](../requirements/functional.md#func-safe-001) |
| Nano MCU | Klipper MCU firmware on the existing Nano; USB link, logic powered from USB only (nothing on VIN); DTR reset | [FUNC-LINK-001](../requirements/functional.md#func-link-001), [PLAT-MCU-001](../requirements/platform.md#plat-mcu-001) |
| NTC front end | Per input: 5 V → 47 kΩ → node → NTC → GND, 100 nF node–GND, 10 kΩ node → ADC pin (protects the pin from a stray 12 V). Suits 100k and 50k beta 3950 over 20–100 °C (≥ 1.8 counts/K) | [FUNC-NTC-001](../requirements/functional.md#func-ntc-001) |
| Fan stage (x2) | 4-pin PC fan header (1 GND switched, 2 12 V, 3 tach, 4 PWM). Low-side IRLZ44N in the fan ground return, 220 Ω gate series, 10 kΩ gate pull-down. PWM control wire driven open-drain by a BS170 on the panel (gate straight on a hardware PWM pin, source on the fan's switched ground, connector pin 1, drain on connector pin 4; the fan's own pull-up sets the high level), logic inverted. Tach input through a 1N4148 (anode on the pin, cathode on the tach wire), internal pull-up | [FUNC-FAN-001](../requirements/functional.md#func-fan-001), [FUNC-FAN-002](../requirements/functional.md#func-fan-002), [FUNC-SAFE-001](../requirements/functional.md#func-safe-001) |
| Light stage | Low-side IRLZ44N, 220 Ω gate series, 10 kΩ gate pull-down, hardware PWM at ~3.9 kHz (`cycle_time: 0.001`, timer0), 1 A continuous | [FUNC-LIGHT-001](../requirements/functional.md#func-light-001), [FUNC-SAFE-001](../requirements/functional.md#func-safe-001) |
| Power input | 2-pole screw terminal (5.08 mm), then a resettable PTC fuse (16 V, hold 3 A) on the panel's inner face, then a high-side AO3401A reverse-polarity switch; 12 V ground tied to logic ground | [TECH-PWR-001](../requirements/technical.md#tech-pwr-001), [TECH-PWR-002](../requirements/technical.md#tech-pwr-002) |

### Fan stage, per fan type (Klipper `fan_generic`)

- 4-wire: `pin` = control-wire PWM pin, inverted (`!`: pin high = BS170 on = control wire low; hardware PWM,
  ~31 kHz), `enable_pin` = supply switch: 0 % cuts the supply, so the fan stops even if it idles at 0 % PWM; tach
  valid at any setting.
- 2/3-wire: `pin` = supply switch (software PWM, low frequency), control-wire pin unused; tach valid at 100 % only.

### Safe state

Every power MOSFET gate (the IRLZ44N supply and light switches) has a pull-down, so all outputs are off while the
pins are high-impedance (power-up, reset, no firmware). The control-wire BS170 gates have none: with the BS170 off
(or floating) a 4-wire fan would run full, but its supply switch is off until Klipper enables it, so the fan stays
still ([FUNC-SAFE-001](../requirements/functional.md#func-safe-001) holds). With the BS170 on (0 % and shutdown, the inverted pin is high) the fan still finds
no ground: the BS170 source is on the fan's switched ground, not GND, so the fan's PWM pin cannot return its supply
current through the BS170 while the supply switch is off. On shutdown or link loss Klipper drives the pins to their shutdown value, 0 ([FUNC-SAFE-001](../requirements/functional.md#func-safe-001)).

### Reverse polarity

The protection is high-side (P-MOSFET in the 12 V line), not an N-MOSFET in the ground return: the 12 V ground is
shared with the USB ground ([TECH-PWR-001](../requirements/technical.md#tech-pwr-001)), so with a reversed supply a low-side switch would let the return current
bypass it through the USB cable and the Pi. Part: AO3401A from stock (P-channel, SOT-23, -30 V, -4 A; as in the Spit
project), drain on the terminal side, source on the load side, so its body diode conducts in the right polarity.

Its gate is rated ±12 V only, and the input can reach 12.6 V, so the gate sits on a 47 kΩ / 47 kΩ divider: 47 kΩ
gate to source, 47 kΩ gate to ground. VGS ≈ -6 V at 12 V (-6.3 V at 12.6 V): fully on (RDS(on) well under 100 mΩ,
~0.2 W at the 2 A real maximum load), half the gate rating, ~0.13 mA quiescent. Reversed supply: VGS ≈ 0, off.

### Pin assignment

| Function | Pin | Note |
|----------|-----|------|
| Fan 1 supply switch / control wire / tach | D2 / D3 / D4 | D3 timer2 hardware PWM |
| Light | D5 | timer0 hardware PWM (~3.9 kHz) |
| Fan 2 tach / supply switch / control wire | D8 / D10 / D11 | D11 timer2, same frequency as D3 |
| NTC 1-3 | A3-A1 | |
| Spare | D6, D7, D9, D12, A0, A4, A5 | D6 shares timer0 with D5 |

D9/D10 have no hardware PWM (timer1 is Klipper's clock), but work as plain outputs and inputs; D13 drives the
on-board LED. A supply switch needs no hardware PWM: on a 4-wire fan it is the on/off `enable_pin`, on a 2/3-wire fan
Klipper drives it with software PWM (`fan_generic` default, any pin, `cycle_time` 0.010 = 100 Hz, fine for a fan).
The pins are chosen so that each MOSFET gate lies in the column of its Nano pin on the main board (D2, D5, D10):
straight gate buses, no crossing.

### Design decisions (hardware change of 2026-12-08)

- **Fuse before the switch**: terminal → fuse → AO3401A. The fuse then protects everything after the terminal,
  the switch included; reversed, the switch blocks and no current flows, so the order does not matter there.
- **Fuse: resettable PTC, 16 V, hold 3 A** (e.g. Littelfuse RGEF300, radial, lead pitch 5.08 mm, body size to
  measure), soldered on the panel's inner face, next to J1: nothing to replace, so no window and no outer-face access.
  Hold 3 A, trip ~5-6 A; derated to ~2.4 A hold at 40 °C, still above the 2 A real maximum load; ~0.1-0.2 W
  dissipated at 2 A. It protects against shorts, not against a 3-5 A overload: accepted, the wires (0.5 mm²) and the
  MOSFETs are rated above that. Replaces the blade fuse in a PCB holder (outer face, window in the front wall).
- **AO3401A** (SOT-23) on a SOT-23 to 3-pin SIL adapter, standing on the panel's inner face.
- **Fan MOSFET: IRLZ44N**, as the light (one part type, ~6 mW at 0.5 A). BS170 rejected for the supply switch:
  ~0.2 A at a 5 V gate.
- **Control wire: BS170 open-drain** (old stock, TO-92, pins D G S, 60 V), one per fan, replacing the 1 kΩ series
  resistor: the Intel 4-wire spec asks for an open-drain drive, and the 60 V drain isolates the Nano pin from the fan
  wire whatever the Klipper config (e.g. a 4-wire fan run with the 2/3-wire variant, D3 / D11 undriven). Placed on the
  panel inner face next to its fan header; the inter-board wire carries the pin (D3 / D11) to the gate. Source on
  the fan's switched ground (connector pin 1), not GND: with the supply switch off and the BS170 on (0 %, shutdown),
  a source on GND would hand the fan a ground through its PWM input (protection diode or pull-up) and it could hum or
  turn; on pin 1 the BS170 only joins two fan-side nodes. With the supply switch on, pin 1 is ~10 mV above GND: same
  drive. On the panel the source reaches pin 1 through an insulated link over the 12 V branch to pin 2.
- **Fan connector: PC fan header 4-pin, 2.54 mm (Molex 47053 style)**: takes 2-, 3- and 4-pin fan plugs as they
  come (keyed, no re-crimping), and its 2.54 mm pitch matches the grid. JST-XH 4 rejected: every fan re-crimped.
- **Three NTC inputs only**: the panel's 28 positions hold the terminal, two fan headers, the light and three NTC
  connectors with their free 5 V position (26 positions); a fourth NTC needs three more.
- **Tach input: 1N4148 per fan**, anode on the Nano pin (D4 / D8, internal pull-up, `^` in the cfg), cathode on the
  fan's tach wire. The fan is switched in its ground return: with the switch off, the fan side of the tach wire can
  rise toward 12 V; the diode blocks it. The fan's open-collector tach pulls the pin low through the diode: low
  level ≈ 0.6-0.7 V plus the fan transistor's saturation, below the ATmega's VIL (1.5 V). Replaces the 4.7 kΩ series
  resistor, which only limited the current into the pin's clamp diode.

## Dependency Injection Map

| Component | Receives | Interface | Requirement |
|-----------|----------|-----------|-------------|
| (none) | | | |

No code is written for this device ([PLAT-MCU-001](../requirements/platform.md#plat-mcu-001)): no class depends on another, so there is no DI constraint.

## Requirement → Component Traceability

| Requirement | Component(s) | Notes |
|-------------|-------------|-------|
| [FUNC-LINK-001](../requirements/functional.md#func-link-001) | Klipper host, Nano MCU | one USB cable, logic powered from it, DTR restart, shutdown on link loss |
| [PLAT-MCU-001](../requirements/platform.md#plat-mcu-001) | Nano MCU | firmware built from the host's Klipper version |
| [FUNC-NTC-001](../requirements/functional.md#func-ntc-001) | NTC front end, Klipper host | 3 inputs, 100k or 50k beta 3950, 20–100 °C, ±2 K, 1 K resolution |
| [FUNC-FAN-001](../requirements/functional.md#func-fan-001) | Fan stage, Power input, Klipper host | 2 outputs on 4-pin connectors, 0.5 A each, fan type in config |
| [FUNC-FAN-002](../requirements/functional.md#func-fan-002) | Fan stage, Klipper host | RPM at any setting (4-wire) or at 100 % (3-wire) |
| [FUNC-LIGHT-001](../requirements/functional.md#func-light-001) | Light stage, Power input | 1 A continuous, PWM ≥ 3.5 kHz |
| [FUNC-SAFE-001](../requirements/functional.md#func-safe-001) | Fan stage, Light stage, Klipper host | gate pull-downs, shutdown value 0 |
| [TECH-PWR-001](../requirements/technical.md#tech-pwr-001) | Power input | screw terminal, 3 A (hold) resettable fuse on the board, shared ground |
| [TECH-PWR-002](../requirements/technical.md#tech-pwr-002) | Power input | high-side reverse-polarity switch |
