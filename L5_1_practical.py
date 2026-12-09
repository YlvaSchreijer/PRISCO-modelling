import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="AESM2040 L5.1 practical")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # AESM2040 · Lecture 5.1 in-class practical
    ## Geo-energy exploration and appraisal: heat in place and well tests

    This notebook replaces the Jupyter notebook `Week6solver_new_AESM2040_class.ipynb`.
    It follows the second part of lecture 5.1:

    1. **Exercise 1 · Conduction** – heat flux from a temperature log
    2. **Exercise 2 · Volumetric heat capacity** – how much heat a m³ of reservoir holds, and how much of it sits in the rock
    3. **Exercise 3 · Heat in place** – the heat a block between two wells can release
    4. **Exercise 4 · Well test** – permeability, productivity index, skin and boundaries from a real-looking draw-down / build-up record
    5. **Exercise 5 · Production test** – connected pore volume of a compartment

    The numbering is the same as on the slides of lecture 5.1.

    How fast this heat can be produced – well pressures, pumping power, the solute (lithium) and thermal fronts and
    the lifetime of a doublet – follows in the lecture 6.1 notebook (`L6_1_practical.py`).

    All **Your turn** formulas are filled in, and the discussion questions have an **Answer**. The inputs are
    taken from your own reservoir (the Prisco reservoir sandstone, files in `data/`): choose a well in the
    *Your reservoir* section. The slide values are given in the text for comparison. Change the inputs with the
    controls; every result updates automatically. Units are SI unless stated otherwise.
    Run it with `marimo edit L5_1_practical.py` (or `marimo run`) from this folder.
    """)


@app.cell
def _():
    import marimo as mo
    import numpy as np
    import matplotlib.pyplot as plt

    # unit conversions used throughout
    DAY = 86400.0            # s
    YEAR = 365.0 * DAY       # s
    MD = 9.869233e-16        # m2 per milliDarcy
    PJ = 1e15                # J
    BAR = 1e5                # Pa
    return MD, mo, np, plt


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Your reservoir: Prisco reservoir sandstone

    The exercises below use the data in `data/` (the same files as `reservoir modelling.ipynb`):

    * `data/well_tops.csv`: top and base of the reservoir sandstone and the log porosity per well (read from the log images)
    * `data/G4_core_analysis (1).csv`: core plugs (porosity, permeability, grain density). Where at least 3 plugs lie in
      the reservoir interval of the chosen well, the core porosity replaces the log porosity.

    Temperature and pressure at mid-reservoir: $T = T_{surface} + \text{gradient}\cdot z$ (Exercise 1) and hydrostatic
    $p = p_{atm} + \rho_{brine}\,g\,z$. There is no temperature log, so the gradient is an assumption: replace it when
    you have measured temperatures.
    """)


@app.cell
def _(mo):
    import pandas as pd

    _dir = mo.notebook_dir() or "."
    wells = pd.read_csv(f"{_dir}/data/well_tops.csv")
    core = pd.read_csv(f"{_dir}/data/G4_core_analysis (1).csv")
    core = core[core.sample_type == "core"].copy()            # drop QA/QC standards, blanks and duplicates
    core["kh_mD"] = pd.to_numeric(core.kh_mD.astype(str).str.replace("<", ""), errors="coerce")

    well_pick = mo.ui.dropdown(options=list(wells.well), value="G4-W4-2", label="well (location in your reservoir)")
    res_in = mo.ui.dictionary({
        "T_surf": mo.ui.number(start=0, stop=30, step=0.5, value=10.0, label="surface temperature (°C)"),
        "grad": mo.ui.number(start=10, stop=60, step=0.5, value=30.0, label="geothermal gradient in Prisco (°C/km)"),
        "rho_brine": mo.ui.number(start=1000, stop=1200, step=5, value=1050, label="brine density (kg/m³)"),
    })
    mo.vstack([well_pick, res_in])
    return core, res_in, well_pick, wells


@app.cell
def _(core, mo, np, res_in, well_pick, wells):
    _w = wells.set_index("well").loc[well_pick.value]
    _r = res_in.value
    _c = core[np.isclose(core.x_km * 1000, _w.x) & np.isclose(core.y_km * 1000, _w.y)]
    _c_res = _c[(_c.from_m >= _w.top_m) & (_c.from_m < _w.base_m)]
    _sand = core[(core.quartz_wt > 50) & (core.clay_wt < 20)]     # sandstone plugs of the reservoir (all wells)
    _use_core = len(_c_res) >= 3

    res = {"well": well_pick.value, "top": _w.top_m, "base": _w.base_m, "h": _w.base_m - _w.top_m}
    res["z_mid"] = (_w.top_m + _w.base_m) / 2
    res["phi"] = _c_res.porosity.mean() if _use_core else _w.porosity
    res["phi_source"] = f"core ({len(_c_res)} plugs)" if _use_core else "log (well_tops.csv)"
    res["rho_grain"] = _sand.grain_density_gcc.mean() * 1000                    # kg/m3
    res["k_core_mD"] = _sand.kh_mD.median()                                     # horizontal, sandstone plugs
    res["T"] = _r["T_surf"] + _r["grad"] * res["z_mid"] / 1000                  # °C
    res["p"] = 1e5 + _r["rho_brine"] * 9.81 * res["z_mid"]                      # Pa
    res["rho_w"] = _r["rho_brine"]
    res = {_k: float(_v) if isinstance(_v, (int, float, np.number)) else _v for _k, _v in res.items()}  # plain floats for the UI

    mo.md(f"""
    | {res['well']} | value |
    |---|---|
    | reservoir sandstone | {res['top']:.0f}–{res['base']:.0f} m, **h = {res['h']:.0f} m** |
    | porosity | **φ = {res['phi']:.3f}** from the {res['phi_source']} |
    | grain density (sandstone core plugs, n = {len(_sand)}) | ρ_r = {res['rho_grain']:.0f} kg/m³ |
    | core permeability (median kh of sandstone plugs) | {res['k_core_mD']:.0f} mD |
    | mid-reservoir depth, temperature, pressure | {res['z_mid']:.0f} m, **T = {res['T']:.0f} °C**, **p = {res['p']/1e5:.0f} bar** |
    """)
    return (res,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Exercise 1 · Conduction: heat flux from a temperature log

    In steady state the vertical heat flux $q$ is the same in every formation:

    $$q = -k\,\frac{\partial T}{\partial z} \qquad\Rightarrow\qquad k_2 = k_1\,\frac{(\partial T/\partial z)_1}{(\partial T/\partial z)_2}$$

    Read the two gradients from the temperature–depth plot on the slide and enter them below.
    """)


@app.cell
def _(mo):
    k_sample = mo.ui.number(start=0.5, stop=6.0, step=0.05, value=3.75, label="k of the sampled formation at 3250 m (W/m/K)")
    grad_1 = mo.ui.number(start=1.0, stop=100.0, step=0.5, value=20.0, label="gradient at 3250 m (°C/km)")
    grad_2 = mo.ui.number(start=1.0, stop=100.0, step=0.5, value=40.0, label="gradient at 2750 m (°C/km)")
    mo.vstack([k_sample, grad_1, grad_2])
    return grad_1, grad_2, k_sample


@app.cell
def _(grad_1, grad_2, k_sample, mo):
    # Your turn: heat flux (W/m2) and conductivity of the formation at 2750 m
    heat_flux = -(k_sample.value)*(grad_1.value/1000) # TODO
    k_2750 = k_sample.value*((grad_1.value)/(grad_2.value)) # TODO

    mo.md(f"Heat flux **q = {heat_flux*1000:.1f} mW/m²** (minus sign: heat flows upward, z is positive downward); "
          f"conductivity at 2750 m **k = {k_2750:.2f} W/(m·K)**. A continental average is about 60–75 mW/m².")
    return (heat_flux,)


@app.cell
def _(heat_flux, k_sample, mo, res, res_in):
    # Prisco: the gradient you use for your reservoir, and the heat flux it implies for the same conductivity
    _q_prisco = -k_sample.value * res_in.value["grad"] / 1000
    mo.md(f"**Your reservoir:** with a gradient of {res_in.value['grad']} °C/km the reservoir at {res['z_mid']:.0f} m "
          f"is at **{res['T']:.0f} °C**. For k = {k_sample.value} W/(m·K) that gradient means q = {_q_prisco*1000:.0f} mW/m² "
          f"(slide example: {heat_flux*1000:.0f} mW/m²). Check that this heat flux is realistic.")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Exercise 2 · Volumetric heat capacity

    The heat stored per m³ of reservoir and per °C is the **volumetric heat capacity**

    $$C_V = \phi\,C_w\rho_w + (1-\phi)\,\rho_r C_r$$

    * Water: $C_w = (\partial H/\partial T)_p \approx \dfrac{H_w(T_2) - H_w(T_1)}{T_2 - T_1}$ from the steam table
    * Sandstone: $C_r = 0.715 + 0.001707\,T + 1.908\cdot10^{-6}\,T^2$ (kJ/(kg °C), T in °C)

    **Exercise data (slide):** p = 100 bar, T₁ = 75 °C, T₂ = 25 °C, ρ_r = 2500 kg/m³, ρ_w = 975 kg/m³, φ = 0.2.

    **Your reservoir:** the inputs below are filled in for the chosen well: φ and ρ_r from the core/logs,
    p and T₁ at mid-reservoir, T₂ = 30 °C (reinjection). The enthalpies are estimated with
    $H \approx 4.18\,T + 0.1\,p_{bar}$ kJ/kg (liquid water: $c_p \approx 4.18$ plus $v\,\Delta p$). This is within
    about 1 % of the steam table below 150 °C; check them in the steam table at your p and T.
    Find $C_V$ and how much the rock and the water contribute.
    """)


@app.cell
def _(mo, res):
    _T1, _T2, _pb = round(res["T"]), 30, res["p"] / 1e5
    _H = lambda T: 4.18 * T + 0.1 * _pb                         # kJ/kg, compressed liquid water (approximation)
    hc = mo.ui.dictionary({
        "phi": mo.ui.number(start=0.01, stop=0.4, step=0.005, value=round(res["phi"], 3), label="porosity φ"),
        "rho_r": mo.ui.number(start=2000, stop=3000, step=10, value=round(res["rho_grain"], -1), label="rock (grain) density ρr (kg/m³)"),
        "rho_w": mo.ui.number(start=900, stop=1200, step=5, value=res["rho_w"], label="water density ρw (kg/m³)"),
        "H1": mo.ui.number(start=0, stop=1000, step=0.5, value=round(_H(_T2), 1),
                           label=f"water enthalpy at T2 = {_T2} °C, {_pb:.0f} bar (kJ/kg)"),
        "H2": mo.ui.number(start=0, stop=1000, step=0.5, value=round(_H(_T1), 1),
                           label=f"water enthalpy at T1 = {_T1} °C, {_pb:.0f} bar (kJ/kg)"),
        "T1": mo.ui.number(start=0, stop=300, value=_T1, label="T1: reservoir temperature (°C)"),
        "T2": mo.ui.number(start=0, stop=300, value=_T2, label="T2: reinjection temperature (°C)"),
    })
    hc
    return (hc,)


@app.cell
def _(hc, mo, plt):
    _h = hc.value
    _Tm = (_h["T1"] + _h["T2"]) / 2          # mean temperature of the cooling range, for C_r
    # heat capacities (kJ/(kg °C)) and volumetric heat capacity (kJ/(m3 °C))
    C_w = (_h["H2"] - _h["H1"]) / (_h["T1"] - _h["T2"])             # (dH/dT)_p from two enthalpies
    C_r = 0.715 + 0.001707 * _Tm + 1.908e-6 * _Tm**2                 # sandstone
    Cv_water = _h["phi"] * C_w * _h["rho_w"]                         # φ C_w ρ_w
    Cv_rock = (1 - _h["phi"]) * _h["rho_r"] * C_r                    # (1-φ) ρ_r C_r
    C_V = Cv_water + Cv_rock

    _fig, _ax = plt.subplots(figsize=(6, 1.8))
    _ax.barh(["C_V"], [Cv_rock], color="#a0522d", label="rock")
    _ax.barh(["C_V"], [Cv_water], left=[Cv_rock], color="#2980b9", label="water")
    _ax.set_xlabel("kJ/(m³ °C)"); _ax.legend(loc="lower right", fontsize=8); plt.tight_layout()
    mo.vstack([mo.md(f"C_w ≈ **{C_w:.2f} kJ/(kg °C)**, C_r ≈ **{C_r:.4f} kJ/(kg °C)** → "
                     f"**C_V = {C_V:,.0f} kJ/(m³ °C)**: rock {Cv_rock/C_V*100:.0f}%, water {Cv_water/C_V*100:.0f}%."), _fig])
    return C_V, Cv_rock


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Exercise 3 · Heat in place

    The **heat in place** that can be released by cooling a block of volume $V$ from $T_0$ to $T_{end}$ is
    $HIP = V\,C_V\,(T_0 - T_{end})$, with $C_V$ from Exercise 2.

    **Exercise data (slide):** block between two wells 800 m long, 400 m wide, 80 m thick; $T_0$ = 75 °C;
    $T_{end}$ = 30 °C, because doublets in Prisco reinject at 30 °C (Week-6 condition). How many years of a
    0.1 PJ/yr heat demand is that?

    **Your reservoir:** the same 800 × 400 m doublet block, with the thickness and temperature of your reservoir at
    the chosen well. (`reservoir modelling.ipynb` with `MODE = "geothermal"` does this for the whole mapped reservoir.)
    """)


@app.cell
def _(hc, mo, res):
    hip_in = mo.ui.dictionary({
        "T0": mo.ui.number(start=0, stop=300, value=hc.value["T1"], label="T_0: reservoir temperature (°C)"),
        "T_end": mo.ui.number(start=0, stop=100, value=hc.value["T2"], label="T_end: reinjection temperature (°C)"),
        "L": mo.ui.number(start=100, stop=5000, step=50, value=800, label="block length (m)"),
        "W": mo.ui.number(start=100, stop=5000, step=50, value=400, label="block width (m)"),
        "h": mo.ui.number(start=5, stop=500, step=5, value=res["h"], label="block thickness = reservoir thickness (m)"),
        "P_PJ": mo.ui.number(start=0.01, stop=5, step=0.01, value=0.1, label="heat demand (PJ/yr)"),
    })
    hip_in
    return (hip_in,)


@app.cell
def _(C_V, Cv_rock, hip_in, mo):
    _h = hip_in.value
    # heat in place (J) and the number of years it covers the demand
    HIP = _h["L"] * _h["W"] * _h["h"] * C_V * 1e3 * (_h["T0"] - _h["T_end"])   # C_V in kJ/(m3 °C) -> J
    hip_years = HIP / (_h["P_PJ"] * 1e15)
    mo.md(f"Cooling the {_h['L']:.0f} × {_h['W']:.0f} × {_h['h']:.0f} m block from {_h['T0']} to {_h['T_end']} °C releases "
          f"**HIP = {HIP/1e15:.2f} PJ**, i.e. **{hip_years:.0f} years** of a {_h['P_PJ']} PJ/yr demand – if all of it could "
          f"be recovered. {Cv_rock/C_V*100:.0f}% of it sits in the rock.")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Your turn (discussion).** Most of the heat sits in the rock, but we can only produce the water. What does that
    mean for how fast the reservoir cools when we inject cold water? (Lecture 6.1 derives the velocity of the
    thermal front from exactly this ratio.)
    """)


@app.cell
def _(C_V, Cv_rock, mo):
    _ratio = (C_V - Cv_rock) / C_V
    mo.md(f"""
    **Answer.** The injected cold water must cool the rock before it can move on, so the cold (thermal) front
    lags far behind the injected water front. Its velocity is roughly the water velocity × φρ_wC_w / C_V
    = **{_ratio:.2f}** for your reservoir: the cold front travels only about {_ratio*100:.0f} % as fast as the
    water. This keeps the production temperature high for a long time (late thermal breakthrough). On the other
    hand, the heat stored in the rock comes out only slowly, by heat transfer to the flowing water.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Exercise 4 · Well test: draw-down and build-up

    A well produced **q = 600 m³/day** of water for $t_p$ seconds and was then shut in. Measured data are
    loaded at the bottom of this notebook (`pressure.txt`, `time.txt`).

    | Parameter | Value |
    |---|---|
    | formation volume factor B | 1.0 |
    | viscosity μ | 1 cP |
    | total compressibility $c_t$ | 1·10⁻¹⁰ 1/Pa |
    | thickness h | **your reservoir** (slide: 75 m) |
    | well radius $r_w$ | 0.1 m |
    | porosity φ (from logs) | **your reservoir** (slide: 0.20) |

    The pressure record is the course example, not a test in your well. Here it is interpreted with the thickness
    and porosity of your reservoir at the chosen well, and the result is compared with the core permeability.
    Replace the data at the bottom of this notebook if your group buys a well test.

    Line-source solution in the middle-time region (infinite-acting radial flow):

    $$p_w = p_i - m\left[\ln t + \ln\frac{k}{\phi\mu c_t r_w^2} + 0.809 + 2s\right],\qquad m = \frac{q\mu B}{4\pi k h}$$
    """)


@app.cell
def _(mo, pressure, res, time):
    wt_q = 600.0 / 86400.0
    wt_mu, wt_B, wt_ct, wt_rw = 1e-3, 1.0, 1e-10, 0.1
    wt_h, wt_phi = res["h"], res["phi"]          # your reservoir (slide: 75 m and 0.20)

    # step 1: the shut-in is where the pressure starts to rise
    i_shut = int((pressure[1:] > pressure[:-1]).argmax())
    t_p = time[i_shut]
    t_dd, p_dd = time[: i_shut + 1], pressure[: i_shut + 1]
    t_bu, p_bu = time[i_shut + 1 :] - t_p, pressure[i_shut + 1 :]

    mtr = mo.ui.range_slider(start=0.0, stop=6.0, step=0.1, value=[2.8, 4.0],
                             label="middle-time region, log10(t / s)", full_width=True)
    mo.vstack([mo.md(f"Shut-in after **t_p = {t_p/86400:.1f} days**; flowing pressure at shut-in "
                     f"{p_dd[-1]/1e5:.1f} bar; initial pressure {pressure[0]/1e5:.1f} bar. "
                     "Move the slider to select the straight semilog line (radial flow)."), mtr])
    return mtr, p_bu, p_dd, t_bu, t_dd, t_p, wt_B, wt_ct, wt_h, wt_mu, wt_phi, wt_q, wt_rw


@app.cell
def _(MD, mo, mtr, np, p_dd, plt, pressure, res, t_dd, wt_B, wt_ct, wt_h, wt_mu, wt_phi, wt_q, wt_rw):
    _sel = (t_dd > 10 ** mtr.value[0]) & (t_dd < 10 ** mtr.value[1])
    _lnt = np.log(t_dd[_sel])
    # least-squares slope and intercept of p versus ln(t), then k and skin
    slope, intercept = np.polyfit(_lnt, p_dd[_sel], 1)                 # p_w = intercept + slope * ln t
    _m = -slope                                                         # m = q mu B / (4 pi k h)
    k_wt = wt_q * wt_mu * wt_B / (4 * np.pi * _m * wt_h)                # m2
    # intercept = p_i - m [ln(k / (phi mu c_t r_w^2)) + 0.809 + 2s]  ->  solve for s
    skin = 0.5 * ((pressure[0] - intercept) / _m - np.log(k_wt / (wt_phi * wt_mu * wt_ct * wt_rw**2)) - 0.809)
    J = wt_q / (pressure[0] - p_dd[-1])   # productivity index at the end of the draw-down

    _fig, _ax = plt.subplots(figsize=(9, 3.8))
    _ax.semilogx(t_dd, p_dd / 1e5, "k.", ms=4, label="draw-down data")
    _ax.semilogx(t_dd[_sel], p_dd[_sel] / 1e5, "o", mfc="none", color="#2980b9", label="selected MTR")
    _tt = np.logspace(0, 6, 50)
    _ax.semilogx(_tt, (intercept + slope * np.log(_tt)) / 1e5, "r--", label="semilog fit")
    _ax.set_xlabel("time (s)"); _ax.set_ylabel("p_w (bar)"); _ax.legend(); _ax.set_title("Draw-down, semilog")
    plt.tight_layout()
    mo.vstack([mo.md(f"Slope m = {-slope/1e5:.3f} bar per ln-cycle → **k = {k_wt/MD:.1f} mD**, "
                     f"kh = {k_wt/MD*wt_h:,.0f} mD·m, skin **s = {skin:.2f}**, "
                     f"productivity index J = {J*86400*1e5:.1f} m³/day/bar."), _fig,
               mo.md(f"**Your reservoir:** with h = {wt_h:.0f} m and φ = {wt_phi:.3f} ({res['well']}) the test gives "
                     f"k = {k_wt/MD:.0f} mD; the sandstone core plugs give a median kh of {res['k_core_mD']:.0f} mD. "
                     "Core plugs measure only a few cm of the best rock; a well test averages over hundreds of metres, "
                     "including shale layers and fractures, so the two need not agree. A positive skin means near-well damage.")])
    return (k_wt,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Diagnostic plot: pressure derivative

    The Bourdet derivative $\;dp/d\ln t\;$ is flat during radial flow (value $m$). Early-time humps are
    wellbore storage and skin; a late-time **rise** means less reservoir than an infinite one
    (a sealing fault doubles the derivative, a closed compartment makes it grow with slope 1);
    a late **drop** means pressure support (aquifer, gas cap, higher permeability).
    """)


@app.cell
def _(k_wt, mo, np, p_bu, p_dd, plt, t_bu, t_dd, t_p, wt_ct, wt_mu, wt_phi):
    def bourdet(t, dp, L=0.1):
        lt = np.log(t)
        der = np.full_like(dp, np.nan)
        for j in range(1, len(t) - 1):
            a = j - 1
            while a > 0 and lt[j] - lt[a] < L:
                a -= 1
            b = j + 1
            while b < len(t) - 1 and lt[b] - lt[j] < L:
                b += 1
            d1 = (dp[j] - dp[a]) / (lt[j] - lt[a]); d2 = (dp[b] - dp[j]) / (lt[b] - lt[j])
            w1 = lt[b] - lt[j]; w2 = lt[j] - lt[a]
            der[j] = (d1 * w1 + d2 * w2) / (w1 + w2)
        return der

    _dp_dd = p_dd[0] - p_dd
    _der_dd = bourdet(t_dd, _dp_dd)
    _dp_bu = p_bu - p_dd[-1]
    _te = t_bu * t_p / (t_p + t_bu)            # Agarwal equivalent time for the build-up
    _ok = _te > 0
    _der_bu = bourdet(_te[_ok], _dp_bu[_ok])

    _fig, _ax = plt.subplots(figsize=(9, 4))
    _ax.loglog(t_dd, _dp_dd / 1e5, "k.", ms=3, label="Δp draw-down")
    _ax.loglog(t_dd, _der_dd / 1e5, "r.", ms=4, label="derivative draw-down")
    _ax.loglog(_te[_ok], _dp_bu[_ok] / 1e5, ".", color="#7f8c8d", ms=3, label="Δp build-up (equiv. time)")
    _ax.loglog(_te[_ok], _der_bu / 1e5, ".", color="#e67e22", ms=4, label="derivative build-up")
    _ax.set_xlabel("time (s)"); _ax.set_ylabel("Δp, dΔp/dln t (bar)"); _ax.legend(fontsize=8)
    _ax.set_title("Log–log diagnostic plot")
    plt.tight_layout()

    _D = k_wt / (wt_phi * wt_mu * wt_ct)
    r_inv = np.sqrt(4 * _D * 1e4)     # radius of investigation when the derivative starts to rise (~1e4 s)
    # answer: plateau (radial flow) level, late level, and the time where the derivative has risen halfway
    _ok_dd = np.isfinite(_der_dd)
    _plateau = np.median(_der_dd[_ok_dd & (t_dd > 10**3.3) & (t_dd < 10**4)])
    _late = np.median(_der_dd[_ok_dd & (t_dd > 10**5.6)])
    _rise = _ok_dd & (t_dd > 1e4) & (_der_dd > 1.5 * _plateau)
    _t_x = t_dd[_rise][0] if _rise.any() else np.nan
    _L_fault = np.sqrt(_D * _t_x / 1.781)   # image well at 2L starts to act when 4 D t / (1.781 (2L)^2) = 1
    mo.vstack([_fig, mo.md(f"Hydraulic diffusivity D = {_D:.2f} m²/s. When the derivative leaves the plateau "
                           f"(≈10⁴ s) the pressure pulse has reached r ≈ {r_inv/1000:.1f} km. "
                           "**Your turn:** what kind of boundary do you see, and roughly how far away is it?"),
               mo.md(f"**Answer.** The derivative is flat at ≈ {_plateau/1e5:.2f} bar (radial flow), then rises and levels "
                     f"off at ≈ {_late/1e5:.2f} bar, i.e. **{_late/_plateau:.1f} × the plateau**. A doubling of the "
                     "derivative that flattens again is the signature of **one sealing fault** (half of the radial flow is "
                     "blocked). It is not a closed compartment, because then the derivative would keep rising with slope 1. "
                     f"The derivative has risen halfway at t ≈ {_t_x:.0f} s, so the fault is at L ≈ √(D t / 1.781) ≈ "
                     f"**{_L_fault:.0f} m** from the well (for the k, φ and h of your reservoir). "
                     "In Prisco, think of fault F1 or the faults at the salt dome.")])


@app.cell
def _(mo, np, p_bu, plt, pressure, t_bu, t_p):
    # Horner plot of the build-up: p_ws versus ln((t_p + Δt)/Δt); extrapolating to Horner time 1 gives p*
    _H = (t_p + t_bu) / t_bu
    _sel = (t_bu > 600) & (t_bu < 1e4)
    _m, _b = np.polyfit(np.log(_H[_sel]), p_bu[_sel], 1)
    _fig, _ax = plt.subplots(figsize=(9, 3.5))
    _ax.semilogx(_H, p_bu / 1e5, "k.", ms=4, label="build-up")
    _hh = np.logspace(0, 7, 50)
    _ax.semilogx(_hh, (_b + _m * np.log(_hh)) / 1e5, "r--", label=f"fit, p* = {_b/1e5:.1f} bar")
    _ax.axhline(pressure[0] / 1e5, color="#2980b9", lw=1, label=f"initial p_i = {pressure[0]/1e5:.1f} bar")
    _ax.invert_xaxis(); _ax.set_xlabel("Horner time (t_p+Δt)/Δt"); _ax.set_ylabel("p_ws (bar)"); _ax.legend()
    plt.tight_layout()
    mo.vstack([_fig, mo.md(f"The build-up gives the same slope ({-_m/1e5:.3f} bar per ln-cycle) as the draw-down. "
                           f"p* is {(pressure[0]-_b)/1e5:.1f} bar **below** p_i: the test has depleted a limited volume "
                           "or felt a boundary. A production test (Exercise 5) quantifies the connected volume.")])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Exercise 5 · Production test: how big is the compartment?

    In a closed compartment the pressure eventually declines linearly in time (pseudo-steady state):

    $$\frac{dp}{dt} = -\frac{q B}{c_t V_p}\qquad\Rightarrow\qquad V_p = \frac{q B}{c_t\,|dp/dt|}$$

    Below is a **synthetic** 30-day production test (not Prisco data). Fit the late straight line on a
    linear time axis and compute the connected pore volume, then the volume of gas or heat it represents.
    """)


@app.cell
def _(mo, np, plt):
    _rng = np.random.default_rng(7)
    pt_t = np.linspace(0.05, 30, 300) * 86400            # s
    pt_q, pt_ct, pt_Vp_true, pt_pi = 2000 / 86400, 5e-10, 4.0e7, 250e5
    _mu, _k, _h, _re, _rw, _phi = 1e-3, 300 * 9.87e-16, 40, 1500, 0.1, 0.2
    _dd = lambda t: pt_q * _mu / (4 * np.pi * _k * _h) * np.log(4 * _k * t / (_phi * _mu * pt_ct * _rw**2 * 1.781))
    _ts = 0.1 * np.pi * _re**2 * _phi * _mu * pt_ct / _k      # start of pseudo-steady state (t_DA ≈ 0.1)
    _drawdown = np.where(pt_t < _ts, _dd(pt_t), _dd(_ts) + pt_q * (pt_t - _ts) / (pt_ct * pt_Vp_true))
    pt_p = pt_pi - _drawdown + _rng.normal(0, 3000, pt_t.size)

    pss_from = mo.ui.slider(1, 25, step=1, value=10, label="start of the straight line (day)")
    _fig, _ax = plt.subplots(figsize=(8, 3))
    _ax.plot(pt_t / 86400, pt_p / 1e5, "k.", ms=3)
    _ax.set_xlabel("time (day)"); _ax.set_ylabel("p_w (bar)"); _ax.set_title("30-day production test, q = 2000 m³/day")
    plt.tight_layout()
    mo.vstack([_fig, pss_from])
    return pss_from, pt_ct, pt_p, pt_q, pt_t


@app.cell
def _(mo, np, pss_from, pt_ct, pt_p, pt_q, pt_t):
    _sel = pt_t > pss_from.value * 86400
    _dpdt = np.polyfit(pt_t[_sel], pt_p[_sel], 1)[0]
    # connected pore volume from the pseudo-steady-state slope (B = 1 for water)
    Vp_conn = pt_q * 1.0 / (pt_ct * abs(_dpdt))   # m3
    _area = Vp_conn / (40 * 0.2)                    # m2, for a 40 m thick layer with phi = 0.2
    mo.md(f"dp/dt = {_dpdt*86400/1e5:.3f} bar/day → **connected pore volume ≈ {Vp_conn/1e6:.0f} million m³**. "
          "For a 40 m thick layer with φ = 0.2, how large an area is that? Is the test long enough for a "
          "big gas field? (Hint: the radius of investigation grows with √t.)\n\n"
          f"**Answer:** A = V_p / (h φ) = {_area/1e6:.1f} km², i.e. a circle with a radius of "
          f"{np.sqrt(_area/np.pi):.0f} m. A 30-day test only 'sees' a radius of investigation r ≈ √(4Dt), which grows "
          "with √t: to prove a compartment 10× larger in area you need a test about 10× longer. For a big gas field a "
          "30-day test sees only part of the field; it gives a minimum connected volume, not the total.")
    return (Vp_conn,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Your reservoir: what would a production test show?

    The pore volume of your reservoir comes from `reservoir modelling.ipynb` (printed under *Volumes*; the default
    is the trap of the `"basin"` block). With the same formula, a test at rate $q$ in a closed compartment of that size
    would show a pressure decline $|dp/dt| = qB/(c_t V_p)$. Pseudo-steady state (the straight line) starts at about
    $t \approx 0.1\,\pi r_e^2\,\phi\mu c_t/k$, with $r_e = \sqrt{V_p/(\pi h \phi)}$ the radius of a circular
    compartment.
    """)


@app.cell
def _(mo):
    pt_res = mo.ui.dictionary({
        "Vp_Mm3": mo.ui.number(start=1, stop=100000, step=1, value=248,
                               label="pore volume of your compartment (million m³), from reservoir modelling.ipynb"),
        "q": mo.ui.number(start=100, stop=10000, step=100, value=2000, label="test rate q (m³/day)"),
        "ct": mo.ui.number(start=1e-11, stop=1e-8, step=1e-11, value=5e-10, label="total compressibility c_t (1/Pa)"),
    })
    pt_res
    return (pt_res,)


@app.cell
def _(MD, Vp_conn, k_wt, mo, np, pt_res, res):
    _v = pt_res.value
    _Vp, _q, _ct = _v["Vp_Mm3"] * 1e6, _v["q"] / 86400, _v["ct"]
    _dpdt = _q / (_ct * _Vp)                                         # Pa/s
    _re = np.sqrt(_Vp / (np.pi * res["h"] * res["phi"]))             # m
    _k = k_wt                                                        # from the well test (Exercise 4)
    _t_pss = 0.1 * np.pi * _re**2 * res["phi"] * 1e-3 * _ct / _k     # s
    mo.md(f"""
    For V_p = {_v['Vp_Mm3']:,.0f} million m³ at q = {_v['q']:.0f} m³/day: **|dp/dt| = {_dpdt*86400/1e5:.3f} bar/day**
    ({_dpdt*30*86400/1e5:.1f} bar in 30 days). With h = {res['h']:.0f} m and φ = {res['phi']:.3f} this is a
    compartment with a radius of **{_re/1000:.1f} km**. With k = {_k/MD:.0f} mD (Exercise 4), pseudo-steady state starts after
    **{_t_pss/86400:.0f} days**{" – longer than a 30-day test, so the test would only give a minimum volume" if _t_pss > 30*86400 else ", so a 30-day test can measure this volume"}.
    The synthetic test above showed {Vp_conn/1e6:.0f} million m³, which is {Vp_conn/_Vp*100:.0f} % of your compartment.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ### Notes for gas wells
    * For gas, replace $p$ by the **pseudo-pressure** $m(p) = 2\int_{p_0}^{p} \frac{p'}{\mu Z}dp'$ (or $p^2$ at
      low pressure); $Z$ and $\mu$ come from the gas composition measured in the test (lecture 7.1, EOS).
    * Gas wells often show **rate-dependent skin** (turbulence near the well); test at two or more rates.

    ### What the Week-5 appraisal items give you
    | Item | Use it for |
    |---|---|
    | Well test (per 100 m) | k·h, skin, boundaries, flowing temperature, fluid composition |
    | 30-day production test | connected (compartment) volume, deliverability, temperature, fluid composition |
    | Re-entry of PRS-01 | a cheap first test in a known well |
    | Core hole with assays | copper grades (lecture 5.2) |
    """)


@app.cell(hide_code=True)
def _(np):
    # ---- measured well-test data (pressure in Pa, time in s), identical to pressure.txt and time.txt ----
    _P = """25981631.11 25979176.57 25976404.88 25973274.66 25969737.65 25965745.59 25961243.31 25956154.98 25950418.54 25943951.26 25936656.6 25928438.05 25919185.29 25908767.31 25897046.22 25883863.45 25869060.4 25852444.04 25833800.62 25812916.4 25789543.17 25763412.04 25734240.32 25701738.43 25665568.54 25625406.58 25580914.71 25531741.3 25477555.4 25418039.86 25352911.98 25281930.45 25204950.49 25121889.35 25032815.98 24937930.33 24837604.71 24732376.93 24623012.29 24510427.8 24395733.51 24280177.38 24165069.4 24051781.65 23941610.32 23835768.9 23735277.81 23640923.06 23553242.43 23472491.03 23398668.87 23331527.72 23270647.01 23215468.27 23165336.49 23119589.78 23077538.65 23038583.27 23002144.48 22967739.64 22934961.97 22903473.61 22873005.68 22843337.54 22814317.5 22785814.58 22757725.34 22729987.73 22702532.8 22675326.09 22648326.22 22621512.51 22594850.48 22568333.25 22541933.22 22515643.51 22489457.22 22463360.57 22437346.65 22411408.57 22385553.23 22359773.73 22334063.18 22308414.69 22282807.56 22257214.22 22231586.41 22205882.75 22180013.62 22153910.07 22127468.68 22100586.02 22073151.78 22045055.64 22016194.19 21986477.78 21955816.8 21924142.28 21891405.98 21857566.51 21822616.98 21786550.51 21749387.77 21711142.55 21671856.22 21631577.05 21590353.29 21548240.12 21505306.46 21461607.49 21417198.36 21372141.12 21326490.93 21280302.95 21233625.45 21186506.68 21138994.9 21091124.6 21042930.25 21099391.42 21114897.73 21134568.47 21146289.56 21174275.38 21190891.74 21209535.16 21230419.38 21253792.61 21279923.74 21309088.57 21341597.35 21377767.24 21417929.2 21462421.07 21511587.59 21565773.48 21625289.03 21690416.91 21761398.43 21838378.4 21921432.64 22010506.01 22105391.66 22205717.28 22310938.17 22420302.81 22532887.3 22647574.69 22763130.82 22878231.9 22991519.66 23101684.09 23207518.62 23308002.81 23402350.67 23490024.4 23570762.01 23644577.28 23711704.64 23772571.56 23827736.51 23877847.6 23923580.53 23965604.08 24004538.77 24040949.98 24075320.35 24108056.66 24139503.64 24169930.21 24199543.19 24228501.17 24256942.04 24284948.55 24312603.42 24339954.92 24367051.32 24393927.08 24420602.9 24447099.45 24473437.42 24499623.71 24525679 24551603.29 24577403.47 24603079.54 24628631.52 24654059.38 24679349.35 24704508.32 24729536.29 24754440.15 24779240.59 24803965.19 24828662.21 24853386.81 24878201.04 24903187.65 24928429.35 24954015.8 24980029.72 25006546.95 25033629.56 25061332.69 25089677.04 25118683.28 25148337.64 25178605.62 25209438.97 25240761.86 25272491.53 25304531.47 25336757.56 25369059.5 25401299.39 25433346.22 25465062.1 25496322.93 25526990.81 25556941.64 25586058.2 25614243.96 25641388.62 25667416.33 25692251.25 25715852"""
    _T = """0.396 0.4464 0.5076 0.5724 0.648 0.7344 0.8316 0.9396 1.0656 1.206 1.3644 1.5408 1.746 1.9728 2.2356 2.5272 2.862 3.2364 3.6648 4.1472 4.6908 5.31 6.0084 6.7968 7.6932 8.7048 9.8496 11.1456 12.6144 14.274 16.1532 18.2772 20.682 23.4036 26.4852 29.97 33.912 38.376 43.4268 49.14 55.6092 62.9244 71.2044 80.5752 91.1808 103.1796 116.7552 132.12 149.508 169.182 191.4444 216.6408 245.1492 277.4088 313.9164 355.2228 401.9688 454.8672 514.728 582.462 659.1132 745.848 843.9984 955.0656 1080.7488 1222.9704 1383.9084 1566.0216 1772.1036 2005.308 2269.1952 2567.8116 2905.7256 3288.1068 3720.8052 4210.4484 4764.5244 5391.5148 6101.0172 6903.8856 7812.4068 8840.484 10003.8528 11320.3152 12810.0204 14495.7636 16403.346 18561.9528 21004.6248 23768.7444 26896.608 30436.0848 34441.3404 38973.672 44102.448 49906.116 56473.56 63905.22 72314.892 81831.204 92599.848 104785.596 118574.928 134178.84 151836.228 171817.2 194427.612 220013.424 248966.244 281729.124 318803.436 360756.72 408230.64 461952 522743.04 591533.64 669376.8 757463.76 857142.72 857144.16 857144.52 857144.88 857145.24 857145.6 857145.96 857146.68 857147.04 857147.4 857148.12 857148.84 857149.56 857150.64 857151.72 857152.8 857153.88 857155.32 857157.12 857158.92 857161.08 857163.6 857166.12 857169.36 857172.96 857176.92 857181.24 857186.28 857192.04 857198.52 857205.72 857214 857223.36 857234.16 857246.04 857259.72 857274.84 857292.48 857311.92 857334.24 857359.44 857387.88 857420.28 857456.64 857498.04 857544.84 857597.76 857657.52 857725.2 857801.88 857888.64 857986.92 858097.8 858223.44 858366 858526.92 858708.72 858915 859148.28 859412.16 859710.6 860048.64 860430.96 860863.68 861353.28 861907.32 862534.44 863244 864046.8 864955.44 865983.24 867146.76 868463.28 869952.96 871638.48 873546.12 875704.68 878147.64 880911.72 884039.4 887578.92 891584.28 896116.68 901245.24 907049.16 913616.28 921048.12 929457.72 938973.96 949742.64 961928.28 975717.72 991321.56 1008979.2 1028959.92 1051570.44 1077156.36 1106109 1138871.88 1175946.48 1217899.44 1265373.36 1319094.72 1379885.76 1448676.36 1526519.52 1614606.84 1714285.8"""
    pressure = np.array([float(x) for x in _P.split()])
    time = np.array([float(x) for x in _T.split()])
    return pressure, time


if __name__ == "__main__":
    app.run()
