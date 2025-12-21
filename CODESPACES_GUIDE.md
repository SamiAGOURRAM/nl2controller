# 🚀 GitHub Codespaces Setup Guide

This guide shows how to test the Objective 2 integration in GitHub Codespaces.

## Prerequisites

- GitHub account
- Both repositories pushed to GitHub:
  - Your `nl2controller` repository
  - Colleagues' `Robotics-project` repository (already public)

---

## Step 1: Push Your Code to GitHub

### 1a. Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `nl2controller`
3. Description: "NL2Controller with Objective 2 Integration"
4. Public or Private (your choice)
5. Click "Create repository"

### 1b. Push Your Code

```bash
cd /c/Users/HMITT/Documents/nl2controller

# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit
git commit -m "Add Objective 2 integration with continuous dynamics

- Added HybridController for two-layer control
- Added ContinuousSimulator for real robot models
- Integrated colleagues' Robotics-project
- Support for all 3 models (unicycle, manipulator, integrator)
- Disturbance handling (random, worst-case, none)
- Complete documentation and examples"

# Add remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/nl2controller.git

# Push
git branch -M main
git push -u origin main
```

---

## Step 2: Launch Codespaces

### 2a. Open Codespaces

1. Go to your GitHub repository: `https://github.com/YOUR_USERNAME/nl2controller`
2. Click the green **"Code"** button
3. Click the **"Codespaces"** tab
4. Click **"Create codespace on main"**

### 2b. Wait for Setup

Codespaces will automatically:
- ✅ Create a container with Python 3.12
- ✅ Clone your `nl2controller` repository to `/workspaces/nl2controller`
- ✅ Clone colleagues' `Robotics-project` to `/workspaces/Robotics-project`
- ✅ Install all dependencies
- ✅ Set up Python path

**This takes ~2-3 minutes.**

You'll see output like:
```
========================================
Setting up Objective 2 Integration
========================================
Cloning Robotics-project...
✅ Robotics-project cloned
✅ Dependencies installed
✅ Setup complete!
========================================
```

---

## Step 3: Test the Integration

### Quick Test

In the Codespaces terminal:

```bash
cd /workspaces/nl2controller/nl2controller
python examples/quick_objective2_test.py
```

**Expected output:**
```
✅ ✅ ✅  TEST PASSED!  ✅ ✅ ✅

Objective 2 integration is working!

What's working:
  1. ✅ Darija → English translation
  2. ✅ English → LTL formalization
  3. ✅ LTL → Controller synthesis
  4. ✅ Continuous dynamics simulation (Model 2: Unicycle)
  5. ✅ Disturbance handling
  6. ✅ Visualization

✅ Visualization saved: objective2_continuous_result.png
```

### View Visualization

In Codespaces:

1. **Navigate to file**: Click `objective2_continuous_result.png` in the file explorer
2. **View image**: Codespaces will display the image
3. **Download**: Right-click → Download (if you want local copy)

### Test All Models

```bash
# Unicycle (Model 2)
python examples/objective2_demo.py --model unicycle

# Manipulator (Model 3)
python examples/objective2_demo.py --model manipulator

# Integrator (Model 1)
python examples/objective2_demo.py --model integrator

# All models
python examples/objective2_demo.py --model all
```

---

## Step 4: Run Your Own Tests

### Create a Test Script

Create `test_my_command.py`:

```python
from src.extended_pipeline import DarijaPipeline

# Create pipeline
pipeline = DarijaPipeline(
    demo_mode=True,
    use_continuous_dynamics=True,
    model_type="unicycle",
    disturbance_mode="random"
)

# Test your Darija command
darija_command = "sir l lyamin u tjneb lhayt"  # Change this!
result = pipeline.process(darija_command)

# Print results
print("=" * 60)
print(f"Input (Darija): {darija_command}")
print(f"Translation: {result.english_command}")
print(f"LTL: {result.grounded_ltl}")
print(f"Controller: {result.controller.num_states} states")
print(f"Success: {result.success}")
print(f"Visualization: {result.grid_visualization}")
print("=" * 60)
```

Run it:
```bash
python test_my_command.py
```

---

## Directory Structure in Codespaces

After setup, your Codespaces will have:

```
/workspaces/
├── nl2controller/              ← Your repository
│   ├── nl2controller/
│   │   ├── src/
│   │   │   ├── synthesis/
│   │   │   │   ├── hybrid_controller.py    ← NEW
│   │   │   │   └── ...
│   │   │   ├── simulation/
│   │   │   │   ├── continuous_sim.py       ← NEW
│   │   │   │   └── ...
│   │   │   └── extended_pipeline.py        ← UPDATED
│   │   ├── examples/
│   │   │   ├── quick_objective2_test.py    ← NEW
│   │   │   └── objective2_demo.py          ← NEW
│   │   └── ...
│   └── .devcontainer/
│       ├── devcontainer.json
│       └── setup.sh
│
└── Robotics-project/           ← Colleagues' repository (auto-cloned)
    ├── models/
    │   ├── unicycle.py
    │   ├── manipulator.py
    │   └── integrator.py
    ├── symbolic/
    │   └── grid_abstraction.py
    ├── controllers/
    │   └── polar.py
    └── sim/
        └── simulator.py
```

---

## Troubleshooting in Codespaces

### Issue: "Robotics-project not found"

**Check if cloned:**
```bash
ls /workspaces
# Should show: nl2controller  Robotics-project
```

**If missing, clone manually:**
```bash
cd /workspaces
git clone https://github.com/mahmoudmaftah/Robotics-project.git
```

### Issue: "Module not found"

**Check Python path:**
```bash
echo $PYTHONPATH
# Should include: /workspaces/nl2controller/nl2controller
```

**If not set:**
```bash
export PYTHONPATH="/workspaces/nl2controller/nl2controller:$PYTHONPATH"
```

### Issue: Import errors

**Reinstall dependencies:**
```bash
cd /workspaces/nl2controller/nl2controller
pip install -r requirements.txt
```

### Issue: Can't see visualization

**Open image in Codespaces:**
1. File Explorer → Find `objective2_continuous_result.png`
2. Click to view
3. Or download: Right-click → Download

---

## Advanced: Custom Configuration

### Modify Robot Model

Edit your test script:
```python
# Use different model
pipeline = DarijaPipeline(
    demo_mode=True,
    use_continuous_dynamics=True,
    model_type="manipulator",  # ← Change this
    disturbance_mode="worst_case"  # ← Change this
)
```

### Modify Disturbances

```python
# No disturbances (smooth trajectory)
pipeline = DarijaPipeline(
    demo_mode=True,
    use_continuous_dynamics=True,
    disturbance_mode="none"
)

# Worst-case disturbances (maximum deviation)
pipeline = DarijaPipeline(
    demo_mode=True,
    use_continuous_dynamics=True,
    disturbance_mode="worst_case"
)
```

### Compare Grid-World vs Continuous

```python
# Grid-world (old)
pipeline_grid = DarijaPipeline(
    demo_mode=True,
    use_continuous_dynamics=False
)
result_grid = pipeline_grid.process("sir l lyamin")

# Continuous (new)
pipeline_cont = DarijaPipeline(
    demo_mode=True,
    use_continuous_dynamics=True
)
result_cont = pipeline_cont.process("sir l lyamin")

# Compare
print("Grid-world simulation:", result_grid.simulation_result)
print("Continuous simulation:", result_cont.simulation_result)
```

---

## Development Workflow in Codespaces

### 1. Make Changes

Edit files in Codespaces (VS Code interface).

### 2. Test Locally

```bash
python examples/quick_objective2_test.py
```

### 3. Commit & Push

```bash
git add .
git commit -m "Your commit message"
git push
```

### 4. Changes Automatically Saved

Codespaces syncs with your GitHub repository.

---

## Cost & Limits

### Free Tier

- **60 hours/month** free for personal accounts
- **2-core machine** (enough for this project)

### Tips to Save Hours

1. **Stop Codespace** when not using:
   - Codespaces → ⋯ → Stop codespace

2. **Auto-stop**: Codespaces stops after 30 min of inactivity (default)

3. **Delete when done**: Delete codespace to free resources

---

## Files to Commit

Before pushing to GitHub, make sure these files are included:

```bash
git add .devcontainer/devcontainer.json
git add .devcontainer/setup.sh
git add src/synthesis/hybrid_controller.py
git add src/simulation/continuous_sim.py
git add src/extended_pipeline.py
git add examples/quick_objective2_test.py
git add examples/objective2_demo.py
git add CODESPACES_GUIDE.md
git add README_INTEGRATION.md
git add INTEGRATION_SUMMARY.md
git add OBJECTIVE2_INTEGRATION_COMPLETE.md

git commit -m "Add Codespaces configuration and integration files"
git push
```

---

## Quick Reference

| Task | Command |
|------|---------|
| **Open terminal** | Click "Terminal" in top menu |
| **Navigate to project** | `cd /workspaces/nl2controller/nl2controller` |
| **Quick test** | `python examples/quick_objective2_test.py` |
| **All models** | `python examples/objective2_demo.py --model all` |
| **View image** | Click `objective2_continuous_result.png` in explorer |
| **Check structure** | `ls /workspaces` |
| **Stop Codespace** | Codespaces menu → Stop |

---

## Success Criteria

✅ Setup completes without errors
✅ `ls /workspaces` shows both repositories
✅ Quick test passes
✅ Visualization image generated
✅ Image shows curved trajectory (not grid)

---

## Next Steps

1. ✅ Push code to GitHub
2. ✅ Launch Codespaces
3. ✅ Run quick test
4. ✅ View visualization
5. ✅ Test all models
6. ✅ Create demo for presentation

---

## Support

If you encounter issues:

1. Check [INTEGRATION_SUMMARY.md](INTEGRATION_SUMMARY.md)
2. Check [OBJECTIVE2_INTEGRATION_COMPLETE.md](OBJECTIVE2_INTEGRATION_COMPLETE.md)
3. Run setup script manually: `bash .devcontainer/setup.sh`
4. Check Codespaces logs in terminal

Good luck! 🚀
