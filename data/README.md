# Test recordings

Each lift is saved by the dashboard's recorder as `lift_<date>_<time>.csv` (one row per 20 ms, 50 Hz) and `lift_<date>_<time>.json` (the name typed in the recorder, the operator and a summary of the lift). [manifest.csv](manifest.csv) lists every recording, the test it belongs to and where the papers use it.

| Folder | Test |
|---|---|
| `E1_imu_noise` | Boom angle at standstill with the 12 V supply and drivers on and off |
| `E2_boom_angle` | Boom angle against a phone inclinometer |
| `E3_load_accuracy` | Load on five unseen masses at 4 to 42° |
| `E5_cut_rules` | Reactive, predictive and speed-aware cut rules on boom up |
| `E10_sway` | Hook sway after a swing stop, shaper off and on (videos in [10.5281/zenodo.24685958](https://doi.org/10.5281/zenodo.24685958)) |
| `E11_testbed` | Boom and telescope repeatability, backlash, maximum lift, outrigger sensors |

Main CSV columns: `t` (s), `load` (kg, tilt-corrected), `pct` (load %, 999 outside the chart), `capKg` (rated load from the chart), `state` (OK, WARN, CUT, FAULT), `mode` (ARMED, BYPASS, OFF), `blocked` (bitmask: 1 and 2 swing, 4 boom down, 8 boom up, 16 retract, 32 extend, 64 hoist, 128 pay-out), `boom` (°), `ext` (mm), `swing` (°), `fsr1` to `fsr4` (raw ADC counts), `m1` to `m4` (motor command for swing, boom, telescope, winch: -1, 0 or 1).

## Where each result comes from

Run the scripts from [analysis/](analysis) with Python 3, numpy and matplotlib (pandas for the outrigger scripts, OpenCV for the E10 video analysis). `results_nums.py` and `e5.py` write `results.json` and `e5_tries.json`; run them before `figures.py` and `e6_grace.py`. `figures.py` writes the five data figures to `analysis/out/`. Their text matches the published figures.

| Paper item | Recordings | Script |
|---|---|---|
| P1 Table III, Figs. e5_traces and e5_cut_rules (12, 13 and 15 approaches, peaks) | `E5_cut_rules`, all 12 | `e5.py`, `figures.py` |
| P1 speed trend of the speed-aware rule (-0.34 points per °/s, r = -0.62) | `E5_cut_rules` | `e6_grace.py` |
| P1 Faults (254 episodes, 4.1 %, median 0.22 s; 42 stopped, 62 on the grace) | `E5_cut_rules` | `results_nums.py` (E6 line), `e6_grace.py` |
| P1 States (79,984 samples, 9 off the rule; capacity within 0.28 g median) | `E5_cut_rules` | `e4_chart.py` |
| P1 selectivity (boom down and pay-out never blocked in 7,884 CUT samples) | `E5_cut_rules` | `e5_selectivity.py` |
| P1 Fig. e1_noise_faults and the motor-noise numbers | `E1_imu_noise` (figure: `lift_20261117_163153`) | `figures.py` |
| P1 Tables IV and V (load), P2 Fig. e3_load_accuracy | `E3_load_accuracy`, `lift_20261118_142510` to `_145809` | `results_nums.py`, `figures.py` |
| P1 Table V (angle), P2 Fig. e2_boom_angle (a) | `E2_boom_angle`, both | `results_nums.py`, `figures.py` |
| P2 Fig. e2_boom_angle (b), boom repeats within 0.2° | `E11_testbed/lift_20261119_164258` | `results_nums.py`, `figures.py` |
| P2 telescope against the tape (39.80 mm mean, SD 0.32 mm) | `E11_testbed/lift_20261120_122125` | `e11_telescope.py` |
| P2 Fig. fsr_moment (r = 0.86 and 0.94) | `E11_testbed/lift_20261120_165019` and `_164212` | `E11_testbed/fsr_moment.py <csv files>`, then `fsr_fig.py` |
| P2 Fig. e10_sway (-49 % RMS sway) | `E10_sway`, both, plus the videos | [E10_sway/analysis](E10_sway/analysis) (see its README) |
| P2 maximum lift table | `E11_testbed/lift_20261120_165019` | No script: the values are the standard weights stacked in the box by the operator. The CSV holds the crane's own reading during each lift |
| P2 boom backlash (about 0.1°, n = 2) | `E11_testbed` backlash v2 and v3 | No script kept: read from the tap holds |
