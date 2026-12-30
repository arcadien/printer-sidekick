# Architecture

Last updated: 2026-12-30 — requirement: [TECH-PWR-001](../requirements/technical.md#tech-pwr-001) (PSU cable fuse; before: [MECH-ENC-001](../requirements/mechanical.md#mech-enc-001)) (first set: [FUNC-LINK-001](../requirements/functional.md#func-link-001), [PLAT-MCU-001](../requirements/platform.md#plat-mcu-001), [TECH-PWR-001](../requirements/technical.md#tech-pwr-001),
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
| Power input | 2-pole screw terminal (5.08 mm), then a resettable PTC fuse (16 V, hold 3 A) on the panel's inner face, then the 12 V rail; reverse-polarity switch in the return: IRLZ44N between J1 − (drain) and the logic ground (source) | [TECH-PWR-001](../requirements/technical.md#tech-pwr-001), [TECH-PWR-002](../requirements/technical.md#tech-pwr-002) |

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

The protection is an N-MOSFET in the ground return, not a P-MOSFET in the 12 V line. The logic ground is shared with
the 12 V ground ([TECH-PWR-001](../requirements/technical.md#tech-pwr-001)) and with the USB ground, which the Pi ties to the printer PSU's V−. With J1 reversed,
PSU V+ reaches J1 −: a high-side switch leaves J1 − on the board GND, so the PSU is shorted through the board, the
USB cable and the Pi (review 2026-12-08, finding 2). In the return, the switch sits between J1 − and the board GND:
reversed, J1 − is at +12 V, its body diode is reverse-biased and VGS ≈ 0, so no current enters the board, whether
the USB is plugged in or not; J1 + then sits at the PSU's V−, the same potential as the board GND, so nothing flows
there either.

Part: IRLZ44N (as Q1–Q3; 55 V, TO-220), standing on the main board, drain on J1 − (wire W1, 0.5 mm²), source on
the GND bus, so its body diode conducts the return current in the right polarity before the channel turns on. Gate
on a 47 kΩ / 47 kΩ divider from the 12 V rail (wire W14): VGS ≈ 6 V (6.3 V at 12.6 V), fully on (RDS(on) ≤ 25 mΩ at
5 V: ≤ 50 mV and ≤ 0.1 W at the 2 A real maximum load), well under the ±16 V gate rating, ~0.13 mA quiescent.
Rejected: a Schottky in the return blocks too, but its ~0.45 V drop raises the board GND above the PSU's V−, and the
USB ground, in parallel, would then carry a large share of the return current. The low drop of the MOSFET keeps the
USB share small, though not zero: the board GND still meets the PSU's V− through the USB cable.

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

### Design decisions (hardware changes of 2026-12-08 and 2026-12-30)

- **Fault current**: a short after F1 returns through Q4. A hard short pulls the 12 V rail down, and with it the
  gate divider: Q4 turns off and the current flows through its body diode (~1 V; 47 A continuous rating). It lasts
  until the PSU cable fuse blows (F 3.15 A: ≤ 0.3 s at 15 A, against ~10.8 s for F1) or the PSU's own short
  protection acts: ~15-30 W for ≤ 0.3 s, under 10 J into a TO-220 without heatsink (~1 J/K): a few °C by estimate.
  Without the cable fuse, F1 alone would leave ~150-300 J in Q4, past its 175 °C junction limit. The board GND then sits ~1 V
  above J1 −, so the USB ground and the Pi, in parallel (~0.2-0.5 Ω by estimate), carry a few amps during that time,
  and all the return current if W1 opens: accepted residual risk (review 2026-12-08-2, finding 1). A soft short that
  leaves the rail above ~4 V keeps Q4 on. Rejected: a capacitor holding the gate up through the fault: at 15-30 A even
  a fully-on Q4 drops 0.4-0.75 V, so the USB share barely changes, and the capacitor slows the turn-on. The SOT-23
  AO3401A of the previous design (−4 A) would have failed first (review 2026-12-08, finding 3).
- **Fuse: resettable PTC, 16 V, hold 3 A** (ESKA FRG300-16F, datasheet in `datasheets/` under its FRU300 rows, radial, lead pitch 5.08 mm, body size to
  measure), soldered on the panel's inner face, next to J1: nothing to replace, so no window and no outer-face access.
  Hold 3 A, trip ~5-6 A; derated to ~2.4 A hold at 40 °C, still above the 2 A real maximum load; ~0.1-0.2 W
  dissipated at 2 A. It protects against shorts, not against a 3-5 A overload: accepted, the wires (0.5 mm²) and the
  MOSFETs are rated above that. Replaces the blade fuse in a PCB holder (outer face, window in the front wall).
- **PSU cable fuse: 5×20 mm glass fuse, fast-blow (F) 3.15 A, 250 V, breaking capacity L (35 A), in an inline
  holder in the red wire at the PSU's V+ end**. It protects the 0.5 mm² cable, upstream of F1, and clears a hard
  short before Q4 overheats (above). 2 A maximum load = 63 % of its rating. IEC 60127-2 sheet 2 (F, L): it holds
  ≥ 1 h at 1.5 In (4.7 A), blows within 30 min at 2.1 In (6.6 A), ≤ 2 s at 2.75 In (8.7 A), ≤ 300 ms at 4 In
  (12.6 A). On a 5-7 A overload either F1 or the glass fuse may open first; above ~9 A the glass fuse blows first
  (to replace). Breaking capacity rated at 250 V AC, no DC rating given: no practical concern at 12 V. Not a
  time-lag (T) fuse: it can hold up to ~3 s at 15 A (~45-90 J into Q4). Off-board, so not in `tools/board.py`.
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

### Enclosure

`mechanicals/enclosure.scad`, two printed parts, implementing [MECH-ENC-001](../requirements/mechanical.md#mech-enc-001):

- **Base**: floor, main board, back and side walls. Its front edge keeps a 1.6 mm lip (`base_lip`), which closes the bottom of the lid's connector slot (open notch, no bridge), that the lid
  wall's 1.2 mm outer skin overlaps (front wall `wall_f` 2.8 mm). A floor U slot, two 1.5 mm ridges with a 0.6 mm 45° lead-in (`floor_ridge`),
  holds the panel's bottom edge front-to-back once the lid is closed.
- **Lid**: top plus the whole front wall section that covers the panel, with the connector windows and a U groove
  holding the panel's top edge: width panel thickness 1.6 + 0.3 mm (`groove_clr`), depth 2.5 mm (`groove_depth`),
  vertical lips. The wall's ends overlap the base side walls (no see-through slit). Printed outer face down, so no
  supports.
- **Assembly order**: solder the panel completely on the bench, slide it into the lid's groove, wire it to the main
  board, close the lid. The main-to-panel W# wires get 70 mm extra length (`PANEL_WIRE_SLACK`) so the lid lies
  open beside the base with the panel connected.
- All the values above are nominals to check on a test print (MEASURE), not facts.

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
| [TECH-PWR-001](../requirements/technical.md#tech-pwr-001) | Power input | screw terminal, 3 A (hold) resettable fuse on the board, PSU cable fuse F 3.15 A at the PSU end, shared ground |
| [TECH-PWR-002](../requirements/technical.md#tech-pwr-002) | Power input | reverse-polarity switch in the 12 V return |
| [MECH-ENC-001](../requirements/mechanical.md#mech-enc-001) | Enclosure | panel soldered on the bench, carried by the lid's front wall section; base edge holds it in Z |
