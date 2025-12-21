# ⚡ Quick Start - Testing & Visualization

## 🏠 Local Testing (Windows)

### 1. Quick Test
```bash
cd /c/Users/HMITT/Documents/nl2controller/nl2controller
python examples/quick_objective2_test.py
```

### 2. View Visualization
```bash
start objective2_continuous_result.png
```

### 3. Test All Models
```bash
python examples/objective2_demo.py --model all
```

---

## ☁️ GitHub Codespaces Testing

### 1. Launch Codespaces

1. Push to GitHub: `git push origin main`
2. Go to GitHub repo → **Code** → **Codespaces** → **Create codespace**
3. Wait 2-3 minutes for setup

### 2. Test in Codespaces

```bash
cd /workspaces/nl2controller/nl2controller
python examples/quick_objective2_test.py
```

### 3. View Visualization

- File Explorer → Click `objective2_continuous_result.png`
- Right-click → Download (optional)

---

## 📊 What You'll See

### Terminal Output
```
✅ ✅ ✅  TEST PASSED!  ✅ ✅ ✅

What's working:
  1. ✅ Darija → English translation
  2. ✅ English → LTL formalization
  3. ✅ LTL → Controller synthesis
  4. ✅ Continuous dynamics (Model 2: Unicycle)
  5. ✅ Disturbance handling
  6. ✅ Visualization

✅ Visualization saved: objective2_continuous_result.png
```

### Visualization (4 Plots)

1. **Trajectory** - Curved path (not grid-aligned) ✅
2. **State Evolution** - Smooth continuous states ✅
3. **Control Inputs** - Respects bounds ✅
4. **Distance to Target** - Decreasing over time ✅

---

## 🧪 Test Different Models

```bash
# Model 1: Double Integrator
python examples/objective2_demo.py --model integrator

# Model 2: Unicycle (default)
python examples/objective2_demo.py --model unicycle

# Model 3: Two-Link Manipulator
python examples/objective2_demo.py --model manipulator
```

---

## 🐍 Use in Your Code

```python
from src.extended_pipeline import DarijaPipeline

# Create pipeline
pipeline = DarijaPipeline(
    demo_mode=True,
    use_continuous_dynamics=True,
    model_type="unicycle",  # or "manipulator" or "integrator"
    disturbance_mode="random"  # or "worst_case" or "none"
)

# Process command
result = pipeline.process("sir l lyamin u tjneb lhayt")

# Check results
if result.success:
    print(f"Translation: {result.english_command}")
    print(f"LTL: {result.grounded_ltl}")
    print(f"Visualization: {result.grid_visualization}")
```

---

## 🔧 Troubleshooting

### Local: Numpy DLL Error
```bash
pip uninstall numpy
pip install numpy --force-reinstall
```

### Codespaces: Repo Not Found
```bash
cd /workspaces
git clone https://github.com/mahmoudmaftah/Robotics-project.git
```

### Both: Check Directory Structure
```bash
# Local
ls /c/Users/HMITT/Documents/
# Should show: nl2controller  Robotics-project

# Codespaces
ls /workspaces
# Should show: nl2controller  Robotics-project
```

---

## 📁 Files Created

Integration files (what I added):
- ✅ `src/synthesis/hybrid_controller.py`
- ✅ `src/simulation/continuous_sim.py`
- ✅ `examples/quick_objective2_test.py`
- ✅ `examples/objective2_demo.py`
- ✅ Documentation: `README_INTEGRATION.md`, `INTEGRATION_SUMMARY.md`

Modified files:
- ✅ `src/extended_pipeline.py` (added continuous dynamics support)

Codespaces files:
- ✅ `.devcontainer/devcontainer.json`
- ✅ `.devcontainer/setup.sh`

---

## ✅ Success Checklist

- [ ] Test runs without errors
- [ ] Output says "TEST PASSED"
- [ ] Image file created: `objective2_continuous_result.png`
- [ ] Image shows **curved** trajectory (not grid-aligned)
- [ ] Image shows 4 plots (trajectory, states, controls, distance)
- [ ] Control inputs respect bounds (visible in plot)

---

## 📚 Full Documentation

- **Quick Start**: This file (you are here!)
- **Integration Summary**: [INTEGRATION_SUMMARY.md](INTEGRATION_SUMMARY.md)
- **Codespaces Guide**: [CODESPACES_GUIDE.md](CODESPACES_GUIDE.md)
- **Complete Guide**: [OBJECTIVE2_INTEGRATION_COMPLETE.md](OBJECTIVE2_INTEGRATION_COMPLETE.md)

---

## 🎯 Next Steps

1. **Local**: Run `python examples/quick_objective2_test.py`
2. **View**: Open `objective2_continuous_result.png`
3. **Codespaces**: Follow [CODESPACES_GUIDE.md](CODESPACES_GUIDE.md)
4. **Integrate**: Use in your code (example above)

**Objective 2 Status: 100% Complete** 🎉
