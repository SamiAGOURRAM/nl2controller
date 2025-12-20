# NL2Controller: Sound NLP-to-Controller Pipeline

A robust software pipeline that accepts Natural Language (NLP) commands and automatically synthesizes a correct-by-construction feedback controller for robotic systems.

## Architecture: Constrained Lift + Dictionary Grounding

```
┌─────────────────────────────────────────────────────────────────────┐
│                        NL2Controller Pipeline                        │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────────────┐   │
│  │   Stage 1    │    │   Stage 2    │    │      Stage 3         │   │
│  │   LIFTING    │───▶│  GROUNDING   │───▶│     SYNTHESIS        │   │
│  │  (nl2ltl)    │    │ (Dictionary) │    │      (TuLiP)         │   │
│  └──────────────┘    └──────────────┘    └──────────────────────┘   │
│                                                                      │
│  Input: NL Command   Pattern + Entities  Grounded LTL    Controller │
│  "Patrol A, avoid C" → Response(p1,p2)  → [](<>A ∧ ¬C) → Automaton  │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

## Soundness Guarantees

1. **Pattern Templates** (Stage 1): Constrains LLM output to Declare patterns - prevents LTL hallucination
2. **Closed Dictionary** (Stage 2): Maps entities to known variables only - prevents variable hallucination
3. **Formal Synthesis** (Stage 3): GR(1) game solving - guarantees realizable controllers

## Project Structure

```
nl2controller/
├── src/
│   ├── lifting/           # Stage 1: NL to abstract LTL patterns
│   ├── grounding/         # Stage 2: Dictionary-based variable mapping
│   ├── synthesis/         # Stage 3: TuLiP integration for controller synthesis
│   ├── pipeline.py        # Main orchestrator
│   └── config.py          # Configuration management
├── tests/
│   ├── test_lifting.py
│   ├── test_grounding.py
│   ├── test_synthesis.py
│   └── test_integration.py
├── data/
│   └── robot_vocabulary.json  # Robot variable dictionary
├── examples/
│   └── demo.py
├── requirements.txt
└── README.md
```

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run tests
pytest tests/ -v

# Run demo
python examples/demo.py
```

## Usage

```python
from nl2controller import NL2ControllerPipeline

# Initialize pipeline with robot vocabulary
pipeline = NL2ControllerPipeline(
    vocabulary_path="data/robot_vocabulary.json",
    openai_api_key="your-api-key"  # Optional: uses mock engine if not provided
)

# Process natural language command
result = pipeline.process("Patrol Zone A and B, avoid Zone C if battery is low")

# Get the synthesized controller
controller = result.controller
print(f"States: {controller.states}")
print(f"Transitions: {controller.transitions}")
```

## Components

### Stage 1: Lifting (nl2ltl)
Uses IBM's nl2ltl framework with GPT engine to extract temporal patterns from natural language.
Output: Declare pattern + extracted entities (no raw variable names)

### Stage 2: Grounding (Dictionary Filter)
Maps extracted entities to robot variables using a closed dictionary.
Fails explicitly if entity cannot be grounded (safety feature).

### Stage 3: Synthesis (TuLiP)
Converts grounded LTL to GR(1) specification and synthesizes reactive controller.

## References

- [VLTL-Bench Paper](https://arxiv.org/html/2507.00877v1)
- [IBM nl2ltl](https://github.com/IBM/nl2ltl)
- [TuLiP Control](https://tulip-control.sourceforge.io/)
