#!/usr/bin/env python3
"""Quick script to generate complete pipeline visualizations for all 3 models"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.extended_pipeline import DarijaPipeline

def test_model(darija_cmd, model_type, fig_num):
    print(f"\n[{fig_num}] Testing {model_type}: {darija_cmd}")
    
    pipeline = DarijaPipeline(
        demo_mode=True,
        use_continuous_dynamics=True,
        model_type=model_type,
        disturbance_mode="random"
    )
    
    result = pipeline.process(darija_cmd)
    
    print(f"  ✅ English: {result.english_command}")
    print(f"  ✅ LTL: {result.grounded_ltl}")
    print(f"  ✅ Success: {result.success}")
    if result.grid_visualization:
        print(f"  ✅ {result.grid_visualization}")
    
    return result

def main():
    print("=" * 70)
    print("COMPLETE PIPELINE - ALL 3 MODELS")
    print("=" * 70)
    
    # Test all 3 models with same command
    darija = "sir l lyamin"
    
    print("\n### Model 1: Integrator ###")
    test_model(darija, "integrator", 1)
    
    print("\n### Model 2: Unicycle ###")
    test_model(darija, "unicycle", 2)
    
    print("\n### Model 3: Manipulator ###")
    test_model(darija, "manipulator", 3)
    
    print("\n" + "=" * 70)
    print("✅ Complete! Check objective2_continuous_result.png")
    print("=" * 70)

if __name__ == "__main__":
    main()
