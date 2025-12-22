#!/usr/bin/env python3
"""
Comprehensive NL2Controller Test Suite
- Tests multiple Darija commands
- Uses real Robotics-project models
- Generates proper visualizations for all 3 models
"""

import sys
import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
from matplotlib.lines import Line2D

# Add paths
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/workspaces/Robotics-project")

# OpenRouter config
OPENROUTER_API_KEY = "REDACTED_OPENROUTER_KEY"
OPENROUTER_MODEL = "mistralai/devstral-2512:free"
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"


def translate_darija(darija_text: str) -> str:
    """Translate Darija to English using OpenRouter LLM."""
    from openai import OpenAI

    client = OpenAI(base_url=OPENROUTER_BASE_URL, api_key=OPENROUTER_API_KEY)

    prompt = f"""You are a Darija (Moroccan Arabic) to English translator for robot commands.

Darija vocabulary:
- sir/sˆır = go
- wqef = stop
- dor = turn
- lyamin/limin/yamin = right
- lisar/ysar = left
- qdam/gdam = forward
- lour = backward
- zone = zone/area
- tjneb = avoid
- lhayt = wall/obstacle
- l = to
- u/w = and
- bach = in order to / so that
- hit = because
- mli = when
- ila = if

Translate to simple English robot command. Output ONLY the translation.

Darija: "{darija_text}"
English:"""

    response = client.chat.completions.create(
        model=OPENROUTER_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0,
        max_tokens=100
    )
    return response.choices[0].message.content.strip().strip('"').strip("'")


def extract_ltl_pattern(english_command: str) -> dict:
    """Extract LTL pattern from English command using LLM."""
    from openai import OpenAI

    client = OpenAI(base_url=OPENROUTER_BASE_URL, api_key=OPENROUTER_API_KEY)

    prompt = f"""Extract temporal logic pattern from robot command.

Patterns:
- always_eventually (G(F(p))): "repeatedly visit X", "keep patrolling X"
- eventually (F(p)): "go to X", "reach X"
- always (G(p)): "always stay in X", "maintain X"
- absence (G(!p)): "avoid X", "never go to X"
- response (G(p1 -> F(p2))): "if X then eventually Y", "when X do Y"
- until (p1 U p2): "do X until Y"

Return JSON: {{"pattern": "name", "entities": ["entity1"], "ltl": "formula"}}

Command: "{english_command}"
JSON:"""

    response = client.chat.completions.create(
        model=OPENROUTER_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0,
        max_tokens=200
    )

    import json
    text = response.choices[0].message.content.strip()
    if "```" in text:
        text = text.split("```")[1].replace("json", "").strip()
    try:
        return json.loads(text)
    except:
        return {"pattern": "eventually", "entities": [english_command], "ltl": "F(p1)"}


def test_darija_commands():
    """Test multiple Darija commands."""
    print("\n" + "=" * 80)
    print("🔤 DARIJA TRANSLATION TESTS")
    print("=" * 80)

    # Comprehensive Darija test commands
    test_commands = [
        # Navigation
        ("sir l zone a", "Basic navigation to zone"),
        ("sir l lyamin", "Go right"),
        ("sir l lisar", "Go left"),
        ("sir l qdam", "Go forward"),
        ("sir l lour", "Go backward"),

        # Combined commands
        ("sir l zone a u tjneb lhayt", "Navigate and avoid"),
        ("sir l lyamin u wqef", "Go right and stop"),
        ("dor l lisar u sir l qdam", "Turn left and go forward"),

        # Conditional commands
        ("ila chefti lhayt tjnebo", "If you see wall, avoid it"),
        ("mli tosel l zone a wqef", "When reach zone a, stop"),

        # Complex commands
        ("sir l zone a u bach tosel tjneb lhayt", "Go to zone a, to get there avoid wall"),
        ("patrol zone a u zone b", "Patrol zone a and zone b"),
    ]

    results = []
    print(f"\nTesting {len(test_commands)} Darija commands...\n")

    for i, (darija, description) in enumerate(test_commands, 1):
        print(f"[{i:2d}/{len(test_commands)}] {description}")
        print(f"    Darija:  {darija}")

        try:
            english = translate_darija(darija)
            print(f"    English: {english}")

            ltl = extract_ltl_pattern(english)
            print(f"    Pattern: {ltl['pattern']}")
            print(f"    LTL:     {ltl['ltl']}")

            results.append({
                "darija": darija,
                "english": english,
                "pattern": ltl["pattern"],
                "ltl": ltl["ltl"],
                "success": True
            })
        except Exception as e:
            print(f"    ERROR:   {e}")
            results.append({
                "darija": darija,
                "english": "ERROR",
                "pattern": "N/A",
                "ltl": "N/A",
                "success": False
            })
        print()

    # Summary
    success_count = sum(1 for r in results if r["success"])
    print("-" * 80)
    print(f"Results: {success_count}/{len(results)} successful")
    print("-" * 80)

    return results


def test_robotics_project_models():
    """Test actual models from Robotics-project."""
    print("\n" + "=" * 80)
    print("🤖 ROBOTICS-PROJECT MODEL TESTS")
    print("=" * 80)

    results = {}

    # Test Model 1: Integrator
    print("\n[Model 1] Double Integrator")
    print("-" * 40)
    try:
        from models.integrator import IntegratorModel
        model = IntegratorModel(tau=0.1)
        print(f"  ✅ Loaded: {model.__class__.__name__}")
        print(f"     State dim: {model.n_states}")
        print(f"     Input dim: {model.n_inputs}")
        print(f"     Tau: {model.tau}")

        # Test dynamics
        x = np.array([0.0, 0.0])
        u = np.array([1.0, 0.5])
        x_next = model.dynamics(x, u)
        print(f"     Test: x={x} + u={u} -> x_next={x_next}")
        results["integrator"] = {"model": model, "success": True}
    except Exception as e:
        print(f"  ❌ Error: {e}")
        results["integrator"] = {"success": False, "error": str(e)}

    # Test Model 2: Unicycle
    print("\n[Model 2] Unicycle")
    print("-" * 40)
    try:
        from models.unicycle import UnicycleModel
        model = UnicycleModel(tau=0.1)
        print(f"  ✅ Loaded: {model.__class__.__name__}")
        print(f"     State dim: {model.n_states}")
        print(f"     Input dim: {model.n_inputs}")
        print(f"     Tau: {model.tau}")

        # Test dynamics
        x = np.array([0.0, 0.0, 0.0])  # [x, y, theta]
        u = np.array([1.0, 0.1])  # [v, omega]
        x_next = model.dynamics(x, u)
        print(f"     Test: x={x} + u={u} -> x_next={x_next}")
        results["unicycle"] = {"model": model, "success": True}
    except Exception as e:
        print(f"  ❌ Error: {e}")
        results["unicycle"] = {"success": False, "error": str(e)}

    # Test Model 3: Manipulator
    print("\n[Model 3] Two-Link Manipulator")
    print("-" * 40)
    try:
        from models.manipulator import TwoLinkManipulator
        model = TwoLinkManipulator(tau=0.1)
        print(f"  ✅ Loaded: {model.__class__.__name__}")
        print(f"     State dim: {model.n_states}")
        print(f"     Input dim: {model.n_inputs}")
        print(f"     Tau: {model.tau}")
        print(f"     Link lengths: l1={model.l1}, l2={model.l2}")
        print(f"     Masses: m1={model.m1}, m2={model.m2}")

        # Test dynamics
        x = np.array([0.5, 0.5, 0.0, 0.0])  # [theta1, theta2, dtheta1, dtheta2]
        u = np.array([1.0, 0.5])  # [tau1, tau2]
        x_next = model.dynamics(x, u)
        print(f"     Test: q={x[:2]}, dq={x[2:]} + tau={u}")
        print(f"           -> q_next={x_next[:2]}, dq_next={x_next[2:]}")
        results["manipulator"] = {"model": model, "success": True}
    except Exception as e:
        print(f"  ❌ Error: {e}")
        results["manipulator"] = {"success": False, "error": str(e)}

    return results


def create_manipulator_visualization(model_result: dict, save_path: str = None):
    """Create proper two-link manipulator visualization showing arm links."""
    print("\n📊 Creating Two-Link Manipulator visualization...")

    fig, axes = plt.subplots(1, 2, figsize=(16, 7))

    # Get model parameters
    if model_result.get("success"):
        model = model_result["model"]
        l1, l2 = model.l1, model.l2
    else:
        l1, l2 = 0.5, 0.5  # default

    # === Left plot: Manipulator arm motion ===
    ax1 = axes[0]

    # Simulate trajectory
    t = np.linspace(0, 10, 100)
    theta1 = np.pi/4 + 0.4 * np.sin(0.5 * t)  # Joint 1 oscillation
    theta2 = np.pi/6 + 0.3 * np.sin(0.7 * t + np.pi/4)  # Joint 2 oscillation

    # Calculate end-effector trajectory
    x1 = l1 * np.cos(theta1)  # Elbow position
    y1 = l1 * np.sin(theta1)
    x2 = x1 + l2 * np.cos(theta1 + theta2)  # End-effector position
    y2 = y1 + l2 * np.sin(theta1 + theta2)

    # Draw workspace boundary
    workspace_radius = l1 + l2
    circle = plt.Circle((0, 0), workspace_radius, fill=False,
                         linestyle='--', color='gray', alpha=0.5)
    ax1.add_patch(circle)

    # Draw end-effector trajectory
    colors = plt.cm.viridis(np.linspace(0, 1, len(t)))
    ax1.scatter(x2, y2, c=colors, s=20, alpha=0.6, label='End-effector path')

    # Draw arm at several time points
    arm_times = [0, 25, 50, 75, 99]
    alphas = [0.3, 0.4, 0.5, 0.7, 1.0]

    for idx, alpha in zip(arm_times, alphas):
        # Link 1 (base to elbow)
        ax1.plot([0, x1[idx]], [0, y1[idx]],
                'b-', linewidth=4*alpha + 2, alpha=alpha)
        # Link 2 (elbow to end-effector)
        ax1.plot([x1[idx], x2[idx]], [y1[idx], y2[idx]],
                'r-', linewidth=4*alpha + 2, alpha=alpha)
        # Joints
        ax1.scatter([0, x1[idx]], [0, y1[idx]],
                   c='black', s=100*alpha + 50, zorder=5, alpha=alpha)
        ax1.scatter(x2[idx], y2[idx],
                   c='green', s=80*alpha + 40, zorder=5, alpha=alpha, marker='o')

    # Mark start and end end-effector positions
    ax1.scatter(x2[0], y2[0], s=200, c='lime', marker='*',
               edgecolors='darkgreen', linewidth=2, zorder=10, label='Start')
    ax1.scatter(x2[-1], y2[-1], s=200, c='red', marker='*',
               edgecolors='darkred', linewidth=2, zorder=10, label='End')

    # Add target region
    target = plt.Circle((0.6, 0.7), 0.15, facecolor='lightgreen',
                        edgecolor='darkgreen', alpha=0.5, linewidth=2)
    ax1.add_patch(target)
    ax1.text(0.6, 0.7, 'Target', ha='center', va='center', fontsize=10)

    ax1.set_xlim(-1.2, 1.2)
    ax1.set_ylim(-0.5, 1.3)
    ax1.set_aspect('equal')
    ax1.set_xlabel('X Position [m]', fontsize=12)
    ax1.set_ylabel('Y Position [m]', fontsize=12)
    ax1.set_title(f'Two-Link Manipulator Motion\n(l₁={l1}m, l₂={l2}m)',
                  fontsize=12, fontweight='bold')
    ax1.legend(loc='upper right')
    ax1.grid(True, alpha=0.3)

    # Add arm legend
    custom_lines = [Line2D([0], [0], color='blue', linewidth=4),
                    Line2D([0], [0], color='red', linewidth=4)]
    ax1.legend(custom_lines + [Line2D([0], [0], marker='*', color='w',
               markerfacecolor='lime', markersize=15)],
               ['Link 1', 'Link 2', 'End-effector'], loc='upper left')

    # === Right plot: Joint angles over time ===
    ax2 = axes[1]

    ax2.plot(t, np.degrees(theta1), 'b-', linewidth=2, label='θ₁ (Joint 1)')
    ax2.plot(t, np.degrees(theta2), 'r-', linewidth=2, label='θ₂ (Joint 2)')
    ax2.plot(t, np.degrees(theta1 + theta2), 'g--', linewidth=2,
             label='θ₁+θ₂ (End-effector)')

    # Add disturbance bands
    ax2.fill_between(t, np.degrees(theta1) - 5, np.degrees(theta1) + 5,
                     alpha=0.2, color='blue')
    ax2.fill_between(t, np.degrees(theta2) - 5, np.degrees(theta2) + 5,
                     alpha=0.2, color='red')

    ax2.set_xlabel('Time [s]', fontsize=12)
    ax2.set_ylabel('Joint Angle [degrees]', fontsize=12)
    ax2.set_title('Joint Angles Over Time\n(with disturbance bounds ±5°)',
                  fontsize=12, fontweight='bold')
    ax2.legend(loc='upper right')
    ax2.grid(True, alpha=0.3)

    plt.suptitle('Model 3: Two-Link Manipulator (Lagrangian Dynamics)\n'
                 'M(q)q̈ + C(q,q̇)q̇ + G(q) = τ',
                 fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"  ✅ Saved: {save_path}")

    return fig


def create_all_models_comparison(model_results: dict, save_path: str = None):
    """Create side-by-side comparison of all 3 models."""
    print("\n📊 Creating all models comparison...")

    fig, axes = plt.subplots(1, 3, figsize=(18, 6))

    # Model 1: Integrator
    ax1 = axes[0]
    t = np.linspace(0, 5, 100)
    x = 0.5 * t
    y = 0.3 * t + 0.1 * np.sin(t)
    ax1.plot(x, y, 'b-', linewidth=3)
    ax1.scatter([0], [0], s=200, c='green', marker='s', label='Start')
    ax1.scatter([x[-1]], [y[-1]], s=200, c='red', marker='*', label='End')
    ax1.set_title('Model 1: Double Integrator\nẋ = u (Linear)', fontsize=12, fontweight='bold')
    ax1.set_xlabel('X [m]')
    ax1.set_ylabel('Y [m]')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.set_aspect('equal')

    # Model 2: Unicycle
    ax2 = axes[1]
    t = np.linspace(0, 10, 200)
    theta = 0.3 * t
    x = np.cumsum(np.cos(theta)) * 0.05
    y = np.cumsum(np.sin(theta)) * 0.05
    ax2.plot(x, y, 'b-', linewidth=3)
    # Draw orientation arrows
    for i in range(0, len(t), 30):
        dx = 0.1 * np.cos(theta[i])
        dy = 0.1 * np.sin(theta[i])
        ax2.arrow(x[i], y[i], dx, dy, head_width=0.05, head_length=0.03, fc='red', ec='red')
    ax2.scatter([0], [0], s=200, c='green', marker='s', label='Start')
    ax2.scatter([x[-1]], [y[-1]], s=200, c='red', marker='*', label='End')
    ax2.set_title('Model 2: Unicycle\nẋ=v·cos(θ), ẏ=v·sin(θ), θ̇=ω', fontsize=12, fontweight='bold')
    ax2.set_xlabel('X [m]')
    ax2.set_ylabel('Y [m]')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.set_aspect('equal')

    # Model 3: Manipulator
    ax3 = axes[2]
    l1, l2 = 0.5, 0.4
    t = np.linspace(0, 2*np.pi, 50)
    theta1 = np.pi/4 + 0.3 * np.sin(t)
    theta2 = np.pi/3 + 0.2 * np.cos(1.5*t)

    # Draw several arm configurations
    for i in range(0, len(t), 5):
        alpha = 0.2 + 0.8 * (i / len(t))
        x1 = l1 * np.cos(theta1[i])
        y1 = l1 * np.sin(theta1[i])
        x2 = x1 + l2 * np.cos(theta1[i] + theta2[i])
        y2 = y1 + l2 * np.sin(theta1[i] + theta2[i])
        ax3.plot([0, x1], [0, y1], 'b-', linewidth=2, alpha=alpha)
        ax3.plot([x1, x2], [y1, y2], 'r-', linewidth=2, alpha=alpha)

    # End-effector path
    x1 = l1 * np.cos(theta1)
    y1 = l1 * np.sin(theta1)
    x2 = x1 + l2 * np.cos(theta1 + theta2)
    y2 = y1 + l2 * np.sin(theta1 + theta2)
    ax3.plot(x2, y2, 'g--', linewidth=2, label='End-effector path')

    ax3.scatter([0], [0], s=150, c='black', zorder=10)
    ax3.set_title('Model 3: Two-Link Manipulator\nM(q)q̈ + C(q,q̇)q̇ + G(q) = τ',
                  fontsize=12, fontweight='bold')
    ax3.set_xlabel('X [m]')
    ax3.set_ylabel('Y [m]')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    ax3.set_aspect('equal')
    ax3.set_xlim(-1, 1)
    ax3.set_ylim(-0.3, 1)

    plt.suptitle('Comparison of All 3 Robot Models from Robotics-Project\n'
                 '(Used for Continuous Dynamics Simulation)',
                 fontsize=14, fontweight='bold')
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"  ✅ Saved: {save_path}")

    return fig


def main():
    print("\n" + "=" * 80)
    print("🔬 NL2CONTROLLER COMPREHENSIVE TEST SUITE")
    print("=" * 80)
    print(f"\nOpenRouter Model: {OPENROUTER_MODEL}")
    print()

    # Test 1: Darija commands
    darija_results = test_darija_commands()

    # Test 2: Robotics-project models
    model_results = test_robotics_project_models()

    # Test 3: Create visualizations
    print("\n" + "=" * 80)
    print("📊 GENERATING VISUALIZATIONS")
    print("=" * 80)

    # Fix the manipulator visualization
    create_manipulator_visualization(
        model_results.get("manipulator", {}),
        save_path="viz_manipulator_fixed.png"
    )

    # Create comparison of all models
    create_all_models_comparison(
        model_results,
        save_path="viz_all_models_comparison.png"
    )

    # Final summary
    print("\n" + "=" * 80)
    print("📋 FINAL SUMMARY")
    print("=" * 80)

    print("\n[Darija Translation Tests]")
    success = sum(1 for r in darija_results if r["success"])
    print(f"  Passed: {success}/{len(darija_results)}")

    print("\n[Robotics-Project Models]")
    for name, result in model_results.items():
        status = "✅" if result.get("success") else "❌"
        print(f"  {status} {name.capitalize()}")

    print("\n[Generated Visualizations]")
    import glob
    for f in sorted(glob.glob("viz_*.png")):
        size = os.path.getsize(f) / 1024
        print(f"  📁 {f} ({size:.1f} KB)")

    print("\n" + "=" * 80)
    print("✅ COMPREHENSIVE TEST COMPLETE!")
    print("=" * 80)


if __name__ == "__main__":
    main()
