<!-- @req PLAT-MCU-001 -->
# Bench — PLAT-MCU-001 Klipper firmware on the Nano

**Requirement:** [PLAT-MCU-001](../../requirements/platform.md#plat-mcu-001)

## Equipment

- The Nano, USB cable to the Klipper host (Pi), magnifier

## Setup

1. Nano out of the board, plugged into the Pi USB only.

## Steps

1. Read the chip marking and the crystal marking.
2. On the Pi, in the host's own Klipper checkout (`git status` clean): `make menuconfig` (atmega328p, 16 MHz),
   `make`.
3. Flash over the Nano USB with `avrdude -p atmega328p -c arduino -P /dev/serial/by-path/<Nano port> -b 115200 -U flash:w:out/klipper.elf.hex:i`
   (the port is the line `ls -l /dev/serial/by-path` gains when the Nano is plugged in; never `/dev/ttyUSB0`, which may
   be the printer mainboard; this Nano's bootloader takes 115200, an old bootloader needs `-b 57600`).
4. Restart Klipper with `[mcu aux]` declared; read the `aux` MCU version line in `klippy.log`.

## Pass criteria

- Chip ATmega328P, 16 MHz crystal, CH340G USB-serial.
- Flashed over the Nano USB port, from the unmodified host Klipper source.
- Klipper starts with no version-mismatch error; the `aux` firmware version equals the host version.

## Results

| Date | Release (tag / commit) | measurements | Pass | By | Notes |
|------|------------------------|--------------|------|----|-------|
