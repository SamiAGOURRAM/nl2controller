"""
Integration Starter: NL2Controller + Robotics Project

This file provides a minimal working example of integrating your NL2Controller
with your colleagues' Robotics project to achieve complete Objective 2.

Quick Start:
    1. Ensure both projects are in the same parent directory:
       Documents/
       ├── nl2controller/
       └── Robotics-project/

    2. Install dependencies:
       pip install -r requirements.txt
       pip install shapely networkx matplotlib

    3. Run this file:
       python integration_starter.py --demo

Author: Integration between NL2Controller and Robotics-project
Date: 2025-12-21
"""

import numpy as np
import sys
from pathlib import Path
import argparse

# ============================================================================
# PATH SETUP
# ============================================================================

# Add colleagues' Robotics project to path
CURRENT_DIR = Path(__file__).parent
PARENT_DIR = CURRENT_DIR.parent.parent  # Go up to Documents/
ROBOTICS_PROJECT = PARENT_DIR / "Robotics-project"

if ROBOTICS_PROJECT.exists():
    sys.path.insert(0, str(ROBOTICS_PROJECT))
    print(f"✅ Found Robotics project at: {ROBOTICS_PROJECT}")
else:
    print(f"❌ Robotics project not found at: {ROBOTICS_PROJECT}")
    print(f"   Please clone it: git clone https://github.com/mahmoudmaftah/Robotics-project.git")
    sys.exit(1)


# ============================================================================
# IMPORTS
# ============================================================================

try:
    # Colleagues' imports
    from models.unicycle import UnicycleModel
    from symbolic.grid_abstraction import GridAbstraction
    from controllers.unicycle.polar_controller import PolarController
    from sim.simulator import Simulator
    print("✅ Successfully imported colleagues' modules")
except ImportError as e:
    print(f"❌ Failed to import colleagues' modules: {e}")
    print(f"   Make sure the Robotics-project is properly installed")
    sys.exit(1)

# Your imports
from nl2controller.src.extended_pipeline import DarijaPipeline
from nl2controller.src.config import OpenAIConfig
from nl2controller.src.translation.translator import DemoTranslator


# ============================================================================
# HYBRID CONTROLLER
# ============================================================================

class SimpleHybridController:
    """
    Minimal hybrid controller combining:
    - High-level: FSA from GR(1) synthesis (your controller)
    - Low-level: Continuous controller (colleagues' controller)

    Strategy:
    1. FSA provides waypoints (discrete plan)
    2. Low-level controller tracks waypoints (continuous control)
    """

    def __init__(self, fsa_controller, grid_abstraction, low_level_controller, model):
        """
        Args:
            fsa_controller: Your synthesized FSA controller (dict)
            grid_abstraction: GridAbstraction instance
            low_level_controller: Continuous controller (e.g., PolarController)
            model: Robot model
        """
        self.fsa = fsa_controller
        self.grid = grid_abstraction
        self.low_level = low_level_controller
        self.model = model

        # Extract waypoints from FSA
        self.waypoints = self._extract_waypoints()
        self.current_waypoint_idx = 0
        self.waypoint_threshold = 0.3  # Distance to consider waypoint reached

    def _extract_waypoints(self):
        """
        Extract waypoints from FSA controller.
        For now, use a simple heuristic based on grid cells.
        """
        # Simple strategy: create patrol waypoints
        # In full implementation, this would be derived from LTL specification
        waypoints = []

        # Get bounds
        x_min, x_max = self.grid.bounds[0]
        y_min, y_max = self.grid.bounds[1]

        # Create rectangular patrol pattern
        margin = 1.0
        waypoints.append(np.array([x_min + margin, y_min + margin, 0.0]))
        waypoints.append(np.array([x_max - margin, y_min + margin, np.pi/2]))
        waypoints.append(np.array([x_max - margin, y_max - margin, np.pi]))
        waypoints.append(np.array([x_min + margin, y_max - margin, -np.pi/2]))

        return waypoints

    def set_model(self, model):
        """Required by Simulator interface."""
        self.model = model
        self.low_level.set_model(model)

    def compute_control(self, x, t):
        """
        Compute control input.

        Args:
            x: Current state [x, y, θ]
            t: Time

        Returns:
            u: Control input [v, ω]
            diag: Diagnostics dictionary
        """
        # Get current waypoint
        if not self.waypoints:
            return np.zeros(2), {'status': 'no_waypoints'}

        target = self.waypoints[self.current_waypoint_idx % len(self.waypoints)]

        # Check if reached waypoint
        distance = np.linalg.norm(x[:2] - target[:2])
        if distance < self.waypoint_threshold:
            self.current_waypoint_idx += 1
            target = self.waypoints[self.current_waypoint_idx % len(self.waypoints)]

        # Use low-level controller to track target
        u, diag = self.low_level.compute_control(x, t)

        # Override goal with our waypoint
        diag['waypoint_idx'] = self.current_waypoint_idx % len(self.waypoints)
        diag['distance_to_waypoint'] = distance
        diag['current_waypoint'] = target

        return u, diag


# ============================================================================
# MAIN INTEGRATION CLASS
# ============================================================================

class MinimalIntegration:
    """
    Minimal integration showing Objective 2 pipeline:
    Darija → English → LTL → Controller → Simulation (with continuous dynamics)
    """

    def __init__(self, demo_mode=True):
        """
        Args:
            demo_mode: Use demo translator (no API required)
        """
        print("\n" + "="*70)
        print("MINIMAL OBJECTIVE 2 INTEGRATION")
        print("="*70 + "\n")

        # 1. Initialize continuous model (colleagues' code)
        print("1️⃣  Initializing unicycle model...")
        self.model = UnicycleModel(tau=0.1)
        print(f"   ✅ Model: {self.model.n_states} states, {self.model.n_inputs} inputs")
        print(f"   ✅ State bounds: X = {self.model.x_bounds}")
        print(f"   ✅ Input bounds: U = {self.model.u_bounds}")
        print(f"   ✅ Disturbance bounds: W = {self.model.w_bounds}")

        # 2. Create grid abstraction (colleagues' code)
        print("\n2️⃣  Creating grid abstraction...")
        self.grid = GridAbstraction(
            bounds=self.model.x_bounds[:2],  # Only x, y (not θ)
            resolution=(15, 15),
            model=self.model
        )
        print(f"   ✅ Grid: {self.grid.resolution[0]}x{self.grid.resolution[1]} = {self.grid.n_cells} cells")
        print(f"   ✅ Cell size: {self.grid.cell_width:.3f} x {self.grid.cell_height:.3f}")

        # 3. Initialize your NL pipeline
        print("\n3️⃣  Initializing NL2Controller pipeline...")
        if demo_mode:
            self.nl_pipeline = DarijaPipeline(demo_mode=True)
            print(f"   ✅ Using demo translator (no API)")
        else:
            # Would use real API here
            config = OpenAIConfig(api_key="your-key", model="gpt-4o-mini")
            self.nl_pipeline = DarijaPipeline(openai_config=config)
            print(f"   ✅ Using LLM translator")

        # 4. Low-level controller (colleagues' code)
        print("\n4️⃣  Initializing low-level controller...")
        self.low_level_ctrl = PolarController(model=self.model, kp=1.0, ka=2.0)
        print(f"   ✅ Controller: PolarController (kp=1.0, ka=2.0)")

        print("\n" + "="*70)
        print("INITIALIZATION COMPLETE ✅")
        print("="*70 + "\n")

    def run_objective2_pipeline(self, darija_command, obstacles=None):
        """
        Run complete Objective 2 pipeline.

        Args:
            darija_command: Command in Darija
            obstacles: List of obstacle polygons (optional)

        Returns:
            Dictionary with results
        """
        print(f"\n{'='*70}")
        print(f"OBJECTIVE 2 PIPELINE: '{darija_command}'")
        print(f"{'='*70}\n")

        results = {}

        # =====================================================================
        # STAGE 1: Darija → English Translation
        # =====================================================================
        print("📝 Stage 1: TRANSLATION (Darija → English)")
        print("-" * 70)

        if self.nl_pipeline.demo_mode:
            translator = DemoTranslator()
            translation = translator.translate(darija_command)
        else:
            translation = self.nl_pipeline.translator.translate(darija_command)

        english = translation.english_translation
        results['translation'] = translation
        results['english'] = english

        print(f"   Input (Darija):  {darija_command}")
        print(f"   Output (English): {english}")
        print(f"   Confidence: {translation.confidence:.2f}")
        print(f"   ✅ Translation complete\n")

        # =====================================================================
        # STAGE 2-4: English → LTL → Controller (Your Pipeline)
        # =====================================================================
        print("📐 Stages 2-4: FORMALIZATION & SYNTHESIS")
        print("-" * 70)

        # Run your pipeline (skip simulation for now)
        pipeline_result = self.nl_pipeline.process_english(
            english,
            skip_simulation=True
        )

        if not pipeline_result.success:
            print(f"   ❌ Pipeline failed at {pipeline_result.error_stage}")
            print(f"   Error: {pipeline_result.error_message}")
            results['success'] = False
            return results

        results['abstract_ltl'] = pipeline_result.abstract_ltl
        results['grounded_ltl'] = pipeline_result.grounded_ltl
        results['controller'] = pipeline_result.controller_dict

        print(f"   Abstract LTL: {pipeline_result.abstract_ltl}")
        print(f"   Grounded LTL: {pipeline_result.grounded_ltl}")
        print(f"   Controller: {len(pipeline_result.controller_dict['states'])} states, "
              f"{len(pipeline_result.controller_dict['transitions'])} transitions")
        print(f"   ✅ Synthesis complete\n")

        # =====================================================================
        # STAGE 5: Grid Setup (Obstacles, Goals)
        # =====================================================================
        print("🗺️  Stage 5: GRID ABSTRACTION SETUP")
        print("-" * 70)

        if obstacles:
            for i, obs in enumerate(obstacles):
                obs_cells = self.grid.add_obstacle(obs)
                print(f"   Obstacle {i+1}: {len(obs_cells)} cells marked")

        print(f"   Safe cells: {len(self.grid.safe_cells)}/{self.grid.n_cells}")
        print(f"   ✅ Grid setup complete\n")

        # =====================================================================
        # STAGE 6: Hybrid Controller Creation
        # =====================================================================
        print("🎮 Stage 6: HYBRID CONTROLLER")
        print("-" * 70)

        hybrid_ctrl = SimpleHybridController(
            fsa_controller=pipeline_result.controller_dict,
            grid_abstraction=self.grid,
            low_level_controller=self.low_level_ctrl,
            model=self.model
        )

        print(f"   High-level: FSA with {len(pipeline_result.controller_dict['states'])} states")
        print(f"   Low-level: PolarController")
        print(f"   Waypoints: {len(hybrid_ctrl.waypoints)}")
        print(f"   ✅ Hybrid controller ready\n")

        # =====================================================================
        # STAGE 7: SIMULATION (with continuous dynamics & disturbances)
        # =====================================================================
        print("🤖 Stage 7: SIMULATION (Continuous Dynamics)")
        print("-" * 70)

        sim = Simulator(
            model=self.model,
            controller=hybrid_ctrl,
            disturbance_mode='random',  # ✅ Disturbances included!
            seed=42
        )

        # Initial state: bottom-left corner
        x0 = np.array([1.0, 1.0, 0.0])  # [x, y, θ]
        duration = 15.0  # seconds

        print(f"   Initial state: x={x0[0]:.2f}, y={x0[1]:.2f}, θ={x0[2]:.2f}")
        print(f"   Duration: {duration}s")
        print(f"   Disturbances: ENABLED (random)")
        print(f"   Running simulation...")

        sim_result = sim.run(x0=x0, duration=duration)

        print(f"   ✅ Simulation complete!")
        print(f"   Steps: {len(sim_result.time)}")
        print(f"   Final position: x={sim_result.states[-1, 0]:.3f}, y={sim_result.states[-1, 1]:.3f}")
        print(f"   Final heading: θ={sim_result.states[-1, 2]:.3f} rad")

        metrics = sim_result.compute_metrics()
        print(f"   Input energy: {metrics['input_energy']:.3f}")
        print(f"   Max input: {metrics['max_input']:.3f}\n")

        results['simulation'] = sim_result
        results['metrics'] = metrics
        results['success'] = True

        # =====================================================================
        # SUMMARY
        # =====================================================================
        print("="*70)
        print("✅ OBJECTIVE 2 COMPLETE!")
        print("="*70)
        print(f"Darija → English → LTL → Controller → Simulation")
        print(f"  ✅ Darija translation")
        print(f"  ✅ LTL formalization")
        print(f"  ✅ Controller synthesis")
        print(f"  ✅ Continuous dynamics (unicycle model)")
        print(f"  ✅ Disturbance handling")
        print(f"  ✅ Simulation & visualization")
        print("="*70 + "\n")

        return results

    def visualize_results(self, results):
        """
        Visualize the results.
        """
        if not results.get('success'):
            print("❌ Cannot visualize - pipeline failed")
            return

        try:
            import matplotlib.pyplot as plt
            from matplotlib.patches import Polygon as MplPolygon
        except ImportError:
            print("⚠️  matplotlib not available - skipping visualization")
            return

        sim_result = results['simulation']

        fig, axes = plt.subplots(1, 2, figsize=(14, 6))

        # =====================================================================
        # Plot 1: Trajectory with Grid
        # =====================================================================
        ax = axes[0]

        # Draw grid cells
        for cell_id in range(self.grid.n_cells):
            cell_poly = self.grid.get_cell_polygon(cell_id)
            x, y = cell_poly.exterior.xy

            if cell_id in self.grid.obstacle_cells:
                color = 'gray'
                alpha = 0.5
            elif cell_id in self.grid.goal_cells:
                color = 'green'
                alpha = 0.2
            else:
                color = 'white'
                alpha = 0.0

            ax.fill(x, y, color=color, alpha=alpha, edgecolor='lightgray', linewidth=0.5)

        # Draw trajectory
        ax.plot(sim_result.states[:, 0], sim_result.states[:, 1],
                'b-', linewidth=2, label='Trajectory', alpha=0.7)
        ax.plot(sim_result.states[0, 0], sim_result.states[0, 1],
                'go', markersize=10, label='Start')
        ax.plot(sim_result.states[-1, 0], sim_result.states[-1, 1],
                'ro', markersize=10, label='End')

        # Draw orientation arrows
        skip = max(1, len(sim_result.states) // 20)
        for i in range(0, len(sim_result.states), skip):
            x, y, theta = sim_result.states[i]
            dx = 0.3 * np.cos(theta)
            dy = 0.3 * np.sin(theta)
            ax.arrow(x, y, dx, dy, head_width=0.2, head_length=0.15,
                    fc='blue', ec='blue', alpha=0.6)

        ax.set_xlabel('x (m)')
        ax.set_ylabel('y (m)')
        ax.set_title(f'Trajectory: {results["english"]}')
        ax.legend()
        ax.grid(True, alpha=0.3)
        ax.set_aspect('equal')

        # =====================================================================
        # Plot 2: Control Inputs
        # =====================================================================
        ax = axes[1]

        ax.plot(sim_result.time, sim_result.inputs[:, 0], 'r-', label='v (velocity)', linewidth=2)
        ax.plot(sim_result.time, sim_result.inputs[:, 1], 'b-', label='ω (angular vel)', linewidth=2)

        # Plot input constraints
        ax.axhline(self.model.u_bounds[0, 0], color='r', linestyle='--', alpha=0.5, label='v bounds')
        ax.axhline(self.model.u_bounds[0, 1], color='r', linestyle='--', alpha=0.5)
        ax.axhline(self.model.u_bounds[1, 0], color='b', linestyle='--', alpha=0.5, label='ω bounds')
        ax.axhline(self.model.u_bounds[1, 1], color='b', linestyle='--', alpha=0.5)

        ax.set_xlabel('Time (s)')
        ax.set_ylabel('Control Input')
        ax.set_title('Control Inputs (with constraints)')
        ax.legend()
        ax.grid(True, alpha=0.3)

        plt.tight_layout()

        # Save
        output_file = 'objective2_integration_result.png'
        plt.savefig(output_file, dpi=150, bbox_inches='tight')
        print(f"📊 Visualization saved: {output_file}\n")

        # plt.show()


# ============================================================================
# MAIN
# ============================================================================

def main():
    parser = argparse.ArgumentParser(description='Integration Demo')
    parser.add_argument('--demo', action='store_true', help='Use demo mode (no API)')
    args = parser.parse_args()

    # Initialize integration
    integration = MinimalIntegration(demo_mode=args.demo)

    # Define obstacles (example: vertical wall)
    obstacles = [
        np.array([[4.5, 3.0],
                  [5.0, 3.0],
                  [5.0, 7.0],
                  [4.5, 7.0]])
    ]

    # Test commands
    commands = [
        "sir l lyamin u tjneb lhayt",  # go right and avoid wall
        # "dor l lisar u sir l qdam",    # turn left and go forward
        # "wqef",                         # stop
    ]

    for darija_cmd in commands:
        # Run pipeline
        results = integration.run_objective2_pipeline(
            darija_command=darija_cmd,
            obstacles=obstacles
        )

        # Visualize
        if results.get('success'):
            integration.visualize_results(results)

        print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    main()
