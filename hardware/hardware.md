# Hardware

Bench-scale model of a truck-mounted telescopic crane, 220 × 150 × 263 mm and 2.3 kg, with a 2 kg counterweight (two 1 kg cast-iron scale weights on the back of the turntable). All parts were designed in Fusion 360 and printed in PLA+, except the turntable disc.

## Axes

| Axis | Drive | Range |
|---|---|---|
| Swing | NEMA17 with a 20:1 printed cycloidal gearbox | Turntable on four 608ZZ bearings on pillars |
| Boom | NEMA17 turning a T8 leadscrew on a pivoting mount | 0 to 50° |
| Telescope | NEMA17 with a T8 leadscrew (8 mm lead) inside the boom | 0 to 45 mm working, 50 mm mechanical |
| Winch | N20 gear motor with encoder | Rope runs along the boom to the load cell at the tip |

The crane lifts up to 1.75 kg with the telescope retracted and 1.35 kg at 50 mm, limited by the boom motor.

## Sensors and electronics

- 5 kg bar load cell with an HX711 and an MPU6050 on a filtered board at the boom tip
- Three AS5600 magnetic encoders on the stepper shafts for swing, boom and telescope
- Four force-sensing resistors, each glued on the screw head under an outrigger pad
- ESP32 for sensing and safety, Arduino Mega 2560 with RAMPS 1.4 and three A4988 drivers for the steppers, DRV8833 for the winch (sleep pin on GPIO 4)
- S-180-12 supply (12 V, 15 A) for the motors, ESP32 powered over USB

Pin list and wiring: [connections.md](connections.md). Wiring diagram: [wiring_diagram.pdf](wiring_diagram.pdf). Boom-tip sensor board with its supply filter: [boom_tip_board.pdf](boom_tip_board.pdf).

## CAD files

[cad_model](cad_model) has the full assembly (`OpenSLI.f3d`, `OpenSLI.step`), every printed part as an STL, and the turntable discs as DXF.

Print in PLA+ with 15 % gyroid infill, 0.3 mm layers for large parts and 0.24 mm for small ones.

The turntable is two 200 mm discs laser cut from 4 mm acrylic. The top disc (`swing_disk_top.dxf`) has 3.5 mm holes for the M3 screws. The bottom disc (`swing_disk_bottom.dxf`) has 5.5 mm holes so the screw heads sit inside it and the underside stays flat for the pillar bearings. The disc can also be printed from `swing_disk.stl`.
