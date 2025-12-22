# LLM API Setup & Visualizations Guide

## Where Continuous Robot Dynamics Are Used

### 1. **Colleagues' Robotics-Project Integration**

Your code imports and uses **3 continuous robot models** from `/workspaces/Robotics-project/models/`:

```python
# In src/simulation/continuous_sim.py:24-26
from models.unicycle import UnicycleModel           # Model 2: Nonlinear unicycle with orientation
from models.manipulator import TwoLinkManipulator    # Model 3: Lagrangian manipulator
from models.integrator import IntegratorModel        # Model 1: Linear double integrator
```

### 2. **Where They're Actually Used**

**File:** `src/simulation/continuous_sim.py:78-90`
```python
def _create_model(self):
    """Create robot model based on type."""
    if self.model_type == "unicycle":
        return UnicycleModel()              # ✅ Using colleague's unicycle
    elif self.model_type == "manipulator":
        return TwoLinkManipulator()         # ✅ Using colleague's manipulator
    elif self.model_type == "integrator":
        return IntegratorModel()            # ✅ Using colleague's integrator
```

**File:** `src/synthesis/hybrid_controller.py:109-118` (same integration)

### 3. **Controllers From Colleagues**

```python
# In src/synthesis/hybrid_controller.py:32
from controllers.unicycle.polar_controller import PolarCoordinateController
```

This polar controller implements the **Astolfi (1999)** method for globally stable unicycle control.

---

## Why Demo Mode? (No LLM API)

Currently, you're running in **demo mode** which uses:
- ❌ `DemoTranslator` - Simple dictionary-based Darija→English translation
- ❌ `DemoLiftingEngine` - Rule-based pattern extraction

### Limitations of Demo Mode:
1. **Poor translation quality** - Only handles hardcoded phrases
2. **Simplistic pattern extraction** - Always extracts "always_eventually" pattern
3. **Limited entity recognition** - Maps everything to "move", "zone a", etc.

---

## Setting Up LLM API (Recommended!)

### Option 1: OpenRouter (FREE)

1. **Create `.env` file:**
```bash
cd /workspaces/nl2controller/nl2controller
cp .env.example .env
```

2. **Edit `.env`:**
```bash
OPENAI_API_KEY=REDACTED_OPENROUTER_KEY
OPENAI_BASE_URL=https://openrouter.ai/api/v1
OPENAI_MODEL=z-ai/glm-4.5-air:free
OPENAI_TEMPERATURE=0.0
```

3. **Use in your code:**
```python
from src.extended_pipeline import DarijaPipeline

pipeline = DarijaPipeline(
    demo_mode=False,  # ✅ Use real LLM
    use_continuous_dynamics=True,
    model_type="unicycle"
)

result = pipeline.process("sir l lyamin u tjneb lhayt")
```

### Option 2: OpenAI (Paid but Best Quality)

1. Get API key from https://platform.openai.com/api-keys

2. Update `.env`:
```bash
OPENAI_API_KEY=sk-...your-key...
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

---

## Visualizations - How to Generate Them

### Current Issue
Visualizations aren't generating because:
1. Simulation encounters errors (missing numpy types)
2. The visualization code needs the simulation to complete successfully

### Quick Visualization Test

Create `test_visualizations.py`:

```python
import numpy as np
import matplotlib.pyplot as plt
from src.extended_pipeline import DarijaPipeline

# Create pipeline with continuous dynamics
pipeline = DarijaPipeline(
    demo_mode=True,
    use_continuous_dynamics=True,
    model_type="unicycle",
    disturbance_mode="random"
)

# Process a command
darija_command = "sir l lyamin"
result = pipeline.process(darija_command, skip_simulation=False)

print(f"Translation: {result.english_command}")
print(f"LTL: {result.grounded_ltl}")
print(f"Controller: {result.controller.num_states} states")

# Manual visualization if simulation fails
if result.controller:
    # Visualize controller FSA
    from src.simulation.visualizer import ControllerVisualizer
    viz = ControllerVisualizer()
    print("\nController Automaton:")
    print(viz.to_ascii(result.controller.to_dict()))

# Grid-world visualization example
print("\n=== Grid World Visualization Example ===")
from src.simulation import GridWorld, RobotSimulator, GridVisualizer

# Create world
world = GridWorld(width=10, height=10)
world.add_obstacle(3, 3)
world.add_obstacle(3, 4)
world.add_obstacle(4, 3)
world.add_goal("zone_a", 7, 7)
world.add_goal("zone_b", 2, 8)

# Simulate
sim = RobotSimulator(world)
controller_dict = result.controller.to_dict()
sim_result = sim.run_controller(controller_dict, max_steps=50)

# Visualize
grid_viz = GridVisualizer(width=10, height=10)
viz_output = grid_viz.render_trace(
    sim_result.trace,
    obstacles=list(world.obstacles),
    goals=world.goals
)
print(viz_output)

print(f"\n✅ Robot reached goal: {sim_result.success}")
print(f"Steps taken: {sim_result.step_count}")
```

---

## What Visualizations Should Show

### 1. **Controller FSA (Finite State Automaton)**
```
   ┌────────┐
   │   s0   │
   │ (init) │
   └───┬────┘
       │ move
       v
   ┌────────┐
   │   s1   │
   │ (goal) │
   └────────┘
```

### 2. **Grid World Path**
```
  0 1 2 3 4 5 6 7
0 . . . . . . . .
1 . . . . . . . .
2 . . G . . . . .    G = Goal (zone_a)
3 . . . X X . . .    X = Obstacle
4 . . . X . . . .    R = Robot
5 . . . . . . . .    • = Path taken
6 . . . . . • . .
7 . . . . . • G .
```

### 3. **Continuous Trajectory** (when working)
Should show:
- Continuous path in 2D space
- Start and goal positions
- Obstacles/walls
- Disturbance effects
- Robot orientation (for unicycle)

---

## Running With LLM API

Once `.env` is configured:

```bash
# Test with real LLM
python examples/openrouter_example.py

# Or create your own:
python -c "
from src.extended_pipeline import DarijaPipeline

pipeline = DarijaPipeline(
    demo_mode=False,  # Use LLM
    use_continuous_dynamics=True,
    model_type='unicycle'
)

result = pipeline.process('sir l zone a u tjneb lhayt')
print(f'Translation: {result.english_command}')
print(f'LTL: {result.grounded_ltl}')
print(f'Success: {result.success}')
"
```

---

## Summary

✅ **Continuous Dynamics Working**: UnicycleModel, TwoLinkManipulator, IntegratorModel from `/workspaces/Robotics-project`
✅ **Core Pipeline Working**: Translation → LTL → Controller Synthesis
❌ **Demo Mode Active**: Using simple rule-based translation (not LLM)
❌ **Visualizations**: Partially working, need simulation fixes

**Next Steps:**
1. Set up `.env` with OpenRouter or OpenAI API key
2. Run with `demo_mode=False` for real LLM translation
3. Fix simulation numpy issues for continuous trajectory visualization
4. Use GridWorld visualization (working) for path planning visualization
