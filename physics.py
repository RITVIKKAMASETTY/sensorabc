"""
physics.py — All sensor physics calculations (pure functions, no Flask dependency).

Unit contract (what the user enters → what this module expects):
  T      : K         (as entered)
  P      : atm       (as entered) → converted to Pa internally where needed
  O2     : %         (as entered)
  a      : m         (as entered)
  L      : m         (as entered)
  M      : g/mol     (as entered) → converted to kg/mol internally (/1000)
  D0     : cm²/s     (as entered) → converted to m²/s internally (*1e-4)
  alpha  : —         (dimensionless)
  I_obs  : A         (magnitude, positive; cathodic reduction convention)

All diffusion coefficients are returned in m²/s.
All currents are returned in A (positive by convention in this model).
"""

import math

# ─── Physical constants ───────────────────────────────────────────────────────
F         = 96485.0    # Faraday constant, C/mol
R_GAS     = 8.314      # Universal gas constant, J/(mol·K)
PI        = math.pi
ATM_TO_PA = 101325.0   # Pa per atm


# ─── Core physics functions ───────────────────────────────────────────────────

def calculate_area(a: float) -> float:
    """Sensor membrane area from microhole radius.
    S = π·a²   [m²]
    """
    return PI * a ** 2


def calculate_knudsen_diffusion(a: float, T: float, M_kg: float) -> float:
    """Knudsen diffusion coefficient (m²/s).
    Dk = (2/3) · a · √(8·R·T / (π·M))
    a      : microhole radius (m)
    T      : temperature (K)
    M_kg   : molar mass (kg/mol)
    """
    return (2.0 / 3.0) * a * math.sqrt(8.0 * R_GAS * T / (PI * M_kg))


def calculate_bulk_diffusion(T: float, P_atm: float,
                             D0_m2: float, alpha: float):
    """Temperature- and pressure-corrected bulk diffusion coefficient (m²/s).
    Db1 = D0 · (T/273)^α          [at 1 atm]
    Db  = Db1 / P_atm             [pressure correction]
    Returns (Db1, Db).
    """
    Db1 = D0_m2 * (T / 273.0) ** alpha
    Db  = Db1 / P_atm
    return Db1, Db


def calculate_effective_diffusion_ideal(Dk: float, Db: float) -> float:
    """Ideal (uncorrected) effective diffusion via series resistance model.
    1/Deff = 1/Dk + 1/Db
    """
    return 1.0 / (1.0 / Dk + 1.0 / Db)


def calculate_ideal_current(S: float, T: float, P_atm: float,
                            L: float, Deff: float, O2_pct: float) -> float:
    """Ideal limiting current from the physics model (A).
    I = (-4·F·S / (R·T·L)) · P_Pa · Deff · ln(1 − O2/100)
    Because ln(1−x) < 0 for x > 0, the result is positive (cathodic magnitude).
    P_atm is converted to Pa internally.
    """
    P_Pa     = P_atm * ATM_TO_PA
    log_term = math.log(1.0 - O2_pct / 100.0)          # negative
    return (-4.0 * F * S / (R_GAS * T * L)) * P_Pa * Deff * log_term


def calculate_observed_deff(I_obs: float, S: float, T: float,
                            P_atm: float, L: float, O2_pct: float) -> float:
    """Back-calculate the effective diffusion coefficient implied by an observed current.
    Deff_obs = I_obs · R · T · L / (−4·F·S·P_Pa·ln(1−O2/100))
    """
    P_Pa     = P_atm * ATM_TO_PA
    log_term = math.log(1.0 - O2_pct / 100.0)          # negative
    denom    = -4.0 * F * S * P_Pa * log_term            # positive
    return (I_obs * R_GAS * T * L) / denom


# ─── Full pipeline for a single experiment ────────────────────────────────────

def full_calculation(params: dict) -> dict:
    """Run the complete physics pipeline for one experiment.

    Expected keys in params:
        T, P, O2, a, L  : as described in module docstring
        M   (g/mol)      → converted internally
        D0  (cm²/s)      → converted internally
        alpha            : dimensionless
        I_obs (A, opt.)  : if present, computes Deff_obs and errors

    Returns a dict of all intermediate and final values.
    Raises ValueError for invalid inputs.
    """
    T     = float(params['T'])
    P_atm = float(params['P'])
    O2    = float(params['O2'])
    a     = float(params['a'])
    L     = float(params['L'])
    M_kg  = float(params['M'])  / 1000.0   # g/mol  → kg/mol
    D0_m2 = float(params['D0']) * 1e-4     # cm²/s  → m²/s
    alpha = float(params['alpha'])

    # ── Input validation ──
    if not (0.0 < O2 < 100.0):
        raise ValueError("O₂ concentration must be between 0 and 100 %.")
    if T <= 0:
        raise ValueError("Temperature must be positive (K).")
    if P_atm <= 0:
        raise ValueError("Pressure must be positive (atm).")
    if a <= 0 or L <= 0:
        raise ValueError("Radius and length must be positive.")

    # ── Physics ──
    S           = calculate_area(a)
    Dk          = calculate_knudsen_diffusion(a, T, M_kg)
    Db1, Db     = calculate_bulk_diffusion(T, P_atm, D0_m2, alpha)
    Deff_ideal  = calculate_effective_diffusion_ideal(Dk, Db)
    I_ideal     = calculate_ideal_current(S, T, P_atm, L, Deff_ideal, O2)

    result = {
        'S'          : S,
        'Dk'         : Dk,
        'Db1'        : Db1,
        'Db'         : Db,
        'Deff_ideal' : Deff_ideal,
        'I_ideal'    : I_ideal,
        'inv_Dk'     : 1.0 / Dk,
        'inv_Db'     : 1.0 / Db,
    }

    # ── Observed current (optional) ──
    raw_Iobs = params.get('I_obs')
    if raw_Iobs is not None and str(raw_Iobs).strip() not in ('', 'None'):
        I_obs = float(raw_Iobs)
        if I_obs == 0.0:
            raise ValueError("Observed current cannot be zero.")
        # Work with magnitude in this model (formula returns positive values)
        I_obs_mag = abs(I_obs)
        Deff_obs  = calculate_observed_deff(I_obs_mag, S, T, P_atm, L, O2)
        error     = I_ideal - I_obs_mag
        pct_error = abs(error) / I_obs_mag * 100.0
        result.update({
            'I_obs'        : I_obs_mag,
            'Deff_obs'     : Deff_obs,
            'inv_Deff_obs' : 1.0 / Deff_obs,
            'error'        : error,
            'pct_error'    : pct_error,
        })

    return result


# ─── Sensitivity analysis ─────────────────────────────────────────────────────

def compute_sensitivities(params: dict, base_result: dict | None = None) -> dict:
    """
    Numerical elasticity: % change in I_ideal for a +1% change in each variable.

    Returns dict mapping variable name → elasticity (%).
    Positive = increasing that variable increases current.
    Negative = increasing that variable decreases current.
    """
    if base_result is None:
        base_result = full_calculation(params)
    I_base = base_result['I_ideal']

    variables = ['T', 'P', 'O2', 'a', 'L']
    labels = {
        'T':   'Temperature',
        'P':   'Pressure',
        'O2':  'O₂ Concentration',
        'a':   'Microhole Radius',
        'L':   'Diffusion Length',
    }
    result = {}
    for var in variables:
        try:
            perturbed = dict(params)
            perturbed[var] = float(params[var]) * 1.01     # +1 % perturbation
            I_new = full_calculation(perturbed)['I_ideal']
            elasticity = (I_new - I_base) / abs(I_base) * 100.0
            result[var] = {
                'label':      labels[var],
                'elasticity': round(elasticity, 4),
                'direction':  'increases' if elasticity > 0 else 'decreases',
            }
        except Exception:
            result[var] = {'label': labels[var], 'elasticity': None, 'direction': None}
    return result
