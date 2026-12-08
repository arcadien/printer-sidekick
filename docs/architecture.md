# Architecture

Last updated: 2026-12-08 — requirement: [FUNC-LINK-001](../requirements/functional.md#func-link-001) (first set: [FUNC-LINK-001](../requirements/functional.md#func-link-001), [PLAT-MCU-001](../requirements/platform.md#plat-mcu-001), [TECH-PWR-001](../requirements/technical.md#tech-pwr-001),
[TECH-PWR-002](../requirements/technical.md#tech-pwr-002), [FUNC-NTC-001](../requirements/functional.md#func-ntc-001), [FUNC-FAN-001](../requirements/functional.md#func-fan-001), [FUNC-FAN-002](../requirements/functional.md#func-fan-002), [FUNC-LIGHT-001](../requirements/functional.md#func-light-001), [FUNC-SAFE-001](../requirements/functional.md#func-safe-001))

Target design. The hardware sources (`tools/board.py`, `klipper/sidekick.cfg`, `README.md`, `hardware/assembly.md`)
still describe the previous design (4 NTC, 1 fan, 2 lights, XH-3 power input) until the hardware change lands.

## Component Diagram

```mermaid
graph TD
  Host["Klipper host (Pi 4, printer.cfg)"] -->|USB serial, Klipper protocol| MCU["Nano MCU (ATmega328P + CH340G, Klipper firmware)"]
  MCU -->|ADC pins| NTC["NTC front end x3 (+1 if room)"]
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
| Fan stage (x2) | 4-pin PC fan connector (GND, 12 V, tach, PWM). Low-side logic-level N-MOSFET in the fan ground return, gate pull-down. PWM control-wire drive from a hardware PWM pin through 1 kΩ. Tach input through 4.7 kΩ, internal pull-up | [FUNC-FAN-001](../requirements/functional.md#func-fan-001), [FUNC-FAN-002](../requirements/functional.md#func-fan-002), [FUNC-SAFE-001](../requirements/functional.md#func-safe-001) |
| Light stage | Low-side IRLZ44N, 220 Ω gate series, 10 kΩ gate pull-down, hardware PWM at ~3.9 kHz (`cycle_time: 0.001`, timer0), 1 A continuous | [FUNC-LIGHT-001](../requirements/functional.md#func-light-001), [FUNC-SAFE-001](../requirements/functional.md#func-safe-001) |
| Power input | 2-pole screw terminal, 3 A fuse on the board, high-side P-MOSFET reverse-polarity switch; 12 V ground tied to logic ground | [TECH-PWR-001](../requirements/technical.md#tech-pwr-001), [TECH-PWR-002](../requirements/technical.md#tech-pwr-002) |

### Fan stage, per fan type (Klipper `fan_generic`)

- 4-wire: `pin` = control-wire PWM pin (hardware PWM, ~31 kHz), `enable_pin` = supply switch: 0 % cuts the supply,
  so the fan stops even if it idles at 0 % PWM; tach valid at any setting.
- 2/3-wire: `pin` = supply switch (software PWM, low frequency), control-wire pin unused; tach valid at 100 % only.

### Safe state

Every MOSFET gate has a pull-down, so all outputs are off while the pins are high-impedance (power-up, reset, no
firmware). On shutdown or link loss Klipper drives the pins to their shutdown value, 0 ([FUNC-SAFE-001](../requirements/functional.md#func-safe-001)).

### Reverse polarity

The protection is high-side (P-MOSFET in the 12 V line), not an N-MOSFET in the ground return: the 12 V ground is
shared with the USB ground ([TECH-PWR-001](../requirements/technical.md#tech-pwr-001)), so with a reversed supply a low-side switch would let the return current
bypass it through the USB cable and the Pi. Part: AO3401A from stock (P-channel, SOT-23, -30 V, -4 A; as in the Spit
project), drain on the terminal side, source on the load side, so its body diode conducts in the right polarity.

Its gate is rated ±12 V only, and the input can reach 12.6 V, so the gate sits on a 47 kΩ / 47 kΩ divider: 47 kΩ
gate to source, 47 kΩ gate to ground. VGS ≈ -6 V at 12 V (-6.3 V at 12.6 V): fully on (RDS(on) well under 100 mΩ,
~0.2 W at the 2 A real maximum load), half the gate rating, ~0.13 mA quiescent. Reversed supply: VGS ≈ 0, off.

### Pin assignment (provisional, fixed by the hardware change)

| Function | Pin | Note |
|----------|-----|------|
| Fan 1 control wire | D3 | timer2 hardware PWM |
| Fan 2 control wire | D11 | timer2, same frequency as D3 |
| Fan 1 / fan 2 supply switch | D7 / D8 | software PWM |
| Fan 1 / fan 2 tach | D2 / D4 | Klipper counter, internal pull-up |
| Light | D6 | timer0 hardware PWM |
| NTC 1-3 | A3-A1 | A0 = optional 4th input (e.g. light MOSFET) |
| Spare | D5, A4, A5 | D5 shares timer0 with D6 |

D9/D10 have no hardware PWM (timer1 is Klipper's clock); D13 drives the on-board LED.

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
| [TECH-PWR-001](../requirements/technical.md#tech-pwr-001) | Power input | screw terminal, 3 A on-board fuse, shared ground |
| [TECH-PWR-002](../requirements/technical.md#tech-pwr-002) | Power input | high-side reverse-polarity switch |
