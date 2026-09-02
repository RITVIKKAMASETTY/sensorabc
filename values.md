# values.md — Ready-to-Use Numbers for SensorCalib App

Copy these values directly into the app at **http://localhost:5001**

---

## Geometry & Gas Parameters
*(Enter these once on the Calibration page — same for all experiments)*

| Field | Value | Unit |
|-------|-------|------|
| Radius (a) | `5e-6` | m |
| Length (L) | `1499e-6` | m |
| Molecular Mass (M) | `32` | g/mol |
| D₀ | `0.181` | cm²/s |
| α (alpha) | `1.75` | — |

---

## Calculator Page
*(http://localhost:5001 — enter one condition at a time)*

| Field | Value | Unit |
|-------|-------|------|
| Temperature | `823` | K |
| Pressure | `0.5615` | atm |
| O₂ % | `21` | % |
| Radius | `5e-6` | m |
| Length | `1499e-6` | m |

> Change Pressure and O₂ to explore different conditions (see table below for P conversions).

---

## Pressure Conversion (kPa → atm)

| P measured (kPa) | P for app (atm) |
|-----------------:|----------------:|
| 56.89 | `0.5615` |
| 62.65 | `0.6183` |
| 63.71 | `0.6288` |
| 77.76 | `0.7675` |

---

## Calibration Page — All 20 Experiments
*(http://localhost:5001/calibration — add 20 rows)*

> **Note:** I_obs must be in Amperes (A), not µA. Multiply µA × 1e-6.
> **T = 823 K** for all rows.

| # | T (K) | P (atm) | O₂ (%) | I_obs (A) | I_obs (µA) for reference |
|--:|------:|--------:|-------:|----------:|-------------------------:|
|  1 | 823 | 0.5615 | 21 | `8.08e-6` | 8.08 µA |
|  2 | 823 | 0.5615 | 40 | `2.127e-5` | 21.27 µA |
|  3 | 823 | 0.5615 | 60 | `2.6986e-5` | 26.986 µA |
|  4 | 823 | 0.5615 | 80 | `5.351e-5` | 53.51 µA |
|  5 | 823 | 0.5615 | 95 | `5.976e-5` | 59.76 µA |
|  6 | 823 | 0.6183 | 21 | `8.32e-6` | 8.32 µA |
|  7 | 823 | 0.6183 | 40 | `2.156e-5` | 21.56 µA |
|  8 | 823 | 0.6183 | 60 | `2.7301e-5` | 27.301 µA |
|  9 | 823 | 0.6183 | 80 | `5.494e-5` | 54.94 µA |
| 10 | 823 | 0.6183 | 95 | `5.918e-5` | 59.18 µA |
| 11 | 823 | 0.6288 | 21 | `9.011e-6` | 9.011 µA |
| 12 | 823 | 0.6288 | 40 | `2.256e-5` | 22.56 µA |
| 13 | 823 | 0.6288 | 60 | `2.7108e-5` | 27.108 µA |
| 14 | 823 | 0.6288 | 80 | `5.79e-5` | 57.9 µA |
| 15 | 823 | 0.6288 | 95 | `6.748e-5` | 67.48 µA |
| 16 | 823 | 0.7675 | 21 | `9.43e-6` | 9.43 µA |
| 17 | 823 | 0.7675 | 40 | `2.378e-5` | 23.78 µA |
| 18 | 823 | 0.7675 | 60 | `2.9196e-5` | 29.196 µA |
| 19 | 823 | 0.7675 | 80 | `5.64e-5` | 56.4 µA |
| 20 | 823 | 0.7675 | 95 | `1.1495e-4` | 114.95 µA |

---

## Calibration Result (pre-computed)
*(These are the A, B values the app will find after clicking Calibrate)*

| Coefficient | Value |
|-------------|-------|
| **A** | `11.7310` |
| **B** | `0.2227` |
| C | `1.0000` (fixed) |
| R² | `0.776` |
| RMSE | `1.244e-5 A` = 12.44 µA |
| MAE | `7.553e-6 A` = 7.55 µA |

---

## Prediction Page — Example Conditions
*(http://localhost:5001/prediction — use A=11.7310, B=0.2227)*

### Predict at standard air (21% O₂, atmospheric pressure)
| Field | Value |
|-------|-------|
| A | `11.7310` |
| B | `0.2227` |
| T | `823` K |
| P | `0.5615` atm |
| O₂ | `21` % |
| a | `5e-6` m |
| L | `1499e-6` m |

### Predict at high O₂ (80%), higher pressure
| Field | Value |
|-------|-------|
| A | `11.7310` |
| B | `0.2227` |
| T | `823` K |
| P | `0.7675` atm |
| O₂ | `80` % |
| a | `5e-6` m |
| L | `1499e-6` m |

---

## Sensitivity Page — Suggested Sweeps
*(http://localhost:5001/sensitivity)*

### Sweep 1: O₂ effect (most interesting for a sensor)
| Setting | Value |
|---------|-------|
| Vary | O₂ % |
| From | `5` |
| To | `95` |
| Points | `100` |
| T (base) | `823` K |
| P (base) | `0.5615` atm |
| a (base) | `5e-6` m |
| L (base) | `1499e-6` m |

### Sweep 2: Pressure effect
| Setting | Value |
|---------|-------|
| Vary | Pressure |
| From | `0.5` |
| To | `0.9` |
| Points | `80` |
| O₂ (base) | `21` % |
| T (base) | `823` K |

### Sweep 3: Temperature effect
| Setting | Value |
|---------|-------|
| Vary | Temperature |
| From | `600` |
| To | `1100` |
| Points | `100` |
| O₂ (base) | `21` % |
| P (base) | `0.5615` atm |

---

## CSV File for Bulk Import (Calibration page → ⬆ CSV)

Save the following as `sensor_data.csv` and upload it:

```
T,P,O2,I_obs
823,0.5615,21,8.08e-6
823,0.5615,40,2.127e-5
823,0.5615,60,2.6986e-5
823,0.5615,80,5.351e-5
823,0.5615,95,5.976e-5
823,0.6183,21,8.32e-6
823,0.6183,40,2.156e-5
823,0.6183,60,2.7301e-5
823,0.6183,80,5.494e-5
823,0.6183,95,5.918e-5
823,0.6288,21,9.011e-6
823,0.6288,40,2.256e-5
823,0.6288,60,2.7108e-5
823,0.6288,80,5.79e-5
823,0.6288,95,6.748e-5
823,0.7675,21,9.43e-6
823,0.7675,40,2.378e-5
823,0.7675,60,2.9196e-5
823,0.7675,80,5.64e-5
823,0.7675,95,1.1495e-4
```
