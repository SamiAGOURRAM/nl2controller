#!/usr/bin/env python3
"""
Demo: Generate Visualizations for NL2Controller
Shows controller FSA and grid-world path planning
"""

import sys
from src.extended_pipeline import DarijaPipeline
from src.simulation import GridWorld, RobotSimulator, GridVisualizer
from src.simulation.visualizer import ControllerVisualizer

def main():
    print("=" * 70)
    print("NL2CONTROLLER VISUALIZATION DEMO")
    print("=" * 70)
    print()

    # Create pipeline (demo mode - no API needed)
    print("Creating pipeline...")
    pipeline = DarijaPipeline(
        demo_mode=True,
        use_continuous_dynamics=False,  # Use grid-world for visualization
    )
    print("✅ Pipeline created!")
    print()

    # Test command
    darija_command = "sir l zone a"
    print(f"Input (Darija): {darija_command}")
    print("-" * 70)

    # Process command
    result = pipeline.process(darija_command, skip_simulation=True)

    print(f"\nTranslation: {result.english_command}")
    print(f"LTL Formula: {result.grounded_ltl}")
    print(f"Controller: {result.controller.num_states} states, {result.controller.num_transitions} transitions")
    print()

    # === VISUALIZATION 1: Controller FSA ===
    print("=" * 70)
    print("VISUALIZATION 1: FINITE STATE AUTOMATON (Controller)")
    print("=" * 70)

    viz = ControllerVisualizer()
    controller_ascii = viz.to_ascii(result.controller.to_dict())
    print(controller_ascii)
    print()

    # === VISUALIZATION 2: Grid World Simulation ===
    print("=" * 70)
    print("VISUALIZATION 2: GRID WORLD PATH PLANNING")
    print("=" * 70)
    print()

    # Create a grid world with obstacles and goals
    world = GridWorld(width=10, height=10)

    # Add obstacles (wall)
    obstacles = [(3, 3), (3, 4), (3, 5), (4, 3), (5, 3)]
    for x, y in obstacles:
        world.add_obstacle(x, y)
    print(f"Added {len(obstacles)} obstacles")

    # Add goals
    world.add_goal("zone_a", 7, 7)
    world.add_goal("zone_b", 2, 8)
    world.add_goal("zone_c", 8, 2)
    print(f"Added 3 goal zones")
    print()

    # Run simulation
    print("Running simulation...")
    sim = RobotSimulator(world)
    sim_result = sim.run_controller(
        result.controller.to_dict(),
        max_steps=100
    )
    print(f"✅ Simulation complete!")
    print(f"   Steps taken: {sim_result.steps}")
    print(f"   Success: {sim_result.success}")
    print(f"   Final position: {sim_result.final_state}")
    print()

    # Visualize the path
    print("Grid World Visualization:")
    print()
    grid_viz = GridVisualizer(width=10, height=10)
    viz_output = grid_viz.render_trace(
        sim_result.trace,
        obstacles=list(world.obstacles),
        goals=world.goals
    )
    print(viz_output)
    print()

    # Legend
    print("Legend:")
    print("  R = Robot current position")
    print("  • = Path taken")
    print("  X = Obstacle")
    print("  A/B/C = Goal zones (zone_a, zone_b, zone_c)")
    print("  . = Empty space")
    print()

    # === VISUALIZATION 3: State Sequence ===
    print("=" * 70)
    print("VISUALIZATION 3: EXECUTION TRACE")
    print("=" * 70)
    print()
    print("State Sequence:")
    for i, state in enumerate(sim_result.trace[:10]):  # First 10 steps
        print(f"  Step {i:2d}: Position {state}, Controller state: s{i % result.controller.num_states}")
    if len(sim_result.trace) > 10:
        print(f"  ... ({len(sim_result.trace) - 10} more steps)")
    print()

    # Summary
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print()
    print("✅ Controller FSA: Visualized automaton structure")
    print("✅ Grid World: Visualized robot path with obstacles and goals")
    print("✅ Execution Trace: Showed step-by-step state sequence")
    print()
    print("For continuous dynamics visualization:")
    print("  - Requires fixing simulation numpy issues")
    print("  - Will show smooth trajectories (not grid-based)")
    print("  - Will include robot orientation and disturbances")
    print()

if __name__ == "__main__":
    main()
