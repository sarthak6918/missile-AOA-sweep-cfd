# Missile body at Mach 2: an angle-of-attack sweep in Ansys Fluent

I ran a 0.6 m long, 0.06 m diameter ogive-cylinder body at Mach 2 and stepped the angle of attack from 0 to 8 degrees. The goal was lift, drag, pitching moment and centre of pressure, to use as loads for structural and thermal work later.

**[Open the interactive report](https://sarthak6918.github.io/missile-AOA-sweep-cfd/)** to switch between angles and compare the flow fields.

![Static pressure around the body at all five angles](figures/contours_all_angles.png)

*Static pressure on the symmetry plane, from Fluent. The air comes from the right and slightly from below. The nose shock gets stronger on the lower, windward side as the angle grows.*

![Lift, drag, pitching moment and centre of pressure against angle of attack](figures/missile_aoa_coefficients.png)

*Coefficients against angle of attack. The hollow markers are a 6° run with a setup error, explained below. They are not part of the results.*

## What I found

- **Lift and pitching moment rise almost linearly.** CN/α is about 2.8 per radian at small angles and reaches 3.05 at 8°.
- **The centre of pressure is close to the nose.** It moves back slowly, from 11.8% of the body length at 2° to 13.3% at 8°. With no fins, the body is statically unstable unless the centre of gravity is ahead of about x = -0.07 m.
- **Drag rises roughly with α squared**, by about 0.001 per degree squared.

| α (deg) | Cd | Cl | Cm | CN | CN/α (per rad) | CP ahead of moment centre (m) | CP from nose (% of length) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.42951 | -0.0002 | 0.00003 | – | – | – | – |
| 2 | 0.43411 | 0.08205 | 0.03709 | 0.0972 | 2.78 | 0.229 | 11.8 |
| 4 | 0.44582 | 0.16668 | 0.07471 | 0.1974 | 2.83 | 0.227 | 12.1 |
| 6 | 0.46719 | 0.25759 | 0.11389 | 0.3050 | 2.91 | 0.224 | 12.7 |
| 8 | 0.50075 | 0.35982 | 0.15623 | 0.4260 | 3.05 | 0.220 | 13.3 |

CN = Cl cos α + Cd sin α is the normal force on the body axes. CP offset = Cm × 0.6 / CN.

**Correction, December 2026:** the first version of this page put the centre of pressure at about 46%. I had converted Cm with a length of 0.06 m, but Fluent's reference length was 0.6 m. Adding up the wall pressures directly gives 10 to 12%, which supports the corrected values. The Fluent coefficients themselves have not changed. I found this in the [structural study](https://github.com/sarthak6918/missile-skin-fea) that uses these loads.

## The 6° run that looked fine but wasn't

My first 6° run converged to a flat Cm of 0.05435. The other angles pointed to about 0.114. Re-running 6° from the 8° solution gave 0.11389, right on the trend. At first I put this down to the wake settling into two different steady states.

The Fluent log shows a simpler cause. The angle is set separately on three far-field boundaries, and in the first run the upstream one, `farfieldin`, was never changed from 4°.

I checked this with two runs, both started from the same 4° solution:

- **Upstream boundary at 4°, the other two at 6°:** this matched the first run's Cd, Cl and Cm exactly for all 40 iterations it completed before Fluent exited.
- **All three boundaries at 6°:** Cm settled at 0.11389, the same as when coming down from 8°. The starting solution makes no real difference.

![Moment history with and without the missed boundary](figures/check_6deg_boundary.png)

The saved cases for every result in the table have the right direction on all three boundaries. Flat monitors and falling residuals show that a run has converged. They don't show that it was set up correctly.

## Mesh check at 4°

| | M2 (124,153 cells) | M3 (335,268 cells) | Difference |
|---|---:|---:|---:|
| Cd | 0.44582 | 0.44206 | -0.8% |
| Cl | 0.16668 | 0.16229 | -2.6% |
| Cm | 0.07471 | 0.07522 | +0.7% |
| CP (% of length from nose) | 12.1 | 11.0 | about 7 mm |

This is a check at one angle, not a full grid-convergence study. I'd quote about ±3% on lift and normal force, and ±1% on drag.

## Setup

| | |
|---|---|
| Geometry | Ogive-cylinder, 0.6 m long, 0.06 m diameter, blunt base, no fins. Nose at x = 0 |
| Domain | Half model, symmetry plane at z = 0. x from -1.5 to 0.3 m, y within ±0.5 m, z from -0.5 to 0 m |
| Freestream | Mach 2, 101325 Pa, 288.15 K (dynamic pressure about 283.7 kPa) |
| Solver | Ansys Fluent 2026 R1 Student, density-based implicit, Roe-FDS, second order, inviscid, energy on, Courant number 5 |
| Flow and drag direction | (-cos α, sin α, 0), set on all three far-field boundaries and the drag report |
| Lift direction | (sin α, cos α, 0) |
| Reference values | Area 1.414e-3 m² (half model), length 0.6 m |
| Moment | About (-0.3, 0, 0), z axis |

Each angle started from the previous solution, without re-initialising.

## Limits

- Inviscid flow, so drag is pressure drag only. There is no skin friction and no heating.
- The blunt-base wake isn't realistic in an inviscid model. Base drag is probably over-predicted.
- Half model, so no sideslip.
- The far-field boundaries are only about 8 diameters to the side and 5 ahead of the nose.
- The mesh was checked at one angle only, and there is no experimental data to compare with.

## Next

- A viscous SST k-omega run at one or two angles, for skin friction and wall heating.
- Wall pressure at 8° as a load case in Ansys Mechanical.

## What's in the repo

| Folder | Contents |
|---|---|
| `results/` | Full results table |
| `contours/` | Pressure pictures from Fluent, 20 to 300 kPa: `field` is the symmetry plane, `body` is the missile surface |
| `figures/` | Plots on this page |
| `docs/` | The interactive report |
| `data/monitors/` | Raw drag, lift and moment histories from Fluent |
| `data/check_6deg/` | Moment histories from the two 6° check runs |
| `cad/` | Body and enclosure geometry (STEP) |
| `scripts/` | Python scripts that make the figures and the report |

The moment files are running logs, so some include iterations from other angles. The value for 0° is at iteration 1977, and for 2° at 2477. The first 6° run is iterations 2978 to 3856 in `m2_8deg_moment.out`.

The Fluent case and data files are too large to include.

## Rebuild the plots and report

```
pip install -r requirements.txt
python scripts/plot_aoa_coefficients.py
python scripts/build_report.py
```
