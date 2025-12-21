# OpenRouter Setup Guide

## Quick Setup

The simplest way to use OpenRouter with NL2Controller:

```python
from nl2controller.src.pipeline import NL2ControllerPipeline
from nl2controller.src.config import OpenAIConfig

# Configure OpenRouter
config = OpenAIConfig(
    api_key="REDACTED_OPENROUTER_KEY",
    base_url="https://openrouter.ai/api/v1",
    model="z-ai/glm-4.5-air:free",
    temperature=0.0
)

# Create pipeline
pipeline = NL2ControllerPipeline(
    vocabulary_path="data/robot_vocabulary.json",
    openai_config=config
)

# Use it!
result = pipeline.process("Patrol Zone A")
```

## With Optional Headers (for OpenRouter rankings)

OpenRouter supports optional headers for rankings. You can use them like this:

```python
from nl2controller.src.lifting.engine import LiftingEngine
from nl2controller.src.pipeline import NL2ControllerPipeline
from nl2controller.src.config import OpenAIConfig

# Configure OpenRouter
config = OpenAIConfig(
    api_key="sk-or-v1-...",
    base_url="https://openrouter.ai/api/v1",
    model="z-ai/glm-4.5-air:free"
)

# Create lifting engine with optional headers
lifting_engine = LiftingEngine.from_config(
    config,
    default_headers={
        "HTTP-Referer": "https://your-site.com",  # Optional
        "X-Title": "NL2Controller App"  # Optional
    }
)

# Create pipeline with custom lifting engine
pipeline = NL2ControllerPipeline(
    vocabulary_path="data/robot_vocabulary.json",
    lifting_engine=lifting_engine
)
```

## Using Environment Variables

Alternatively, set environment variables:

```bash
export OPENAI_API_KEY="REDACTED_OPENROUTER_KEY"
export OPENAI_BASE_URL="https://openrouter.ai/api/v1"
export OPENAI_MODEL="z-ai/glm-4.5-air:free"
```

Then use:
```python
pipeline = NL2ControllerPipeline(vocabulary_path="data/robot_vocabulary.json")
```

## Grid and Visualization

✅ **Grid and visualization ARE fully implemented!**

The pipeline includes:
- **ControllerVisualizer**: ASCII diagrams of the controller automaton
- **GridVisualizer**: Grid world visualization showing robot path, obstacles, goals
- **RobotSimulator**: Simulates controller execution on a grid

Example:

```python
from src.simulation.visualizer import ControllerVisualizer, GridVisualizer
from src.simulation.robot_sim import GridWorld, RobotSimulator

# Visualize controller
viz = ControllerVisualizer()
print(viz.to_ascii(result.controller.to_dict()))

# Create grid world
world = GridWorld(width=8, height=8)
world.add_goal("zone_a", 6, 2)
world.add_obstacle(3, 3)

# Simulate
sim = RobotSimulator(world)
sim_result = sim.run_controller(result.controller.to_dict(), max_steps=50)

# Visualize grid
grid_viz = GridVisualizer(width=8, height=8)
print(grid_viz.render_trace(
    sim_result.trace,
    obstacles=list(world.obstacles),
    goals=world.goals
))
```

## Complete Example

See `examples/openrouter_example.py` for a complete working example with:
- OpenRouter configuration
- Controller synthesis
- Grid world simulation
- Visualization output

Run it with:
```bash
python examples/openrouter_example.py
```

