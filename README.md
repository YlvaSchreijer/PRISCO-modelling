# PRISCO reservoir model

A simple 3D model of the Prisco **reservoir sandstone** (below the halite), built from the three **seismic
sections**, the **well logs** (read from images) and the **core data** in `data/`. It calculates volumes for
three uses:

| `MODE` | What it calculates |
|---|---|
| `"gas"` | gas initially in place (GIIP) above the contact or spill point, in billion sm³ and PJ |
| `"co2"` | CO₂ storage capacity: (a) of the structural trap, (b) if the compartment is closed (limited by pressure) |
| `"geothermal"` | heat in place and recoverable heat, and how many years that covers a heat demand |

The formulas come from the lecture 5.1 practical (`L5_1_practical.py`): temperature from the gradient
(Ex. 1), volumetric heat capacity C_V (Ex. 2), heat in place (Ex. 3), and compressibility × pore volume (Ex. 5).

## Files

| File | What it is |
|---|---|
| `reservoir modelling.ipynb` | the model (Jupyter notebook). You normally only edit the **Settings** cell |
| `L5_1_practical.ipynb` | the lecture 5.1 practical (Jupyter notebook), completed and using the reservoir values from `data/` for a chosen well (`WELL`) |
| `L5_1_practical.py` | the same practical in the original marimo format (`marimo edit L5_1_practical.py`) |
| `core analysis.ipynb` | core plots, QA/QC and thermal conductivity per formation |
| `data/well_test_pressure.txt`, `data/well_test_time.txt` | well-test record of the L5.1 practical (course example, Pa and s) |
| `data/seismic_*.csv` | the three seismic sections (amplitudes) |
| `data/G4_core_analysis (1).csv` | core plugs of wells G4-W4-2 and G4-W4-4 (porosity, permeability, mineralogy) |
| `data/well_tops.csv` | reservoir top/base, porosity and NTG per well, **read by eye from the log images** (check them!) |
| `data/log_tops.csv` | **all formation tops and bases** in the five boreholes (plus log porosity and a note on the log signature), read by eye from the log images |
| `well tests.ipynb` | plots of the five week-5 well and production tests (folders `1`-`5`); saves `output/well_tests_*.png` |
| `output/` | created when you run the model: `boreholes.png`, `sections_picks.png`, `maps.png` and `model_3d.html` |
| `make_example_data.py`, `example_data/` | from the first version (made-up data, other file format); no longer used by the notebook |

## Quick start

1. Open `reservoir modelling.ipynb` and select your conda kernel (e.g. `mude-base-2026`). It needs
   numpy, pandas, scipy, matplotlib and plotly (all in the MUDE environment).
2. **Run All.** First check `output/sections_picks.png`: the black dots must follow the base of the
   reservoir on every section. The volumes are printed under the *Volumes* cell. The maps and the
   interactive 3D model appear in the notebook and are saved in `output/`.
3. After changing a setting, run the Settings cell and everything below it again (or just Run All).

## The data and how the notebook uses it

### Seismic sections (`data/seismic_*.csv`)

Each file is one section with no header: **rows = time samples** (501 rows, 4 ms apart = 0–2 s TWT) and
**columns = traces** (100 m apart, column 0 at 0 m).

| File | Line | Note |
|---|---|---|
| `seismic_E-W_x06km.csv` | E-W line at **y = 6 km** (x 0–43 km) | the file name says "x06km", but it is the y = 6 km line |
| `seismic_E-W_x22km.csv` | E-W line at **y = 22 km** (x 0–43 km) | |
| `seismic_N-S_x22km.csv` | N-S line at **x = 22 km** (y 0–26.7 km) | |

This geometry was checked: the traces at the line crossings, (22, 6) km and (22, 22) km, are identical.

**Horizon tracking.** The base of the reservoir sandstone (sandstone on top of the organic-rich shale) is a strong
**trough** below the halite in all wells. The notebook follows it automatically from a few **seeds** (`SEEDS` in
Settings: line, position along the line, TWT). From each seed it takes the strongest trough within ±`TRACK_WINDOW_MS`
on the next trace, and stops at the `frm`/`to` limits (put these at the faults) or where the reflector gets weaker
than `TRACK_MIN_AMP`. The picks are checked where lines cross (they tie exactly at both crossings).

The faults cut the horizon, so each **fault block** is mapped on its own (`MODEL_BLOCK`):

| Block | Area | Wells | Result |
|---|---|---|---|
| `"basin"` (default) | east of fault F1: y=6 line from x ≈ 10 km, the whole N-S line, y=22 line from x ≈ 21 km | G4-W4-2, G4-W4-6, G4-W3-4, PRS-01 | closed dome at G4-W3-4 (x 34, y 6 km), spill point ≈ 1280 m (1260–1290 m depending on `CELL`) |
| `"west"` | west of F1: y=6 line x < 9.3 km, y=22 line x < 19.5 km | G4-W4-4, G4-W3-3 | the highest point is at the end of the y=22 line, so no closure can be mapped (trap volume 0) |

To track another reflector (e.g. the top of the halite, a peak), add seeds with `POLARITY = +1` or a different
`HORIZON` name.

### Boreholes and log tops (`data/log_tops.csv`)

Section 0 of the notebook shows the six borehole locations on a map with the seismic lines, prints a table with
the measured depths of every formation per borehole, and draws the formations side by side
(`output/boreholes.png`). It also checks that the reservoir interval in `well_tops.csv` matches the log tops.

```
well,x,y,formation,top_m,base_m,porosity,log_image,note
G4-W4-2,22000,6000,Halite,1600,1730,0.00,logs_x22.0km_y6.0km.png,GR ~0; resistivity ~5000; Vp ~4500
```

Top depth (m) of each formation, read from the logs:

| Formation | G4-W4-2 (22, 6) | G4-W4-6 (22, 14) | G4-W4-4 (4, 22) | G4-W3-3 (5.5, 22) | G4-W3-4 (34, 6) | PRS-01 (38, 6) |
|---|---|---|---|---|---|---|
| Silt | 0 | 0 | 0 | 0 | 0 | 0 |
| Sand | 430 | 490 | 180 | 180 | 100 | 255 |
| Shale | 840 | 930 | 340 | 340 | 200 | 480 |
| Limestone | 1180 | 1310 | 470 | 470 | 300 | 680 |
| Sandstone | 1480 | 1640 | 600 | 600 | 350 | 855 |
| Halite | 1600 | 1750 | 700 | 700 | 450 | 965 |
| Shale (calcareous organic) | – | – | 810 | 810 | 1040 | 1230 |
| Reservoir sandstone | 1730 | 1950 | 830 (core: 828) | 840 | 1080 | 1260 |
| Shale (organic-rich) | 1880 | 2110 | 940 | 940 | 1220 | 1410 |
| Granite basement | 2470 | not reached | 1810 | 1820 | 1820 | 2025 |

The logs end at 3000 m. The thin calcareous organic shale below the halite (gamma-ray spike) is only visible in the
western wells and at the dome; in the basin wells it may be too thin to see on the image. G4-W4-6 has no velocity log.

### Wells (`data/well_tops.csv`)

```
well,x,y,top_m,base_m,porosity,ntg,sw,source
G4-W4-2,22000,6000,1730,1880,0.15,1.0,,approx. read from logs_x22.0km_y6.0km.png
```

| Well | x, y (km) | Reservoir (m) | Image |
|---|---|---|---|
| G4-W4-2 | 22, 6 | 1730–1880 | `logs_x22.0km_y6.0km.png` |
| G4-W4-6 | 22, 14 | 1950–2110 | `logs_x22.0km_y14.0km.png` |
| G4-W4-4 | 4, 22 | 828–940 | `logs_x4.0km_y22.0km.png` (top = first sandstone core plug, 828 m) |
| G4-W3-3 | 5.5, 22 | 840–940 | `log 5.5.22.png` (well name from the South-line section) |
| G4-W3-4 | 34, 6 | 1080–1220 | `log 34.6.png` |
| PRS-01 | 38, 6 | 1260–1410 | `PRS-01_updated.png` (gas interpreted at 1260–1275 m) |

Well names follow the tender map. All numbers in this file are **rough
readings from the log images**: please check them and correct them where needed.

* `top_m`, `base_m`: reservoir sandstone = the low gamma-ray interval directly below the halite (GR ≈ 0, very high
  resistivity, Vp ≈ 4500 m/s) and above the organic-rich shale (GR ≈ 150).
* `porosity`: average of the porosity log over that interval. `ntg`: net-to-gross (1.0 = all sand).
* `sw`: optional (empty = `SW_GAS` is used).

**Depth conversion (well tie).** At each well the notebook compares `base_m` with the seismic TWT of the tracked
horizon at the well: `V_avg = 2 · base_m / TWT`. These velocities (≈ 2690 m/s in the basin, ≈ 2870 m/s in the west,
≈ 3550 m/s at the dome, where the salt is thick) are mapped with inverse-distance weighting (IDW), and
`depth = V_avg · TWT / 2`. So the depth map passes exactly through the log depths at the wells.

The **top** of the reservoir is a weak reflector (halite → thin shale → sand), so top = base − thickness, with
the thickness (`base_m − top_m`) from the wells, mapped with IDW.

### Core (`data/G4_core_analysis (1).csv`)

Only rows with `sample_type == "core"` are used (the standards, blanks and field duplicates have no data). `kh_mD`
values like `<0.001` are read as 0.001. Where at least `CORE_MIN_SAMPLES` plugs lie inside a well's reservoir
interval and `USE_CORE = True`, the core porosity and NTG replace the log values. A plug is net if
`porosity > PHI_CUTOFF` and `clay_wt/100 < VSH_CUTOFF`.

* G4-W4-4 (790–839 m): halite (790–808 m), calcareous organic shale (808–828 m), reservoir sandstone from 828 m (φ ≈ 0.15,
  kh ≈ 270 mD). The 12 sandstone plugs (828–840 m) fall inside the reservoir interval.
* G4-W4-2 (2250–2299 m): shale (≈ 50 % clay, φ ≈ 0.06), **below** the reservoir (1730–1880 m), so not used
  for the reservoir. It does describe the organic-rich shale under the reservoir.

## Where the log images are needed (please add them to `data/logs/`)

The well logs only exist as images, so their numbers have to be read by eye and typed into
`data/well_tops.csv`. They are used in these parts of the code:

| Log | Used for | Where in the notebook |
|---|---|---|
| gamma ray (+ resistivity, Vp) | **top and base of the reservoir** (`top_m`, `base_m`) | §2 well tie (base depth → velocity), §3 thickness → top surface |
| porosity | reservoir **porosity** per well | §4 properties → pore volume, GIIP, CO₂ mass, C_V |
| gamma ray | **net-to-gross**: `vshale = (GR − GR_sand)/(GR_shale − GR_sand)`, net if `vshale < VSH_CUTOFF` | §4 (`ntg` column) |
| resistivity | **water saturation** for gas, Archie: `Sw = (a·Rw / (φ^m · Rt))^(1/n)` | §6 gas volume (`sw` column; now `SW_GAS` is used) |
| p-wave velocity | check of the depth conversion. The velocities from the well tie should agree with the average of the Vp log down to the reservoir | §2 (now only `base_m` is used) |
| density | not used now (could replace `RHO_ROCK`, or be used for a density porosity) | |

If you digitize a log (e.g. with WebPlotDigitizer), the average porosity, NTG and Sw over `top_m`–`base_m` can
go straight into `well_tops.csv`.

## What the script does (step by step)

1. **Seismic and tracking:** load the sections, follow the base-reservoir trough from the seeds, check the line
   crossings, plot the QC figure `output/sections_picks.png`.
2. **Well tie:** TWT of the horizon at each well → `V_avg` per well → velocity map (IDW).
3. **Surfaces:** the TWT picks of the chosen block are interpolated linearly onto the grid of the tender map
   (0-43 km east, 0-26.8 km south, origin in the NW corner) with cells of `CELL` m
   (empty outside the picked area), converted to depth, and top = base − thickness.
4. **Properties:** porosity and NTG per well (logs or core), mapped with IDW. Temperature =
   `T_SURFACE + GRADIENT · depth`; pressure is hydrostatic, `1 bar + RHO_P · g · depth`.
   `GRADIENT` and `RHO_P` are fitted to the week-5 well tests (see `well tests.ipynb`).
5. **Contact / spill point:** with `CONTACT = "spill"`, the structure is "filled" from the crest downward until
   it leaks over the edge of the mapped area. You can also give a depth (e.g. a gas–water contact from the
   resistivity log).
6. **Volumes:**
   * GRV (gross rock volume) = Σ cell area × thickness; pore volume = GRV × NTG × φ
   * gas: `GIIP = PV_trap · (1 − Sw) / Bg`, with `Bg = (p_sc/p) · (T/T_sc) · Z`
   * CO₂ trap: `M = PV_trap · (1 − Sw_irr) · E · ρ_CO2`
   * CO₂ closed compartment: `M = c_t · PV · Δp_max · ρ_CO2` (Ex. 5). The smaller of the two is the
     capacity, unless the reservoir is connected to a large aquifer.
   * geothermal: `C_V = φ ρ_w C_w + (1 − φ) ρ_r C_r` (Ex. 2), `HIP = Σ V · C_V · (T − T_inject)` (Ex. 3),
     recoverable = `RECOVERY · HIP`
7. **Maps** (`output/maps.png`): top depth, thickness and net porosity, with the wells, the picks and the trap outline.
8. **3D model** (`output/model_3d.html`): top surface (coloured by `COLOR_BY`), base (grey), contact plane (red),
   picks (black), wells with the reservoir interval and the core plugs coloured by porosity.

## Settings you will probably change

| Setting | Meaning | Where to get it |
|---|---|---|
| `MODE` | `"gas"`, `"co2"` or `"geothermal"` | your project choice |
| `MODEL_BLOCK` | `"basin"` or `"west"` | which prospect you model |
| `SEEDS`, `TRACK_*` | horizon tracking | the seismic sections; check `sections_picks.png` |
| `data/well_tops.csv` | tops, porosity, NTG, Sw | the log images |
| `USE_CORE`, `VSH_CUTOFF`, `PHI_CUTOFF` | core data and net cut-offs | core data / your choice, explain it |
| `GRADIENT`, `T_SURFACE` | temperature gradient | fitted to the well-test temperatures |
| `RHO_P` | density that sets the hydrostatic pressure | fitted to the well-test pressures |
| `RHO_W` | brine density, for the heat content | formation-water analyses |
| `CONTACT` | `"spill"` or a depth in m | resistivity log (Sw change) or spill point |
| `RHO_CO2` | CO₂ density at reservoir p and T | look up p and T (printed in gas mode) in the NIST webbook |
| `C_T`, `DP_MAX` | compressibility and allowed pressure rise | well test / production test (Ex. 4, 5), fracture pressure |
| `RECOVERY`, `T_INJECT`, `HEAT_DEMAND_PJ` | geothermal | Week-6 conditions (reinjection at 30 °C) |
| `X_RANGE`, `Y_RANGE` | map area covered by the grid (m east, m south) | the Prisco tender map |
| `CELL` | grid cell size | 100–250 m; smaller is slower |

## Limitations (mention these in your report)

* **Only three 2D lines.** Between the lines the surface is a linear interpolation, so the shape of a structure
  away from the lines (e.g. the closure of the dome to the north and south) is not known. The trap outline
  follows the triangles between the lines. The maps only cover the area between the lines.
* **One reservoir zone** between a top and a base. There are no layers inside it, no faults inside a block and
  no permeability model. The faults are only used to split the blocks.
* Top = base − thickness from the wells (the top reflector is too weak to track).
* Porosity, NTG, thickness and velocity between the wells come from IDW: with 2–3 wells per block this is a rough guess.
* The well tops and porosities are read by eye from images.
* The volumes are **in place**. Recovery factors (gas), storage efficiency (CO₂) and recovery (heat) are simple
  factors you choose.
* A spill point at the edge of the mapped area may just mean the seismic lines stop there, not that the
  structure really leaks.

## Ideas to extend it yourself

* Track the top of the halite or the top of the reservoir as a second horizon (a peak: `POLARITY = +1`).
* Calculate `sw` from the resistivity log with Archie, and set `CONTACT` to the gas–water contact.
* Run the model for a low, mid and high case (e.g. porosity, thickness or `CONTACT`) and report the range.
