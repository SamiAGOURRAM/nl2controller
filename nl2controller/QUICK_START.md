# Quick Start Guide

## Setup Without LLM API (For Testing)

```python
from nl2controller.src.pipeline import NL2ControllerPipeline
from nl2controller.src.lifting.engine import BaseLiftingEngine, LiftingResult, ExtractedEntity
from nl2controller.src.lifting.patterns import get_pattern
import re

# Create a simple test lifting engine (no API needed)
class SimpleLiftingEngine(BaseLiftingEngine):
    def lift(self, nl_command: str) -> LiftingResult:
        cmd_lower = nl_command.lower()
        
        # Detect pattern
        if "patrol" in cmd_lower or "visit" in cmd_lower:
            pattern = get_pattern("always_eventually")
        elif "avoid" in cmd_lower:
            pattern = get_pattern("absence")
        elif "if" in cmd_lower or "when" in cmd_lower:
            pattern = get_pattern("response")
        else:
            pattern = get_pattern("existence")
        
        # Extract entities
        entities = []
        for match in re.finditer(r"(zone\s+[a-z]|charging\s+station)", cmd_lower, re.IGNORECASE):
            entities.append(ExtractedEntity(
                text=match.group(),
                placeholder=f"p{len(entities) + 1}"
            ))
        
        if not entities:
            entities.append(ExtractedEntity(text=cmd_lower, placeholder="p1"))
        
        # Build LTL
        placeholders = [e.placeholder for e in entities[:pattern.arity]]
        while len(placeholders) < pattern.arity:
            placeholders.append(f"p{len(placeholders) + 1}")
        
        abstract_ltl = pattern.instantiate(*placeholders)
        
        return LiftingResult(
            pattern=pattern,
            entities=entities,
            abstract_ltl=abstract_ltl,
            original_command=nl_command
        )
    
    def lift_multi(self, nl_command: str) -> "MultiLiftingResult":
        # Simple: just lift once
        from nl2controller.src.lifting.engine import MultiLiftingResult
        return MultiLiftingResult(results=[self.lift(nl_command)])

# Use it
pipeline = NL2ControllerPipeline(
    vocabulary_path="data/robot_vocabulary.json",
    lifting_engine=SimpleLiftingEngine()  # ← No API needed!
)

result = pipeline.process("Patrol Zone A")
print(result.controller)
```

## Setup With LLM API

```python
from nl2controller.src.pipeline import NL2ControllerPipeline
from nl2controller.src.config import OpenAIConfig

# Option 1: Explicit config
config = OpenAIConfig(api_key="sk-your-key", model="gpt-4o-mini")
pipeline = NL2ControllerPipeline(
    vocabulary_path="data/robot_vocabulary.json",
    openai_config=config
)

# Option 2: Environment variables
# export OPENAI_API_KEY="sk-your-key"
pipeline = NL2ControllerPipeline(vocabulary_path="data/robot_vocabulary.json")

# Use it
result = pipeline.process("Patrol Zone A and Zone B, avoid Zone C")
```

## What You Get

```python
result = pipeline.process("Patrol Zone A")

# 1. Abstract LTL (with placeholders)
print(result.abstract_ltl)  # "G(F(p1))"

# 2. Grounded LTL (with real variables)
print(result.grounded_ltl)  # "G(F(location == ZONE_A))"

# 3. Controller (finite automaton)
print(result.controller.num_states)  # Number of states
print(result.controller.states)      # List of State objects
print(result.controller.transitions) # List of Transition objects

# 4. Visualizations
from nl2controller.src.simulation.visualizer import ControllerVisualizer
viz = ControllerVisualizer()
print(viz.to_ascii(result.controller.to_dict()))  # ASCII diagram
print(result.controller.to_dot())  # Graphviz DOT
```

## Configure Your Robot

Edit `data/robot_vocabulary.json`:

```json
{
  "variables": {
    "locations": {
      "zone a": "location == ZONE_A",     ← Add your zones here
      "your location": "location == YOUR_LOC"
    },
    "sensors": {
      "low battery": "sys.battery < 20",  ← Add your sensors
      "obstacle": "sensors.obstacle == True"
    },
    "actions": {
      "patrol": "action.patrol == True",  ← Add your actions
      "charge": "action.charging == True"
    }
  }
}
```

That's it! The vocabulary defines what your robot "knows".

