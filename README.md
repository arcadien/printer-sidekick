# printer-sidekick

Auxiliary Klipper MCU for the CR-10 "all in one": an Arduino Pro Mini (ATmega328P, 5 V / 16 MHz) flashed with Klipper, linked to the embedded Raspberry Pi 4 by a CH340 USB/serial breakout, driving the enclosure fan, two lights and several temperature sensors from a small stripboard; every outside connection is a JST-XH on a panel board at 90° ([`hardware/assembly.md`](hardware/assembly.md)).

Status: **design notes only** (2026-11-28), nothing built or flashed yet. To revisit.

## Repository

- `klipper/`: Klipper config draft.
- `hardware/assembly.md`: parts, safety, build order, off-board wires; `tools/board.py` checks both stripboards and generates `renders/board.svg` and `renders/board_links.md`.
- `hardware/enclosure.scad`: enclosure prototype; `hardware/enclosure.3mf`: its print file (generated).
- `datasheets/`: part drawings.
- `plugins/hardware/`: the `hardware` Claude Code plugin, developed here before it moves to the marketplace (`claude --plugin-dir plugins/hardware` to use it); `migration/`: what the other projects change when it is installed.

## Context

- Printer: CR-10 "all in one" (electronics in the base), mainboard Creality v1.1.5 (8-bit AVR), Klippain config, Raspberry Pi 4 Model B embedded.
- Bed now switched by an external MOSFET (2026-11-28): PSU → MOSFET in 2.5 mm² solid wire, MOSFET → bed in flexible wire. Bed hold at 65 °C: ~51 % power fan off, ~55 % with part fan at 90 %.
- Wish: watch the MOSFET heatsink and/or the "−" terminal going to the bed; dim a small LED bar and/or IR LEDs with PWM; drive the enclosure fan (4-wire, PWM pin); read several temperatures. All from the Pi and Klipper.
- Parts on hand: small Arduinos, assorted MOSFETs and transistors, kapton.

## Options considered

| Option | Verdict |
|---|---|
| Mainboard spare pins | No: both thermistor inputs used (hotend, bed), almost no free PWM pin on the Creality v1.1.5. |
| Pi only (Klipper host MCU) | Works: DS18B20 on 1-wire (GPIO4) + Pi hardware PWM on GPIO12/13 (`dtoverlay=pwm-2chan`). No ADC, so no NTC. Needs 3.3 V logic-level MOSFETs (AO3400, IRLML2502). Pi already uses SPI touchscreen (`ads7846`, GPIO 7-11, 25) and CSI camera (ov5647). Kept as fallback. |
| **Arduino Pro Mini as Klipper MCU** | **Chosen** (the Arduino on hand; same ATmega328P as a Nano): ADC for NTCs, 5 V gate drive, one USB cable through a CH340 breakout, self-contained board with JST-XH connectors. If it disconnects, Klipper shuts down (acceptable, even safer). |

## Pinout (ATmega328P)

Klipper uses timer1 for its system clock on AVR, so **D9/D10 cannot do hardware PWM**. Available hardware PWM: D5/D6 (timer0), D3/D11 (timer2). Pins on the same timer share the PWM frequency.

| Function | Pro Mini pin | Klipper name |
|---|---|---|
| Fan PWM | D3 | `PD3` |
| Fan tach | D2 | `^PD2` |
| Light 1 | D5 | `PD5` |
| Light 2 | D6 | `PD6` |
| Temperatures 1-4 (NTC 100k 3950) | A0-A3 | `PC0`-`PC3` |
| Spare (I²C later) | A4, A5 | `PC4`, `PC5` |

DS18B20 is not an option on the Pro Mini: Klipper supports it only through the Linux host MCU.

## Circuit

- **12 V in**: JST-XH 3-pin (12 V on pin 3, so it cannot go into a 2-pin thermistor socket), 1 A inline blade fuse at the PSU (short LED strips and a fan: well under 1 A). 12 V ground tied to the Pro Mini GND.
- **Link to the Pi**: Pi USB → CH340 breakout (jumper on 5 V) → Pro Mini 6-pin FTDI header (GND, CTS, VCC, TX, RX, DTR): plugs straight on if the breakout uses the FTDI pin order, otherwise wire breakout TX → Pro Mini RX and RX → TX. DTR resets the board through the Pro Mini's on-board 100 nF: Klipper restarts the MCU this way and avrdude uses it to flash.
- **Pro Mini power**: 5 V from the breakout VCC only, nothing on RAW (12 V on RAW would heat the regulator for nothing).
- **Each light**: JST-XH "+12 V / − switched", low-side N-MOSFET BS170 (TO-92, on hand; 500 mA is its 10 V-gate rating: keep it under ~0.2 A at a 5 V gate, ample for 10-15 cm LED strips; a BC337-25 fits the same holes for more current), 100 Ω gate series resistor, 10 kΩ gate pull-down (off at boot).
- **4-wire fan**: JST-XH 4, re-crimped in the order GND, PWM, 12 V, tach (a forced 12 V plug then meets GND/12 V, or the 1 kΩ / 4.7 kΩ series resistors), 12 V permanent, PWM wire to D3 through 1 kΩ, tach to D2 through 4.7 kΩ (internal pull-up). Many 4-wire fans do not stop at 0 % PWM: add a MOSFET on the fan 12 V if a full stop is needed.
- **Each NTC**: 5 V → 47 kΩ → node → NTC → GND (47 kΩ, not the usual hotend 4.7 kΩ: with a 100k NTC, 4.7 kΩ puts the node at 4.78 V at 25 °C, no resolution; 47 kΩ gives 3.4 V at 25 °C, 0.65 V at 100 °C), 100 nF node–GND against bed switching noise, 10 kΩ from the node to An (12 V on a node, from a worn Kapton or a wrong plug, then only pushes ~0.7 mA into the clamp diode), JST-XH 2 (the thermistors are already crimped).
- **Sensor mounting**: on the heatsink close to the MOSFET tab, second one on the "−" bed screw terminal (a loose terminal heats before the MOSFET and is what usually burns). Kapton + a dab of thermal paste: tab and "−" terminal are at drain potential, not ground.
- **IR LEDs**: series resistor on the board (R10, at the board end) or a constant-current driver. Only useful if the camera is a NoIR ov5647 (standard one has an IR-cut filter; test: point a TV remote at it, the camera must see its LED blink).
  - Wavelength: **850/875 nm**. CMOS sensors like the ov5647 are roughly twice as sensitive there as at 940 nm, so a brighter, less noisy image for the same LED power. 940 nm is fully invisible to the eye, 850/875 nm shows a faint red glow: irrelevant inside a printer.
- **PWM frequency**: ≥ 10 kHz for lights if a camera films them (banding otherwise).

## Klipper config (draft)

See [`klipper/sidekick.cfg`](klipper/sidekick.cfg). Firmware: build from the Pi's own Klipper checkout (`make menuconfig` → atmega328p, 16 MHz, serial at 250000 baud), otherwise Klipper refuses to start on version mismatch. Flash through the breakout: `avrdude -p atmega328p -c arduino -P /dev/ttyUSB0 -b 57600 -U flash:w:out/klipper.elf.hex:i` (`-b 115200` if the bootloader is Optiboot).

## Open questions

- IR LED current (BS170 up to ~0.2 A at a 5 V gate, else BC337-25) and fan model (does it accept ~31 kHz; Klipper's AVR hardware PWM gives 16 MHz / 510 ≈ 31.4 kHz at the shortest cycle, not 25 kHz).
- Chip marking: confirm ATmega328P (an ATmega168 Pro Mini has too little flash for Klipper).
- Fan control source: enclosure temperature, MOSFET temperature, or max of both.
- Next steps: measure the breakout and the panel position, print the enclosure prototype ([`hardware/assembly.md`](hardware/assembly.md)); a KiCad schematic later.
