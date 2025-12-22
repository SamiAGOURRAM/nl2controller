#!/usr/bin/env python3
"""
Simple Gemini Demo - Single Request
Tests one translation and one pattern extraction to avoid rate limits
"""

import time
from src.lifting.gemini_engine import GeminiLiftingEngine
from src.translation.gemini_translator import GeminiDarijaTranslator

# Your Gemini API key
GEMINI_API_KEY = "REDACTED_GEMINI_KEY"


def main():
    print("\n" + "=" * 70)
    print("🌟 GEMINI API SIMPLE TEST")
    print("=" * 70)
    print()
    print("Testing with minimal API calls to avoid rate limits...")
    print()

    # Test 1: Single Translation
    print("-" * 70)
    print("TEST 1: Darija Translation")
    print("-" * 70)

    translator = GeminiDarijaTranslator.from_api_key(GEMINI_API_KEY)
    darija = "sir l zone a"

    print(f"Input (Darija): {darija}")
    result = translator.translate(darija)
    print(f"Output (English): {result.english}")
    print(f"Confidence: {result.confidence:.2f}")

    if result.confidence < 0.8:
        print("⚠️  Using fallback translation (API rate limited or unavailable)")
    else:
        print("✅ Using Gemini API")
    print()

    # Wait to avoid rate limit
    print("Waiting 5 seconds to avoid rate limit...")
    time.sleep(5)

    # Test 2: Single Pattern Extraction
    print("-" * 70)
    print("TEST 2: LTL Pattern Extraction")
    print("-" * 70)

    engine = GeminiLiftingEngine.from_api_key(GEMINI_API_KEY)
    command = result.english

    print(f"Input: {command}")
    ltl_result = engine.lift(command)
    print(f"Pattern: {ltl_result.pattern.name}")
    print(f"Entities: {[e.text for e in ltl_result.entities]}")
    print(f"Abstract LTL: {ltl_result.abstract_ltl}")
    print(f"Confidence: {ltl_result.confidence:.2f}")

    if ltl_result.confidence < 0.8:
        print("⚠️  Using fallback extraction (API rate limited or unavailable)")
    else:
        print("✅ Using Gemini API")
    print()

    # Summary
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print()

    if result.confidence >= 0.8 and ltl_result.confidence >= 0.8:
        print("🎉 SUCCESS! Gemini API is working!")
        print()
        print("Next steps:")
        print("  1. Use Gemini in your pipeline")
        print("  2. Implement rate limiting for multiple requests")
        print("  3. See GEMINI_SETUP.md for full documentation")
    else:
        print("⚠️  FALLBACK MODE ACTIVE")
        print()
        print("Reasons:")
        print("  - API rate limited (429 error) → Wait 5-10 minutes")
        print("  - Network issue → Check connection")
        print("  - API key issue → Verify key is valid")
        print()
        print("Solutions:")
        print("  1. Wait 5-10 minutes for rate limit to reset")
        print("  2. Get new API key: https://aistudio.google.com/apikey")
        print("  3. Fallback still works! (dictionary-based)")
    print()


if __name__ == "__main__":
    main()
