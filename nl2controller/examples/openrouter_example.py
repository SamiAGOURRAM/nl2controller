#!/usr/bin/env python3
"""
OpenRouter Example - Using OpenRouter API with NL2Controller

This example shows how to configure the pipeline to use OpenRouter
with the glm-4.5-air:free model.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.pipeline import NL2ControllerPipeline
from src.config import OpenAIConfig
from src.simulation.robot_sim import GridWorld, RobotSimulator
from src.simulation.visualizer import ControllerVisualizer, GridVisualizer


def main():
    print("=" * 70)
    print("NL2Controller with OpenRouter API")
    print("=" * 70)
    print()
    
    # Configure OpenRouter
    config = OpenAIConfig(
        api_key="REDACTED_OPENROUTER_KEY",
        base_url="https://openrouter.ai/api/v1",
        model="z-ai/glm-4.5-air:free",
        temperature=0.0,  # Deterministic for better results
        timeout=60  # OpenRouter can be slower
    )
    
    print(f"✅ Configured OpenRouter:")
    print(f"   Model: {config.model}")
    print(f"   Base URL: {config.base_url}")
    print()
    
    # Create pipeline
    vocab_path = Path(__file__).parent.parent / "data" / "robot_vocabulary.json"
    
    pipeline = NL2ControllerPipeline(
        vocabulary_path=str(vocab_path),
        openai_config=config
    )
    
    # Test commands - simple commands use process(), complex multi-part use process_multi()
    test_commands_single = [
        "Patrol Zone A",
        "Avoid Zone C",
    ]
    
    test_commands_multi = [
        "If low battery, go to charging station",
        "Patrol Zone A and Zone B, avoid Zone C"
    ]
    
    # Process single-pattern commands
    for cmd in test_commands_single:
        print("\n" + "=" * 70)
        print(f"📝 Processing: '{cmd}'")
        print("=" * 70)
        
        try:
            result = pipeline.process(cmd)
            
            if result.success:
                print(f"\n✅ SUCCESS")
                print(f"\n📐 Abstract LTL: {result.abstract_ltl}")
                print(f"🎯 Grounded LTL: {result.grounded_ltl}")
                
                print(f"\n🎮 Controller:")
                print(f"   States: {result.controller.num_states}")
                print(f"   Transitions: {result.controller.num_transitions}")
                
                # Visualize controller
                viz = ControllerVisualizer()
                print(f"\n📊 Controller Visualization:")
                print(viz.to_ascii(result.controller.to_dict()))
                
                # Create grid world for simulation
                world = GridWorld(width=8, height=8)
                
                # Add obstacles (Zone C as obstacle)
                obstacles = [(3, 3), (3, 4), (4, 3), (4, 4)]
                for obs in obstacles:
                    world.add_obstacle(*obs)
                
                # Add goals
                world.add_goal("zone_a", 6, 2)
                world.add_goal("zone_b", 2, 6)
                world.add_goal("charging_station", 0, 0)
                
                # Simulate controller (only if it has real robot actions)
                print(f"\n🤖 Simulating controller execution...")
                print(f"   Note: Basic synthesis creates abstract controllers - simulation may show abstract actions")
                simulator = RobotSimulator(world)
                sim_result = simulator.run_controller(
                    result.controller.to_dict(),
                    max_steps=50
                )
                
                print(f"\n   Simulation Result: {sim_result}")
                print(f"   Steps: {sim_result.steps}")
                print(f"   Final Position: {sim_result.final_state.position}")
                if sim_result.goals_reached:
                    print(f"   Goals Reached: {sim_result.goals_reached}")
                if sim_result.violations:
                    print(f"   Violations: {sim_result.violations}")
                # Explain why robot doesn't move
                if sim_result.final_state.position == (0, 0):
                    print(f"\n   ℹ️  Note: Robot stays at (0,0) because this is an ABSTRACT controller.")
                    print(f"        Basic synthesis creates logical state machines, not physical motion controllers.")
                    print(f"        The controller shows the specification structure (states/transitions),")
                    print(f"        but actions like 'start_monitoring' are logical, not physical movement.")
                    print(f"        For actual robot movement, use TuLiP synthesis or controllers with")
                    print(f"        physical actions like 'move_forward', 'turn_left', etc.")
                
                # Visualize grid
                grid_viz = GridVisualizer(width=8, height=8)
                print(f"\n🗺️  Grid World Visualization:")
                print(grid_viz.render_trace(
                    sim_result.trace,
                    obstacles=list(world.obstacles),
                    goals=world.goals
                ))
                
            else:
                print(f"\n❌ FAILED at stage: {result.error_stage}")
                print(f"   Error: {result.error_message}")
                if result.warnings:
                    print(f"   Warnings: {result.warnings}")
                    
        except Exception as e:
            print(f"\n❌ Exception: {e}")
            import traceback
            traceback.print_exc()
    
    # Process multi-pattern commands
    for cmd in test_commands_multi:
        print("\n" + "=" * 70)
        print(f"📝 Processing (multi-pattern): '{cmd}'")
        print("=" * 70)
        
        try:
            result = pipeline.process_multi(cmd)  # Use process_multi for complex commands
            
            if result.success:
                print(f"\n✅ SUCCESS")
                print(f"\n📐 Abstract LTL: {result.abstract_ltl}")
                print(f"🎯 Grounded LTL: {result.grounded_ltl}")
                
                print(f"\n🎮 Controller:")
                print(f"   States: {result.controller.num_states}")
                print(f"   Transitions: {result.controller.num_transitions}")
                
                # Visualize controller
                viz = ControllerVisualizer()
                print(f"\n📊 Controller Visualization:")
                print(viz.to_ascii(result.controller.to_dict()))
                
                # Create grid world for simulation
                world = GridWorld(width=8, height=8)
                
                # Add obstacles (Zone C as obstacle)
                obstacles = [(3, 3), (3, 4), (4, 3), (4, 4)]
                for obs in obstacles:
                    world.add_obstacle(*obs)
                
                # Add goals
                world.add_goal("zone_a", 6, 2)
                world.add_goal("zone_b", 2, 6)
                world.add_goal("charging_station", 0, 0)
                
                # Simulate controller
                print(f"\n🤖 Simulating controller execution...")
                print(f"   Note: Basic synthesis creates abstract controllers - simulation may show abstract actions")
                simulator = RobotSimulator(world)
                sim_result = simulator.run_controller(
                    result.controller.to_dict(),
                    max_steps=50
                )
                
                print(f"\n   Simulation Result: {sim_result}")
                print(f"   Steps: {sim_result.steps}")
                print(f"   Final Position: {sim_result.final_state.position}")
                if sim_result.goals_reached:
                    print(f"   Goals Reached: {sim_result.goals_reached}")
                if sim_result.violations:
                    print(f"   Violations: {sim_result.violations}")
                # Explain why robot doesn't move
                if sim_result.final_state.position == (0, 0):
                    print(f"\n   ℹ️  Note: Robot stays at (0,0) because this is an ABSTRACT controller.")
                    print(f"        Basic synthesis creates logical state machines, not physical motion controllers.")
                    print(f"        The controller shows the specification structure (states/transitions),")
                    print(f"        but actions like 'start_monitoring' are logical, not physical movement.")
                    print(f"        For actual robot movement, use TuLiP synthesis or controllers with")
                    print(f"        physical actions like 'move_forward', 'turn_left', etc.")
                
                # Visualize grid
                grid_viz = GridVisualizer(width=8, height=8)
                print(f"\n🗺️  Grid World Visualization:")
                print(grid_viz.render_trace(
                    sim_result.trace,
                    obstacles=list(world.obstacles),
                    goals=world.goals
                ))
                
            else:
                print(f"\n❌ FAILED at stage: {result.error_stage}")
                print(f"   Error: {result.error_message}")
                if result.warnings:
                    print(f"   Warnings: {result.warnings}")
                    
        except Exception as e:
            print(f"\n❌ Exception: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 70)
    print("Example Complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()

