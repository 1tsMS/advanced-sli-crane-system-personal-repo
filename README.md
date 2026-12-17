# OpenASLI Crane

An open-source, low-cost instrumented telescopic crane testbed for load-safety and anti-sway experiments.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24685834.svg)](https://doi.org/10.5281/zenodo.24685834)

Archived on Zenodo: design files, firmware, software, build assets and recordings [10.5281/zenodo.24685834](https://doi.org/10.5281/zenodo.24685834) (all versions; v1.0.2 at [10.5281/zenodo.24689874](https://doi.org/10.5281/zenodo.24689874)), test videos [10.5281/zenodo.24685958](https://doi.org/10.5281/zenodo.24685958).

---

## Authors & Affiliations

Department of Automation and Robotics, Vivekanand Education Society's Institute of Technology (VESIT), Mumbai 400074, India.

| Name | Role | Email | ORCID |
|---|---|---|---|
| Mohammed Salah Chogle | Author (Corresponding) | 2023.mohammed.chogle@ves.ac.in | [0009-0006-9579-7658](https://orcid.org/0009-0006-9579-7658) |
| Ali Kalsekar | Author | d2024.ali.kalsekar@ves.ac.in | [0009-0008-4891-7404](https://orcid.org/0009-0008-4891-7404) |
| Aayush Kadam | Author | 2023.aayush.kadam@ves.ac.in | [0009-0001-9392-3335](https://orcid.org/0009-0001-9392-3335) |
| Gopalkrishnan Narayanan | Supervisor | n.gopalkrishnan@ves.ac.in | — |

---

## Problem Statement

> To compare the measured hook load with a rated-capacity chart in real time, warn the operator in stages, stop only the motions that would overload the crane while still allowing the motions that make it safer, and fall back to a safe state if a sensor fails. This must be done with affordable sensors and one embedded controller, and shown on a scale model of a low-capacity truck-mounted pick-and-carry crane.

---

## Abstract

Small truck-mounted pick-and-carry cranes usually work without a safe load indicator, so the operator judges the load and stability from experience alone. This project builds **Advanced SLI**, a safe load indicator for a scale-model truck-mounted crane with swing, boom-lift, telescopic and winch axes. It measures the hook load, boom angle and telescope extension, compares the load with a rated-capacity chart in real time, and stops only the motions that would make the lift unsafe, using hobby-grade parts and one embedded controller.

An ESP32 running FreeRTOS reads three AS5600 encoders on the stepper motors, an MPU6050 IMU and a 5 kg load cell with an HX711 at the boom tip, four force sensors under the outrigger pads and the N20 winch encoder. An Arduino Mega 2560 with a RAMPS 1.4 shield drives the three steppers. Every 20 ms the firmware looks up the rated load in an editable 2-D load chart (boom angle × extension, bilinear, up to four swing zones), works out the load percentage and sets the state to OK, WARN or CUT with a 2 % hysteresis. In the default ARMED mode each axis direction is checked one step ahead. Only directions that would reach the cut level without lowering the load percentage are blocked, so moves that reduce the load moment stay available. A missing chart, a failed sensor or an impossible load puts the system in FAULT, where only boom up, retract and rope pay-out are allowed. A latched emergency stop and a 400 ms dead-man stop work in every mode, without the PC. A FastAPI backend and a React dashboard show live values, edit and upload the chart, run calibrations and log sessions. A zero-vibration-and-derivative (ZVD) input shaper on the swing axis and an outrigger-based tipping margin were added as first advanced features.

The crane lifts up to 1.75 kg with the telescope retracted and 1.35 kg at 50 mm, limited by the boom motor. The tests and their recordings are summarised under [Testing and Results](#testing-and-results) and in [data/](data). The load is corrected for the tilt of the load cell but not for rope swing, the boom angle comes from the IMU, and there is no hardware emergency stop or limit switch. The system is an uncertified scale-model demonstrator, not a device for a real crane.

---

## Objectives

1. To study existing safe load indicators and load-moment limiters, and find the gap for low-capacity cranes.
2. To build a scale-model crane with swing, boom-lift, telescopic and winch axes as a test platform.
3. To design a sensor and control system for load, boom angle, extension, swing, rope length, outrigger force and motion.
4. To add load-chart limits with warning and cut levels, and a selective, predictive cut of unsafe motions.
5. To add a fault mode, a latched emergency stop and a dead-man stop that do not depend on the PC.
6. To provide a dashboard for monitoring, calibration, load-chart editing and logging.
7. To take first steps towards advanced features: swing anti-sway and a tipping-margin indicator.
8. To test the system on the scale model against its requirements.

---

## Scope of the Project

- Design and fabrication of a four-axis scale-model truck-mounted crane (swing, boom lift, telescope, winch)
- Sensor integration: 5 kg load cell (HX711), MPU6050 IMU, three AS5600 magnetic encoders, N20 winch encoder, four outrigger force sensors
- ESP32 FreeRTOS firmware for sensing and all safety decisions; Arduino Mega + RAMPS 1.4 for stepper control
- Browser dashboard with a FastAPI backend for live monitoring, load-chart editing, calibration and logging
- Safety software: 2-D load chart, selective predictive cut, fault mode, latched E-stop, dead-man stop
- First advanced features: ZVD input shaping on swing, outrigger-based tipping margin
- Capacity measurement and acceptance testing on the scale model
- Out of scope for now: hydraulics, learned tipping prediction, operator scoring, use on a real crane

---

## Existing System

Large construction-grade cranes typically come with factory-fitted Rated Capacity Indicator (RCI) / SLI systems. However, small, local, truck-mounted pick-and-carry hydraulic cranes commonly used at smaller worksites usually operate without such systems.

Limitations of the current situation:

- High cost of commercial SLI systems relative to the value of low-capacity cranes
- Lack of retrofittable options for older or lower-capacity crane models
- Operators rely on experience/judgement rather than real-time load feedback
- No predictive safety features (e.g., sway or tipping warnings) on this crane category
- Limited accessibility of safety technology for smaller crane operators

---

## Proposed System

**Main idea:** An affordable safe load indicator that runs entirely on one microcontroller, developed and tested on a custom-built scale-model crane.

**How it works:** The ESP32 measures the hook load (load cell at the boom tip), boom angle (IMU), telescope extension, swing angle and rope length. Every 20 ms it looks up the rated capacity in a 2-D load chart and computes the load percentage. It warns at 90 % and cuts at 100 % by default. Each motion direction is checked one step ahead, and only the directions that would overload the crane are blocked, so the operator can always move the load back to safety. A fault mode, a latched E-stop and a dead-man stop work without the PC. The PC dashboard only shows values and forwards commands.

**Major components:** Four-axis scale-model crane, ESP32 (sensing and safety), Arduino Mega 2560 + RAMPS 1.4 (steppers), DRV8833 (winch), load cell + HX711, MPU6050, three AS5600 encoders, four FSRs, FastAPI backend and React dashboard.

**Expected benefits:** Real-time load awareness, motion cut before overload, safe moves always available, a low-cost architecture suited to smaller cranes, and a base for future predictive safety features.

**Changes from the proposal:** a load cell replaced the hydraulic-pressure measurement (the model has no hydraulics), a browser dashboard replaced PyQt6, and input shaping replaced PID anti-sway.

**Video** https://www.youtube.com/watch?v=u0mv6QGTxTg

---

## System Architecture




![System Architecture](images/system_architecture_v2.png)




---

## Hardware Requirements

| ID | Component | Specification | Quantity | Purpose |
|---|---|---|---|---|
| E1 | NEMA17 Stepper Motor | 17HS8401, 4.2 kg-cm | 3 | Swing, boom lift, telescopic extension actuation |
| E2 | Arduino Mega 2560 + RAMPS 1.4 + A4988 Kit | 5 A4988 drivers included (3 installed: X, Y, Z) | 1 kit | Stepper pulse execution (ramps, shaper, dead-man) |
| E3 | ESP32 Development Board | 30-pin DevKit | 1 | Main controller: sensors, SLI logic, commands |
| E4 | N20 DC Gear Motor | 12 V, 125 RPM, encoder-integrated | 1 | Winch (rope) drive (fed ~5 V via DRV8833) |
| E5 | DRV8833 Motor Driver | Dual H-bridge | 1 | N20 winch drive (sleep pin wired to GPIO 4) |
| E6 | AS5600 Magnetic Encoder | with diametric magnet | 3 | Swing, boom and telescope motor shaft rotation |
| E7 | MPU6050 IMU | GY-521 6-axis | 1 | Boom elevation/pitch angle at the boom tip |
| E8 | Load Cell + HX711 | 5 kg bar cell | 1 | Hook load sensing at the boom tip |
| E9 | SmartElex HX711 | Split-supply board | 1 | Replacement load-cell amplifier on boom-tip sensor board |
| E10 | Force Sensing Resistor | RP-C18.3-ST | 4 | Outrigger pad load distribution (tipping trend) |
| E11 | 12 V Power Supply | SMPS S-180-12 (12 V, 15 A, 180 W) | 1 | RAMPS and stepper power |
| E12 | Boom-Tip Filter Parts | Ferrite beads, 330 µH choke, resistors, decoupling caps | 1 lot | Supply and I2C/HX711 filtering at the boom tip |

---

## Software Requirements

| Sr. No. | Software / Tool | Version | Purpose |
| ------- | --------------- | ------- | ------- |
| 1       | Arduino IDE / arduino-cli | IDE 2, ESP32 core 2.0.11 | Firmware development |
| 2       | Fusion 360      | —       | Mechanical CAD design |
| 3       | Python          | 3.x     | FastAPI backend, serial link, CSV logging |
| 4       | Node.js + React | React 19, Vite 8 | Browser dashboard |
| 5       | HX711 library (Rob Tillaart) | 0.6.3 | Load cell reading |

---

## Technologies Used

* Embedded C++ (Arduino framework) on ESP32 and Arduino Mega
* FreeRTOS (six tasks on two ESP32 cores)
* Software-controlled (bit-banged) I2C on four buses
* Complementary filter for the IMU boom angle
* Bilinear load-chart lookup with predictive, per-direction motion cut
* Zero-vibration-and-derivative (ZVD) input shaping for swing anti-sway
* Python, FastAPI, WebSocket, pyserial (backend)
* React, TypeScript, Vite, Recharts (dashboard)
* CAD Design (Fusion 360), 3D printing and laser cutting

---

## Methodology

1. Literature survey: load-moment limiters, crane stability, sway control, low-cost sensing
2. Problem identification: small cranes lack an affordable SLI
3. Requirement analysis: 15 requirements with acceptance criteria
4. System design: ESP32 + Mega architecture, sensors, load chart and safety logic
5. Hardware/software development: crane mechanism, sensor sketches, firmware, backend, dashboard
6. Integration: firmware v2 (FreeRTOS, software I2C), SLI and load chart, capacity measurement
7. Testing and validation: crane characterization and acceptance tests (`E1`–`E11`)
8. Open-hardware documentation, reproducible data archive, and publication

---

## Design Files

| File Type | File Name / Link | Description |
|---|---|---|
| CAD Model | [hardware/cad_model](hardware/cad_model) | Full assembly (`OpenSLI.f3d`, `OpenSLI.step`), 27 printed part STLs (incl. `outrigger1/2`, `encoder_mount`, `magnet_spacer`), and turntable disc DXFs (`swing_disk_top.dxf`, `swing_disk_bottom.dxf`) |
| 3D Print Plates | [hardware/all_3dprints.3mf](hardware/all_3dprints.3mf), [images/slicer](images/slicer) | Pre-arranged Creality Print project (7 plates, 724.81 g PLA+, 21 h 12 m) and plate screenshots |
| Parts Index & CAD Visuals | [images/cad_renders_labeled/components_index.pdf](images/cad_renders_labeled/components_index.pdf), [images/cad_renders_labeled](images/cad_renders_labeled) | Master `E`/`M`/`L`/`P` parts index, labeled exploded views, cross-sections, and raw CAD renders ([images/cad_renders](images/cad_renders)) |
| Circuit Diagram | [hardware/wiring_diagram.pdf](hardware/wiring_diagram.pdf), [hardware/boom_tip_board.pdf](hardware/boom_tip_board.pdf), [images/circuit_diagram.png](images/circuit_diagram.png), [hardware/connections.md](hardware/connections.md) | Pin-level wiring, boom-tip filter board schematic, and ESP32/Mega/sensor connections |
| Mechanical Guide | [hardware/hardware.md](hardware/hardware.md) | `P1–P27` part index, slicing parameters, bearings, leadscrews, couplings, and fasteners |
| PCB Design | — | Built on prototype perfboard (top/bottom photos in [images/photos](images/photos)) |
| Flowchart | [images/flowchart.png](images/flowchart.png) | Evaluation order of the ESP32 safety task |

**Photos and videos.** Build close-ups and test photos (unloaded gearbox, boom-tip load cell and rope path, boom-tip filter board, ESP32 carrier perfboard, leadscrews, winch) are in [images/photos](images/photos). Labeled exploded CAD renders and slicer plate layouts are in [images/cad_renders_labeled](images/cad_renders_labeled) and [images/slicer](images/slicer). Videos are in [images/videos](images/videos): boom lift, swing and outrigger force demos, the boom angle checked against a phone inclinometer (`E2`, short clip and full run), the telescope checked against a tape measure (`E11`), and the slow-motion sway pilot (`E10`). Three videos over GitHub's file-size limit are archived on Zenodo ([10.5281/zenodo.24685958](https://doi.org/10.5281/zenodo.24685958)): the `E10` sway runs with the shaper off and on (matching `lift_20261120_162126` and `lift_20261120_162334`) and the initial model test.

---

## Circuit Diagram

![Circuit Diagram](images/circuit_diagram.png)

---

## Flowchart / Algorithm

![Flowchart](images/flowchart.png)

### Algorithm

1. Start: the ESP32 boots in ARMED mode, loads the calibration and load chart from flash and calibrates the gyro
2. Every 10 ms, read the load cell, encoders, IMU, FSRs and winch count
3. Every 20 ms, check for FAULT (no chart, sensor down, load above 10 kg or stale); in FAULT allow only boom up, retract and pay out
4. Otherwise look up the rated capacity in the 2-D chart and compute the load percentage
5. Set OK / WARN / CUT (90 % / 100 % by default, 2 % hysteresis)
6. For each axis and direction, compute the load percentage one step ahead; block it if it reaches the cut level without lowering the percentage
7. Refuse blocked commands, stop any moving axis that becomes blocked, and send `$T` (50 Hz) and `$S` (5 Hz) to the dashboard
8. E-stop latch (`T0` until `RST`), 400 ms dead-man and 3 s watchdog run in every mode

---

## Implementation Details

### Hardware Implementation

The swing axis is a NEMA17 with a 20:1 cycloidal reducer, on a turntable resting on four pillar bearings. The turntable is two 4 mm laser-cut acrylic discs: the top one has 3.5 mm holes for the M3 screws, the bottom one 5.5 mm holes so the screw heads sit inside it and the underside stays flat for the bearings (it can also be printed from `swing_disk.stl`). The boom is raised by a self-locking leadscrew with a T-nut joint, and a second T8 leadscrew moves the telescope (8 mm lead, calibrated 8.11 mm per motor turn, 0–45 mm working range). The N20 winch is fixed on the boom; the rope runs along the telescope and over the 5 kg load cell at the boom tip. The AS5600 encoders sit on the stepper motors using rear PCB caps (`encoder_mount.stl`) and shaft centering rings (`magnet_spacer.stl`), each on its own I2C bus, and the MPU6050 has a fourth bus, all with 4.7 kΩ pull-ups. Four FSRs under the outrigger pads use the ESP32's ADC1. The Mega drives the three steppers through A4988 drivers on a RAMPS 1.4; the ESP32 drives the winch through a DRV8833 whose sleep pin is on GPIO4. The 12 V supply powers the RAMPS and the three steppers. The ESP32 is powered over USB, and its 5 V pin feeds the DRV8833 (winch) and the boom-tip board. The electronics sit on one protoboard with JST connectors, and the boom-tip board filters the sensor supply. Pins, cables, and CAD/print parts: [hardware/hardware.md](hardware/hardware.md), [hardware/connections.md](hardware/connections.md), [hardware/wiring_diagram.pdf](hardware/wiring_diagram.pdf), and [images/cad_renders_labeled/components_index.pdf](images/cad_renders_labeled/components_index.pdf).

### Software Implementation

The ESP32 firmware (`software/firmware/esp32_mainv2`) runs six FreeRTOS tasks: sensors (100 Hz) and safety (50 Hz) on core 1; commands, serial output, the swing/boom/IMU bus (100 Hz) and flash storage on core 0. Each resource has one owner task. It talks to the PC over USB at 115200 baud and to the Mega over UART at 57600 baud using text commands (`M1`–`M4`, `T0`, `RST`, `SLI`, `LC`, `CAL0`–`CAL9`). The Mega program (`mega_executor`) steps the motors with a lift ramp, the swing ZVD shaper and a dead-man. The FastAPI backend (`software/sli_desktop/backend`) streams telemetry over WebSocket, takes REST commands, logs CSV and stores chart profiles. The React dashboard (`software/sli_desktop/dashboard`) shows live values, hold-to-run controls, the load-chart editor with a range diagram, calibration tools and a lift recorder.

---

## Code Structure

````text
advanced-sli-crane-system-personal-repo/
│
├── README.md
├── CITATION.cff
├── .zenodo.json
├── docs/
│   ├── project_status_report.md
│   ├── software_design_plan.md
│   └── sensor_issues_2026-10-10.md
│
├── data/                        (paper test recordings E1-E11, manifest.csv, analysis/)
│
├── hardware/
│   ├── all_3dprints.3mf         (7 pre-arranged Creality Print plates)
│   ├── connections.md
│   ├── hardware.md
│   ├── wiring_diagram.pdf
│   ├── boom_tip_board.pdf
│   └── cad_model/               (OpenSLI.f3d, OpenSLI.step, 27 part STLs, 2 disc DXFs)
│
├── software/
│   ├── firmware/
│   │   ├── esp32_mainv2/        (current ESP32 firmware)
│   │   ├── esp32_main/          (first firmware)
│   │   ├── esp32_nov9/          (9 Nov EMI diagnostic snapshot)
│   │   ├── mega_executor/       (Arduino Mega stepper executor)
│   │   └── host_tests/          (714 unit tests)
│   ├── sli_desktop/
│   │   ├── backend/             (FastAPI + 58 pytest tests)
│   │   └── dashboard/           (React + Vite)
│   └── test_codes/              (single-sensor bring-up sketches)
│
├── images/
│   ├── cad_renders/             (raw Fusion 360 exploded & section renders)
│   ├── cad_renders_labeled/     (labeled renders + components_index.pdf)
│   ├── slicer/                  (Plates 1-7 & print summary stats)
│   ├── photos/                  (build close-ups & test photos)
│   ├── videos/                  (demo and test clips)
│   ├── system_architecture_v2.png
│   ├── circuit_diagram.png
│   ├── flowchart.png
│   ├── ui_crane.jpg
│   └── dashboard_*.jpg
│
├── reference/
│   └── reference papers/        (bibliography; PDFs not redistributed)
│
├── LICENSE                      (MIT: firmware + software)
├── LICENSE-HARDWARE             (CERN-OHL-P v2: hardware/)
└── LICENSE-DOCS-DATA            (CC BY 4.0: docs, images, data)
````

---

## How to Run the Project

### Step 1: Clone the Repository

````bash
git clone https://github.com/1tsMS/advanced-sli-crane-system-personal-repo.git
````

### Step 2: Install Dependencies

````bash
pip install -r software/sli_desktop/backend/requirements.txt
cd software/sli_desktop/dashboard && npm install
````

Firmware needs the ESP32 Arduino core 2.0.11 and the HX711 library by Rob Tillaart (0.6.3).

### Step 3: Upload / Run the Code

````bash
cd software/sli_desktop/backend && python main.py
cd software/sli_desktop/dashboard && npm run dev
````

or

````bash
arduino-cli compile --fqbn esp32:esp32:esp32 software/firmware/esp32_mainv2
arduino-cli upload -p COMx --fqbn esp32:esp32:esp32 software/firmware/esp32_mainv2
arduino-cli upload -p COMy --fqbn arduino:avr:mega software/firmware/mega_executor
````

Flash `esp32_mainv2` (the current firmware; `esp32_main` and `esp32_nov9` are kept as history). The winch driver stays asleep while the ESP32 boots or is flashed.

### Step 4: Observe the Output

Open the dashboard at `http://localhost:5173` and connect to the ESP32's COM port. Live telemetry updates at 50 Hz, the header shows the SLI state (OK / WARN / CUT / FAULT) and mode (ARMED / BYPASS / OFF), and a blocked motion is named with the moves that are still allowed. Upload a load chart from the Load Chart tab before lifting; with no chart the SLI stays in FAULT by design.

---

## Testing and Results

| Test No. | Test Description | Expected Result | Actual Result | Status      |
| -------- | ---------------- | --------------- | ------------- | ----------- |
| E3 | Load accuracy, five unseen masses 0.20–0.85 kg, 4–40° | Small error after tilt correction | Within 1.95 % in all 26 holds (−16.4 % at 42° without correction) | Done |
| E2 | Boom angle against a phone inclinometer (1° resolution), 0–50° | Agreement within the reference | +0.11° mean, −0.30 to +0.42° over 21 holds | Done |
| E5 | Cut rules on boom up, 0.95 kg, medium and fast speed | No overshoot past the rated load | Reactive went over on every approach; none of the 28 predictive and speed-aware approaches went over (highest 100.0 %) | Done |
| E1 | Boom angle at standstill with the 12 V supply and drivers on | Steady angle under motor noise | Within about 0.5° | Done |
| E11 | Telescope against a tape measure, 8 returns to 40 mm | Repeatable extension | 39.80 mm mean, SD 0.32 mm | Done |
| E11 | Maximum lift per extension | Record the motor stall limit | 1.75 kg retracted to 1.35 kg at 50 mm | Done |
| E11 | Outrigger sensors against the load moment | Follow the moment | r = 0.86 and 0.94 (uncalibrated) | Done |
| E10 | Hook sway after a swing stop, shaper off and on (exploratory) | Less sway with the shaper | 2.51 → 1.27 mm RMS (−49 %) | Done |

Full methods and numbers are in the two papers; [data/README.md](data/README.md) maps every figure, table and number to its recordings and script.

---

## Result Images / Videos

![The OpenASLI crane with its counterweights](images/photos/final_build_front_1.jpg)
![Dashboard](images/ui_crane.jpg)

More build close-ups, PCB photos, and test photos are in [images/photos](images/photos); labeled exploded CAD renders and slicer plates are in [images/cad_renders_labeled](images/cad_renders_labeled) and [images/slicer](images/slicer). Video: [project demo on YouTube](https://www.youtube.com/watch?v=u0mv6QGTxTg). Short test clips are in [images/videos](images/videos).

---

## Applications

1. Teaching and research platform for crane safety, load charts and anti-sway control
2. Test bed for crane control and monitoring algorithms before trying them on real cranes
3. Reference design for a look-ahead safe load indicator (a starting point, not a certified device)

---

## Advantages

1. Cuts only the unsafe motion directions, so moves that make the lift safer stay available
2. Stops a move one step before the limit instead of after it
3. All safety decisions and stops run on the ESP32 and work even if the PC stops
4. Low cost: hobby-grade parts, one microcontroller and an editable load chart

---

## Limitations

1. The load chart is a motor stall limit, not a stability limit
2. The load is not corrected for rope swing, and the boom angle comes from the IMU, checked only against a 1° phone inclinometer
3. All stops are in software; there is no hardware E-stop or limit switch
4. Scale model only: lifts up to 1.75 kg, turntable not held down, not certified for real cranes

---

## Future Scope

1. Improve dashboard ergonomics and layout
2. Hardware E-stop on the 12 V supply, lift-axis limit switches, turntable hold-down rollers
3. Rope-angle load correction, boom-encoder calibration cross-checked with the IMU, stability-based chart and tipping limit in the cut logic
4. Operator scoring, learned tipping prediction and trials on a real crane

---

## Related Manuscripts

1. **Testbed & Open Hardware (target: *HardwareX*):** *An open-source, low-cost instrumented telescopic crane testbed for load-safety and anti-sway experiments* (companion hardware paper documenting CAD, BOM, build, and sensor/axis characterization).
2. **Safe Load Indicator Control Logic (target: IEEE GIEST 2027):** *A Safe Load Indicator with Look-Ahead Motion Cut-Off, Tested on a Scale Telescopic Crane* (look-ahead cut rules, fault handling, and comparative overshoot experiments).

---

## References

````text
[1] V. Herrera-Pérez, F. Salguero-Caparrós, M. d. C. Pardo-Ferreira, and J. C. Rubio-Romero, "Key factors in crane-related occupational accidents in the Spanish construction industry (2012–2021)," Int. J. Environ. Res. Public Health, vol. 20, no. 22, Art. no. 7080, 2023.
[2] G. Kalairassan, M. Boopathi, and R. M. Mohan, "Analysis of load monitoring system in hydraulic mobile cranes," IOP Conf. Ser.: Mater. Sci. Eng., vol. 263, Art. no. 062045, 2017.
[3] S.-H. Noh et al., "Economical auto moment limiter for preventing mobile cargo crane overload," Sensors, vol. 20, no. 21, Art. no. 6355, 2020.
[4] R. Fukagawa, T. Muro, and K. Tanigami, "Evaluation of an alarm system to prevent the overturning of truck cranes," in Proc. 14th ISARC, Pittsburgh, PA, USA, 1997.
[5] N. Kaur, C. J. Adams, W. E. Singhose, and S. Devasia, "Mitigating dynamic tip-over during mobile crane slewing using input shaping," arXiv:2512.11228, 2025.
[6] Y. Fang, Y. K. Cho, and J. Chen, "A framework for real-time pro-active safety assistance for mobile crane lifting operations," Autom. Constr., vol. 72, pp. 367–379, 2016.
[7] J. Goh, Y. Fang, and B. Ens, "Embedded visualizations in crane operation user interfaces for real-time assistance," Autom. Constr., vol. 173, Art. no. 106078, 2025.
[8] T. Kusznir and J. Smoczek, "Soft-computing-based estimation of a static load for an overhead crane," Sensors, vol. 23, no. 13, Art. no. 5842, 2023.
[9] J. A. dos Reis, L. M. Vellame, L. B. Marinho, and I. S. T. Lordêlo, "A metrological assessment of the HX711 integrated circuit for enhancing lysimeter measurement accuracy," Sci. Agric., vol. 83, Art. no. e20240162, 2026.
[10] A. O. Garzón-Posada, L. Paredes-Madrid, A. Peña, V. M. Fontalvo, and C. Palacio, "Enhancing part-to-part repeatability of force-sensing resistors using a Lean Six Sigma approach," Micromachines, vol. 13, no. 6, Art. no. 840, 2022.
````

---

## License

This repository uses three open-source licenses matching the *HardwareX* / OSHWA-compliant split:

- **Hardware (`hardware/`):** CERN Open Hardware Licence Version 2 - Permissive (`CERN-OHL-P-2.0`) — see [LICENSE-HARDWARE](LICENSE-HARDWARE). The 20:1 swing cycloidal gearbox (`P6`–`P11`) is adapted under `CC BY` from [Thingiverse thing:4604783](https://www.thingiverse.com/thing:4604783) by Dan Royer (`i-make-robots`).
- **Firmware & Software (`software/`):** MIT License — see [LICENSE](LICENSE)
- **Documentation, Images & Datasets (`docs/`, `images/`, `data/`):** Creative Commons Attribution 4.0 International (`CC BY 4.0`) — see [LICENSE-DOCS-DATA](LICENSE-DOCS-DATA)
