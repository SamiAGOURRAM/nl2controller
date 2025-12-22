# NL2Controller Report Visualizations

## Summary of All Available Figures

### 1. Complete Pipeline Visualizations (proper_pipeline)
Shows full 5-stage pipeline with grid-world A* path planning:

| File | Darija Command | English | LTL Pattern |
|------|---------------|---------|-------------|
| `proper_pipeline_1.png` | sir l zone a | go to zone a | F(zone_a) |
| `proper_pipeline_2.png` | sir l lyamin u wqef | go right and stop | F(right) |
| `proper_pipeline_3.png` | tjneb lhayt | avoid the wall | G(!wall) |
| `proper_pipeline_4.png` | patrol zone a u zone b | patrol zones | G(F(a) ∧ F(b)) |
| `proper_pipeline_5.png` | sir l lisar | go left | F(left) |

**Use for:** Demonstrating complete pipeline flow, grid-world simulation, A* planning

---

### 2. Continuous Model Visualizations (NEW - 3 Commands × 3 Models)

#### Command: "sir l lyamin" (go to the right)
| File | Model | Description |
|------|-------|-------------|
| `report_sir_l_lyamin_integrator.png` | Model 1 | Double integrator moving right |
| `report_sir_l_lyamin_unicycle.png` | Model 2 | Unicycle with orientation arrows |
| `report_sir_l_lyamin_manipulator.png` | Model 3 | Arm poses + end-effector path |
| `report_sir_l_lyamin_comparison.png` | All 3 | Side-by-side comparison |

#### Command: "sir l qdam" (go forward)
| File | Model | Description |
|------|-------|-------------|
| `report_sir_l_qdam_integrator.png` | Model 1 | Integrator moving forward |
| `report_sir_l_qdam_unicycle.png` | Model 2 | Unicycle facing up |
| `report_sir_l_qdam_manipulator.png` | Model 3 | Arm extending forward |
| `report_sir_l_qdam_comparison.png` | All 3 | Side-by-side comparison |

#### Command: "sir l zone a" (go to zone A)
| File | Model | Description |
|------|-------|-------------|
| `report_sir_l_zone_a_integrator.png` | Model 1 | Diagonal trajectory |
| `report_sir_l_zone_a_unicycle.png` | Model 2 | Diagonal with orientation |
| `report_sir_l_zone_a_manipulator.png` | Model 3 | Arm moving to target |
| `report_sir_l_zone_a_comparison.png` | All 3 | Side-by-side comparison |

**Use for:** Showing same NL command → different robot dynamics

---

### 3. Legacy Visualizations

| File | Description |
|------|-------------|
| `viz_controller_fsa.png` | Finite State Automaton (controller structure) |
| `viz_grid_world.png` | Grid world environment |
| `viz_continuous_unicycle.png` | Unicycle continuous simulation |
| `viz_continuous_integrator.png` | Integrator continuous simulation |
| `viz_continuous_manipulator.png` | Manipulator continuous simulation |
| `viz_all_models_comparison.png` | All models comparison |

---

## Recommended Figures for Report

### For Pipeline Overview:
1. `proper_pipeline_1.png` - Shows complete flow with grid-world

### For Each Model:
2. `report_sir_l_lyamin_integrator.png` - Model 1: Double Integrator
3. `report_sir_l_lyamin_unicycle.png` - Model 2: Unicycle
4. `report_sir_l_lyamin_manipulator.png` - Model 3: Manipulator

### For Model Comparison:
5. `report_sir_l_lyamin_comparison.png` - All 3 models, same command

### For Different Commands:
6. `report_sir_l_qdam_comparison.png` - "go forward" on all models
7. `proper_pipeline_3.png` - "avoid wall" (different LTL pattern)

---

## What Each Visualization Shows

### Pipeline Stages:
1. **DARIJA** → Input in Moroccan Arabic
2. **ENGLISH** → Translation
3. **LTL** → Temporal Logic formula
4. **SYNTHESIS** → Controller (FSA)
5. **SIMULATION** → Robot execution

### Model-Specific:
- **Integrator**: Position trajectory (x,y over time)
- **Unicycle**: Trajectory + orientation arrows
- **Manipulator**: Multiple arm poses + end-effector path + joint angles

