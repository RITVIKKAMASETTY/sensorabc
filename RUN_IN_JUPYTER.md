# Running SensorCalib in Jupyter Notebook

## Step 1 — Install dependencies (run once)

Paste this in a cell and run it:

```python
import subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "install",
                "flask", "numpy", "scipy", "scikit-learn"], check=True)
print("✅ All packages installed.")
```

---

## Step 2 — Change directory to the project folder

```python
import os
os.chdir(r"/Volumes/Untitled/untitled folder 22")   # ← update this path if needed
print("Working directory:", os.getcwd())
```

---

## Step 3 — Start the app (paste and run this single cell)

```python
import threading
from app import app

PORT = 5001

def run():
    app.run(host="0.0.0.0", port=PORT, debug=False, use_reloader=False)

t = threading.Thread(target=run, daemon=True)
t.start()

from IPython.display import display, HTML
display(HTML(f"""
<div style="
    background:#0e1729;color:#22d3ee;padding:1.2rem 1.5rem;
    border-radius:10px;border:1px solid #22d3ee;font-family:monospace;
    font-size:1rem;margin-top:0.5rem;display:inline-block;">
  ⚗ SensorCalib is running →
  <a href='http://localhost:{PORT}' target='_blank'
     style='color:#34d399;font-weight:700;text-decoration:none;'>
    http://localhost:{PORT}
  </a>
</div>
"""))
print(f"\n✅ App is running at http://localhost:{PORT}")
print("Keep this cell running. Open the link in your browser.")
```

> **The app stays alive as long as the notebook kernel is running.**  
> Click the link above (or open `http://localhost:5001` in your browser).

---

## Step 4 — Stop the app

Simply **restart the kernel** (`Kernel → Restart`) or shut down the notebook.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `Port 5001 already in use` | Change `PORT = 5001` to `5002` or any free port |
| `ModuleNotFoundError: flask` | Re-run Step 1 |
| `No module named 'app'` | Make sure Step 2 ran with the correct folder path |
| Page doesn't load | Wait 2 seconds after running Step 3, then refresh |

---

## Full project structure (for reference)

```
untitled folder 22/
├── app.py              ← Flask app
├── physics.py          ← All physics equations
├── calibration.py      ← A/B regression calibration
├── static/
│   ├── style.css
│   └── main.js
├── templates/
│   ├── base.html
│   ├── index.html      ← Calculator (main page)
│   ├── calibration.html
│   ├── analysis.html
│   ├── sensitivity.html
│   └── prediction.html
└── data/               ← Calibration results saved here
```
