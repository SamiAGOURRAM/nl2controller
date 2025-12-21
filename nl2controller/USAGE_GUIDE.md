# NL2Controller Usage Guide

## 1. LLM API Requirements

### Do you need an LLM API?

**Yes, for production use** - but there are alternatives for testing:

#### Option 1: Real LLM API (Recommended for Production)
```python
from nl2controller.src.config import OpenAIConfig
from nl2controller.src.pipeline import NL2ControllerPipeline

# Configure with OpenAI
config = OpenAIConfig(
    api_key="sk-your-key-here",
    model="gpt-4o-mini",
    base_url="https://api.openai.com/v1"
)

pipeline = NL2ControllerPipeline(
    vocabulary_path="data/robot_vocabulary.json",
    openai_config=config
)
```

**Supports any OpenAI-compatible API:**
- OpenAI: `https://api.openai.com/v1`
- Azure OpenAI: `https://<resource>.openai.azure.com/`
- Ollama (local): `http://localhost:11434/v1`
- vLLM (local): `http://localhost:8000/v1`
- Together AI, Anyscale, etc.

#### Option 2: Mock/Test Engine (For Testing/Development)
```python
from nl2controller.src.lifting.engine import BaseLiftingEngine, LiftingResult, ExtractedEntity
from nl2controller.src.lifting.patterns import get_pattern

class TestLiftingEngine(BaseLiftingEngine):
    """Keyword-based lifting without LLM API."""
    
    def lift(self, nl_command: str) -> LiftingResult:
        # Simple keyword matching instead of LLM
        if "patrol" in nl_command.lower():
            pattern = get_pattern("always_eventually")
            entities = [ExtractedEntity(text="Zone A", placeholder="p1")]
            abstract_ltl = pattern.instantiate("p1")
            return LiftingResult(pattern=pattern, entities=entities, abstract_ltl=abstract_ltl)
        # ... more patterns
```

#### Option 3: Environment Variables
```bash
export OPENAI_API_KEY="sk-your-key"
export OPENAI_BASE_URL="https://api.openai.com/v1"  # optional
export OPENAI_MODEL="gpt-4o-mini"  # optional
```

Then create pipeline without explicit config:
```python
pipeline = NL2ControllerPipeline(vocabulary_path="data/robot_vocabulary.json")
# Will use environment variables automatically
```

---

## 2. Output and Visualization

### What does the output look like?

The pipeline produces multiple output formats:

#### A. Controller Automaton (ASCII Visualization)
```
╔══════════════════════════════════════╗
║         CONTROLLER AUTOMATON         ║
╠══════════════════════════════════════╣
║ States:                              ║
║   → ◉ s0_idle                        ║
║     ○ s1_moving                      ║
║     ○ s2_avoiding                    ║
║     ○ s3_goal                        ║
╠══════════════════════════════════════╣
║ Transitions:                         ║
║   s0_idle → s1_moving [move_forward] ║
║   s1_moving → s2_avoiding [turn_left] / obstacle ║
║   s1_moving → s3_goal [stop] / at_goal ║
╚══════════════════════════════════════╝
```

#### B. Grid World Visualization (Simulation)
```
┌─────────────────────────┐
│ .  .  .  .  .  .  .  G │
│ .  .  .  █  █  .  .  . │
│ .  .  .  █  █  .  .  . │
│ .  ·  ·  █  .  ·  ·  . │
│ .  ·  ·  .  .  .  .  . │
│ △  .  .  .  .  .  .  . │
└─────────────────────────┘

Legend:
  △ Robot (facing north)
  █ Obstacle
  · Path taken
  G Goal: goal
```

#### C. Graphviz DOT Format (For Diagrams)
```dot
digraph Controller {
    rankdir=LR;
    node [shape=circle];
    node [shape=doublecircle]; "s3_goal";
    node [shape=circle];
    
    __start__ [shape=point];
    __start__ -> "s0_idle";
    
    "s0_idle" -> "s1_moving" [label="move_forward"];
    "s1_moving" -> "s2_avoiding" [label="obstacle / turn_left"];
    "s1_moving" -> "s3_goal" [label="at_goal / stop"];
}
```

#### D. Python Objects
```python
result = pipeline.process("Patrol Zone A")

# Access results
print(result.controller)  # Controller object
print(result.controller.states)  # List of State objects
print(result.controller.transitions)  # List of Transition objects
print(result.grounded_ltl)  # "G(F(location == ZONE_A))"
print(result.controller.to_dict())  # Dictionary export
print(result.controller.to_dot())  # Graphviz DOT
```

#### E. Execution Trace (Simulation)
```
Step 0: init       @ (0,0) facing NORTH, props: []
Step 1: move_forward @ (0,1) facing NORTH, props: []
Step 2: move_forward @ (0,2) facing NORTH, props: []
Step 3: turn_right @ (0,2) facing EAST, props: []
Step 4: move_forward @ (1,2) facing EAST, props: []
Step 5: move_forward @ (2,2) facing EAST, props: ['at_goal']
```

---

## 3. System Variables Setup

### How are variables defined?

System variables are set up in **two places**:

#### A. Robot Vocabulary (`data/robot_vocabulary.json`)
This maps **natural language phrases** → **system variable expressions**:

```json
{
  "variables": {
    "locations": {
      "zone a": "location == ZONE_A",
      "zone b": "location == ZONE_B",
      "charging station": "location == CHARGING_STATION"
    },
    "sensors": {
      "low battery": "sys.battery < 20",
      "obstacle detected": "sensors.obstacle == True"
    },
    "actions": {
      "patrol": "action.patrol == True",
      "charge": "action.charging == True"
    }
  },
  "aliases": {
    "area a": "zone a",
    "base": "charging station"
  }
}
```

**This is where you define what phrases map to what variables.**

#### B. Transition System (Optional, for GR(1) Synthesis)
This defines the **robot's capabilities and dynamics**:

```python
from nl2controller.src.synthesis.transition_system import TransitionSystem

ts = TransitionSystem()

# Environment variables (uncontrollable)
ts.add_env_var("obstacle_detected", {"true", "false"})
ts.add_env_var("battery_level", {"low", "medium", "high"})

# System variables (controllable by robot)
ts.add_sys_var("location", {"ZONE_A", "ZONE_B", "CHARGING_STATION"})
ts.add_sys_var("action", {"patrol", "charge", "wait"})

# Initial conditions
ts.add_sys_init("location == ZONE_A")
ts.add_env_init("battery_level == medium")

# Safety constraints (always hold)
ts.add_sys_safety("(action == charge) -> (location == CHARGING_STATION)")
ts.add_env_safety("!(battery_level == low & obstacle_detected == true)")

# Goals (from LTL specification)
ts.add_sys_goal("location == ZONE_A")  # Eventually reach Zone A
```

**This tells the synthesizer what the robot CAN do.**

---

## 4. Targets and Goals Setup

### How are targets/goals configured?

#### A. In Grid World (For Simulation)
```python
from nl2controller.src.simulation.robot_sim import GridWorld

world = GridWorld(width=10, height=10)

# Add obstacles
world.add_obstacle(3, 3)
world.add_obstacle(4, 3)
world.add_obstacle(5, 3)

# Add goals (target locations)
world.add_goal("goal", 7, 7)
world.add_goal("zone_a", 6, 2)
world.add_goal("zone_b", 2, 6)

# Use in simulator
simulator = RobotSimulator(world)
```

#### B. In LTL Specification (From Natural Language)
Goals come from your **natural language command**:

```python
# Command: "Patrol Zone A and Zone B"
# Becomes LTL: G(F(location == ZONE_A) & F(location == ZONE_B))
# This means: "Always eventually visit Zone A AND Zone B"

result = pipeline.process("Patrol Zone A and Zone B")
# The controller will ensure both zones are visited infinitely often
```

#### C. In Transition System (For Formal Synthesis)
```python
# Add goal as system progress (liveness)
ts.add_sys_goal("location == ZONE_A")
ts.add_sys_goal("location == ZONE_B")
```

---

## Complete Example

```python
from nl2controller.src.pipeline import NL2ControllerPipeline
from nl2controller.src.config import OpenAIConfig
from nl2controller.src.simulation.robot_sim import GridWorld, RobotSimulator
from nl2controller.src.simulation.visualizer import GridVisualizer, ControllerVisualizer

# 1. Setup configuration
config = OpenAIConfig(
    api_key="sk-your-key",  # Or use environment variable
    model="gpt-4o-mini"
)

# 2. Create pipeline (vocabulary loaded from data/robot_vocabulary.json)
pipeline = NL2ControllerPipeline(
    vocabulary_path="data/robot_vocabulary.json",
    openai_config=config
)

# 3. Process natural language command
result = pipeline.process("Patrol Zone A and Zone B, avoid Zone C")

# 4. Check results
if result.success:
    print(f"Abstract LTL: {result.abstract_ltl}")
    print(f"Grounded LTL: {result.grounded_ltl}")
    print(f"Controller: {result.controller.num_states} states")
    
    # 5. Visualize controller
    viz = ControllerVisualizer()
    print(viz.to_ascii(result.controller.to_dict()))
    
    # 6. Simulate (optional)
    world = GridWorld(width=8, height=8)
    world.add_goal("zone_a", 6, 2)
    world.add_goal("zone_b", 2, 6)
    world.add_obstacle(3, 3)  # Zone C as obstacle
    
    simulator = RobotSimulator(world)
    sim_result = simulator.run_controller(
        result.controller.to_dict(),
        max_steps=100
    )
    
    # 7. Visualize simulation
    grid_viz = GridVisualizer(width=8, height=8)
    print(grid_viz.render_trace(
        sim_result.trace,
        obstacles=list(world.obstacles),
        goals=world.goals
    ))
else:
    print(f"Error: {result.error_message} at stage {result.error_stage}")
```

---

## Quick Reference

| Component | Where Defined | Purpose |
|-----------|--------------|---------|
| **Variables** | `data/robot_vocabulary.json` | Maps NL phrases → system variables |
| **Robot Model** | `TransitionSystem` (optional) | Defines robot capabilities/constraints |
| **Goals/Targets** | NL command → LTL | From user's natural language |
| **Grid Layout** | `GridWorld` | For simulation/visualization only |

**Key Point**: The vocabulary JSON is the **main configuration** - it defines what your robot "knows about". The transition system is optional but provides better synthesis quality.

