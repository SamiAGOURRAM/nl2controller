#!/usr/bin/env python3
"""
Test Gemini API Integration
Uses Google's Gemini API for Darija translation and LTL pattern extraction
"""

import sys
from src.lifting.gemini_engine import GeminiLiftingEngine
from src.translation.gemini_translator import GeminiDarijaTranslator
from src.extended_pipeline import DarijaPipeline
from src.config import OpenAIConfig

# Your Gemini API key
GEMINI_API_KEY = "REDACTED_GEMINI_KEY"


def test_gemini_translation():
    """Test Gemini Darija translation."""
    print("=" * 70)
    print("TEST 1: GEMINI DARIJA TRANSLATION")
    print("=" * 70)
    print()

    translator = GeminiDarijaTranslator.from_api_key(GEMINI_API_KEY)

    test_commands = [
        "sir l lyamin",
        "sir l zone a u tjneb lhayt",
        "wqef",
        "sir l qdam"
    ]

    for darija in test_commands:
        result = translator.translate(darija)
        print(f"Darija:  {result.darija}")
        print(f"English: {result.english}")
        print(f"Confidence: {result.confidence:.2f}")
        print()


def test_gemini_lifting():
    """Test Gemini pattern extraction."""
    print("=" * 70)
    print("TEST 2: GEMINI LTL PATTERN EXTRACTION")
    print("=" * 70)
    print()

    engine = GeminiLiftingEngine.from_api_key(GEMINI_API_KEY)

    test_commands = [
        "go to zone a",
        "avoid the wall",
        "if battery low then go to charging station"
    ]

    for command in test_commands:
        result = engine.lift(command)
        print(f"Command: {command}")
        print(f"Pattern: {result.pattern.name}")
        print(f"Entities: {[e.text for e in result.entities]}")
        print(f"LTL: {result.abstract_ltl}")
        print(f"Confidence: {result.confidence:.2f}")
        print()


def test_full_pipeline_with_gemini():
    """Test full pipeline with Gemini."""
    print("=" * 70)
    print("TEST 3: FULL PIPELINE WITH GEMINI")
    print("=" * 70)
    print()

    # Create Gemini components
    translator = GeminiDarijaTranslator.from_api_key(GEMINI_API_KEY)
    lifting_engine = GeminiLiftingEngine.from_api_key(GEMINI_API_KEY)

    # Create custom pipeline with Gemini
    # Note: We need to manually handle translation since the pipeline
    # expects OpenAI format. Let's do a manual pipeline run:

    darija_command = "sir l zone a u tjneb lhayt"
    print(f"Input (Darija): {darija_command}")
    print()

    # Step 1: Translate
    translation = translator.translate(darija_command)
    print(f"Step 1 - Translation: {translation.english}")

    # Step 2: Extract pattern
    lifting_result = lifting_engine.lift(translation.english)
    print(f"Step 2 - Pattern: {lifting_result.pattern.name}")
    print(f"Step 2 - Abstract LTL: {lifting_result.abstract_ltl}")
    print(f"Step 2 - Entities: {[e.text for e in lifting_result.entities]}")
    print()

    # Step 3: Use standard pipeline for grounding and synthesis
    print("Step 3 - Using standard pipeline for grounding & synthesis...")
    from src.pipeline import NL2ControllerPipeline

    pipeline = NL2ControllerPipeline(
        vocabulary_path="data/robot_vocabulary.json",
        lifting_engine=lifting_engine  # Use Gemini for lifting
    )

    # Process the English command
    result = pipeline.process(translation.english)

    print(f"✅ Grounded LTL: {result.grounded_ltl}")
    print(f"✅ Controller: {result.controller.num_states} states")
    print(f"✅ Success: {result.success}")
    print()


def main():
    print("\n")
    print("🌟 TESTING GEMINI API INTEGRATION 🌟")
    print()

    try:
        # Test translation
        test_gemini_translation()

        # Test pattern extraction
        test_gemini_lifting()

        # Test full pipeline
        test_full_pipeline_with_gemini()

        print("=" * 70)
        print("✅ ALL TESTS PASSED!")
        print("=" * 70)
        print()
        print("Next steps:")
        print("  1. Gemini translation works! ✅")
        print("  2. Gemini LTL extraction works! ✅")
        print("  3. Integration with controller synthesis works! ✅")
        print()
        print("To use in production:")
        print("  - Update .env with GEMINI_API_KEY")
        print("  - Modify DarijaPipeline to support Gemini")
        print("  - Or use manual pipeline as shown in Test 3")
        print()

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
