# E10: swing sway with input shaping off vs ZVD on (20 Nov 2026)

**Result:** the ZVD shaper cut residual hook sway after a swing stop by **49 %**.
RMS 2.51 ± 0.27 mm (off, n = 4) → 1.27 ± 0.64 mm (on, n = 8); peak 4.24 ± 0.46 → 2.18 ± 0.99 mm.
Welch p = 0.001, Mann-Whitney (one-sided) p = 0.002 (exploratory).
This is ZVD on the **default** pendulum length (period 13.5 % short) against **no shaping**. ZV was not measured, and ZVD with the proper length has not been run.

## Folder contents

| File | What it is |
|---|---|
| `E10_sway_ab.png` | Main figure: every trial's sway after the stop + RMS envelopes, RMS bars with points |
| `encoder_staircase.png` | Swing encoder speed around each release: proof the shaper ran |
| `pilot_8429_sway.png` | Pilot clip: raw sway, box twist (< 0.3 Hz), pendulum (0.6-2 Hz) |
| `trials.csv` | One row per trial (times, swing angle, tracking quality, peak, RMS) |
| `final.json` | Same trials plus the full band-passed sway trace of each |
| `sync.json` | Video ↔ log offsets and every swing release from the encoder |
| `../lift_20261120_162126.*` | Backend log "Swing-shaper_off" (one folder up) |
| `../lift_20261120_162334.*` | Backend log "Swing-shaper_on" (one folder up) |
| `e10_ab.py` | Reference: the A/B analysis cleaned into one script (written after the fact, **not run**) |
| `pilot_8429.py` | Reference: the pilot-clip analysis as one script |
| `scratch/` | The working folder copied as-is: the scripts and outputs that produced the published numbers (`scratch/ab/final.py` gives `final.json`). Its scripts open `IMG_8433.MOV` / `IMG_8434.MOV` from the current folder, so rename the Zenodo videos back to those names or edit the path |

The pilot clip is in [images/videos](../../../images/videos). The two A/B videos are too large for GitHub (167 and 340 MB) and are in a separate Zenodo record ([10.5281/zenodo.24685958](https://doi.org/10.5281/zenodo.24685958)). In the scripts and notes below, `IMG_8429` = `e10_slowmo_trial.MOV` (pilot), `IMG_8433` = `e10_sway_shaper_off_lift_20261120_162126.MOV` (off) and `IMG_8434` = `e10_sway_shaper_on_lift_20261120_162334.MOV` (on).

## Firmware under test

- **Mega** (`mega_executor/zvd_shaper.h`, replaces `zv_shaper.h`): each change of the swing speed reference is applied as
  `out(t) = 0.25 ref(t) + 0.5 ref(t - T/2) + 0.25 ref(t - T)`.
  Two delay lines (T/2 and T), each a queue of 8 timed changes. Protocol unchanged: `I1 P<T/2 ms>` / `I0`.
  ZV (old) used 0.5 / 0.5 at 0 and T/2. ZVD is robust to a wrong period: with a 20 % period error ~7-10 % of the sway remains (ZV: ~31 %).
  Cost: a shaped stop ends T after the release (about 0.9 s here), not T/2. E-stop, SLI cuts and the dead-man stop are never shaped.
- **ESP32** (`command_task.cpp`, `shaper_math.h`): L = hookDrop + load offset, T/2 = π √(L/g).
  `SHP 1 L<measured>` now stores `offset = L - hookDrop` at that moment, so L follows the winch afterwards.
  A bare `SHP 1` keeps the last offset. The boot default offset is 25 mm.
- The boom axis is deliberately not shaped.
- Host tests: shaper 37 pass (714 in total). Both boards compiled and ZVD was running in the A/B (encoder staircase).

## Pilot clip (IMG_8429, 1080p30, camera looking along the boom, box load, hand pushes)

- Hook block = vertical 30 mm cylinder, 134 px wide (sd 1.5) → 4.47 px/mm.
- Pendulum ring-down at 62-67 s: peaks 1.00 s apart → **T = 1.00 s, L_eff = 9810 (T/2π)² = 248 mm, ζ ≈ 0.03**.
- A slow ~8 s mode dominated the raw signal. It is the box **twisting** on the twine: the label visibly yaws, and the hook moves ±6 mm with it because the box centre of mass is not under the hook. A 0.6-2 Hz band-pass separates it cleanly (8× frequency gap).
- The cyan tip centroid jittered 6.5 px. A grey template match on the tip housing jittered 0.07 px, so template matching is used for the tip from here on.

## A/B setup

- Camera fixed, side-on to the whole crane, 1080p, 59.92 fps.
- Each trial: the boom sits at a far side, MS steadies the load by hand, then the boom swings to the centre (pointing at the camera). No touching at the centre. At the centre, tangential sway shows up as left-right in the frame.
- Load 0.697 kg, hookDrop 171 mm (constant), boom ≈ 22.4°, extension 0, swing speed 12.7 deg/s.
- The ON log has `shaping = 1` from t = 1.72 s (the backend sets it from the ESP32's `$SHP` confirmation). The OFF log is 0 throughout.

## How the hook and tip were detected

**Tip (boom reference):** a grey patch of the load cell + tip housing, cut from a still centred frame (IMG_8434 at 116.8 s, x 880-1230, y 60-330 px).
Every frame is template-matched (`cv2.matchTemplate`, `TM_CCOEFF_NORMED`) inside y 0-500, x 400-1700. The peak is refined to sub-pixel with a parabola through the peak and its two neighbours.
The match score also tells when the boom is centred: it plateaus at 0.65-1.0 there and drops to ~0.3-0.5 at the sides.

**Hook:** colour mask on the bronze cylinder in HSV, H 12-21, S 60-170, V 40-130, ROI y 600-1020, x 900-1600.
These ranges come from pixel samples: hook H 16-19, S 80-120, V 60-105; cardboard is brighter (V 140-190); the white board and black weights are unsaturated (S < 10).
Then a 5×5 morphological opening, the largest connected blob, and for each pixel row with more than 60 blob pixels the midpoint (min + max)/2. The median of those midpoints is the cylinder axis x.
The axis of a vertical cylinder does not move when it twists, so twist does not leak in as fake sway. Rows with fewer pixels (knots, zip ties) are ignored.
The median row width (133-139 px in every trial) is the scale: 30 mm → 4.5 px/mm.

The first attempt matched a template of the hook instead. It locked onto the black counterweights once, so it was replaced by the colour mask.

**The rope is not tracked.** Thin twine against a busy background is unreliable, and it isn't needed.

**Sway** = (hook x - tip x) / 4.5 mm. Subtracting the tip cancels camera and boom motion. Frames with a tip score below 0.5 are interpolated over (none occurred in the analysis windows: 100 % valid).
Then a 2nd-order Butterworth band-pass, 0.5-2 Hz, run forward and backward (`filtfilt`, zero phase). It removes the box twist and drift and keeps the ~1 Hz pendulum.

## Video ↔ log sync and stop times

- The backend log runs at 50 Hz; its `swing` column is the encoder angle (deg) and `m1` is the commanded swing direction (-1/0/+1).
- "Moving" in the log = |d swing/dt| > 1 deg/s. "Moving" in the video = the tip score is changing (|Δscore| smoothed over 15 frames > 0.003).
  The offset is scanned from -6 to +6 s in 0.02 s steps, keeping the one where the two agree most:
  **video = log - 1.70 s** (off, 84 % agreement), **video = log + 0.78 s** (on, 75 %).
- A release is where `m1` goes to 0. The real stop is when the encoder speed stays below 0.5 deg/s for 10 samples.
  Off: the stop comes 0.04-0.06 s after the release. On: 0.94-0.96 s after (the ZVD tail).
- The stops found in the video earlier agree with these to about 0.4 s.

## Trial selection

Not fixed in advance: the window, stop definition and trial set were revised after earlier results were seen (-35 % → -46 % → -49 %; see "Superseded numbers"). Treat the p-values as exploratory.

- Centre stops only: swing angle 340-356° at the stop.
- Held for at least 3.8 s: the analysis window is **0.3-3.8 s after the stop**, which fits the shortest hold (3.9 s).
- Off: 4 stops (log 10.6, 27.1, 66.1, 88.5 s). On: 8 stops (23.9, 49.8, 66.2, 89.0, 114.9, 147.5, 181.8, 206.3 s).
- Only excluded: a 0.8 s correction jog at log 160.2 s (348.5° → 342.3°), which is not a swing stop.
- Per trial: **peak** = half the peak-to-peak and **RMS** of the band-passed sway in the window, plus the period from an FFT (Hann window, 32× zero-padding).

## Results

| Trial | Log t (s) | Swing (°) | Peak (mm) | RMS (mm) |
|---|---|---|---|---|
| off | 10.60 | 347.3 | 3.62 | 2.19 |
| off | 27.12 | 349.0 | 4.19 | 2.62 |
| off | 66.12 | 345.7 | 4.47 | 2.39 |
| off | 88.50 | 345.7 | 4.68 | 2.82 |
| on | 23.86 | 348.5 | 1.34 | 0.73 |
| on | 49.82 | 343.8 | 1.91 | 1.19 |
| on | 66.16 | 353.3 | 1.53 | 0.74 |
| on | 89.02 | 351.9 | 0.59 | 0.31 |
| on | 114.89 | 343.9 | 3.14 | 1.95 |
| on | 147.49 | 348.5 | 3.12 | 1.90 |
| on | 181.81 | 343.3 | 2.54 | 1.38 |
| on | 206.31 | 342.8 | 3.26 | 1.99 |

| | Off (n = 4) | ZVD on (n = 8) | Change | Welch p | MWU p |
|---|---|---|---|---|---|
| RMS | 2.51 ± 0.27 mm | 1.27 ± 0.64 mm | -49 % | 0.001 | 0.002 |
| Peak | 4.24 ± 0.46 mm | 2.18 ± 0.99 mm | -49 % | 0.001 | 0.002 |

- The sway period is 1.02-1.08 s in every trial (off mean T = 1.041 s → L_eff ≈ 269 mm for this load).
- **The encoder proves the shaper ran:** every shaped release steps 12.7 → 9.5 → 3.2 → 0 deg/s (¾, ¼, 0). The steps are 0.454 / 0.446 s apart (sd 0.009, n = 16 releases).
  That is the T/2 the shaper used, which means it ran on the **default L ≈ 196-201 mm** (171 + 25), not the measured length. The real T/2 is 0.52 s, so the shaper was 13.5 % short.

## Why 49 % and not the ~95 % of theory

Items 2 and 3 are hypotheses; they were not isolated.

1. The shaper period was 13.5 % short (default L). ZVD theory alone still predicts only ~4 % left, so this is not the main cause.
2. The boom structure flexes and the swing gearbox has backlash at the stop. The tip itself keeps ringing (visible in the video), and that is not shaped.
3. Hook/box twist leaks a little into the 0.5-2 Hz band.
4. Small n (4 / 8). The ON spread is large (0.31-1.99 mm RMS), and it is not explained by the arrival direction (checked).

## Superseded numbers

A first pass done before the logs were found gave -35 % RMS (n = 4 / 7). It took stop times from the video (±0.4 s), missed the ON stop at 353° (weak tip match there), and its 5 s window caught the start of the next move in the 3.9 s-hold trial. **Use the numbers above.**

## Next (optional)

- `SHP 1 L269` for this load, 5 off + 5 on at the same speed, recorded in the backend.

## `scratch/` map (what produced the numbers)

- Pilot: `track.py` (WhatsApp clip, first look), `track2.py` + `tip.py` (1080p hook + tip track), `yaw.py` (twist check), `mov/` (outputs, `sway_mm.png`, `slowcmp.jpg` = label-yaw crops).
- A/B: `ab/track.py` (full-clip tip/hook template track → `ab/IMG_843x.csv`), `ab/segs.py` / `ab/seg_track.py` (first segment try), `ab/color_track.py` (colour hook), `ab/residual.py` (first pass, superseded), `ab/final.py` (**final numbers**), `ab/sync.json`, `ab/final.json`, `ab/enc.png`, `ab/locks.jpg` (tracker lock check).
- The sync and staircase steps were run inline in the session. `e10_ab.py` puts them into one script for reference.
