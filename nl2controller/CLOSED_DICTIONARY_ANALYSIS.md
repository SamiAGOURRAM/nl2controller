# Closed Dictionary Approach: Flaws and Trade-offs

## Overview

The **closed dictionary** grounding approach is a safety feature that maps natural language entities to robot variables using only a predefined vocabulary. While it provides important safety guarantees, it has several limitations.

## How It Works

```python
# Vocabulary defines allowed mappings
{
  "zone a": "location == ZONE_A",
  "low battery": "sys.battery < 20"
}

# If entity not in vocabulary → FAIL LOUD (explicit error)
# If entity in vocabulary → Ground to system variable
```

## Strengths (Why We Use It)

1. **Prevents Variable Hallucination**: LLMs can't invent new variables
2. **Explicit Failures**: Unknown entities cause clear errors (not silent bugs)
3. **Domain Safety**: Only known robot capabilities can be referenced
4. **Traceability**: Every variable maps to a known system component

## Flaws and Limitations

### 1. **Limited Vocabulary Coverage** ⚠️

**Problem**: The dictionary must be manually curated. If a user mentions something not in the vocabulary, the entire pipeline fails.

**Example**:
```python
# User says: "Patrol Zone X"
# Vocabulary only has: Zone A, Zone B, Zone C
# Result: GroundingError - pipeline fails
```

**Impact**: 
- Users must know what phrases are "allowed"
- Requires constant vocabulary maintenance
- Brittle for new environments/robots

**Mitigation**: 
- Provide suggestions when entities fail
- Allow runtime vocabulary updates
- Use fuzzy matching (reduces safety guarantees)

---

### 2. **No Compositional Understanding** ⚠️

**Problem**: The dictionary treats phrases as atomic units. It doesn't understand composition.

**Example**:
```python
# Vocabulary has:
#   "zone a": "location == ZONE_A"
#   "zone b": "location == ZONE_B"
#   "patrol": "action.patrol == True"

# User says: "Patrol zone a and zone b"
# ✅ Works (both "zone a" and "zone b" are in vocabulary)

# But user says: "Go to the third floor"
# ❌ Fails if "third floor" not explicitly in vocabulary
#    Even though "floor" might be understood conceptually
```

**Impact**: 
- Can't handle novel but valid combinations
- Requires exhaustive enumeration of all possible phrases
- Fails on creative but valid language

---

### 3. **Translation/Language Loss** ⚠️

**Problem**: Subtle nuances in natural language may not map to vocabulary entries, especially when translating from Darija → English → Variables.

**Example**:
```python
# Darija: "سير بزربة" (go quickly)
# Translation: "go quickly"
# Vocabulary only has: "go", "move", "patrol"
# ❌ "quickly" modifier is lost - no velocity variable mapping
```

**Impact**:
- Modifiers (adverbs, adjectives) are often lost
- Temporal nuances may be simplified
- Rich semantic information gets flattened

---

### 4. **Context Ignorance** ⚠️

**Problem**: The dictionary lookup is context-free. The same phrase always maps to the same variable, regardless of context.

**Example**:
```python
# Vocabulary: "battery" → "sys.battery"
# "low battery" → "sys.battery < 20"

# User says: "Check the battery" vs "The battery is low"
# Both might extract "battery" entity
# But they should map to different variables:
#   - "Check battery" → read sensor
#   - "Battery is low" → condition check
```

**Impact**:
- Can't handle context-dependent meanings
- May ground incorrectly in some contexts
- Loses semantic distinctions

---

### 5. **Maintenance Burden** ⚠️

**Problem**: Dictionary must be manually updated for every new:
- Robot capability
- Environment feature
- User phrase variation
- Synonym/alias

**Example**:
```python
# New robot has a "laser scanner"
# Must add ALL these entries manually:
{
  "laser scanner": "sensors.laser == True",
  "laser": "sensors.laser == True",
  "scanner": "sensors.laser == True",
  "laser scanner active": "sensors.laser == True",
  # ... many variations
}
```

**Impact**:
- High maintenance cost
- Vocabulary grows unbounded
- Requires domain expert knowledge
- Easy to miss synonyms/aliases

---

### 6. **No Learning or Adaptation** ⚠️

**Problem**: Static dictionary can't learn from usage patterns or adapt to user language.

**Example**:
```python
# Users consistently say "move forward" but vocabulary has "go forward"
# Dictionary doesn't learn that "move forward" should map to same variable
# Requires manual update
```

**Impact**:
- Can't adapt to user preferences
- No learning from feedback
- Static throughout robot lifetime

---

### 7. **Cross-Domain Portability** ⚠️

**Problem**: Dictionary is robot/environment specific. Can't easily reuse across domains.

**Example**:
```python
# Vocabulary for warehouse robot
{
  "zone a": "location == ZONE_A",
  "forklift": "env.forklift == True"
}

# Can't reuse for hospital robot - need completely new dictionary
# Even though both have "zone a", it means different things
```

**Impact**:
- Poor code reuse
- Requires new vocabulary per robot type
- Can't share knowledge across domains

---

### 8. **Ambiguity Handling** ⚠️

**Problem**: Dictionary doesn't resolve ambiguities well. If a phrase could map to multiple variables, it needs explicit disambiguation entries.

**Example**:
```python
# User says: "Go to the door"
# Vocabulary might have:
#   "front door": "location == FRONT_DOOR"
#   "back door": "location == BACK_DOOR"
#   "door": ???  # Which one?

# Dictionary needs explicit rules:
#   "door" → error (ambiguous)
#   OR "door" → default to FRONT_DOOR (loses precision)
```

**Impact**:
- Ambiguities must be resolved manually
- Either fails on ambiguous phrases or defaults arbitrarily
- No principled disambiguation

---

## Alternatives and Hybrid Approaches

### 1. **Open Dictionary with Validation**
Allow LLM to propose new mappings, but validate against robot capabilities.

```python
# LLM proposes: "third floor" → "location == FLOOR_3"
# System checks: Does robot have FLOOR_3 capability?
#   - Yes → Accept and add to vocabulary
#   - No → Reject with explanation
```

### 2. **Hierarchical/Compositional Dictionary**
Dictionary understands parts and composition.

```python
{
  "zones": ["A", "B", "C"],  # Enumerated set
  "floor": {"domain": [1, 2, 3], "var": "location.floor"}
}

# Can ground "third floor" by composition:
#   "third" → 3
#   "floor" → location.floor
#   Result: "location.floor == 3"
```

### 3. **Learned Embeddings**
Use semantic embeddings to find similar phrases.

```python
# "move quickly" → find similar: "go fast", "move rapidly"
# If "go fast" in vocabulary → use its mapping
```

### 4. **Interactive Clarification**
When ambiguity occurs, ask user for clarification.

```python
# "Go to the door" → System: "Which door? Front or back?"
# User: "Front" → Ground to FRONT_DOOR
```

---

## Comparison: Closed vs. Open Dictionary

| Aspect | Closed Dictionary | Open Dictionary |
|--------|------------------|-----------------|
| **Safety** | ✅ High (no hallucination) | ⚠️ Lower (risk of incorrect mapping) |
| **Coverage** | ❌ Limited to vocabulary | ✅ Handles any phrase |
| **Maintenance** | ❌ High (manual updates) | ✅ Low (automatic) |
| **Portability** | ❌ Per-robot vocabulary | ✅ General vocabulary |
| **Adaptability** | ❌ Static | ✅ Can learn |
| **Error Handling** | ✅ Explicit failures | ⚠️ Silent errors possible |
| **Brittleness** | ❌ Fails on unknowns | ✅ Handles novel inputs |

---

## Recommendations

### For Safety-Critical Systems
**Use Closed Dictionary** with:
- Comprehensive vocabulary maintenance
- Fuzzy matching as fallback (with warnings)
- Runtime vocabulary updates
- User suggestions on failures

### For Research/Prototyping
**Use Hybrid Approach**:
- Closed dictionary as base
- LLM suggestions for unknown phrases
- Human-in-the-loop validation
- Learning from corrections

### For General-Purpose Robots
**Consider Open Dictionary** with:
- Capability-aware validation
- Confidence thresholds
- Interactive disambiguation
- Continuous learning

---

## Conclusion

The closed dictionary approach is a **trade-off between safety and flexibility**:

✅ **Choose closed dictionary when:**
- Safety is critical (autonomous robots, industrial systems)
- Domain is well-defined and stable
- You can maintain comprehensive vocabulary
- Explicit failures are acceptable

⚠️ **Consider alternatives when:**
- Vocabulary is too large to maintain
- Users need flexibility in phrasing
- Domain changes frequently
- Learning/adaptation is important

The current implementation's **strict_mode=True** provides maximum safety but maximum brittleness. **strict_mode=False** with fuzzy matching provides a middle ground but reduces safety guarantees.

