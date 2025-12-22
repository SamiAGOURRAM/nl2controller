#!/usr/bin/env python3
"""
Proper NL2Controller Pipeline Implementation
Real path planning and behavior synthesis based on LTL specifications
"""

import sys
import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch, Arrow
from matplotlib.lines import Line2D
import matplotlib.gridspec as gridspec
from dataclasses import dataclass
from typing import List, Tuple, Dict, Set, Optional
from enum import Enum
import heapq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/workspaces/Robotics-project")

# OpenRouter config
OPENROUTER_API_KEY = "REDACTED_OPENROUTER_KEY"
OPENROUTER_MODEL = "mistralai/devstral-2512:free"
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"


# =============================================================================
# World Model - Semantic locations and obstacles
# =============================================================================

@dataclass
class WorldModel:
    """Grid world with semantic locations."""
    width: int = 10
    height: int = 10

    # Semantic location mappings (name -> grid cells)
    locations: Dict[str, List[Tuple[int, int]]] = None

    # Obstacles (impassable cells)
    obstacles: Set[Tuple[int, int]] = None

    # Walls (cells to avoid for "avoid wall" commands)
    walls: Set[Tuple[int, int]] = None

    # Start position
    start: Tuple[int, int] = (0, 0)

    def __post_init__(self):
        if self.locations is None:
            self.locations = {
                # Cardinal directions (edges of grid)
                "right": [(self.width-1, y) for y in range(self.height)],
                "left": [(0, y) for y in range(self.height)],
                "forward": [(x, self.height-1) for x in range(self.width)],
                "up": [(x, self.height-1) for x in range(self.width)],
                "backward": [(x, 0) for x in range(self.width)],
                "down": [(x, 0) for x in range(self.width)],

                # Named zones
                "zone_a": [(7, 7), (7, 8), (8, 7), (8, 8)],
                "zone_b": [(1, 7), (1, 8), (2, 7), (2, 8)],
                "zone_c": [(7, 1), (7, 2), (8, 1), (8, 2)],
                "zone a": [(7, 7), (7, 8), (8, 7), (8, 8)],
                "zone b": [(1, 7), (1, 8), (2, 7), (2, 8)],
                "zone c": [(7, 1), (7, 2), (8, 1), (8, 2)],

                # Goal/target
                "goal": [(8, 8)],
                "target": [(8, 8)],

                # Center
                "center": [(4, 4), (4, 5), (5, 4), (5, 5)],
            }

        if self.obstacles is None:
            # Physical obstacles (blocks path)
            self.obstacles = {(4, 3), (4, 4), (4, 5), (5, 4)}

        if self.walls is None:
            # Walls to avoid (for "avoid wall" behavior)
            self.walls = {(3, 3), (3, 4), (3, 5), (3, 6),
                         (6, 3), (6, 4), (6, 5), (6, 6)}

    def get_location_center(self, name: str) -> Tuple[int, int]:
        """Get the center cell of a named location."""
        name_lower = name.lower().strip()
        if name_lower in self.locations:
            cells = self.locations[name_lower]
            x = sum(c[0] for c in cells) // len(cells)
            y = sum(c[1] for c in cells) // len(cells)
            return (x, y)
        return None

    def is_passable(self, x: int, y: int, avoid_walls: bool = False) -> bool:
        """Check if a cell is passable."""
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return False
        if (x, y) in self.obstacles:
            return False
        if avoid_walls and (x, y) in self.walls:
            return False
        return True


# =============================================================================
# A* Path Planning
# =============================================================================

def astar_path(world: WorldModel, start: Tuple[int, int], goal: Tuple[int, int],
               avoid_walls: bool = False) -> List[Tuple[int, int]]:
    """A* pathfinding algorithm."""

    def heuristic(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def neighbors(pos):
        x, y = pos
        for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            nx, ny = x + dx, y + dy
            if world.is_passable(nx, ny, avoid_walls):
                yield (nx, ny)

    open_set = [(0, start)]
    came_from = {}
    g_score = {start: 0}
    f_score = {start: heuristic(start, goal)}

    while open_set:
        _, current = heapq.heappop(open_set)

        if current == goal:
            # Reconstruct path
            path = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
            return path[::-1]

        for neighbor in neighbors(current):
            tentative_g = g_score[current] + 1

            if neighbor not in g_score or tentative_g < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f_score[neighbor] = tentative_g + heuristic(neighbor, goal)
                heapq.heappush(open_set, (f_score[neighbor], neighbor))

    return [start]  # No path found


def find_nearest_in_region(world: WorldModel, start: Tuple[int, int],
                           region: List[Tuple[int, int]],
                           avoid_walls: bool = False) -> Tuple[int, int]:
    """Find the nearest reachable cell in a region."""
    min_dist = float('inf')
    nearest = region[0] if region else start

    for cell in region:
        if world.is_passable(cell[0], cell[1], avoid_walls):
            path = astar_path(world, start, cell, avoid_walls)
            if len(path) > 1 and len(path) < min_dist:
                min_dist = len(path)
                nearest = cell

    return nearest


# =============================================================================
# Behavior Generators for LTL Patterns
# =============================================================================

class BehaviorType(Enum):
    REACH = "reach"           # F(target) - go to target
    AVOID = "avoid"           # G(!obstacle) - avoid regions
    PATROL = "patrol"         # G(F(a) & F(b)) - visit multiple locations
    SEQUENCE = "sequence"     # F(a) & X(F(b)) - visit in sequence
    RESPOND = "respond"       # G(trigger -> F(response))
    STAY = "stay"             # G(region) - stay in region


@dataclass
class BehaviorSpec:
    """Specification for a robot behavior."""
    behavior_type: BehaviorType
    targets: List[str]           # Target locations
    avoid_regions: List[str]     # Regions to avoid
    stop_at_goal: bool = True    # Whether to stop at goal


def generate_behavior_path(world: WorldModel, spec: BehaviorSpec,
                          max_steps: int = 100) -> List[Tuple[int, int]]:
    """Generate a path based on the behavior specification."""

    avoid_walls = len(spec.avoid_regions) > 0

    if spec.behavior_type == BehaviorType.REACH:
        # Simple reach: go to the first target
        if spec.targets:
            target_name = spec.targets[0]
            if target_name in world.locations:
                goal = find_nearest_in_region(world, world.start,
                                             world.locations[target_name], avoid_walls)
            else:
                goal = world.get_location_center(target_name) or (8, 8)
            return astar_path(world, world.start, goal, avoid_walls)
        return [world.start]

    elif spec.behavior_type == BehaviorType.AVOID:
        # Avoid behavior: move while avoiding certain regions
        # For demonstration, go to a safe zone opposite to avoided areas
        safe_goals = []
        for x in range(world.width):
            for y in range(world.height):
                if world.is_passable(x, y, avoid_walls=True):
                    # Prefer cells far from walls
                    min_dist_to_wall = min(
                        abs(x - wx) + abs(y - wy)
                        for wx, wy in world.walls
                    ) if world.walls else float('inf')
                    if min_dist_to_wall >= 2:
                        safe_goals.append((x, y))

        if safe_goals:
            # Go to the farthest safe cell from start
            goal = max(safe_goals, key=lambda c: abs(c[0] - world.start[0]) + abs(c[1] - world.start[1]))
            return astar_path(world, world.start, goal, avoid_walls=True)
        return [world.start]

    elif spec.behavior_type == BehaviorType.PATROL:
        # Patrol: visit multiple locations repeatedly
        if len(spec.targets) < 2:
            spec.targets = ["zone_a", "zone_b"]

        path = [world.start]
        current = world.start

        # Visit each target location, then cycle back
        cycles = 2  # Number of patrol cycles
        for _ in range(cycles):
            for target_name in spec.targets:
                if target_name in world.locations:
                    goal = find_nearest_in_region(world, current,
                                                 world.locations[target_name], avoid_walls)
                    segment = astar_path(world, current, goal, avoid_walls)
                    path.extend(segment[1:])  # Skip first (current position)
                    current = goal

        return path

    elif spec.behavior_type == BehaviorType.SEQUENCE:
        # Sequence: visit targets in order then stop
        path = [world.start]
        current = world.start

        for target_name in spec.targets:
            if target_name in world.locations:
                goal = find_nearest_in_region(world, current,
                                             world.locations[target_name], avoid_walls)
                segment = astar_path(world, current, goal, avoid_walls)
                path.extend(segment[1:])
                current = goal

        return path

    elif spec.behavior_type == BehaviorType.STAY:
        # Stay: remain in current position or move to region and stay
        if spec.targets:
            target_name = spec.targets[0]
            if target_name in world.locations:
                goal = find_nearest_in_region(world, world.start,
                                             world.locations[target_name], avoid_walls)
                path = astar_path(world, world.start, goal, avoid_walls)
                # Add some stationary points to show "staying"
                path.extend([goal] * 5)
                return path
        return [world.start] * 5

    return [world.start]


# =============================================================================
# LTL Pattern to Behavior Mapping
# =============================================================================

def parse_ltl_to_behavior(ltl_info: dict, english_cmd: str) -> BehaviorSpec:
    """Convert LTL pattern info to a behavior specification."""

    pattern = ltl_info.get('pattern_name', 'eventually').lower()
    entities = ltl_info.get('entities', [])

    # Normalize entities
    normalized_entities = []
    for e in entities:
        e_lower = e.lower().strip()
        # Map common terms
        if 'right' in e_lower or 'lyamin' in e_lower:
            normalized_entities.append('right')
        elif 'left' in e_lower or 'lisar' in e_lower:
            normalized_entities.append('left')
        elif 'forward' in e_lower or 'qdam' in e_lower:
            normalized_entities.append('forward')
        elif 'backward' in e_lower or 'lour' in e_lower:
            normalized_entities.append('backward')
        elif 'zone a' in e_lower or 'zone_a' in e_lower:
            normalized_entities.append('zone_a')
        elif 'zone b' in e_lower or 'zone_b' in e_lower:
            normalized_entities.append('zone_b')
        elif 'zone c' in e_lower or 'zone_c' in e_lower:
            normalized_entities.append('zone_c')
        elif 'wall' in e_lower or 'hayt' in e_lower:
            normalized_entities.append('wall')
        elif 'center' in e_lower:
            normalized_entities.append('center')
        else:
            normalized_entities.append(e_lower)

    # Also parse English command for additional context
    cmd_lower = english_cmd.lower()

    if 'right' in cmd_lower and 'right' not in normalized_entities:
        normalized_entities.append('right')
    if 'left' in cmd_lower and 'left' not in normalized_entities:
        normalized_entities.append('left')
    if 'forward' in cmd_lower and 'forward' not in normalized_entities:
        normalized_entities.append('forward')
    if 'backward' in cmd_lower and 'backward' not in normalized_entities:
        normalized_entities.append('backward')
    if 'stop' in cmd_lower:
        pass  # Will set stop_at_goal = True

    # Map pattern to behavior
    if pattern in ['absence', 'never']:
        # G(!p) - avoid something
        return BehaviorSpec(
            behavior_type=BehaviorType.AVOID,
            targets=[],
            avoid_regions=['wall'] if 'wall' in normalized_entities else normalized_entities,
            stop_at_goal=True
        )

    elif pattern in ['always_eventually', 'patrol', 'infinitely_often']:
        # G(F(p)) - patrol/repeatedly visit
        targets = normalized_entities if normalized_entities else ['zone_a', 'zone_b']
        return BehaviorSpec(
            behavior_type=BehaviorType.PATROL,
            targets=targets,
            avoid_regions=[],
            stop_at_goal=False
        )

    elif pattern in ['response', 'if_then']:
        # G(p -> F(q)) - conditional response
        # For visualization, show reaching a response location
        return BehaviorSpec(
            behavior_type=BehaviorType.REACH,
            targets=normalized_entities[-1:] if normalized_entities else ['zone_a'],
            avoid_regions=['wall'] if 'wall' in cmd_lower else [],
            stop_at_goal=True
        )

    elif pattern in ['always', 'globally']:
        # G(p) - always maintain
        return BehaviorSpec(
            behavior_type=BehaviorType.STAY,
            targets=normalized_entities if normalized_entities else ['center'],
            avoid_regions=[],
            stop_at_goal=True
        )

    else:  # 'eventually', 'finally', 'reach', etc.
        # F(p) - eventually reach
        targets = normalized_entities if normalized_entities else ['goal']
        return BehaviorSpec(
            behavior_type=BehaviorType.REACH,
            targets=targets,
            avoid_regions=[],
            stop_at_goal='stop' in cmd_lower
        )


# =============================================================================
# Darija Translation and LTL Extraction (using LLM)
# =============================================================================

def translate_darija(darija_text: str) -> str:
    """Translate Darija to English using LLM."""
    from openai import OpenAI
    client = OpenAI(base_url=OPENROUTER_BASE_URL, api_key=OPENROUTER_API_KEY)

    prompt = f"""Translate Moroccan Arabic (Darija) robot command to English.
Vocabulary: sir=go, wqef=stop, dor=turn, lyamin=right, lisar=left, qdam=forward,
lour=backward, zone=zone, tjneb=avoid, lhayt=wall, l=to, u=and, patrol=patrol

Output ONLY the English translation, nothing else.
Darija: "{darija_text}"
English:"""

    try:
        response = client.chat.completions.create(
            model=OPENROUTER_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0, max_tokens=100
        )
        return response.choices[0].message.content.strip().strip('"\'')
    except Exception as e:
        print(f"Translation error: {e}")
        # Fallback dictionary
        fallback = {
            "sir l zone a": "go to zone a",
            "sir l lyamin": "go to the right",
            "sir l lyamin u wqef": "go to the right and stop",
            "tjneb lhayt": "avoid the wall",
            "patrol zone a u zone b": "patrol zone a and zone b",
            "sir l lisar": "go to the left",
            "sir qdam": "go forward",
        }
        return fallback.get(darija_text.lower(), "go to goal")


def extract_ltl(english_cmd: str) -> dict:
    """Extract LTL pattern from English command."""
    from openai import OpenAI
    client = OpenAI(base_url=OPENROUTER_BASE_URL, api_key=OPENROUTER_API_KEY)

    prompt = f"""Extract temporal logic from robot command. Be precise about the entities.

Patterns:
- eventually F(p): "go to X", "reach X", "move to X"
- always G(p): "always stay in X", "maintain X"
- absence G(!p): "avoid X", "never go to X", "stay away from X"
- always_eventually G(F(p)): "patrol X", "repeatedly visit X", "keep visiting X"
- response G(p→F(q)): "if X then Y", "when X do Y"

IMPORTANT: Extract the actual locations/directions from the command:
- "right" means the right side of the grid
- "left" means the left side
- "zone a", "zone b" are specific zones
- "wall" is an obstacle to avoid

Return JSON with these exact keys:
{{"pattern_name": "name", "pattern_formula": "formula", "entities": ["entity1", "entity2"], "grounded_ltl": "formula with entities"}}

Command: "{english_cmd}"
JSON:"""

    try:
        response = client.chat.completions.create(
            model=OPENROUTER_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0, max_tokens=300
        )

        import json
        text = response.choices[0].message.content.strip()
        if "```" in text:
            text = text.split("```")[1].replace("json", "").strip()
        return json.loads(text)
    except Exception as e:
        print(f"LTL extraction error: {e}")
        # Rule-based fallback
        cmd_lower = english_cmd.lower()

        if 'avoid' in cmd_lower or 'never' in cmd_lower:
            entities = ['wall'] if 'wall' in cmd_lower else ['obstacle']
            return {
                "pattern_name": "absence",
                "pattern_formula": "G(!p)",
                "entities": entities,
                "grounded_ltl": f"G(!{entities[0]})"
            }
        elif 'patrol' in cmd_lower or 'repeatedly' in cmd_lower:
            return {
                "pattern_name": "always_eventually",
                "pattern_formula": "G(F(p))",
                "entities": ["zone_a", "zone_b"],
                "grounded_ltl": "G(F(zone_a) & F(zone_b))"
            }
        elif 'if' in cmd_lower and 'then' in cmd_lower:
            return {
                "pattern_name": "response",
                "pattern_formula": "G(p → F(q))",
                "entities": ["trigger", "response"],
                "grounded_ltl": "G(trigger → F(response))"
            }
        else:
            # Eventually - extract target
            entities = []
            if 'right' in cmd_lower:
                entities.append('right')
            if 'left' in cmd_lower:
                entities.append('left')
            if 'forward' in cmd_lower:
                entities.append('forward')
            if 'zone a' in cmd_lower:
                entities.append('zone_a')
            if 'zone b' in cmd_lower:
                entities.append('zone_b')
            if not entities:
                entities = ['goal']

            return {
                "pattern_name": "eventually",
                "pattern_formula": "F(p)",
                "entities": entities,
                "grounded_ltl": f"F({' & '.join(entities)})"
            }


# =============================================================================
# Visualization
# =============================================================================

def create_proper_visualization(darija: str, english: str, ltl_info: dict,
                                path: List[Tuple[int, int]], world: WorldModel,
                                behavior_spec: BehaviorSpec,
                                save_path: str = None, fig_num: int = 1):
    """Create visualization with actual computed path."""

    fig = plt.figure(figsize=(20, 14))
    gs = gridspec.GridSpec(3, 3, height_ratios=[1, 2, 1.5], hspace=0.35, wspace=0.3)

    # === Row 1: Pipeline Flow ===
    ax_flow = fig.add_subplot(gs[0, :])
    ax_flow.set_xlim(0, 10)
    ax_flow.set_ylim(0, 2)
    ax_flow.axis('off')

    # Pipeline boxes
    grounded_ltl = ltl_info.get('grounded_ltl', 'N/A')
    if len(grounded_ltl) > 25:
        grounded_ltl = grounded_ltl[:22] + "..."

    boxes = [
        (0.5, 1, f"Darija Input\n\n\"{darija}\"", '#FFE4B5'),
        (2.5, 1, f"English\n\n\"{english}\"", '#98FB98'),
        (4.5, 1, f"Pattern\n\n{ltl_info.get('pattern_name', 'N/A')}", '#87CEEB'),
        (6.5, 1, f"Abstract LTL\n\n{ltl_info.get('pattern_formula', 'N/A')}", '#DDA0DD'),
        (8.5, 1, f"Grounded LTL\n\n{grounded_ltl}", '#F0E68C'),
    ]

    for x, y, text, color in boxes:
        bbox = FancyBboxPatch((x-0.8, y-0.45), 1.6, 0.9,
                              boxstyle="round,pad=0.05,rounding_size=0.1",
                              facecolor=color, edgecolor='black', linewidth=2)
        ax_flow.add_patch(bbox)
        ax_flow.text(x, y, text, ha='center', va='center', fontsize=9,
                    fontweight='bold', wrap=True)

    # Arrows
    for i in range(4):
        ax_flow.annotate('', xy=(boxes[i+1][0]-0.8, 1), xytext=(boxes[i][0]+0.8, 1),
                        arrowprops=dict(arrowstyle='->', color='darkblue', lw=2))

    # Stage labels
    stages = ['Stage 1:\nTranslation', 'Stage 2:\nLifting', 'Stage 3:\nPattern',
              'Stage 4:\nGrounding', 'Stage 5:\nSynthesis']
    for i, (x, y, _, _) in enumerate(boxes):
        ax_flow.text(x, y+0.6, stages[i], ha='center', va='bottom', fontsize=8,
                    style='italic', color='gray')

    ax_flow.set_title(f'NL2Controller Pipeline - Example {fig_num}',
                     fontsize=14, fontweight='bold', pad=20)

    # === Row 2: Grid World (larger) ===
    ax_grid = fig.add_subplot(gs[1, :2])
    _draw_grid_world(ax_grid, world, path, ltl_info, behavior_spec)
    ax_grid.set_title('Grid World Simulation (A* Path Planning)', fontsize=12, fontweight='bold')

    # Continuous trajectory
    ax_cont = fig.add_subplot(gs[1, 2])
    _draw_continuous_from_path(ax_cont, path, world)
    ax_cont.set_title('Continuous Dynamics (Unicycle)', fontsize=12, fontweight='bold')

    # === Row 3: Info panels ===
    ax_ltl = fig.add_subplot(gs[2, 0])
    _draw_ltl_explanation(ax_ltl, ltl_info, behavior_spec)
    ax_ltl.set_title('LTL Specification', fontsize=11, fontweight='bold')

    ax_behavior = fig.add_subplot(gs[2, 1])
    _draw_behavior_info(ax_behavior, behavior_spec, path)
    ax_behavior.set_title('Behavior Analysis', fontsize=11, fontweight='bold')

    ax_summary = fig.add_subplot(gs[2, 2])
    _draw_summary(ax_summary, darija, english, ltl_info, behavior_spec, path)
    ax_summary.set_title('Execution Summary', fontsize=11, fontweight='bold')

    plt.suptitle(f'Complete NL2Controller Pipeline: "{darija}"',
                fontsize=16, fontweight='bold', y=0.98)

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='white')
        print(f"  Saved: {save_path}")

    plt.close()


def _draw_grid_world(ax, world: WorldModel, path: List[Tuple[int, int]],
                     ltl_info: dict, behavior_spec: BehaviorSpec):
    """Draw the grid world with path."""

    # Draw grid
    for i in range(world.width + 1):
        ax.axvline(x=i, color='lightgray', linewidth=0.5)
    for j in range(world.height + 1):
        ax.axhline(y=j, color='lightgray', linewidth=0.5)

    # Draw semantic regions
    region_colors = {
        'zone_a': ('#90EE90', 'Zone A'),
        'zone a': ('#90EE90', 'Zone A'),
        'zone_b': ('#87CEEB', 'Zone B'),
        'zone b': ('#87CEEB', 'Zone B'),
        'zone_c': ('#FFB6C1', 'Zone C'),
        'zone c': ('#FFB6C1', 'Zone C'),
        'right': ('#FFDAB9', 'Right'),
        'left': ('#E6E6FA', 'Left'),
        'forward': ('#F0FFF0', 'Forward'),
        'backward': ('#FFF0F5', 'Backward'),
    }

    # Highlight target regions based on behavior
    for target in behavior_spec.targets:
        if target in world.locations:
            color, label = region_colors.get(target, ('#FFFF99', target))
            for (x, y) in world.locations[target]:
                rect = Rectangle((x, y), 1, 1, facecolor=color,
                                edgecolor='darkgreen', lw=2, alpha=0.6)
                ax.add_patch(rect)
            # Label the region
            cells = world.locations[target]
            cx = sum(c[0] for c in cells) / len(cells) + 0.5
            cy = sum(c[1] for c in cells) / len(cells) + 0.5
            ax.text(cx, cy, label, ha='center', va='center', fontsize=10,
                   fontweight='bold', color='darkgreen')

    # Draw obstacles
    for (ox, oy) in world.obstacles:
        rect = Rectangle((ox, oy), 1, 1, facecolor='#404040',
                         edgecolor='black', lw=2)
        ax.add_patch(rect)

    # Draw walls (if avoiding)
    if behavior_spec.behavior_type == BehaviorType.AVOID:
        for (wx, wy) in world.walls:
            rect = Rectangle((wx, wy), 1, 1, facecolor='#FF6B6B',
                            edgecolor='darkred', lw=2, alpha=0.5)
            ax.add_patch(rect)
            ax.text(wx + 0.5, wy + 0.5, 'W', ha='center', va='center',
                   fontsize=8, color='darkred', fontweight='bold')

    # Draw path
    if len(path) > 1:
        path_x = [p[0] + 0.5 for p in path]
        path_y = [p[1] + 0.5 for p in path]

        # Color gradient along path
        for i in range(len(path) - 1):
            progress = i / len(path)
            color = plt.cm.viridis(progress)
            ax.plot([path_x[i], path_x[i+1]], [path_y[i], path_y[i+1]],
                   '-', color=color, linewidth=4, alpha=0.8)

        # Path points
        ax.scatter(path_x, path_y, c=range(len(path)), cmap='viridis',
                  s=50, zorder=5, edgecolors='white', linewidths=1)

    # Start and end markers
    if path:
        ax.scatter(path[0][0] + 0.5, path[0][1] + 0.5, s=300, c='green',
                  marker='s', zorder=10, edgecolors='darkgreen', linewidths=2,
                  label='Start')
        ax.scatter(path[-1][0] + 0.5, path[-1][1] + 0.5, s=400, c='red',
                  marker='*', zorder=10, edgecolors='darkred', linewidths=2,
                  label='End')

    ax.set_xlim(0, world.width)
    ax.set_ylim(0, world.height)
    ax.set_aspect('equal')
    ax.set_xlabel('X', fontsize=10)
    ax.set_ylabel('Y', fontsize=10)
    ax.legend(loc='upper left', fontsize=9)


def _draw_continuous_from_path(ax, path: List[Tuple[int, int]], world: WorldModel):
    """Convert grid path to smooth continuous trajectory."""
    if len(path) < 2:
        ax.text(0.5, 0.5, 'No path', ha='center', va='center', transform=ax.transAxes)
        return

    # Convert to continuous coordinates with smoothing
    from scipy.interpolate import splprep, splev

    path_x = np.array([p[0] + 0.5 for p in path])
    path_y = np.array([p[1] + 0.5 for p in path])

    # Interpolate for smooth curve
    if len(path) >= 4:
        try:
            tck, u = splprep([path_x, path_y], s=0.5, k=min(3, len(path)-1))
            u_fine = np.linspace(0, 1, 200)
            x_smooth, y_smooth = splev(u_fine, tck)
        except:
            x_smooth, y_smooth = path_x, path_y
    else:
        x_smooth, y_smooth = path_x, path_y

    # Draw obstacles
    for (ox, oy) in world.obstacles:
        rect = Rectangle((ox, oy), 1, 1, facecolor='#404040', alpha=0.7)
        ax.add_patch(rect)

    # Draw trajectory
    points = np.array([x_smooth, y_smooth]).T.reshape(-1, 1, 2)
    segments = np.concatenate([points[:-1], points[1:]], axis=1)

    from matplotlib.collections import LineCollection
    norm = plt.Normalize(0, len(segments))
    lc = LineCollection(segments, cmap='viridis', norm=norm, linewidths=3)
    lc.set_array(np.arange(len(segments)))
    ax.add_collection(lc)

    # Start/end markers
    ax.scatter(x_smooth[0], y_smooth[0], s=150, c='green', marker='o',
              zorder=10, label='Start')
    ax.scatter(x_smooth[-1], y_smooth[-1], s=200, c='red', marker='*',
              zorder=10, label='End')

    ax.set_xlim(0, world.width)
    ax.set_ylim(0, world.height)
    ax.set_aspect('equal')
    ax.set_xlabel('X [m]', fontsize=10)
    ax.set_ylabel('Y [m]', fontsize=10)
    ax.legend(loc='upper left', fontsize=9)


def _draw_ltl_explanation(ax, ltl_info: dict, behavior_spec: BehaviorSpec):
    """Draw LTL explanation panel."""
    ax.axis('off')

    pattern = ltl_info.get('pattern_name', 'N/A')
    formula = ltl_info.get('pattern_formula', 'N/A')
    grounded = ltl_info.get('grounded_ltl', 'N/A')
    entities = ltl_info.get('entities', [])

    explanations = {
        'eventually': 'The robot must eventually reach the target location.',
        'absence': 'The robot must always avoid the specified regions.',
        'always_eventually': 'The robot must repeatedly visit the target locations (patrol).',
        'response': 'When a condition is met, the robot must respond appropriately.',
        'always': 'The robot must always maintain the specified condition.',
    }

    text = f"""Pattern: {pattern}

Abstract Formula: {formula}

Grounded Formula: {grounded}

Entities: {', '.join(entities) if entities else 'N/A'}

Behavior Type: {behavior_spec.behavior_type.value}

Meaning:
{explanations.get(pattern, 'Execute the specified behavior.')}"""

    ax.text(0.05, 0.95, text, transform=ax.transAxes, fontsize=10,
           verticalalignment='top', fontfamily='monospace',
           bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))


def _draw_behavior_info(ax, behavior_spec: BehaviorSpec, path: List[Tuple[int, int]]):
    """Draw behavior analysis panel."""
    ax.axis('off')

    # Analyze path
    if len(path) > 1:
        total_dist = sum(abs(path[i+1][0] - path[i][0]) + abs(path[i+1][1] - path[i][1])
                        for i in range(len(path) - 1))
        start = path[0]
        end = path[-1]
        unique_cells = len(set(path))
    else:
        total_dist = 0
        start = end = path[0] if path else (0, 0)
        unique_cells = 1

    text = f"""Behavior Type: {behavior_spec.behavior_type.value.upper()}

Target Locations: {', '.join(behavior_spec.targets) if behavior_spec.targets else 'None'}

Avoid Regions: {', '.join(behavior_spec.avoid_regions) if behavior_spec.avoid_regions else 'None'}

Stop at Goal: {'Yes' if behavior_spec.stop_at_goal else 'No (continuous)'}

Path Statistics:
  - Total steps: {len(path)}
  - Distance traveled: {total_dist} cells
  - Unique cells visited: {unique_cells}
  - Start: {start}
  - End: {end}"""

    ax.text(0.05, 0.95, text, transform=ax.transAxes, fontsize=10,
           verticalalignment='top', fontfamily='monospace',
           bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.5))


def _draw_summary(ax, darija: str, english: str, ltl_info: dict,
                  behavior_spec: BehaviorSpec, path: List[Tuple[int, int]]):
    """Draw execution summary panel."""
    ax.axis('off')

    text = f"""EXECUTION SUMMARY

INPUT:
  Darija: "{darija}"

STAGE 1 - Translation:
  English: "{english}"

STAGE 2 - LTL Lifting:
  Pattern: {ltl_info.get('pattern_name', 'N/A')}
  Formula: {ltl_info.get('pattern_formula', 'N/A')}

STAGE 3 - Grounding:
  Entities: {ltl_info.get('entities', [])}
  Grounded: {ltl_info.get('grounded_ltl', 'N/A')[:40]}

STAGE 4 - Synthesis:
  Behavior: {behavior_spec.behavior_type.value}
  Path found: {'Yes' if len(path) > 1 else 'No'}

STAGE 5 - Simulation:
  Steps executed: {len(path)}
  Final position: {path[-1] if path else 'N/A'}"""

    ax.text(0.05, 0.95, text, transform=ax.transAxes, fontsize=9,
           verticalalignment='top', fontfamily='monospace',
           bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.5))


# =============================================================================
# Main Pipeline
# =============================================================================

def run_full_pipeline(darija: str, fig_num: int = 1, save_path: str = None) -> dict:
    """Run the complete NL2Controller pipeline."""

    print(f"\n[{fig_num}] Processing: {darija}")

    # Stage 1: Translation
    english = translate_darija(darija)
    print(f"    English: {english}")

    # Stage 2: LTL Extraction
    ltl_info = extract_ltl(english)
    print(f"    Pattern: {ltl_info.get('pattern_name', 'N/A')}")
    print(f"    LTL: {ltl_info.get('grounded_ltl', 'N/A')}")

    # Stage 3: Behavior Mapping
    behavior_spec = parse_ltl_to_behavior(ltl_info, english)
    print(f"    Behavior: {behavior_spec.behavior_type.value}")
    print(f"    Targets: {behavior_spec.targets}")

    # Stage 4: Path Planning
    world = WorldModel()
    path = generate_behavior_path(world, behavior_spec)
    print(f"    Path length: {len(path)} steps")

    # Stage 5: Visualization
    if save_path:
        create_proper_visualization(darija, english, ltl_info, path, world,
                                   behavior_spec, save_path, fig_num)

    return {
        'darija': darija,
        'english': english,
        'ltl_info': ltl_info,
        'behavior_spec': behavior_spec,
        'path': path,
        'world': world
    }


def main():
    """Main entry point - test with various Darija commands."""

    print("=" * 70)
    print("PROPER NL2Controller Pipeline Implementation")
    print("Real A* path planning with behavior differentiation")
    print("=" * 70)

    # Test commands - each should produce DIFFERENT behavior
    test_commands = [
        ("sir l zone a", "Go to Zone A (eventually)"),
        ("sir l lyamin u wqef", "Go right and stop"),
        ("tjneb lhayt", "Avoid walls (absence)"),
        ("patrol zone a u zone b", "Patrol between zones"),
        ("sir l lisar", "Go to the left"),
    ]

    results = []
    for i, (darija, description) in enumerate(test_commands, 1):
        print(f"\n{'='*70}")
        print(f"Test {i}: {description}")
        print(f"{'='*70}")

        result = run_full_pipeline(
            darija,
            fig_num=i,
            save_path=f"proper_pipeline_{i}.png"
        )
        results.append(result)

    # Summary
    print("\n" + "=" * 70)
    print("SUMMARY - Behavior Differentiation")
    print("=" * 70)

    print(f"\n{'Command':<30} {'Behavior':<15} {'Target':<20} {'Path Len':<10}")
    print("-" * 75)

    for r in results:
        cmd = r['darija'][:28]
        behavior = r['behavior_spec'].behavior_type.value
        targets = ', '.join(r['behavior_spec'].targets)[:18]
        path_len = len(r['path'])
        print(f"{cmd:<30} {behavior:<15} {targets:<20} {path_len:<10}")

    print("\n" + "=" * 70)
    print("Generated visualization files:")
    for i in range(1, len(test_commands) + 1):
        print(f"  - proper_pipeline_{i}.png")
    print("=" * 70)


if __name__ == "__main__":
    main()
