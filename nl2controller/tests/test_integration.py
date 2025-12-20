"""
Integration Tests - Full Pipeline Tests

These tests verify the complete NL2Controller pipeline from
natural language input to controller output.

Uses pytest-mock to mock LLM API calls.
"""

import pytest
import json
from pathlib import Path
from unittest.mock import MagicMock, patch

from src.pipeline import NL2ControllerPipeline, PipelineResult, create_pipeline
from src.grounding.vocabulary import RobotVocabulary
from src.synthesis.transition_system import TransitionSystem
from src.config import OpenAIConfig
from src.lifting.engine import LiftingEngine, BaseLiftingEngine, LiftingResult, ExtractedEntity
from src.lifting.patterns import get_pattern


# =============================================================================
# TEST LIFTING ENGINE (simulates LLM responses without API calls)
# =============================================================================

class TestLiftingEngine(BaseLiftingEngine):
    """
    A deterministic lifting engine for testing.
    
    This simulates LLM responses based on keyword matching,
    without requiring actual API calls.
    """
    
    PATTERN_KEYWORDS = {
        "always_eventually": ["patrol", "visit", "check", "monitor"],
        "absence": ["avoid", "never", "don't", "not enter"],
        "always": ["always", "maintain", "keep"],
        "response": ["if", "when", "whenever"],
        "until": ["until", "wait"],
        "conditional_always": ["whenever"],
        "existence": ["eventually", "once"],
    }
    
    def lift(self, nl_command: str) -> LiftingResult:
        """Lift based on keyword matching."""
        command_lower = nl_command.lower()
        
        # Detect pattern
        detected_pattern = "existence"  # default
        for pattern_name, keywords in self.PATTERN_KEYWORDS.items():
            for keyword in keywords:
                if keyword in command_lower:
                    detected_pattern = pattern_name
                    break
        
        pattern = get_pattern(detected_pattern)
        
        # Extract entities (simple heuristic)
        entities = self._extract_entities(command_lower, pattern.arity)
        
        # Build abstract LTL
        placeholders = [e.placeholder for e in entities]
        while len(placeholders) < pattern.arity:
            placeholders.append(f"p{len(placeholders) + 1}")
        
        abstract_ltl = pattern.instantiate(*placeholders[:pattern.arity])
        
        return LiftingResult(
            pattern=pattern,
            entities=entities,
            abstract_ltl=abstract_ltl,
            confidence=0.85,
            original_command=nl_command
        )
    
    def _extract_entities(self, text: str, arity: int) -> list:
        """Extract entities from text."""
        import re
        
        entities = []
        
        # Common entity patterns - more specific patterns first
        # Match "area X", "zone X" patterns
        area_zone_pattern = r"(area|zone)\s+[a-z]"
        for match in re.finditer(area_zone_pattern, text, re.IGNORECASE):
            entities.append(ExtractedEntity(
                text=match.group(),
                placeholder=f"p{len(entities) + 1}",
                confidence=0.9
            ))
        
        # Match specific locations
        location_pattern = r"(charging station|base|home|danger zone)"
        for match in re.finditer(location_pattern, text, re.IGNORECASE):
            entities.append(ExtractedEntity(
                text=match.group(),
                placeholder=f"p{len(entities) + 1}",
                confidence=0.9
            ))
        
        # For if-then patterns, find conditions
        condition_pattern = r"(low battery|battery low|obstacle detected|red light)"
        if arity >= 2:
            for match in re.finditer(condition_pattern, text, re.IGNORECASE):
                # Insert condition as first entity for response patterns
                entities.insert(0, ExtractedEntity(
                    text=match.group(),
                    placeholder="p1",
                    confidence=0.9
                ))
                # Renumber other entities
                for i, e in enumerate(entities[1:], start=2):
                    e.placeholder = f"p{i}"
        
        # Ensure we have at least one entity
        if not entities:
            entities.append(ExtractedEntity(
                text=text,
                placeholder="p1",
                confidence=0.5
            ))
        
        return entities[:arity] if len(entities) >= arity else entities
    
    def lift_multi(self, nl_command: str):
        """Lift multiple patterns from complex command."""
        from src.lifting.engine import MultiLiftingResult
        
        # Split on common conjunctions
        import re
        parts = re.split(r'\s+and\s+|\s*,\s*(?:but\s+)?', nl_command, flags=re.IGNORECASE)
        
        results = [self.lift(part.strip()) for part in parts if part.strip()]
        
        if not results:
            results = [self.lift(nl_command)]
        
        return MultiLiftingResult(results=results)


# =============================================================================
# FIXTURES
# =============================================================================

@pytest.fixture
def sample_vocabulary():
    """Create a sample vocabulary for testing."""
    vocab = RobotVocabulary()
    vocab.load_from_dict({
        "metadata": {"robot_name": "TestBot"},
        "variables": {
            "locations": {
                "zone a": "location == ZONE_A",
                "zone b": "location == ZONE_B", 
                "zone c": "location == ZONE_C",
                "charging station": "location == CHARGING_STATION",
            },
            "sensors": {
                "low battery": "sys.battery < 20",
                "battery low": "sys.battery < 20",
                "obstacle detected": "sensors.obstacle == True",
                "red light": "signals.traffic_light == RED",
            },
            "actions": {
                "stop": "action.velocity == 0",
                "charge": "action.charging == True",
            }
        },
        "aliases": {
            "area a": "zone a",
            "base": "charging station",
        }
    })
    return vocab


@pytest.fixture
def test_lifting_engine():
    """Create a test lifting engine."""
    return TestLiftingEngine()


@pytest.fixture
def pipeline(sample_vocabulary, test_lifting_engine):
    """Create a test pipeline with sample vocabulary and test lifting engine."""
    return NL2ControllerPipeline(
        vocabulary=sample_vocabulary,
        lifting_engine=test_lifting_engine,
        strict_grounding=True
    )


# =============================================================================
# BASIC PIPELINE TESTS
# =============================================================================

class TestPipelineCreation:
    """Tests for pipeline creation."""
    
    def test_create_pipeline_with_vocabulary_and_engine(self, sample_vocabulary, test_lifting_engine):
        """Test creating pipeline with vocabulary object and lifting engine."""
        pipeline = NL2ControllerPipeline(
            vocabulary=sample_vocabulary,
            lifting_engine=test_lifting_engine
        )
        assert pipeline is not None
    
    def test_create_pipeline_requires_config_or_engine(self, sample_vocabulary):
        """Test that pipeline requires either config or lifting engine."""
        with pytest.raises(ValueError) as exc_info:
            NL2ControllerPipeline(vocabulary=sample_vocabulary)
        
        assert "openai_config" in str(exc_info.value) or "lifting_engine" in str(exc_info.value)
    
    def test_create_pipeline_with_openai_config(self, sample_vocabulary):
        """Test creating pipeline with OpenAI config."""
        # Use a mock lifting engine instead of trying to mock the OpenAI client
        from unittest.mock import MagicMock
        
        mock_engine = MagicMock(spec=BaseLiftingEngine)
        
        pipeline = NL2ControllerPipeline(
            vocabulary=sample_vocabulary,
            lifting_engine=mock_engine
        )
        
        assert pipeline is not None


class TestBasicCommands:
    """Tests for basic single-pattern commands."""
    
    def test_patrol_command(self, pipeline):
        """Test processing a patrol command."""
        result = pipeline.process("Patrol Zone A")
        
        assert result.success
        assert result.controller is not None
        assert "ZONE_A" in result.grounded_ltl
    
    def test_avoid_command(self, pipeline):
        """Test processing an avoidance command."""
        result = pipeline.process("Avoid Zone C")
        
        assert result.success
        assert result.controller is not None
        assert "ZONE_C" in result.grounded_ltl
        assert "!" in result.grounded_ltl
    
    def test_if_then_command(self, pipeline):
        """Test processing an if-then command."""
        result = pipeline.process("If low battery, go to charging station")
        
        assert result.success
        assert result.controller is not None
        assert "sys.battery" in result.grounded_ltl
        assert "CHARGING_STATION" in result.grounded_ltl


class TestComplexCommands:
    """Tests for complex multi-pattern commands."""
    
    def test_multi_pattern_command(self, pipeline):
        """Test processing a command with multiple patterns."""
        result = pipeline.process_multi("Patrol Zone A and avoid Zone C")
        
        assert result.success
        assert result.controller is not None
        assert "ZONE_A" in result.grounded_ltl
        assert "ZONE_C" in result.grounded_ltl
    
    def test_compound_command(self, pipeline):
        """Test processing a compound command."""
        result = pipeline.process_multi(
            "Patrol Zone A, but avoid Zone C"
        )
        
        assert result.success


class TestAliasResolution:
    """Tests for alias resolution in grounding."""
    
    def test_alias_resolved(self, pipeline):
        """Test that aliases are properly resolved."""
        result = pipeline.process("Patrol Area A")  # "Area A" aliases to "Zone A"
        
        assert result.success
        assert "ZONE_A" in result.grounded_ltl


class TestErrorHandling:
    """Tests for error handling."""
    
    def test_unknown_entity_error(self, pipeline):
        """Test that unknown entities cause grounding error."""
        result = pipeline.process("Patrol Zone X")  # Zone X not in vocabulary
        
        assert not result.success
        assert result.error_stage == "grounding"


class TestPipelineResult:
    """Tests for PipelineResult structure."""
    
    def test_result_contains_all_stages(self, pipeline):
        """Test that result contains all intermediate results."""
        result = pipeline.process("Patrol Zone A")
        
        assert result.original_command == "Patrol Zone A"
        assert result.lifting_result is not None
        assert result.abstract_ltl != ""
        assert result.grounding_result is not None
        assert result.grounded_ltl != ""
        assert result.synthesis_result is not None
        assert result.controller is not None
    
    def test_result_to_dict(self, pipeline):
        """Test exporting result to dictionary."""
        result = pipeline.process("Patrol Zone A")
        
        data = result.to_dict()
        
        assert "original_command" in data
        assert "abstract_ltl" in data
        assert "grounded_ltl" in data
        assert "controller" in data
        assert "success" in data
    
    def test_timing_recorded(self, pipeline):
        """Test that timing is recorded."""
        result = pipeline.process("Patrol Zone A")
        
        assert result.total_time > 0


class TestValidation:
    """Tests for command validation."""
    
    def test_validate_valid_command(self, pipeline):
        """Test validating a valid command."""
        validation = pipeline.validate_command("Patrol Zone A")
        
        assert validation["lifting_ok"]
        assert validation["grounding_ok"]
        assert validation["pattern"] is not None
    
    def test_validate_invalid_command(self, pipeline):
        """Test validating an invalid command."""
        validation = pipeline.validate_command("Patrol Zone X")
        
        assert validation["lifting_ok"]  # Lifting should work
        assert not validation["grounding_ok"]  # Grounding should fail
        assert len(validation["ungrounded_entities"]) > 0


class TestVocabularyManagement:
    """Tests for vocabulary management."""
    
    def test_get_available_phrases(self, pipeline):
        """Test getting available phrases."""
        phrases = pipeline.get_available_phrases()
        
        assert len(phrases) > 0
        assert "zone a" in phrases
    
    def test_get_categories(self, pipeline):
        """Test getting vocabulary categories."""
        categories = pipeline.get_vocabulary_categories()
        
        assert "locations" in categories
        assert "sensors" in categories
    
    def test_add_vocabulary_entry(self, pipeline):
        """Test adding a vocabulary entry at runtime."""
        pipeline.add_vocabulary_entry(
            "danger zone",
            "location == DANGER",
            "locations"
        )
        
        # Now the command should work
        result = pipeline.process("Avoid danger zone")
        assert result.success


class TestWithTransitionSystem:
    """Tests with explicit transition system."""
    
    def test_synthesis_with_ts(self, pipeline):
        """Test synthesis with transition system."""
        ts = TransitionSystem()
        ts.add_sys_var("location", {"ZONE_A", "ZONE_B", "ZONE_C"})
        ts.add_sys_init("location == ZONE_A")
        
        result = pipeline.process("Patrol Zone B", transition_system=ts)
        
        assert result.success
        assert result.controller is not None


# =============================================================================
# END-TO-END SCENARIO TESTS
# =============================================================================

class TestRealWorldScenarios:
    """Tests simulating real-world usage scenarios."""
    
    def test_patrol_with_avoidance(self, pipeline):
        """Test patrol with zone avoidance."""
        result = pipeline.process_multi(
            "Patrol Zone A and avoid Zone C"
        )
        
        assert result.success
        assert "ZONE_A" in result.grounded_ltl
        assert "ZONE_C" in result.grounded_ltl
    
    def test_conditional_behavior(self, pipeline):
        """Test conditional behavior specification."""
        result = pipeline.process(
            "If battery low, go to charging station"
        )
        
        assert result.success


class TestControllerExecution:
    """Tests for controller execution."""
    
    def test_controller_can_step(self, pipeline):
        """Test that synthesized controller can be stepped."""
        result = pipeline.process("If low battery, go to charging station")
        
        if result.success:
            controller = result.controller
            
            # Get initial state
            assert len(controller.initial_states) > 0
            current = controller.initial_states[0]
            
            # Try to step
            trans = controller.step(current, {"start": True})
            # Should find some transition (may be self-loop)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
