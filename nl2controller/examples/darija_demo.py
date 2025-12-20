#!/usr/bin/env python3
"""
Darija to Controller Demo

Demonstrates the complete pipeline:
Darija → English → LTL → Controller → Simulation

Usage:
    # Demo mode (no API required):
    python examples/darija_demo.py --demo
    
    # With OpenAI API:
    export OPENAI_API_KEY="your-api-key"
    python examples/darija_demo.py
    
    # With custom endpoint (Ollama, vLLM, etc.):
    export OPENAI_BASE_URL="http://localhost:11434/v1"
    export OPENAI_MODEL="llama2"
    python examples/darija_demo.py
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.translation.translator import DemoTranslator, DarijaTranslator
from src.simulation.robot_sim import RobotSimulator, GridWorld, Direction
from src.simulation.visualizer import ControllerVisualizer, GridVisualizer


def demo_translation():
    """Demonstrate Darija to English translation."""
    print("\n" + "=" * 60)
    print("📝 STAGE 1: DARIJA → ENGLISH TRANSLATION")
    print("=" * 60 + "\n")
    
    translator = DemoTranslator()
    
    # Example commands in Darija (both Arabic script and transliteration)
    commands = [
        # Navigation commands
        ("sir l lyamin", "Navigate right"),
        ("dor l lisar", "Turn left"),
        ("sir l qdam", "Go forward"),
        ("wqef", "Stop"),
        
        # Compound commands
        ("sir l lyamin u tjneb lhayt", "Navigate right and avoid wall"),
        ("dor l lisar u sir l qdam", "Turn left then go forward"),
        
        # Arabic script examples
        ("سير", "Go (Arabic)"),
        ("وقف", "Stop (Arabic)"),
    ]
    
    print("┌" + "─" * 58 + "┐")
    print("│{:^58}│".format("Darija Robot Commands"))
    print("├" + "─" * 28 + "┬" + "─" * 29 + "┤")
    print("│{:^28}│{:^29}│".format("Input (Darija)", "Output (English)"))
    print("├" + "─" * 28 + "┼" + "─" * 29 + "┤")
    
    for darija, desc in commands:
        result = translator.translate(darija)
        input_display = darija[:25] + "..." if len(darija) > 25 else darija
        output_display = result.english_translation[:26] + "..." if len(result.english_translation) > 26 else result.english_translation
        print("│ {:<26} │ {:<27} │".format(input_display, output_display))
    
    print("└" + "─" * 28 + "┴" + "─" * 29 + "┘")


def demo_ltl_patterns():
    """Demonstrate LTL pattern extraction."""
    print("\n" + "=" * 60)
    print("📐 STAGE 2: ENGLISH → LTL PATTERNS")
    print("=" * 60 + "\n")
    
    # Simulated patterns (would come from LLM in production)
    patterns = [
        {
            "english": "go right and avoid the wall",
            "pattern": "response",
            "abstract_ltl": "G(trigger → F response)",
            "grounded": "G(move_right → F !wall_collision)",
            "description": "Whenever moving right, eventually ensure no wall collision"
        },
        {
            "english": "turn left then go forward",
            "pattern": "precedence",
            "abstract_ltl": "(!B U A) ∨ G(!B)",
            "grounded": "(!go_forward U turn_left) ∨ G(!go_forward)",
            "description": "Don't go forward until you've turned left"
        },
        {
            "english": "stop when you see an obstacle",
            "pattern": "conditional_response",
            "abstract_ltl": "G(condition → X action)",
            "grounded": "G(obstacle_detected → X stop)",
            "description": "When obstacle detected, stop next"
        },
        {
            "english": "always eventually reach the goal",
            "pattern": "always_eventually",
            "abstract_ltl": "G(F goal)",
            "grounded": "G(F at_goal)",
            "description": "Infinitely often reach goal state"
        }
    ]
    
    for p in patterns:
        print(f"📌 \"{p['english']}\"")
        print(f"   Pattern: {p['pattern']}")
        print(f"   Abstract LTL: {p['abstract_ltl']}")
        print(f"   Grounded LTL: {p['grounded']}")
        print(f"   Meaning: {p['description']}")
        print()


def demo_controller():
    """Demonstrate controller synthesis."""
    print("\n" + "=" * 60)
    print("🎮 STAGE 3: LTL → CONTROLLER SYNTHESIS")
    print("=" * 60 + "\n")
    
    # Sample synthesized controller
    controller = {
        "states": ["s0_idle", "s1_moving", "s2_turning", "s3_avoiding", "s4_goal"],
        "initial_state": "s0_idle",
        "accepting_states": ["s4_goal"],
        "transitions": [
            {"from": "s0_idle", "to": "s1_moving", "action": "move_forward", "guard": "start"},
            {"from": "s1_moving", "to": "s1_moving", "action": "move_forward", "guard": "!obstacle"},
            {"from": "s1_moving", "to": "s3_avoiding", "action": "turn_left", "guard": "obstacle"},
            {"from": "s3_avoiding", "to": "s1_moving", "action": "move_forward", "guard": "!obstacle"},
            {"from": "s1_moving", "to": "s4_goal", "action": "stop", "guard": "at_goal"},
        ],
        "ltl_specs": [
            "G(obstacle → F !obstacle)",  # Always eventually avoid obstacles
            "G(at_goal → X stop)",         # Stop at goal
            "F at_goal"                     # Eventually reach goal
        ],
        "realizable": True
    }
    
    visualizer = ControllerVisualizer()
    
    # ASCII visualization
    print(visualizer.to_ascii(controller))
    print()
    
    # Summary
    print(visualizer.print_summary(controller))


def demo_simulation():
    """Demonstrate robot simulation."""
    print("\n" + "=" * 60)
    print("🤖 STAGE 4: CONTROLLER EXECUTION & SIMULATION")
    print("=" * 60 + "\n")
    
    # Create a simple grid world
    world = GridWorld(width=8, height=6)
    
    # Add obstacles (wall)
    for x in range(3, 6):
        world.add_obstacle(x, 3)
    world.add_obstacle(3, 2)
    world.add_obstacle(3, 4)
    
    # Add goal
    world.add_goal("goal", 7, 5)
    
    # Create simulator
    sim = RobotSimulator(world)
    
    # Execute a sequence of commands
    commands = [
        "move_forward",
        "move_forward",
        "move_forward",
        "turn_right",
        "move_forward",
        "move_forward",
        "move_forward",
        "move_forward",
        "turn_left",
        "move_forward",
        "move_forward",
        "move_forward",
        "move_forward",
        "move_forward",
    ]
    
    result = sim.run_simple_commands(commands)
    
    # Show grid
    print("Grid World (after execution):")
    print()
    print(sim.get_ascii_visualization())
    print()
    
    print(f"📊 Simulation Result:")
    print(f"   Steps executed: {result.steps}")
    print(f"   Final position: {result.final_state.position}")
    print(f"   Direction: {result.final_state.direction.name}")
    print()
    
    # Visualize trace
    grid_viz = GridVisualizer(width=8, height=6)
    print(grid_viz.render_trace(
        result.trace, 
        obstacles=list(world.obstacles),
        goals=world.goals
    ))


def demo_full_pipeline():
    """Demonstrate the complete Darija pipeline (conceptual)."""
    print("\n" + "=" * 60)
    print("🌟 COMPLETE PIPELINE: DARIJA → CONTROLLER → EXECUTION")
    print("=" * 60 + "\n")
    
    print("Pipeline Flow:")
    print()
    print("  ┌─────────────────────────────────────────────────────┐")
    print("  │                                                     │")
    print("  │  📝 Darija: \"sir l lyamin u tjneb lhayt\"           │")
    print("  │                      │                              │")
    print("  │                      ▼                              │")
    print("  │  🔄 English: \"go to the right and avoid the wall\" │")
    print("  │                      │                              │")
    print("  │                      ▼                              │")
    print("  │  📐 LTL: G(move_right → F ¬wall_collision)         │")
    print("  │                      │                              │")
    print("  │                      ▼                              │")
    print("  │  🎮 Controller: 4 states, 5 transitions            │")
    print("  │                      │                              │")
    print("  │                      ▼                              │")
    print("  │  🤖 Execution: Simulated on 8x6 grid               │")
    print("  │                                                     │")
    print("  └─────────────────────────────────────────────────────┘")
    print()
    
    # Sample execution result
    print("Sample Execution Trace:")
    print()
    print("  Step 0: init       @ (0,0) facing NORTH")
    print("  Step 1: turn_right @ (0,0) facing EAST")
    print("  Step 2: move       @ (1,0) facing EAST  ·")
    print("  Step 3: move       @ (2,0) facing EAST  ··")
    print("  Step 4: move       @ (3,0) facing EAST  ···")
    print("  Step 5: wall_near  @ (3,0) → turn_left")
    print("  Step 6: move       @ (3,1) facing NORTH ····")
    print("  Step 7: move       @ (3,2) facing NORTH ·····")
    print("  Step 8: continue...")
    print()
    print("  ✅ Goal reached: Controller successfully avoided wall!")


def main():
    """Run the complete demo."""
    print("\n" + "=" * 60)
    print("       NL2CONTROLLER: DARIJA → ROBOT CONTROLLER")
    print("=" * 60)
    print()
    print("This demo shows the complete pipeline for converting")
    print("Moroccan Arabic (Darija) commands to robot controllers.")
    print()
    print("Stages:")
    print("  1. Translation (Darija → English)")
    print("  2. Lifting (English → LTL patterns)")
    print("  3. Grounding (Abstract → Grounded LTL)")
    print("  4. Synthesis (LTL → Controller)")
    print("  5. Simulation (Controller → Execution)")
    
    # Check for --demo flag
    demo_mode = "--demo" in sys.argv
    
    if demo_mode:
        print("\n[Running in DEMO mode - no API calls]")
    
    # Run all stages
    demo_translation()
    demo_ltl_patterns()
    demo_controller()
    demo_simulation()
    demo_full_pipeline()
    
    print("\n" + "=" * 60)
    print("                    DEMO COMPLETE")
    print("=" * 60)
    print()
    print("To use with real LLM:")
    print("  export OPENAI_API_KEY='your-key'")
    print("  python examples/darija_demo.py")
    print()
    print("For custom endpoint (Ollama, vLLM, Azure):")
    print("  export OPENAI_BASE_URL='http://localhost:11434/v1'")
    print("  export OPENAI_MODEL='llama2'")
    print("  python examples/darija_demo.py")


if __name__ == "__main__":
    main()
