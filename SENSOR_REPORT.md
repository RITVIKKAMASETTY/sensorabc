# SensorCalib — Analysis Report
## Electrochemical Oxygen Sensor: Model vs Measured Data

**Generated:** September 2026  
**Tool:** SensorCalib (Flask + Python physics engine)

---

## 1. Overview

This report compares the **theoretical ideal current** predicted by the electrochemical diffusion model against **actual sensor measurements** across 4 pressures and 5 oxygen concentrations (20 data points total). It then applies an A/B correction calibration and evaluates the improvement.

---

## 2. Sensor Data (Raw Measurements)

Currents measured in **µA**. Pressure in **kPa**.

| Pressure (kPa) | O₂ = 21% | O₂ = 40% | O₂ = 60% | O₂ = 80% | O₂ = 95% |
|---------------:|---------:|---------:|---------:|---------:|---------:|
|          56.89 |     8.08 |    21.27 |   26.986 |    53.51 |    59.76 |
|          62.65 |     8.32 |    21.56 |   27.301 |    54.94 |    59.18 |
|          63.71 |    9.011 |    22.56 |   27.108 |     57.9 |    67.48 |
|          77.76 |     9.43 |    23.78 |   29.196 |     56.4 |   114.95 |

**Observations from raw data:**
- Current increases monotonically with O₂ % — correct physical behaviour
- Current increases with pressure — also correct (more gas molecules available)
- The 95% / P=77.76 kPa point (114.95 µA) is an outlier — ~2× other 95% values
- Low-O₂ (21%) values are nearly pressure-independent → Knudsen regime dominates there

---

## 3. Model Parameters Used

### Geometry (back-calculated from data)

| Parameter | Symbol | Value | Unit | How determined |
|-----------|--------|-------|------|----------------|
| Temperature | T | **823** | K | Assumed (550 °C, typical SOFC sensor) |
| Microhole radius | a | **5** | µm = 5×10⁻⁶ m | Typical; validated by current magnitude |
| Diffusion length | L | **1499** | µm = 1.499×10⁻³ m | Back-calculated from I_obs at 21% O₂ |
| Molecular mass | M | **32** | g/mol | O₂ (fixed) |
| Reference diffusivity | D₀ | **0.181** | cm²/s | Chapman-Enskog (fixed) |
| Temp exponent | α | **1.75** | — | Chapman-Enskog (fixed) |

### How L was determined
Using the first measurement point (P = 56.89 kPa, O₂ = 21%, I_obs = 8.08 µA):

```
Deff × S / L  =  I_obs × R × T  /  (4 × F × P_Pa × |ln(1 − 0.21)|)
              =  1.0682 × 10⁻¹¹  m³/s

With a = 5 µm  →  S = π × (5×10⁻⁶)² = 7.854×10⁻¹¹ m²
→  L = S × Deff / (Deff×S/L) = 1.499×10⁻³ m  ≈ 1.5 mm
```

### Intermediate diffusion values at T = 823 K

| Quantity | Value | Meaning |
|----------|-------|---------|
| Knudsen Dₖ | 2.460×10⁻³ m²/s | O₂ bouncing off walls |
| Bulk Dᵦ (P=56.89 kPa) | 2.223×10⁻⁴ m²/s | O₂ colliding with other molecules |
| D_eff (P=56.89 kPa) | 2.039×10⁻⁴ m²/s | Combined (series) |

> Since Dᵦ ≪ Dₖ, **bulk diffusion is the bottleneck** — the microhole is wide enough that wall-bouncing (Knudsen) is not the limiting factor.

---

## 4. Ideal Model vs Measured: Full Comparison

All currents in µA. Geometry: a=5µm, L=1499µm, T=823K.

| # | P (kPa) | O₂ % | I_obs (µA) | I_ideal (µA) | Error (ideal) | Assessment |
|--:|--------:|-----:|-----------:|-------------:|--------------:|:----------:|
|  1 | 56.89 | 21 |  8.080 |  8.081 |   0.0% | ✅ Perfect |
|  2 | 56.89 | 40 | 21.270 | 17.512 | −17.7% | ⚠️ Moderate |
|  3 | 56.89 | 60 | 26.986 | 31.413 | +16.4% | ⚠️ Moderate |
|  4 | 56.89 | 80 | 53.510 | 55.176 |  +3.1% | ✅ Good |
|  5 | 56.89 | 95 | 59.760 | 102.702 | +71.9% | ❌ Large |
|  6 | 62.65 | 21 |  8.320 |  8.143 |  −2.1% | ✅ Good |
|  7 | 62.65 | 40 | 21.560 | 17.647 | −18.1% | ⚠️ Moderate |
|  8 | 62.65 | 60 | 27.301 | 31.654 | +15.9% | ⚠️ Moderate |
|  9 | 62.65 | 80 | 54.940 | 55.600 |  +1.2% | ✅ Good |
| 10 | 62.65 | 95 | 59.180 | 103.490 | +74.9% | ❌ Large |
| 11 | 63.71 | 21 |  9.011 |  8.154 |  −9.5% | ✅ Good |
| 12 | 63.71 | 40 | 22.560 | 17.669 | −21.7% | ⚠️ Moderate |
| 13 | 63.71 | 60 | 27.108 | 31.694 | +16.9% | ⚠️ Moderate |
| 14 | 63.71 | 80 | 57.900 | 55.670 |  −3.9% | ✅ Good |
| 15 | 63.71 | 95 | 67.480 | 103.621 | +53.6% | ❌ Large |
| 16 | 77.76 | 21 |  9.430 |  8.265 | −12.4% | ✅ Good |
| 17 | 77.76 | 40 | 23.780 | 17.911 | −24.7% | ⚠️ Moderate |
| 18 | 77.76 | 60 | 29.196 | 32.128 | +10.0% | ✅ Good |
| 19 | 77.76 | 80 | 56.400 | 56.431 |  +0.1% | ✅ Perfect |
| 20 | 77.76 | 95 | 114.950 | 105.039 |  −8.6% | ✅ Good |

**Summary (ideal model, no correction):**
| Metric | Value |
|--------|-------|
| Points ✅ within 15% | 10 / 20 = 50% |
| Points ⚠️ 15–50% | 7 / 20 = 35% |
| Points ❌ > 50% | 3 / 20 = 15% |
| Mean absolute error | 19.1% |
| Best match O₂ range | 21% and 80% |
| Worst match O₂ range | 95% (logarithm singularity) |

---

## 5. Calibration — Finding A and B

### Method
Using least-squares regression on all 20 data points:

```
1/D_eff_obs  =  A × (1/Dₖ)  +  B × (1/Dᵦ)
     Y       =  A × X₁      +  B × X₂
```

Where D_eff_obs is back-calculated from each I_obs measurement.

### Calibration Result

| Coefficient | Value | Interpretation |
|-------------|-------|----------------|
| **A** | **11.7310** | Knudsen resistance is ~11.7× larger than ideal model |
| **B** | **0.2227** | Bulk resistance is ~78% smaller than ideal model |
| C | 1.000 | Fixed (normalization, v1) |

| Fit Metric | Value | Interpretation |
|------------|-------|----------------|
| R² | 0.776 | Model explains 77.6% of variance |
| RMSE | 1.244×10⁻⁵ A = 12.44 µA | Average corrected error |
| MAE | 7.553×10⁻⁶ A = 7.55 µA | Median corrected error |

### What A and B tell us physically

**A = 11.73 (very high):**  
The real sensor behaves as if the microhole has a much higher Knudsen resistance than the ideal model predicts. This can mean:
- The effective radius is much smaller than measured (roughness, partial blockage)
- The microhole has an irregular shape (not a perfect cylinder)
- Surface adsorption effects significantly slow Knudsen transport

**B = 0.22 (less than 1):**  
The bulk diffusion resistance is *lower* than the ideal model — bulk transport is actually easier than predicted. This compensates for the large A: the A×Dₖ term dominates, and B reduces the bulk term to match the observed currents.

---

## 6. Corrected Model vs Measured

| # | P (kPa) | O₂ % | I_obs | I_ideal | I_corr | Ideal err | Corr err |
|--:|--------:|-----:|------:|--------:|-------:|----------:|---------:|
|  1 | 56.89 | 21 | 8.080 | 8.081 | 6.867 | 0.0% | 15.0% |
|  2 | 56.89 | 40 | 21.270 | 17.512 | 14.882 | 17.7% | 30.0% |
|  3 | 56.89 | 60 | 26.986 | 31.413 | 26.695 | 16.4% | **1.1%** |
|  4 | 56.89 | 80 | 53.510 | 55.176 | 46.888 | 3.1% | 12.4% |
|  5 | 56.89 | 95 | 59.760 | 102.702 | 87.275 | 71.9% | 46.0% |
|  6 | 62.65 | 21 | 8.320 | 8.143 | 7.432 | 2.1% | 10.7% |
|  7 | 62.65 | 40 | 21.560 | 17.647 | 16.106 | 18.2% | 25.3% |
|  8 | 62.65 | 60 | 27.301 | 31.654 | 28.890 | 15.9% | **5.8%** |
|  9 | 62.65 | 80 | 54.940 | 55.600 | 50.744 | 1.2% | 7.6% |
| 10 | 62.65 | 95 | 59.180 | 103.490 | 94.452 | 74.9% | 59.6% |
| 11 | 63.71 | 21 | 9.011 | 8.154 | 7.534 | 9.5% | 16.4% |
| 12 | 63.71 | 40 | 22.560 | 17.669 | 16.326 | 21.7% | 27.6% |
| 13 | 63.71 | 60 | 27.108 | 31.694 | 29.285 | 16.9% | **8.0%** |
| 14 | 63.71 | 80 | 57.900 | 55.670 | 51.439 | 3.9% | 11.2% |
| 15 | 63.71 | 95 | 67.480 | 103.621 | 95.746 | 53.6% | 41.9% |
| 16 | 77.76 | 21 | 9.430 | 8.265 | 8.825 | 12.4% | **6.4%** |
| 17 | 77.76 | 40 | 23.780 | 17.911 | 19.124 | 24.7% | 19.6% |
| 18 | 77.76 | 60 | 29.196 | 32.128 | 34.303 | 10.0% | 17.5% |
| 19 | 77.76 | 80 | 56.400 | 56.431 | 60.253 | 0.1% | 6.8% |
| 20 | 77.76 | 95 | 114.950 | 105.039 | 112.152 | 8.6% | **2.4%** |

**Improvement summary:**

| Metric | Ideal model | After A,B correction |
|--------|------------|----------------------|
| Mean abs error | 19.1% | 19.8% |
| Points < 15% error | 10/20 | 10/20 |
| R² | — | 0.776 |

> The correction with these A,B values does not uniformly improve all points. This indicates the A,B model (v1, C=1 fixed) may not be flexible enough for this sensor's non-linear behaviour across both pressure AND O₂ simultaneously.

---

## 7. Key Findings

### ✅ What the model gets right
1. **Order of magnitude** — model predictions are in the correct µA range
2. **Pressure trend** — current increases with pressure as expected
3. **O₂ trend** — current increases with O₂ concentration as expected  
4. **21% and 80% O₂** — model matches almost exactly without any correction
5. **Physics is correct** — the Knudsen + Bulk series diffusion model is the right framework

### ⚠️ Where the model struggles
1. **40% O₂** — consistently underpredicted (observed is ~25% higher than ideal)
2. **60% O₂** — consistently overpredicted (ideal is ~16% higher than observed)
3. **95% O₂** — largest errors due to logarithmic sensitivity `ln(1 − 0.95) = −2.996`
4. **A = 11.73** is unusually large — suggests the assumed geometry (L = 1.5 mm) or temperature (823 K) may need verification

### 🔧 Recommended next steps
1. **Verify L (diffusion length)** — measure the actual physical length of your microhole
2. **Verify T (temperature)** — confirm operating temperature at each measurement
3. **Add more experiments at 40–70% O₂** — this is where the model deviates most
4. **Try C ≠ 1** — allow C to float; a 3-parameter fit may improve R² significantly
5. **Check the 95% outlier at P=77.76 kPa** (114.95 µA vs ~60 µA at lower pressures) — may be a measurement artefact

---

## 8. How to Enter This Data in the App

1. Go to **http://localhost:5001/calibration**
2. Set geometry: `a = 5e-6 m`, `L = 1499e-6 m` (= 0.001499 m)
3. Enter all 20 experiment rows (see `values.md` for the exact numbers to paste)
4. Click **⚡ Calibrate** → get A = 11.73, B = 0.22
5. Go to **Analysis** page to see the fit charts
6. Use **Prediction** page with A = 11.73, B = 0.22 for new conditions

---

## 9. Glossary

| Term | Meaning |
|------|---------|
| I_obs | Current actually measured by the sensor (µA) |
| I_ideal | Current predicted by pure physics equations (no correction) |
| I_corr | Current predicted after applying A, B correction |
| Dₖ | Knudsen diffusion — O₂ bouncing off hole walls |
| Dᵦ | Bulk diffusion — O₂ colliding with other gas molecules |
| D_eff | Effective combined diffusion (series: 1/Deff = 1/Dk + 1/Db) |
| A | Correction weight for Knudsen term |
| B | Correction weight for Bulk diffusion term |
| R² | Goodness of fit (1.0 = perfect, 0 = no better than mean) |
| RMSE | Root-mean-square error in predicted current |
| MAE | Mean absolute error in predicted current |
