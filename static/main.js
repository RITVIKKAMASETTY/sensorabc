/* main.js — shared utilities for SensorCalib */

/* ── API helpers ──────────────────────────────────────────────────────── */
const API = {
  async post(url, data) {
    const r = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    if (!r.ok) {
      const txt = await r.text();
      throw new Error(`HTTP ${r.status}: ${txt}`);
    }
    return r.json();
  },
  async get(url) {
    const r = await fetch(url);
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return r.json();
  }
};

/* ── Number formatting ─────────────────────────────────────────────────── */
/**
 * Format a value for display. Uses scientific notation for very small/large numbers.
 * Returns '—' for null/undefined/NaN.
 */
function fmtVal(val, sigfigs = 4) {
  if (val === null || val === undefined || val === '') return '—';
  const v = Number(val);
  if (!isFinite(v)) return '—';
  if (v === 0) return '0';
  const abs = Math.abs(v);
  if (abs < 1e-2 || abs >= 1e5) return v.toExponential(3);
  return parseFloat(v.toPrecision(sigfigs)).toString();
}

function fmtSci(val, digits = 3) {
  if (val === null || val === undefined || val === '') return '—';
  const v = Number(val);
  if (!isFinite(v)) return '—';
  return v.toExponential(digits);
}

function fmtPct(val, dp = 2) {
  if (val === null || val === undefined) return '—';
  const v = Number(val);
  if (!isFinite(v)) return '—';
  return v.toFixed(dp) + ' %';
}

function fmtFixed(val, dp = 4) {
  if (val === null || val === undefined) return '—';
  const v = Number(val);
  if (!isFinite(v)) return '—';
  return v.toFixed(dp);
}

/* ── DOM helpers ──────────────────────────────────────────────────────── */
function $(id)         { return document.getElementById(id); }
function setText(id, v){ const el = $(id); if (el) el.textContent = v; }
function showEl(id)    { const el = $(id); if (el) el.classList.remove('hidden'); }
function hideEl(id)    { const el = $(id); if (el) el.classList.add('hidden'); }

function setLoading(btn, loading) {
  if (!btn) return;
  if (loading) {
    btn._origHTML = btn.innerHTML;
    btn.innerHTML = '<span class="spinner"></span>&nbsp;Calculating…';
    btn.disabled = true;
  } else {
    if (btn._origHTML) btn.innerHTML = btn._origHTML;
    btn.disabled = false;
  }
}

function showError(containerId, msg) {
  const el = $(containerId);
  if (!el) return;
  el.innerHTML = `<div class="alert alert-error">⚠&nbsp; ${msg}</div>`;
  el.classList.remove('hidden');
}

function clearMsg(containerId) {
  const el = $(containerId);
  if (!el) return;
  el.innerHTML = '';
  el.classList.add('hidden');
}

/* ── Error colour helper ──────────────────────────────────────────────── */
function errClass(pct) {
  if (pct === null || pct === undefined) return '';
  if (pct < 5)  return 'color-green';
  if (pct < 15) return 'color-yellow';
  return 'color-red';
}

/* ── Chart.js global dark-theme defaults ──────────────────────────────── */
if (typeof Chart !== 'undefined') {
  Chart.defaults.color          = '#8fa3bf';
  Chart.defaults.borderColor    = '#1a2d4a';
  Chart.defaults.font.family    = "'Inter', sans-serif";
  Chart.defaults.font.size      = 11;
  Chart.defaults.plugins.legend.labels.boxWidth  = 12;
  Chart.defaults.plugins.legend.labels.padding   = 14;
  Chart.defaults.plugins.tooltip.backgroundColor = '#0e1729';
  Chart.defaults.plugins.tooltip.borderColor     = '#22d3ee';
  Chart.defaults.plugins.tooltip.borderWidth     = 1;
  Chart.defaults.plugins.tooltip.titleColor      = '#e8edf5';
  Chart.defaults.plugins.tooltip.bodyColor       = '#8fa3bf';
  Chart.defaults.plugins.tooltip.padding         = 10;
}

/* ── CSV parser (simple, handles quoted fields) ──────────────────────── */
function parseCSV(text) {
  const lines = text.trim().split('\n').map(l => l.trim()).filter(Boolean);
  if (lines.length < 2) return { headers: [], rows: [] };
  const headers = lines[0].split(',').map(h => h.trim().toLowerCase());
  const rows = lines.slice(1).map(line => {
    const vals = line.split(',').map(v => v.trim());
    const row = {};
    headers.forEach((h, i) => { row[h] = vals[i] || ''; });
    return row;
  });
  return { headers, rows };
}

/* ── Default sensor parameters ───────────────────────────────────────── */
const DEFAULTS = {
  T:     823,
  P:     1.0,
  O2:    21,
  a:     5e-6,
  L:     1e-4,
  M:     32,
  D0:    0.181,
  alpha: 1.75
};
