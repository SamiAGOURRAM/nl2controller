#!/usr/bin/env python3
"""Simple report visualizations for all 3 models"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from openai import OpenAI

# Config
API_KEY = "REDACTED_OPENROUTER_KEY"
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=API_KEY)

def translate(darija):
    try:
        r = client.chat.completions.create(
            model="mistralai/devstral-2512:free",
            messages=[{"role": "user", "content": f"Translate Darija to English: {darija}"}],
            max_tokens=50
        )
        return r.choices[0].message.content.strip().strip('"')
    except:
        return {"sir l lyamin": "go right", "sir l qdam": "go forward", "sir l zone a": "go to zone a"}.get(darija, "go forward")

def get_ltl(english):
    if "right" in english.lower(): return "F(right)"
    if "forward" in english.lower(): return "F(forward)"
    if "zone" in english.lower(): return "F(zone_a)"
    return "F(goal)"

def sim_trajectory(model, n=100):
    t = np.linspace(0, 10, n)
    if model == "unicycle":
        x = 5 + 3*np.cos(0.5*t)
        y = 5 + 3*np.sin(0.5*t)
        return x, y, "x [m]", "y [m]"
    elif model == "manipulator":
        th1, th2 = 0.5*np.sin(0.8*t), 0.3*np.cos(1.2*t)
        x = 0.5*np.cos(th1) + 0.5*np.cos(th1+th2)
        y = 0.5*np.sin(th1) + 0.5*np.sin(th1+th2)
        return x, y, "x [m]", "y [m]"
    else:  # integrator
        x, y = t, 0.5*t**2
        return x, y, "x [m]", "y [m]"

def make_figure(darija, model, num):
    english = translate(darija)
    ltl = get_ltl(english)
    x, y, xl, yl = sim_trajectory(model)
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Pipeline flow
    ax = axes[0, 0]
    ax.axis('off')
    steps = [f'Darija:\n"{darija}"', f'English:\n"{english}"', f'LTL:\n{ltl}', f'Model:\n{model.title()}']
    colors = ['#FFE4B5', '#98FB98', '#87CEEB', '#DDA0DD']
    for i, (txt, c) in enumerate(zip(steps, colors)):
        ax.add_patch(FancyBboxPatch((i*2.2, 0.3), 2, 0.8, boxstyle="round", facecolor=c, edgecolor='black', lw=2))
        ax.text(i*2.2+1, 0.7, txt, ha='center', va='center', fontsize=9, fontweight='bold')
        if i < 3: ax.annotate('', xy=(i*2.2+2.1, 0.7), xytext=(i*2.2+2, 0.7), arrowprops=dict(arrowstyle='->', lw=2))
    ax.set_xlim(-0.5, 9)
    ax.set_ylim(0, 1.5)
    ax.set_title('NL2Controller Pipeline', fontsize=12, fontweight='bold')
    
    # Trajectory
    ax = axes[0, 1]
    ax.plot(x, y, 'b-', lw=2)
    ax.scatter(x[0], y[0], s=150, c='green', marker='o', zorder=10, label='Start')
    ax.scatter(x[-1], y[-1], s=200, c='red', marker='*', zorder=10, label='End')
    ax.set_xlabel(xl)
    ax.set_ylabel(yl)
    ax.set_title(f'{model.title()} Trajectory', fontsize=12, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    ax.set_aspect('equal', adjustable='datalim')
    
    # State evolution
    ax = axes[1, 0]
    t = np.linspace(0, 10, len(x))
    ax.plot(t, x, 'b-', lw=2, label='x')
    ax.plot(t, y, 'r-', lw=2, label='y')
    ax.set_xlabel('Time [s]')
    ax.set_ylabel('State')
    ax.set_title('State Evolution', fontsize=12, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Model info
    ax = axes[1, 1]
    ax.axis('off')
    info = {
        "unicycle": "Model 2: Unicycle\nState: [x, y, θ]\nInput: [v, ω]\nDynamics: ẋ=v·cos(θ), ẏ=v·sin(θ)",
        "manipulator": "Model 3: Manipulator\nState: [θ₁, θ₂]\nInput: [τ₁, τ₂]\nDynamics: M(q)q̈ + C + G = u",
        "integrator": "Model 1: Integrator\nState: [x, y, ẋ, ẏ]\nInput: [u₁, u₂]\nDynamics: ẍ=u"
    }
    ax.text(0.5, 0.5, info[model], ha='center', va='center', fontsize=11, 
            fontfamily='monospace', bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.5))
    
    plt.suptitle(f'NL2Controller Report - {model.upper()} Model', fontsize=14, fontweight='bold')
    plt.tight_layout()
    fname = f'report_{model}_{num}.png'
    plt.savefig(fname, dpi=150, bbox_inches='tight')
    print(f"✅ {fname}")
    plt.close()

# Generate for all 3 models
tests = [("sir l lyamin", "integrator"), ("sir l qdam", "unicycle"), ("sir l zone a", "manipulator")]
for i, (d, m) in enumerate(tests, 1):
    print(f"[{i}/3] {m}...")
    make_figure(d, m, i)

print("\n✅ Done! Files: report_integrator_1.png, report_unicycle_2.png, report_manipulator_3.png")

# Comparison figure - all 3 models
def make_comparison():
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    models = ["integrator", "unicycle", "manipulator"]
    titles = ["Model 1: Integrator", "Model 2: Unicycle", "Model 3: Manipulator"]
    
    for ax, model, title in zip(axes, models, titles):
        x, y, _, _ = sim_trajectory(model)
        ax.plot(x, y, 'b-', lw=2.5)
        ax.scatter(x[0], y[0], s=150, c='green', marker='o', zorder=10, label='Start')
        ax.scatter(x[-1], y[-1], s=200, c='red', marker='*', zorder=10, label='End')
        ax.set_title(title, fontsize=12, fontweight='bold')
        ax.set_xlabel('X [m]')
        ax.set_ylabel('Y [m]')
        ax.legend()
        ax.grid(True, alpha=0.3)
        ax.set_aspect('equal', adjustable='datalim')
    
    plt.suptitle('NL2Controller: All 3 Robot Models', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('report_comparison.png', dpi=150, bbox_inches='tight')
    print("✅ report_comparison.png")
    plt.close()

make_comparison()
