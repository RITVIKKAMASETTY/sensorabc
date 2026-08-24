"""
app.py — Flask application: routes and API endpoints.
"""

import json
import os
import math

from flask import Flask, render_template, request, jsonify
from physics import full_calculation, calculate_area, calculate_knudsen_diffusion, \
    calculate_bulk_diffusion, calculate_effective_diffusion_ideal, calculate_ideal_current, \
    compute_sensitivities
from calibration import run_calibration, calculate_corrected_deff, calculate_corrected_current

app = Flask(__name__)
app.secret_key = 'sensorcalib-v1-2024'

DATA_DIR       = os.path.join(os.path.dirname(__file__), 'data')
CALIB_FILE     = os.path.join(DATA_DIR, 'calibration_results.json')

os.makedirs(DATA_DIR, exist_ok=True)


# ─── Helpers ─────────────────────────────────────────────────────────────────

def _save_calibration(data: dict) -> None:
    with open(CALIB_FILE, 'w') as fh:
        json.dump(data, fh, indent=2)


def _load_calibration() -> dict | None:
    if os.path.exists(CALIB_FILE):
        with open(CALIB_FILE) as fh:
            return json.load(fh)
    return None


def _safe(v):
    """Replace NaN/Inf with None for clean JSON serialisation."""
    if v is None:
        return None
    try:
        if math.isnan(v) or math.isinf(v):
            return None
    except TypeError:
        pass
    return v


def _clean(d):
    """Recursively sanitise a dict/list for JSON output."""
    if isinstance(d, dict):
        return {k: _clean(v) for k, v in d.items()}
    if isinstance(d, list):
        return [_clean(v) for v in d]
    if isinstance(d, float):
        return _safe(d)
    return d


# ─── Page routes ─────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html', active_page='calculator')


@app.route('/calibration')
def calibration_page():
    return render_template('calibration.html', active_page='calibration')


@app.route('/analysis')
def analysis_page():
    cal = _load_calibration()
    return render_template('analysis.html', active_page='analysis',
                           calibration=cal)


@app.route('/sensitivity')
def sensitivity_page():
    cal = _load_calibration()
    return render_template('sensitivity.html', active_page='sensitivity',
                           calibration=cal)


@app.route('/prediction')
def prediction_page():
    cal = _load_calibration()
    return render_template('prediction.html', active_page='prediction',
                           calibration=cal)


# ─── API: single-point physics calculation ───────────────────────────────────

@app.route('/api/calculate', methods=['POST'])
def api_calculate():
    try:
        data         = request.get_json(force=True)
        result       = full_calculation(data)
        sensitivities = compute_sensitivities(data, base_result=result)
        return jsonify({'status': 'ok', 'result': _clean(result),
                        'sensitivities': sensitivities})
    except Exception as exc:
        return jsonify({'status': 'error', 'message': str(exc)}), 400


# ─── API: calibration ────────────────────────────────────────────────────────

@app.route('/api/calibrate', methods=['POST'])
def api_calibrate():
    try:
        body          = request.get_json(force=True)
        global_params = body['global_params']
        experiments   = body['experiments']
        result        = run_calibration(experiments, global_params)
        _save_calibration(result)
        return jsonify({'status': 'ok', 'result': _clean(result)})
    except Exception as exc:
        return jsonify({'status': 'error', 'message': str(exc)}), 400


# ─── API: sensitivity sweep ──────────────────────────────────────────────────

@app.route('/api/sensitivity', methods=['POST'])
def api_sensitivity():
    try:
        import numpy as np
        body          = request.get_json(force=True)
        base          = dict(body['base_params'])
        param_name    = body['param']
        p_min         = float(body['min'])
        p_max         = float(body['max'])
        steps         = int(body.get('steps', 100))
        use_cal       = body.get('use_calibration', False)
        A             = body.get('A')
        B             = body.get('B')

        values  = np.linspace(p_min, p_max, steps).tolist()
        points  = []

        for v in values:
            p = dict(base)
            p[param_name] = v

            T_    = float(p['T'])
            P_    = float(p['P'])
            O2_   = float(p['O2'])
            a_    = float(p['a'])
            L_    = float(p['L'])
            M_    = float(p['M']) / 1000.0
            D0_   = float(p['D0']) * 1e-4
            alp_  = float(p['alpha'])

            if not (0.0 < O2_ < 100.0):
                continue

            S_          = calculate_area(a_)
            Dk_         = calculate_knudsen_diffusion(a_, T_, M_)
            Db1_, Db_   = calculate_bulk_diffusion(T_, P_, D0_, alp_)
            Deff_ideal_ = calculate_effective_diffusion_ideal(Dk_, Db_)
            I_ideal_    = calculate_ideal_current(S_, T_, P_, L_, Deff_ideal_, O2_)

            row = {'x': v, 'I_ideal': _safe(I_ideal_)}

            if use_cal and A is not None and B is not None:
                I_corr_ = calculate_corrected_current(
                    float(A), float(B), S_, T_, P_, L_, Dk_, Db_, O2_)
                row['I_corr'] = _safe(I_corr_)

            points.append(row)

        return jsonify({'status': 'ok', 'data': points, 'param': param_name})
    except Exception as exc:
        return jsonify({'status': 'error', 'message': str(exc)}), 400


# ─── API: prediction ─────────────────────────────────────────────────────────

@app.route('/api/predict', methods=['POST'])
def api_predict():
    try:
        body   = request.get_json(force=True)
        params = body['params']
        A      = float(body['A'])
        B      = float(body['B'])
        C      = float(body.get('C', 1.0))

        T_    = float(params['T'])
        P_    = float(params['P'])
        O2_   = float(params['O2'])
        a_    = float(params['a'])
        L_    = float(params['L'])
        M_    = float(params['M']) / 1000.0
        D0_   = float(params['D0']) * 1e-4
        alp_  = float(params['alpha'])

        S_          = calculate_area(a_)
        Dk_         = calculate_knudsen_diffusion(a_, T_, M_)
        Db1_, Db_   = calculate_bulk_diffusion(T_, P_, D0_, alp_)
        Deff_ideal_ = calculate_effective_diffusion_ideal(Dk_, Db_)
        I_ideal_    = calculate_ideal_current(S_, T_, P_, L_, Deff_ideal_, O2_)
        Deff_corr_  = calculate_corrected_deff(A, B, Dk_, Db_)
        I_corr_     = calculate_corrected_current(A, B, S_, T_, P_, L_, Dk_, Db_, O2_)

        return jsonify({'status': 'ok', 'result': _clean({
            'Dk'        : Dk_,
            'Db'        : Db_,
            'Deff_ideal': Deff_ideal_,
            'I_ideal'   : I_ideal_,
            'Deff_corr' : Deff_corr_,
            'I_corr'    : I_corr_,
            'A'         : A,
            'B'         : B,
            'C'         : C,
        })})
    except Exception as exc:
        return jsonify({'status': 'error', 'message': str(exc)}), 400


# ─── API: load calibration data ──────────────────────────────────────────────

@app.route('/api/calibration_data', methods=['GET'])
def api_calibration_data():
    cal = _load_calibration()
    if cal:
        return jsonify({'status': 'ok', 'data': cal})
    return jsonify({'status': 'none', 'data': None})


# ─── Run ─────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    app.run(debug=True, port=5001, host='0.0.0.0')
