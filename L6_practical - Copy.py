import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="AESM2040 L6.1 practical")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # AESM2040 · Lecture 6.2 in-class practical
    ## Engineering concepts: injection, production and storage

    Exercises in the order of the lecture:

    1. **Darcy's law** – rate from pressure (linear) and bottom-hole pressure from rate (radial); pumping power of a well
    2. **Gas storage and CO₂ injection** – expansion factor and pressure build-up
    3. **Gas production for Prisco** – volumes, p/Z depletion, CO₂ to store
    4. **Compaction** – subsidence from production, uplift from injection
    5. **Fronts and lithium production** – water and energy conservation → lithium and thermal front velocities, doublet lifetime, layered reservoirs, lithium output
    6. **Design check for the Week-6 plan** – number of wells, spacing, pressure limits

    Cells marked **Your turn** contain formulas to complete (`...`). Units are SI unless stated otherwise.
    """)


@app.cell
def _():
    import marimo as mo
    import numpy as np
    import matplotlib.pyplot as plt
    from scipy.optimize import brentq
    from scipy.special import erfc

    DAY = 86400.0
    YEAR = 365.0 * DAY
    MD = 9.869233e-16
    BAR = 1e5
    PJ = 1e15
    return BAR, DAY, MD, PJ, YEAR, brentq, erfc, mo, np, plt


@app.cell(hide_code=True)
def _(np):
    # ---------- Peng–Robinson EOS for CO2 / CH4 mixtures (provided; derived in lecture 7.1) ----------
    R_GAS = 8.314462618          # J/mol/K
    P_SC, T_SC = 101325.0, 288.65  # standard conditions (Pa, K): 1 atm, 60 °F as on the slides
    COMPONENTS = {
        #        Tc (K)  pc (Pa)    omega   M (kg/mol)
        "CO2": (304.13, 73.77e5, 0.2250, 0.04401),
        "CH4": (190.56, 45.99e5, 0.0115, 0.01604),
    }
    K_IJ = {("CO2", "CH4"): 0.10, ("CH4", "CO2"): 0.10}

    def pr_z(p, T, comp):
        """Compressibility factor Z of a gas mixture. p in Pa, T in K, comp = {'CO2': 0.9, 'CH4': 0.1}.
        If the cubic has three real roots, the root with the lowest Gibbs energy is returned."""
        names = list(comp)
        x = np.array([comp[n] for n in names], dtype=float)
        x = x / x.sum()
        Tc = np.array([COMPONENTS[n][0] for n in names]); pc = np.array([COMPONENTS[n][1] for n in names])
        om = np.array([COMPONENTS[n][2] for n in names])
        m = 0.37464 + 1.54226 * om - 0.26992 * om**2
        alpha = (1 + m * (1 - np.sqrt(T / Tc))) ** 2
        a = 0.45724 * R_GAS**2 * Tc**2 / pc * alpha
        b = 0.07780 * R_GAS * Tc / pc
        am = 0.0
        for i, ni in enumerate(names):
            for j, nj in enumerate(names):
                am += x[i] * x[j] * np.sqrt(a[i] * a[j]) * (1 - K_IJ.get((ni, nj), 0.0))
        bm = float(np.sum(x * b))
        A = am * p / (R_GAS * T) ** 2
        B = bm * p / (R_GAS * T)
        roots = np.roots([1.0, -(1 - B), A - 3 * B**2 - 2 * B, -(A * B - B**2 - B**3)])
        roots = np.real(roots[np.abs(np.imag(roots)) < 1e-9])
        roots = roots[roots > B]
        if len(roots) == 1:
            return float(roots[0])
        s2 = np.sqrt(2.0)
        def g(Z):  # reduced Gibbs energy (ln fugacity coefficient)
            return Z - 1 - np.log(Z - B) - A / (2 * s2 * B) * np.log((Z + (1 + s2) * B) / (Z + (1 - s2) * B))
        return float(min(roots, key=g))

    def molar_mass(comp):
        tot = sum(comp.values())
        return sum(v / tot * COMPONENTS[n][3] for n, v in comp.items())

    def gas_density(p, T, comp):
        """kg/m3 at reservoir conditions"""
        return p * molar_mass(comp) / (pr_z(p, T, comp) * R_GAS * T)

    def sc_density(comp):
        """kg per standard m3 (ideal gas at 1 atm, 15 °C)"""
        return P_SC * molar_mass(comp) / (R_GAS * T_SC)

    def expansion_factor(p, T, comp):
        """E = V_sc / V_res = (p Z_sc T_sc) / (Z T p_sc) with Z_sc = 1"""
        return p * T_SC / (pr_z(p, T, comp) * T * P_SC)

    return expansion_factor, gas_density, pr_z, sc_density


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 1. Darcy's law

    **Linear flow** (slide "compute rate based on pressure"): $\;Q = \dfrac{k A}{\mu}\dfrac{p_1 - p_2}{L}$

    **Radial inflow** (Dupuit, slide "compute pressure based on injection rate"):
    $\;Q = \dfrac{2\pi k h}{\mu}\dfrac{p_w - p_r}{\ln(R/r_w) + s}$ for injection.
    """)


@app.cell
def _(mo):
    lin = mo.ui.dictionary({
        "L": mo.ui.number(start=10, stop=5000, value=500, label="length L (m)"),
        "H": mo.ui.number(start=1, stop=200, value=10, label="height (m)"),
        "W": mo.ui.number(start=1, stop=2000, value=20, label="thickness / width (m)"),
        "p1": mo.ui.number(start=1, stop=600, value=200, label="inlet p1 (bar)"),
        "p2": mo.ui.number(start=1, stop=600, value=100, label="outlet p2 (bar)"),
        "mu": mo.ui.number(start=0.05, stop=10, step=0.05, value=0.4, label="viscosity (cP)"),
        "k": mo.ui.number(start=0.1, stop=5000, value=100, label="permeability (mD)"),
    })
    rad = mo.ui.dictionary({
        "R": mo.ui.number(start=10, stop=5000, value=500, label="radius R (m)"),
        "h": mo.ui.number(start=1, stop=200, value=10, label="height h (m)"),
        "Q": mo.ui.number(start=1, stop=20000, value=100, label="injection rate (m³/day)"),
        "pr": mo.ui.number(start=1, stop=600, value=200, label="reservoir pressure (bar)"),
        "mu": mo.ui.number(start=0.05, stop=10, step=0.05, value=1.0, label="viscosity (cP)"),
        "k": mo.ui.number(start=0.1, stop=5000, value=100, label="permeability (mD)"),
        "rw": mo.ui.number(start=0.05, stop=0.5, step=0.01, value=0.15, label="well radius (m)"),
        "s": mo.ui.number(start=-5, stop=20, step=0.5, value=0, label="skin s (-)"),
    })
    mo.hstack([mo.vstack([mo.md("**Linear**"), lin]), mo.vstack([mo.md("**Radial**"), rad])])
    return lin, rad


@app.cell
def _(BAR, DAY, MD, lin, mo, np, rad):
    _l, _r = lin.value, rad.value
    # Your turn: linear rate (m3/s) and bottom-hole injection pressure (Pa)
    cP, bar, day = 1e-3, 1e5, 86400.0 
    # Your turn: linear rate (m3/s) and bottom-hole injection pressure (Pa)
    Q_lin = (_l['k'] * MD) * (_l['H'] * _l['W']) / (_l['mu'] * cP) \
            * ((_l['p1'] - _l['p2']) * bar) / _l['L'] # TODO
    p_bhp = _r['pr'] * bar + (_r['Q'] / day) * (_r['mu'] * cP) \
            / (2 * np.pi * _r['k'] * MD * _r['h']) \
            * (np.log(_r['R'] / _r['rw']) + _r['s']) # TODO
    mo.md(f"Linear: **Q = {Q_lin*DAY:.1f} m³/day**. Radial: **p_w = {p_bhp/BAR:.1f} bar** "
          f"(Δp = {p_bhp/BAR - _r['pr']:.1f} bar). Check your units: 1 mD ≈ 10⁻¹⁵ m², 1 cP = 10⁻³ Pa·s.")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 2. Gas storage and CO₂ injection: pressure build-up

    Expansion factor $E = \dfrac{V_{sc}}{V_{res}} = \dfrac{p\,T_{sc}}{Z\,T\,p_{sc}}$.
    With a constant storage (pore) volume $V$ and $\Delta V$ standard m³ injected:

    $$\frac{p}{Z} = \frac{p_0}{Z_0}\left(1 + \frac{\Delta V}{V_0}\right),\qquad V_0 = E_0 V$$

    The slide exercise assumes $Z = Z_0$. The cell below also solves it with $Z(p)$ from the Peng–Robinson EOS.
    **Exercise data:** storage volume 1 km³ at 200 bar and 80 °C, 100 Mt CO₂ injected (water and rock incompressible).
    """)


@app.cell
def _(mo):
    st = mo.ui.dictionary({
        "V": mo.ui.number(start=0.01, stop=10, step=0.01, value=1.0, label="storage volume (km³)"),
        "p0": mo.ui.number(start=10, stop=400, value=200, label="initial pressure (bar)"),
        "T": mo.ui.number(start=20, stop=200, value=80, label="temperature (°C)"),
        "M": mo.ui.number(start=1, stop=500, value=100, label="CO₂ injected (Mt)"),
        "gas": mo.ui.dropdown(["CO2", "CH4"], value="CO2", label="gas"),
    })
    st
    return (st,)


@app.cell
def _(BAR, brentq, expansion_factor, gas_density, mo, pr_z, sc_density, st):
    _s = st.value
    _comp = {_s["gas"]: 1.0}
    _T = _s["T"] + 273.15
    _V = _s["V"] * 1e9
    _p0 = _s["p0"] * BAR
    E0 = expansion_factor(_p0, _T, _comp)
    V0_sc = E0 * _V                                   # standard m3 initially in place
    dV_sc = _s["M"] * 1e9 / sc_density(_comp)         # standard m3 injected
    Z0 = pr_z(_p0, _T, _comp)
    # Your turn: pressure with Z = Z0 (slide assumption)
    p_simple = _p0*(1+dV_sc/V0_sc)  # TODO
    # with a real-gas Z(p): find p so that the mass in place equals initial + injected
    _m_target = gas_density(_p0, _T, _comp) * _V + _s["M"] * 1e9
    p_eos = brentq(lambda p: gas_density(p, _T, _comp) * _V - _m_target, _p0, 50 * _p0)
    mo.md(f"""
    Initially E₀ = {E0:.0f}, Z₀ = {Z0:.2f}: **{V0_sc/1e9:.0f} billion Sm³** ({gas_density(_p0,_T,_comp)*_V/1e9:.0f} Mt) in place;
    {_s['M']} Mt = {dV_sc/1e9:.1f} billion Sm³.

    * with Z = Z₀: **p = {p_simple/BAR:.0f} bar**
    * with Peng–Robinson Z(p): **p = {p_eos/BAR:.0f} bar** (Z = {pr_z(p_eos,_T,_comp):.2f})

    Which answer is closer to reality, and why does Z change so much with pressure for CO₂ near its critical point?
    Try other temperatures and switch the gas to CH₄.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Your turn (discussion).** How many wells do you need for this plateau if one well delivers at most
    2 million Sm³/day (Week-6 tender rule)? What does the aquifer do to the pressure, and what does it do to
    the *recovery* of the field? The CO₂ from one year of burning is about 1 Mt: compare with the injection
    capacity estimated in section 2.

    ---
    ## 3. Compaction: subsidence from production, uplift from injection

    The overburden (OP) is carried by the fluid pressure (FP) and the grains (GP): $OP = FP + GP$.
    Producing lowers FP, so GP rises and the reservoir compacts; injecting does the opposite.

    $$\Delta h = c_m\,\Delta\sigma'\,h = c_m\,\Delta p\,h$$

    At the surface the subsidence bowl is usually smaller than $\Delta h$ when the reservoir is deep and
    narrow; for a first estimate take the surface movement equal to $\Delta h$.
    Typical $c_m$: 0.3–1·10⁻⁵ 1/bar for consolidated sandstone (Groningen ≈ 0.5·10⁻⁵ 1/bar).
    """)


@app.cell
def _(mo):
    cp = mo.ui.dictionary({
        "cm": mo.ui.number(start=1e-6, stop=2e-4, step=1e-6, value=1e-5, label="compaction coefficient c_m (1/bar)"),
        "h": mo.ui.number(start=5, stop=300, value=100, label="reservoir thickness (m)"),
        "V": mo.ui.number(start=10, stop=5000, value=500, label="uplift exercise: CO₂ pore volume in place (million m³)"),
        "p0": mo.ui.number(start=10, stop=400, value=100, label="uplift exercise: current pressure (bar)"),
        "T": mo.ui.number(start=20, stop=200, value=100, label="uplift exercise: temperature (°C)"),
        "M": mo.ui.number(start=1, stop=500, value=50, label="uplift exercise: CO₂ injected (Mt)"),
    })
    cp
    return (cp,)


@app.cell
def _(BAR, brentq, cp, gas_density, gp, mo, p_vol):
    _c = cp.value
    # production case: use the pressure drop of section 3
    dh_prod = ...  # TODO m
    # injection case (slide "evaluate the uplift"): mass balance with pore-volume change, then uplift
    _T = _c["T"] + 273.15; _V0 = _c["V"] * 1e6; _p0 = _c["p0"] * BAR; _comp = {"CO2": 1.0}
    _m0 = gas_density(_p0, _T, _comp) * _V0
    _f = lambda p: gas_density(p, _T, _comp) * _V0 * (1 + _c["cm"] / BAR * (p - _p0)) - (_m0 + _c["M"] * 1e9)
    p_inj = brentq(_f, _p0, 100 * _p0)
    dh_inj = ...  # TODO m
    mo.md(f"Production: Δp = {gp.value['p_i'] - p_vol[-1]/BAR:.0f} bar → **subsidence ≈ {dh_prod*100:.1f} cm**. "
          f"Injection: CO₂ in place {_m0/1e9:.0f} Mt; after +{_c['M']} Mt the pressure is **{p_inj/BAR:.0f} bar** "
          f"→ **uplift ≈ {dh_inj*100:.1f} cm**. Compare with the government limit on surface movement.")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 4. Fronts: from conservation equations to breakthrough times

    **Water (mass) conservation** in 1D with Darcy velocity $v$: $\;\dfrac{\partial(\phi\rho_w)}{\partial t} + \dfrac{\partial(\rho_w v)}{\partial x} = 0$.
    For incompressible water and rock $\partial v/\partial x = 0$, so $v = Q/A$ everywhere. A dissolved component
    (lithium, concentration $c$) is carried by the water:

    $$\frac{\partial(\phi c)}{\partial t} + \frac{\partial(v c)}{\partial x} = 0
    \;\Rightarrow\; \frac{\partial c}{\partial t} + \frac{v}{\phi}\frac{\partial c}{\partial x} = 0
    \;\Rightarrow\; u = \frac{v}{\phi},\qquad t_{Li} = \frac{L}{u} = \frac{\phi A L}{Q}$$

    **Energy conservation** (conduction neglected, rock and fluid at the same temperature):

    $$\frac{\partial}{\partial t}\Big[\big(\phi\rho_fC_f + (1-\phi)\rho_rC_r\big)T\Big] + \frac{\partial(\rho_fC_f\,v\,T)}{\partial x} = 0
    \;\Rightarrow\; u_T = \lambda u,\quad \lambda = \frac{\phi\rho_fC_f}{\phi\rho_fC_f + (1-\phi)\rho_rC_r},\quad t_T = \frac{t_{Li}}{\lambda}$$

    $\lambda$ is the water share of the volumetric heat capacity $C_V$ from lecture 5.1. The data below are the doublet
    of the slide exercise. In a **layered** reservoir the water takes the permeable layers first: breakthrough is earlier
    and the production temperature declines gradually instead of in one step.
    """)


@app.cell
def _(mo):
    fr = mo.ui.dictionary({
        "P_PJ": mo.ui.number(start=0.01, stop=2.0, step=0.01, value=0.1, label="required heat (PJ/yr)"),
        "T0": mo.ui.number(start=30, stop=200, value=75, label="reservoir temperature (°C)"),
        "T_inj": mo.ui.number(start=5, stop=70, value=30, label="injection temperature (°C)"),
        "L": mo.ui.number(start=200, stop=3000, step=50, value=800, label="well spacing (m)"),
        "h": mo.ui.number(start=10, stop=300, step=5, value=80, label="thickness (m)"),
        "W": mo.ui.number(start=100, stop=3000, step=50, value=400, label="swept width (m)"),
        "phi": mo.ui.number(start=0.05, stop=0.35, step=0.01, value=0.2, label="porosity"),
        "rho_r": mo.ui.number(start=2000, stop=3000, step=10, value=2500, label="rock density (kg/m³)"),
        "C_r": mo.ui.number(start=600, stop=1200, step=10, value=850, label="rock specific heat (J/kg/K)"),
        "rho_f": mo.ui.number(start=950, stop=1200, step=5, value=975, label="water density (kg/m³)"),
        "C_f": mo.ui.number(start=3500, stop=4300, step=10, value=4000, label="water specific heat (J/kg/K)"),
        "contrast": mo.ui.slider(1, 50, step=1, value=10, label="permeability contrast of the two layers"),
        "frac_hi": mo.ui.slider(0.1, 0.9, step=0.05, value=0.3, label="thickness fraction of the high-k layer"),
    })
    fr
    return (fr,)


@app.cell
def _(DAY, PJ, YEAR, erfc, fr, mo, np, plt):
    _f = fr.value
    _A = _f["h"] * _f["W"]
    _fluid = _f["phi"] * _f["rho_f"] * _f["C_f"]
    _rock = (1 - _f["phi"]) * _f["rho_r"] * _f["C_r"]
    # Your turn: rate, velocities, thermal retardation and arrival times
    q_fr = ...  # TODO m3/s
    v_fr = ...  # TODO m/s
    lam_fr = ...  # TODO
    t_tracer = ...  # TODO yr
    t_thermal = ...  # TODO yr
    _hip_years = _A * _f["L"] * (_fluid + _rock) * (_f["T0"] - _f["T_inj"]) / (_f["P_PJ"] * PJ)

    _t = np.linspace(0.1, 2.0 * t_thermal, 500) * YEAR
    def _front(v, t, L=_f["L"], a=30.0):
        return 1 - 0.5 * erfc((L - v * t) / (2 * np.sqrt(a * v * t)))
    _T_hom = _front(lam_fr * v_fr, _t)
    # two layers sharing the total rate in proportion to k*h
    _fh, _c = _f["frac_hi"], _f["contrast"]
    _q_hi = _c * _fh / (_c * _fh + (1 - _fh))
    _T_lay = _q_hi * _front(lam_fr * v_fr * _q_hi / _fh, _t) + (1 - _q_hi) * _front(lam_fr * v_fr * (1 - _q_hi) / (1 - _fh), _t)
    _fig, _ax = plt.subplots(figsize=(8, 3.4))
    _ax.plot(_t / YEAR, _T_hom, label="homogeneous")
    _ax.plot(_t / YEAR, _T_lay, label=f"two layers (k contrast {_c})")
    _ax.axvline(t_tracer, ls=":", color="k", label="lithium-poor brine arrives")
    _ax.set_xlabel("time (yr)"); _ax.set_ylabel("normalised production temperature"); _ax.legend(fontsize=8)
    plt.tight_layout()
    mo.vstack([mo.md(f"Q = **{q_fr*DAY:,.0f} m³/day**; u = {v_fr*DAY:.3f} m/day; λ = {lam_fr:.2f}: lithium front after "
                     f"**{t_tracer:.1f} yr**, cold front after **{t_thermal:.1f} yr** (homogeneous). Heat in place of the "
                     f"swept block / demand = {_hip_years:.1f} yr. **Your turn:** why are the last two equal in this 1D model, "
                     f"and why is a real doublet worse? In the layered case the high-k layer takes {_q_hi*100:.0f}% of the flow."),
               _fig])
    return lam_fr, q_fr


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Lithium production of the doublet

    Lithium in the brine is produced as *concentration × flow rate × time × recovery* of the extraction plant (DLE);
    lithium carbonate equivalent LCE = 5.323 × Li. The spent, lithium-poor brine is reinjected and travels with the
    water, so it reaches the producer at the solute front – long before the cold front. A 1D front with dispersivity α:

    $$f(t) = 1 - \tfrac12\,\mathrm{erfc}\!\left(\frac{L - u_f t}{2\sqrt{\alpha u_f t}}\right),\qquad
    c_{prod} = c_0\,[\,f + (1-f)(1-R)\,]$$

    with $u_f = u$ for the brine and $\lambda u$ for temperature. Values are generic literature values, not Prisco data.
    The doublet is the one set above.
    """)


@app.cell
def _(mo):
    li_in = mo.ui.dictionary({
        "c_li": mo.ui.slider(10, 400, step=5, value=180, label="Li in brine c0 (mg/L)"),
        "R": mo.ui.slider(0.3, 0.95, step=0.05, value=0.8, label="DLE recovery (-)"),
        "alpha": mo.ui.slider(1, 200, step=1, value=40, label="dispersivity α (m)"),
        "years": mo.ui.slider(5, 60, step=1, value=40, label="production period (yr)"),
    })
    li_in
    return (li_in,)


@app.cell
def _(YEAR, erfc, fr, lam_fr, li_in, mo, np, plt, q_fr):
    _f, _p = fr.value, li_in.value
    _v = q_fr / (_f["h"] * _f["W"]) / _f["phi"]
    _ty = np.linspace(0.01, _p["years"], 600)
    _t = _ty * YEAR

    def _front(v, t):
        return 1 - 0.5 * erfc((_f["L"] - v * t) / (2 * np.sqrt(_p["alpha"] * v * t)))

    _fs, _ft = _front(_v, _t), _front(lam_fr * _v, _t)
    li_c = _p["c_li"] * (_fs + (1 - _fs) * (1 - _p["R"]))            # mg/L in the produced brine
    # Your turn: lithium (t Li per year) and lithium carbonate equivalent (t LCE per year)
    li_t = ...  # TODO
    lce_t = ...  # TODO
    _cum = float(np.sum(0.5 * (li_t[1:] + li_t[:-1]) * np.diff(_ty)))
    _in_place = _f["phi"] * _f["h"] * _f["W"] * _f["L"] * _p["c_li"] * 1e-6

    _fig, _ax = plt.subplots(1, 2, figsize=(11, 3.6))
    _ax[0].plot(_ty, _ft, color="#c0392b", label="temperature (normalised)")
    _ax[0].plot(_ty, li_c / _p["c_li"], color="#2980b9", label="Li in produced brine (normalised)")
    _ax[0].set_xlabel("time (yr)"); _ax[0].set_title("Solute front first, cold front later"); _ax[0].legend(fontsize=8)
    _ax[1].plot(_ty, lce_t, color="#16a085")
    _ax[1].set_xlabel("time (yr)"); _ax[1].set_ylabel("t LCE per year"); _ax[1].set_title("Lithium carbonate equivalent output")
    plt.tight_layout()
    mo.vstack([mo.md(f"Initial output **{li_t[0]:.0f} t Li/yr = {lce_t[0]:.0f} t LCE/yr**; cumulative {_cum:,.0f} t Li over "
                     f"{_p['years']} years, against {_in_place:,.0f} t Li dissolved in the swept block. "
                     "**Your turn:** why can the doublet produce more lithium than is dissolved between the wells, and why "
                     "does the lithium business end long before the heat business? What would you measure to pin this down?"),
               _fig])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 5. Design check for the Week-6 development plan

    A quick consistency check before you submit the well schedule: number of doublets for your heat target,
    lifetime against the plan horizon, injection pressure against the fracture pressure, and the pumping power
    $P = Q\,\Delta p/\eta$ of the two wells (its cost and the other energy losses follow in lecture 7.1).
    Rate limits are the tender rules (water ≤ 10,000 m³/day per well).
    """)


@app.cell
def _(mo):
    ds = mo.ui.dictionary({
        "target_PJ": mo.ui.number(start=0.1, stop=20, step=0.1, value=2.0, label="heat target (PJ/yr)"),
        "Q": mo.ui.number(start=100, stop=10000, step=100, value=4000, label="rate per doublet (m³/day)"),
        "dT": mo.ui.number(start=10, stop=120, value=45, label="T_res − T_inj (°C)"),
        "kh": mo.ui.number(start=100, stop=100000, step=100, value=5000, label="k·h (mD·m)"),
        "L": mo.ui.number(start=300, stop=4000, step=50, value=1500, label="well spacing (m)"),
        "depth": mo.ui.number(start=500, stop=5000, step=50, value=2500, label="depth (m)"),
        "fg": mo.ui.number(start=0.12, stop=0.22, step=0.005, value=0.17, label="fracture gradient (bar/m)"),
        "horizon": mo.ui.number(start=5, stop=50, value=20, label="plan horizon (yr)"),
    })
    ds
    return (ds,)


@app.cell
def _(BAR, DAY, MD, PJ, YEAR, ds, mo, np):
    _d = ds.value
    _P = _d["Q"] / DAY * 975 * 4000 * _d["dT"]                # W per doublet
    n_doublets = int(np.ceil(_d["target_PJ"] * PJ / YEAR / _P))
    _dp = _d["Q"] / DAY * 0.5e-3 * np.log(_d["L"] / 2 / 0.1) / (2 * np.pi * _d["kh"] * MD)
    _p_hyd = 0.1 * _d["depth"] * BAR
    _p_frac = _d["fg"] * _d["depth"] * BAR
    _p_inj = _p_hyd + _dp
    _lam, _phi, _A = 0.3, 0.2, _d["L"] * 100      # rough: 100 m thick, swept width = spacing
    _t_life = _d["L"] / (_lam * _d["Q"] / DAY / _A / _phi) / YEAR
    _P_pump = _d["Q"] / DAY * 2 * _dp / 0.5                  # W: producer + injector, pump efficiency 50%
    _ok = lambda c: "✅" if c else "⚠️"
    mo.md(f"""
    | Check | Value | |
    |---|---|---|
    | Power per doublet | {_P/1e6:.1f} MW | |
    | Doublets needed | **{n_doublets}** ({2*n_doublets} wells) | |
    | Rate within tender limit | {_d['Q']:,} m³/day | {_ok(_d['Q'] <= 10000)} |
    | Injection pressure vs 90% of fracture pressure | {_p_inj/BAR:.0f} vs {_p_frac/BAR:.0f} bar | {_ok(_p_inj < 0.9*_p_frac)} |
    | Pumping power, both wells (P = Q·Δp/η, η = 0.5) | {_P_pump/1e6:.2f} MW_e (COP {_P/_P_pump:.0f}) | |
    | Rough thermal lifetime vs horizon | {_t_life:.0f} vs {_d['horizon']} yr | {_ok(_t_life >= _d['horizon'])} |

    The lifetime here assumes 100 m net thickness and a swept width equal to the spacing; use your own
    static model and section 5 for a better number. Keep ~10% margin below the fracture pressure.
    """)


if __name__ == "__main__":
    app.run()
