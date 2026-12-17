# Hardware

Bench-scale model of a truck-mounted telescopic crane, 220 × 150 × 263 mm and 2.3 kg, with a 2 kg counterweight (two 1 kg cast-iron scale weights on the back of the turntable). All parts were designed in Fusion 360 and printed in PLA+, except the turntable disc.

## Axes

| Axis | Drive | Range |
|---|---|---|
| Swing | NEMA17 with a 20:1 printed cycloidal gearbox (adapted under CC BY from [thing:4604783](https://www.thingiverse.com/thing:4604783) by Dan Royer / i-make-robots) | Turntable on four 608ZZ bearings on pillars |
| Boom | NEMA17 turning a T8 leadscrew on a pivoting mount | 0 to 50° |
| Telescope | NEMA17 with a T8 leadscrew (8 mm lead) inside the boom | 0 to 45 mm working, 50 mm mechanical |
| Winch | N20 gear motor with encoder | Rope runs along the boom to the load cell at the tip |

The crane lifts up to 1.75 kg with the telescope retracted and 1.35 kg at 50 mm, limited by the boom motor.

## Sensors and electronics

- 5 kg bar load cell with an HX711 and an MPU6050 on a filtered board at the boom tip
- Three AS5600 magnetic encoders on the stepper shafts for swing, boom and telescope
- Four force-sensing resistors, each glued on the screw head under an outrigger pad
- ESP32 for sensing and safety, Arduino Mega 2560 with RAMPS 1.4 and three A4988 drivers for the steppers, DRV8833 for the winch (sleep pin on GPIO 4)
- S-180-12 supply (12 V, 15 A) for the RAMPS and the three steppers. The ESP32 is powered over USB, and its 5 V pin feeds the DRV8833 and the boom-tip board

Pin list and wiring: [connections.md](connections.md). Wiring diagram: [wiring_diagram.pdf](wiring_diagram.pdf). Boom-tip sensor board with its supply filter: [boom_tip_board.pdf](boom_tip_board.pdf).

## CAD files

[cad_model](cad_model) has the full assembly (`OpenSLI.f3d`, `OpenSLI.step`), every printed part as an STL, and the turntable discs as DXF. [all_3dprints.3mf](all_3dprints.3mf) holds all seven pre-arranged slicer plates for a Creality K1 SE (0.4 mm nozzle, 652.61 g model + 72.20 g supports = 724.81 g PLA+, 21 h 12 m total), and [components_index.pdf](../images/cad_renders_labeled/components_index.pdf) gives the full `P1–P27` / `L1–L2` / `E1–E12` / `M1–M8` cross-reference alongside the labeled CAD and slicer images.

Standard parts print in PLA+ with 0.30 mm layer height, 15 % gyroid infill, and tree supports (0.2 mm top-Z distance). High-load or fine-tooth parts (`P10`, `P14`, `P22`, `P23`) print at 0.24 mm layer height and 100 % infill.

| ID | STL / DXF | Qty | Plate | Part |
|---|---|---|---|---|
| `P1` | `base_plate.stl` | 1 | Plate 1 | Base with holes for the support pillars and outriggers, and the swing motor pocket |
| `P2` | `support_pillar.stl` | 4 | Plate 2 | Pillars carrying the 608ZZ bearings under the turntable |
| `P3` | `outrigger1.stl` | 2 | Plate 2 | Outrigger legs, mirrored side A |
| `P4` | `outrigger2.stl` | 2 | Plate 2 | Outrigger legs, mirrored side B |
| `P5` | `outrigger_plate.stl` | 4 | Plate 2 | Outrigger pads (an FSR is glued on the screw head below each) |
| `P6` | `gearbox_mount.stl` | 1 | Plate 3 | Cycloidal stationary lower ring |
| `P7` | `gearbox_output.stl` | 1 | Plate 3 | 20:1 cycloidal rotating output cup |
| `P8` | `cycloidal_gearA.stl` | 1 | Plate 3 | Lower cycloidal rotor disc |
| `P9` | `cycloidal_gearB.stl` | 1 | Plate 3 | Upper cycloidal rotor disc (180° phase) |
| `P10` | `eccentric_shaft.stl` | 1 | Plate 3 | Eccentric input cam on swing shaft (0.24 mm, 100 % infill) |
| `P11` | `circlip.stl` | 2 | Plate 3 | Retaining rings in the gearbox |
| `P12` | `Nema17_cover.stl` | 1 | Plate 4 | Trunnion pivot collar around boom stepper |
| `P13` | `trunnion_mount2.stl` | 1 | Plate 4 | Lower U-cradle for boom-lift stepper |
| `P14` | `tnut_connector.stl` | 1 | Plate 4 | Pivot joint coupling boom leadscrew nut to the boom (0.24 mm, 100 % infill) |
| `P15` | `spacer_coupling.stl` | 1 | Plate 4 | 71 mm standoff sleeve holding the telescope aluminium coupling |
| `P16` | `boomtop.stl` | 1 | Plate 4 | Boom tip carrying the 5 kg load cell and sensor board |
| `P17` | `trunnion_mount.stl` | 1 | Plate 5 | Main A-frame riser on the turntable |
| `P18` | `Boom_body.stl` | 1 | Plate 5 | Outer structural boom tube |
| `P19` | `extension_body.stl` | 1 | Plate 5 | Inner sliding telescopic section |
| `P20` | `winch_housing.stl` | 1 | Plate 6 | Winch body and N20 motor cradle |
| `P21` | `winch_housing_cover.stl` | 1 | Plate 6 | Interlocking drum side cover plate |
| `P22` | `winch_worm_gear.stl` | 1 | Plate 6 | Self-locking worm on N20 shaft (0.24 mm, 100 % infill) |
| `P23` | `winch_gear_drum.stl` | 1 | Plate 6 | Worm wheel with grooved cable spool (0.24 mm, 100 % infill) |
| `P24` | `hook.stl` | 1 | Plate 6 | Crane load hook block |
| `P25` | `encoder_mount.stl` | 3 | Plate 7 | Rear AS5600 PCB caps on all three NEMA17 motors |
| `P26` | `magnet_spacer.stl` | 3 | Plate 3 | Centering rings holding AS5600 magnets on motor shafts |
| `P27` | `swing_disk.stl` | (1) | Optional | 10 mm printed turntable disc, only if printed instead of laser cut |
| `L1` | `swing_disk_top.dxf` | 1 | Laser cut | Upper 4 mm acrylic disc (3.5 mm M3 thru-holes) |
| `L2` | `swing_disk_bottom.dxf` | 1 | Laser cut | Lower 4 mm acrylic disc (5.5 mm recessed bolt-head holes, flat bearing face) |

## Other mechanical parts

- Three 6702 bearings (15 × 21 × 4 mm) and two printed circlips (`P11`) in the cycloidal gearbox, held by four M3 × 25 mm screws
- Four 608ZZ bearings on the support pillars (`P2`) and pivots
- Two T8 leadscrews (8 × 100 mm) with copper nuts, for the boom and the telescope
- Two aluminium 5 to 8 mm shaft couplings (EasyMech). The boom motor drives its leadscrew through one directly. For the telescope, the printed spacer coupling (`P15`, 71 mm) sits on the motor shaft and the second aluminium coupling is pressed into it 55.6 mm from the motor end
- Rear encoder mounting caps (`P25`) and magnet centering rings (`P26`) for the three AS5600 shaft encoders
- M3 fasteners (5, 8, 15/20, and 25 mm with nuts) for the frame, winch drum, and gearbox assembly
- About 3 mm nylon rope for the winch
- Two 1 kg cast-iron scale weights as the counterweight

The turntable is two 200 mm discs laser cut from 4 mm acrylic (`L1`, `L2`). The top disc (`swing_disk_top.dxf`) has 3.5 mm holes for the M3 screws. The bottom disc (`swing_disk_bottom.dxf`) has 5.5 mm holes so the screw heads sit inside it and the underside stays flat for the pillar bearings. The disc can also be printed from `swing_disk.stl` (`P27`).
