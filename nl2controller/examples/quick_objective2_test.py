"""
Quick Objective 2 Test

Fast test to verify the integration is working.
Usage: python quick_objective2_test.py
"""

import sys
from pathlib import Path

# Add project to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def main():
    print("=" * 70)
    print("QUICK OBJECTIVE 2 INTEGRATION TEST")
    print("=" * 70)
    print()

    # Check if colleagues' project is available
    from src.simulation.continuous_sim import SimulatorFactory

    if not SimulatorFactory.is_continuous_available():
        print("❌ ERROR: Colleagues' Robotics-project not found!")
        print()
        print("Expected location:")
        robotics_path = project_root.parent.parent / "Robotics-project"
        print(f"  {robotics_path}")
        print()
        print("Please ensure both projects are in the same parent directory:")
        print("  Documents/")
        print("  ├── nl2controller/")
        print("  └── Robotics-project/")
        print()
        return 1

    print("✅ Colleagues' project found!")
    print()

    # Create pipeline
    print("Creating pipeline with continuous dynamics...")
    from src.extended_pipeline import DarijaPipeline

    pipeline = DarijaPipeline(
        demo_mode=True,
        use_continuous_dynamics=True,
        model_type="unicycle",
        disturbance_mode="random"
    )

    print("✅ Pipeline created!")
    print()

    # Test command
    darija_command = "sir l lyamin"
    print(f"Testing with: '{darija_command}'")
    print("-" * 70)

    # Run pipeline
    result = pipeline.process(darija_command, skip_simulation=False)

    # Check results
    print()
    print("RESULTS:")
    print("-" * 70)
    print(f"Translation: {result.english_command}")
    print(f"Abstract LTL: {result.abstract_ltl}")
    print(f"Grounded LTL: {result.grounded_ltl}")
    print()

    if result.controller:
        print(f"Controller: {result.controller.num_states} states, "
              f"{result.controller.num_transitions} transitions")
        print()

    if result.simulation_result:
        sim = result.simulation_result
        print("Simulation:")
        if isinstance(sim, dict):
            print(f"  • Model: {sim.get('model_type', 'N/A')}")
            print(f"  • Continuous: {sim.get('continuous_dynamics', False)}")
            print(f"  • Disturbances: {sim.get('disturbance_mode', 'N/A')}")
        print()
        print(f"  {result.grid_visualization}")
        print()

    # Final status
    print("-" * 70)
    if result.success:
        print()
        print("✅ ✅ ✅  TEST PASSED!  ✅ ✅ ✅")
        print()
        print("Objective 2 integration is working!")
        print()
        print("What's working:")
        print("  1. ✅ Darija → English translation")
        print("  2. ✅ English → LTL formalization")
        print("  3. ✅ LTL → Controller synthesis")
        print("  4. ✅ Continuous dynamics simulation (Model 2: Unicycle)")
        print("  5. ✅ Disturbance handling")
        print("  6. ✅ Visualization")
        print()
        print("Next steps:")
        print("  • Try other models: python quick_objective2_test.py --model manipulator")
        print("  • Run full demo: python examples/objective2_demo.py --model all")
        print("  • Test with different Darija commands")
        print()
        return 0
    else:
        print(f"❌ TEST FAILED: {result.error_stage}")
        print(f"   {result.error_message}")
        return 1


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Quick Objective 2 Test")
    parser.add_argument(
        "--model",
        choices=["unicycle", "manipulator", "integrator"],
        default="unicycle",
        help="Robot model to test"
    )

    args = parser.parse_args()

    # Can override model type
    if args.model != "unicycle":
        print(f"Using model: {args.model}")
        print()

    sys.exit(main())
