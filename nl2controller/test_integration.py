"""
Simple integration test to verify imports and basic structure.
"""

import sys
from pathlib import Path

# Add to path
sys.path.insert(0, str(Path(__file__).parent))

print("Testing imports...")
print("-" * 70)

# Test 1: Import continuous simulator
print("1. Testing continuous_sim imports...")
try:
    from src.simulation.continuous_sim import ContinuousSimulator, SimulatorFactory
    print("   ✅ continuous_sim imports successful")
except Exception as e:
    print(f"   ❌ Error: {e}")
    sys.exit(1)

# Test 2: Import hybrid controller
print("2. Testing hybrid_controller imports...")
try:
    from src.synthesis.hybrid_controller import HybridController, HybridControllerConfig
    print("   ✅ hybrid_controller imports successful")
except Exception as e:
    print(f"   ❌ Error: {e}")
    sys.exit(1)

# Test 3: Import extended pipeline
print("3. Testing extended_pipeline imports...")
try:
    from src.extended_pipeline import DarijaPipeline
    print("   ✅ extended_pipeline imports successful")
except Exception as e:
    print(f"   ❌ Error: {e}")
    sys.exit(1)

# Test 4: Check if colleagues' code is available
print("4. Checking colleagues' project availability...")
available = SimulatorFactory.is_continuous_available()
if available:
    print("   ✅ Colleagues' Robotics-project found!")
else:
    print("   ⚠️  Colleagues' Robotics-project not found (will use grid-world)")
    print("   Expected at: C:\\Users\\HMITT\\Documents\\Robotics-project")

# Test 5: Create pipeline (without running)
print("5. Testing pipeline creation...")
try:
    pipeline = DarijaPipeline(
        demo_mode=True,
        use_continuous_dynamics=available
    )
    print(f"   ✅ Pipeline created (continuous={pipeline.use_continuous_dynamics})")
except Exception as e:
    print(f"   ❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()
print("=" * 70)
print("✅ ALL IMPORT TESTS PASSED!")
print("=" * 70)
print()

if available:
    print("Integration status: READY")
    print()
    print("Next steps:")
    print("  • Run full test: python examples/quick_objective2_test.py")
    print("  • Run demo: python examples/objective2_demo.py --model unicycle")
else:
    print("Integration status: PARTIAL (grid-world only)")
    print()
    print("To enable continuous dynamics:")
    print("  1. Ensure Robotics-project is in: C:\\Users\\HMITT\\Documents\\Robotics-project")
    print("  2. Re-run this test")

print()
