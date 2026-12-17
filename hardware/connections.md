# Connections

Pin numbers match `software/firmware/esp32_mainv2/config.h` and `mega_executor/mega_executor.ino`. Drawing: [wiring_diagram.pdf](wiring_diagram.pdf). Boom-tip board: [boom_tip_board.pdf](boom_tip_board.pdf).

Everything on the ESP32 side sits on one protoboard: the ESP32 and the DRV8833 on header pins, the cables on JST connectors. The ESP32 is powered by the PC over USB. Its VIN (about 4.5 to 5 V) feeds the boom-tip board and the DRV8833, and its 3V3 pin feeds the encoders, the force sensors and the I2C pull-ups.

## ESP32 cables

| Connector | Pin | Signal | ESP32 |
|---|---|---|---|
| J1 boom-tip board, 6-pin JST | 1 | 5V | VIN |
| | 2 | GND | GND |
| | 3 | SDA (MPU6050, I2C bus 0) | GPIO21 |
| | 4 | SCL (MPU6050, I2C bus 0) | GPIO22 |
| | 5 | HX711 DT | GPIO16 |
| | 6 | HX711 SCK | GPIO17 |
| J2 boom AS5600, 4-pin JST | 1, 2 | VCC, GND | 3V3, GND |
| | 3, 4 | SDA, SCL (bus 1) | GPIO25, GPIO26 |
| J3 telescope AS5600, 4-pin JST | 1, 2 | VCC, GND | 3V3, GND |
| | 3, 4 | SDA, SCL (bus 2) | GPIO15, GPIO5 |
| J4 swing AS5600, 4-pin JST | 1, 2 | VCC, GND | 3V3, GND |
| | 3, 4 | SDA, SCL (bus 3) | GPIO32, GPIO33 |
| J5 outrigger force sensors, 5-pin JST | 1 | common supply | 3V3 |
| | 2, 3 | front left, front right | GPIO34, GPIO35 |
| | 4, 5 | rear left, rear right | GPIO39, GPIO36 |
| J6 N20 winch, 6-pin JST | 1, 2 | motor M1, M2 | DRV8833 OUT1, OUT2 |
| | 3, 4 | encoder VCC, GND | 3V3, GND |
| | 5, 6 | encoder A, B | GPIO18, GPIO19 |

All four I2C buses are bit-banged in firmware, one device per bus (every AS5600 has the same address, 0x36; the MPU6050 is 0x68). Each SDA and SCL line has a 4.7 kΩ pull-up to 3V3 on the protoboard. GPIO15 and GPIO5 are strapping pins that must be high at reset; the pull-ups keep them high.

Each force sensor sits between 3V3 and its ADC pin, with a 10 kΩ resistor from the ADC pin to GND (ADC1 pins only, 0 to 3.3 V).

## DRV8833 (winch driver, header pins)

| DRV8833 | Connects to |
|---|---|
| VCC (VM) | ESP32 VIN (5 V) |
| GND | GND |
| IN1, IN2 | GPIO13, GPIO14 (PWM) |
| EEP (sleep) | GPIO4 |
| OUT1, OUT2 | J6 pins 1, 2 |

The driver stays asleep until the firmware pulls EEP high after setting the brake, so the winch does not move while the ESP32 boots or is flashed. The N20 is a 12 V motor run from 5 V, so the winch is slower than its rating.

## ESP32 to Arduino Mega (2 wires)

| ESP32 | Mega |
|---|---|
| GPIO27 (TX2) | D19 (RX1) |
| GND | GND |

57600 baud. The ESP32 only sends; the Mega's TX1 (D18, a 5 V signal) is not connected.

## Mega 2560 + RAMPS 1.4 (steppers)

| RAMPS slot | Axis | STEP, DIR, EN (Mega pins) |
|---|---|---|
| X | swing | 54, 55, 38 |
| Y | telescope | 60, 61, 56 |
| Z | boom | 46, 48, 62 |

Three A4988 drivers. Each NEMA17 (17HS8401) connects to its slot with its 4-wire cable. The S-180-12 supply (12 V, 15 A) feeds the RAMPS power input only, and the Mega takes its power from the RAMPS board. Under-driver MS1–MS3 jumper caps on the sealed test unit were not inspected prior to teardown; for reproduction, install all three jumpers (`1/16` microstepping) on `X`, `Y`, and `Z` and set `Vref` near 0.7–0.8 A RMS per phase. Because all position feedback comes from the IMU and AS5600 encoders rather than open-loop step counts, microstepping changes only the axis speed per command, which is matched via the dashboard speed slider. Link the PSU −V terminal to its earth (FG) terminal: this cut the noise on the boom-tip sensors.

## Grounds

One common ground: ESP32, protoboard, boom-tip board, DRV8833 and the Mega are joined through the cables above.
