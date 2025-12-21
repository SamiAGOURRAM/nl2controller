#!/usr/bin/env python3
"""
Quick OpenRouter Setup - Minimal Example

Shows the simplest way to use OpenRouter with NL2Controller.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.pipeline import NL2ControllerPipeline
from src.config import OpenAIConfig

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
result = pipeline.process("Patrol Zone A and Zone B, avoid Zone C")

if result.success:
    print(f"✅ Success!")
    print(f"   Abstract LTL: {result.abstract_ltl}")
    print(f"   Grounded LTL: {result.grounded_ltl}")
    print(f"   Controller: {result.controller.num_states} states")
    
    # Visualize
    from src.simulation.visualizer import ControllerVisualizer
    viz = ControllerVisualizer()
    print("\n" + viz.to_ascii(result.controller.to_dict()))
    
    # Grid simulation
    from src.simulation.robot_sim import GridWorld, RobotSimulator
    from src.simulation.visualizer import GridVisualizer
    
    world = GridWorld(width=8, height=8)
    world.add_goal("zone_a", 6, 2)
    world.add_goal("zone_b", 2, 6)
    world.add_obstacle(3, 3)  # Zone C as obstacle
    
    sim = RobotSimulator(world)
    sim_result = sim.run_controller(result.controller.to_dict(), max_steps=50)
    
    grid_viz = GridVisualizer(width=8, height=8)
    print("\n" + grid_viz.render_trace(
        sim_result.trace,
        obstacles=list(world.obstacles),
        goals=world.goals
    ))
else:
    print(f"❌ Error: {result.error_message}")

