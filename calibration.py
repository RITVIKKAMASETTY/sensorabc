"""
calibration.py — Regression-based calibration of the A/B correction model.

The correction model (v1, C = 1):
    1/Deff_obs  =  A/Dk  +  B/Db
    Y           =  A·X1  +  B·X2
where X1 = 1/Dk, X2 = 1/Db, Y = 1/Deff_obs.

A and B are determined by multiple-linear least-squares over all experiments.
C = 1 is a normalization choice; three parameters cannot all be determined
independently from the same current equation without an additional constraint.
"""

import math
import numpy as np
from physics import (
    F, R_GAS, ATM_TO_PA,
    full_calculation,
    calculate_ideal_current,
)


# ─── Correction model helpers ─────────────────────────────────────────────────

def calculate_corrected_deff(A: float, B: float,
                             Dk: float, Db: float) -> float:
    """Corrected effective diffusion: Deff_corr = 1 / (A/Dk + B/Db)."""
    return 1.0 / (A / Dk + B / Db)


def calculate_corrected_current(A: float, B: float,
                                S: float, T: float, P_atm: float,
                                L: float, Dk: float, Db: float,
                                O2_pct: float) -> float:
    """Corrected sensor current using calibrated A, B (C = 1)."""
    Deff_corr = calculate_corrected_deff(A, B, Dk, Db)
    return calculate_ideal_current(S, T, P_atm, L, Deff_corr, O2_pct)


# ─── Regression ──────────────────────────────────────────────────────────────

def fit_AB(X1: np.ndarray, X2: np.ndarray,
           Y: np.ndarray) -> tuple[float, float, float]:
    """Fit A, B using ordinary least squares: Y = A·X1 + B·X2.
    Returns (A, B, C) where C = 1.0 always in v1.
    """
    X      = np.column_stack([X1, X2])
    coefs  = np.linalg.lstsq(X, Y, rcond=None)[0]
    A, B   = float(coefs[0]), float(coefs[1])
    return A, B, 1.0


# ─── Full calibration pipeline ────────────────────────────────────────────────

def run_calibration(experiments: list[dict],
                    global_params: dict) -> dict:
    """
    Run the complete calibration pipeline.

    Parameters
    ----------
    experiments   : list of dicts, each with keys T, P, O2, I_obs.
                    May also contain per-row a, L, M, D0, alpha to override globals.
    global_params : dict with a, L, M, D0, alpha (shared geometry/gas props).

    Returns
    -------
    dict with:
        A, B, C         : calibration coefficients
        experiments     : per-experiment detailed results
        metrics         : RMSE, MAE, R²
    """
    if len(experiments) < 2:
        raise ValueError("At least 2 experiments are required for regression.")

    # Merge global params into each experiment row
    full_exps = [{**global_params, **exp} for exp in experiments]

    # ── Physics for every experiment ──
    calc_results = [full_calculation(exp) for exp in full_exps]

    # ── Build regression vectors ──
    X1 = np.array([r['inv_Dk']       for r in calc_results])
    X2 = np.array([r['inv_Db']       for r in calc_results])
    Y  = np.array([r['inv_Deff_obs'] for r in calc_results])

    A, B, C = fit_AB(X1, X2, Y)

    # ── Validation ──
    per_exp     = []
    I_pred_list = []
    I_obs_list  = []

    for i, (exp, r) in enumerate(zip(full_exps, calc_results)):
        Dk    = r['Dk']
        Db    = r['Db']
        S     = r['S']
        T     = float(exp['T'])
        P     = float(exp['P'])
        L     = float(exp['L'])
        O2    = float(exp['O2'])
        I_obs = float(exp['I_obs'])

        I_corr    = calculate_corrected_current(A, B, S, T, P, L, Dk, Db, O2)
        Deff_corr = calculate_corrected_deff(A, B, Dk, Db)

        pct_corr = abs(I_corr - I_obs) / abs(I_obs) * 100.0 if I_obs != 0 else None

        per_exp.append({
            'exp_index'      : i + 1,
            'T'              : T,
            'P'              : P,
            'O2'             : O2,
            'I_obs'          : I_obs,
            'Dk'             : Dk,
            'Db1'            : r['Db1'],
            'Db'             : Db,
            'Deff_ideal'     : r['Deff_ideal'],
            'I_ideal'        : r['I_ideal'],
            'Deff_obs'       : r.get('Deff_obs'),
            'Deff_corr'      : Deff_corr,
            'I_corr'         : I_corr,
            'inv_Dk'         : r['inv_Dk'],
            'inv_Db'         : r['inv_Db'],
            'inv_Deff_obs'   : r.get('inv_Deff_obs'),
            'error_ideal'    : r.get('error'),
            'pct_error_ideal': r.get('pct_error'),
            'error_corr'     : I_corr - I_obs,
            'pct_error_corr' : pct_corr,
        })

        I_pred_list.append(I_corr)
        I_obs_list.append(I_obs)

    I_pred = np.array(I_pred_list)
    I_obs_a = np.array(I_obs_list)

    residuals = I_pred - I_obs_a
    rmse      = float(np.sqrt(np.mean(residuals ** 2)))
    mae       = float(np.mean(np.abs(residuals)))

    ss_res = float(np.sum(residuals ** 2))
    ss_tot = float(np.sum((I_obs_a - np.mean(I_obs_a)) ** 2))
    r2     = float(1.0 - ss_res / ss_tot) if ss_tot > 0 else None

    return {
        'A'          : A,
        'B'          : B,
        'C'          : C,
        'experiments': per_exp,
        'metrics'    : {'rmse': rmse, 'mae': mae, 'r2': r2},
    }
