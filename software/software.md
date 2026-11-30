# Software

## Folders

| Folder | What it is |
|---|---|
| `firmware/esp32_mainv2` | Current ESP32 firmware: sensors, safe load indicator, winch, link to the Mega. Flash this one |
| `firmware/mega_executor` | Arduino Mega program that steps the three motors, with the lift ramp, swing ZVD input shaper and dead-man stop |
| `firmware/host_tests` | Unit tests for the firmware logic that run on a PC (714 checks) |
| `firmware/esp32_nov9`, `firmware/esp32_main` | Older builds, kept as history |
| `sli_desktop/backend` | FastAPI backend: serial link, WebSocket telemetry, REST commands, CSV logging, load chart profiles |
| `sli_desktop/dashboard` | React dashboard: live values, hold-to-move controls, load chart editor, calibration and lift recorder |
| `test_codes` | Bring-up sketches for each sensor and serial link |

## How it fits together

The ESP32 runs FreeRTOS. It reads the sensors at 100 Hz and runs the safe load indicator at 50 Hz. It talks to the PC over USB at 115200 baud and sends motor commands to the Mega over UART at 57600 baud. All safety decisions, the E-stop and the dead-man stop run on the ESP32, so they work even if the PC disconnects. The dashboard only shows values and forwards commands.

## Running it

Firmware needs the ESP32 Arduino core 2.0.11 and the HX711 library by Rob Tillaart (0.6.3).

```bash
pip install -r software/sli_desktop/backend/requirements.txt
cd software/sli_desktop/dashboard && npm install

cd software/sli_desktop/backend && python main.py
cd software/sli_desktop/dashboard && npm run dev
```

Open the dashboard at `http://localhost:5173`, pick the ESP32's serial port and upload a load chart before lifting. With no chart the safe load indicator stays in FAULT.

The host tests build with any C++17 compiler; each test file names its build command in its header, for example:

```bash
cd software/firmware
g++ -std=c++17 -I esp32_mainv2 -I host_tests host_tests/test_safety.cpp esp32_mainv2/load_chart.cpp esp32_mainv2/safety_logic.cpp -o test_safety && ./test_safety
```
