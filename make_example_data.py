"""
Make a small FAKE data set in the folder example_data/, so that "reservoir modelling.ipynb"
can run before you have your own seismic picks and logs.

The files show the format your own files must have (same column names).
The numbers are invented: a dome-shaped sandstone at about 1800-2000 m depth.

Usage:  python make_example_data.py
"""
import os
import numpy as np
import pandas as pd

rng = np.random.default_rng(1)
os.makedirs("example_data", exist_ok=True)
V_AVG = 2400.0      # m/s, the velocity used to make the TWT picks


def top_depth(x, y):
    """Top reservoir: a dome (crest 1800 m at x=4000, y=3000) on a gentle eastward dip."""
    r2 = (x - 4000) ** 2 + (y - 3000) ** 2
    return 1950 + 0.02 * (x - 4000) - 150 * np.exp(-r2 / (2 * 1500**2))


def base_depth(x, y):
    """Base reservoir: about 80 m below the top."""
    return top_depth(x, y) + 80 + 10 * np.sin(x / 1500)


# ---- 1. seismic lines: start and end point of every section ----
lines = pd.DataFrame({
    "line":    ["L1", "L2", "L3", "L4"],
    "x_start": [0,    0,    4000, 1000],
    "y_start": [2000, 4000, 0,    500],
    "x_end":   [8000, 8000, 4000, 7500],
    "y_end":   [2000, 4000, 6000, 5500],
})
lines.to_csv("example_data/seismic_lines.csv", index=False)

# ---- 2. horizon picks read from the sections: distance along the line + TWT ----
rows = []
for _, ln in lines.iterrows():
    length = np.hypot(ln.x_end - ln.x_start, ln.y_end - ln.y_start)
    for d in np.arange(0, length + 1, 250):
        x = ln.x_start + d / length * (ln.x_end - ln.x_start)
        y = ln.y_start + d / length * (ln.y_end - ln.y_start)
        for name, z in [("top_reservoir", top_depth(x, y)), ("base_reservoir", base_depth(x, y))]:
            twt = 2 * z / V_AVG * 1000 + rng.normal(0, 3)       # ms, with picking noise
            rows.append({"line": ln.line, "horizon": name, "distance_m": round(d), "twt_ms": round(twt, 1)})
pd.DataFrame(rows).to_csv("example_data/section_picks.csv", index=False)

# ---- 3. wells: name, position and (optional) top reservoir depth picked on the logs ----
wells = pd.DataFrame({"well": ["W1", "W2", "W3"], "x": [4000, 5500, 2500], "y": [3000, 3500, 2000]})
wells["top_m"] = top_depth(wells.x, wells.y).round(1)
wells.to_csv("example_data/wells.csv", index=False)

# ---- 4. logs: one row per depth sample ----
rows = []
for _, w in wells.iterrows():
    top, base = top_depth(w.x, w.y), base_depth(w.x, w.y)
    for z in np.arange(top - 40, base + 40, 0.5):
        if top <= z <= base:                     # sandstone with a few shale streaks
            shale = rng.random() < 0.15
            vsh = rng.uniform(0.5, 0.9) if shale else rng.uniform(0.05, 0.25)
            phi = rng.normal(0.08, 0.02) if shale else rng.normal(0.22 - 0.02 * (w.well == "W3"), 0.03)
            sw = 1.0 if shale else (0.3 if z < 1880 else 1.0)    # "gas" above 1880 m
        else:                                    # shale above and below
            vsh, phi, sw = rng.uniform(0.6, 0.95), rng.normal(0.06, 0.02), 1.0
        rows.append({"well": w.well, "depth_m": round(z, 1), "porosity": round(max(phi, 0.01), 3),
                     "vshale": round(vsh, 2), "sw": sw})
pd.DataFrame(rows).to_csv("example_data/logs.csv", index=False)

print("Example data written to example_data/")
