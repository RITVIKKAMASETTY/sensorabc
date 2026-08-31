# ⚗ Running SensorCalib in Jupyter

## Easiest way — use the ready-made notebook

A notebook called **`run_app.ipynb`** is already in the project folder.

```
Step 1:  Open run_app.ipynb in Jupyter
Step 2:  Click  Kernel → Restart & Run All
Step 3:  Click the green button that appears → app opens in your browser
Step 4:  Keep the notebook running while you use the app
```

That's it. The notebook handles everything automatically.

---

## If you prefer to do it manually (3 cells)

Open a **new notebook**, paste and run each cell:

### Cell 1 — Install packages *(once only)*
```python
import subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "install",
                "--quiet", "flask", "numpy", "scipy", "scikit-learn"])
print("✅ Done")
```

### Cell 2 — Go to the project folder
```python
import os
os.chdir(r"/Volumes/Untitled/untitled folder 22")
print("Folder:", os.getcwd())
```

> ⚠️ Change the path above if your folder is in a different location.

### Cell 3 — Start the app
```python
import threading, time
from app import app

def run():
    app.run(host="0.0.0.0", port=5001, debug=False, use_reloader=False)

threading.Thread(target=run, daemon=True).start()
time.sleep(1.5)
print("✅  Open in browser →  http://localhost:5001")
```

Then open **http://localhost:5001** in your browser.

---

## Stopping the app

| Method | How to stop |
|---|---|
| Notebook | Kernel → Restart Kernel |
| Terminal | Press `Ctrl + C` |

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `Port 5001 already in use` | Change `port=5001` to `port=5002` in Cell 3 |
| `ModuleNotFoundError: flask` | Re-run Cell 1 |
| `No module named 'app'` | Re-run Cell 2 with the correct folder path |
| App opens but page is blank | Wait 2 seconds then refresh the browser |
| `run_app.ipynb` not found | Make sure Jupyter is opened from the project folder |

---

## How to open Jupyter from the right folder

**Mac Terminal:**
```bash
cd "/Volumes/Untitled/untitled folder 22"
jupyter notebook
```

Or open JupyterLab:
```bash
cd "/Volumes/Untitled/untitled folder 22"
jupyter lab
```

Then double-click `run_app.ipynb` in the file browser on the left.
