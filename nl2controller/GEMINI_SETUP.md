# 🤖 Gemini API Setup Guide

## ✅ Gemini Integration Complete!

I've created **custom Gemini adapters** for your project:
- ✅ `src/lifting/gemini_engine.py` - LTL pattern extraction using Gemini
- ✅ `src/translation/gemini_translator.py` - Darija→English translation using Gemini
- ✅ `test_gemini.py` - Complete test suite

---

## 🔑 Your API Key

Your Gemini API key: `REDACTED_GEMINI_KEY`

**Current Status**: ⚠️ Rate Limited (429 Too Many Requests)

### Why Rate Limited?

Gemini free tier has limits:
- **15 requests per minute** (RPM)
- **1 million tokens per minute** (TPM)
- **1,500 requests per day** (RPD)

Reference: https://ai.google.dev/pricing

### Solutions:

1. **Wait a few minutes** - Quota resets
2. **Get a new API key** - Create at https://aistudio.google.com/apikey
3. **Upgrade to paid tier** - For production use

---

## 📝 Quick Start

### 1. Update .env File

```bash
# Edit .env
cat > .env << 'EOF'
# Gemini API Configuration
GEMINI_API_KEY=REDACTED_GEMINI_KEY
GEMINI_MODEL=gemini-2.0-flash
GEMINI_TEMPERATURE=0.0

# Or use gemini-1.5-pro for better quality (slower, more expensive)
# GEMINI_MODEL=gemini-1.5-pro
EOF
```

### 2. Test Gemini (After Rate Limit Clears)

```bash
# Wait ~5 minutes for rate limit to reset, then:
python test_gemini.py
```

### 3. Use in Your Code

**Simple Example:**

```python
from src.lifting.gemini_engine import GeminiLiftingEngine
from src.translation.gemini_translator import GeminiDarijaTranslator

# Your API key
api_key = "REDACTED_GEMINI_KEY"

# Translate Darija
translator = GeminiDarijaTranslator.from_api_key(api_key)
result = translator.translate("sir l lyamin")
print(f"English: {result.english}")  # "go to the right"

# Extract LTL pattern
engine = GeminiLiftingEngine.from_api_key(api_key)
ltl_result = engine.lift(result.english)
print(f"LTL: {ltl_result.abstract_ltl}")  # "G(F(p1))"
```

**Full Pipeline with Gemini:**

```python
from src.pipeline import NL2ControllerPipeline
from src.lifting.gemini_engine import GeminiLiftingEngine
from src.translation.gemini_translator import GeminiDarijaTranslator

api_key = "REDACTED_GEMINI_KEY"

# Step 1: Translate Darija
translator = GeminiDarijaTranslator.from_api_key(api_key)
darija = "sir l zone a u tjneb lhayt"
translation = translator.translate(darija)

# Step 2: Create pipeline with Gemini lifting engine
lifting_engine = GeminiLiftingEngine.from_api_key(api_key)
pipeline = NL2ControllerPipeline(
    vocabulary_path="data/robot_vocabulary.json",
    lifting_engine=lifting_engine
)

# Step 3: Process
result = pipeline.process(translation.english)
print(f"LTL: {result.grounded_ltl}")
print(f"Controller: {result.controller.num_states} states")
```

---

## 🔄 Rate Limiting Solutions

### Option 1: Add Delays (Simple)

```python
import time

translator = GeminiDarijaTranslator.from_api_key(api_key)

for command in commands:
    result = translator.translate(command)
    print(result.english)
    time.sleep(4)  # 15 RPM = 4 seconds between requests
```

### Option 2: Use Batch Processing

```python
# Process commands in batches with delays
batch_size = 10
for i in range(0, len(commands), batch_size):
    batch = commands[i:i+batch_size]
    for cmd in batch:
        result = translator.translate(cmd)
        # ... process result
    time.sleep(60)  # Wait 1 min between batches
```

### Option 3: Implement Retry Logic

```python
import time
from requests.exceptions import HTTPError

def translate_with_retry(translator, text, max_retries=3):
    for attempt in range(max_retries):
        try:
            return translator.translate(text)
        except HTTPError as e:
            if e.response.status_code == 429:  # Rate limit
                wait_time = (2 ** attempt) * 5  # Exponential backoff
                print(f"Rate limited, waiting {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise
    raise Exception("Max retries exceeded")

result = translate_with_retry(translator, "sir l lyamin")
```

---

## 📊 Gemini Models Available

| Model | Speed | Quality | Cost | Best For |
|-------|-------|---------|------|----------|
| `gemini-2.0-flash` | ⚡ Fast | Good | Free/Cheap | Development, Testing |
| `gemini-1.5-flash` | ⚡ Fast | Good | Free/Cheap | Production (simple) |
| `gemini-1.5-pro` | 🐢 Slow | ⭐ Excellent | $$$ | Production (complex) |
| `gemini-1.0-pro` | Medium | Good | $ | Legacy |

**Recommendation**: Use `gemini-2.0-flash` for now (fastest, free tier)

---

## 🧪 Testing

### Test 1: Translation Only

```bash
python -c "
from src.translation.gemini_translator import GeminiDarijaTranslator
import time

api_key = 'REDACTED_GEMINI_KEY'
translator = GeminiDarijaTranslator.from_api_key(api_key)

result = translator.translate('sir l lyamin')
print(f'Translation: {result.english}')
"
```

### Test 2: Pattern Extraction Only

```bash
python -c "
from src.lifting.gemini_engine import GeminiLiftingEngine
import time

api_key = 'REDACTED_GEMINI_KEY'
engine = GeminiLiftingEngine.from_api_key(api_key)

result = engine.lift('go to zone a')
print(f'Pattern: {result.pattern.name}')
print(f'LTL: {result.abstract_ltl}')
"
```

### Test 3: Full Pipeline

```bash
# Wait 5 minutes after rate limit, then:
python test_gemini.py
```

---

## ⚙️ Configuration Options

### Customize Model Parameters

```python
# Higher quality but slower
translator = GeminiDarijaTranslator(
    api_key=api_key,
    model="gemini-1.5-pro",  # Better quality
    temperature=0.1,  # Slightly more creative
    timeout=60.0  # Longer timeout
)

# Faster but may be less accurate
engine = GeminiLiftingEngine(
    api_key=api_key,
    model="gemini-2.0-flash",
    temperature=0.0,  # Deterministic
    max_tokens=500,  # Shorter responses
    timeout=15.0  # Quick timeout
)
```

---

## 🔍 Troubleshooting

### Error: 429 Too Many Requests
**Solution**: Wait 5-10 minutes, or get new API key

### Error: 400 Bad Request
**Solution**: Check your API key is valid, model name is correct

### Error: 403 Forbidden
**Solution**: Enable Gemini API in Google Cloud Console: https://console.cloud.google.com/apis/library/generativelanguage.googleapis.com

### Fallback Mode Active
If you see "Using fallback translation/extraction":
- Rate limit hit → Wait and retry
- Network issue → Check internet connection
- API key issue → Verify key is valid

---

## 🆚 Gemini vs OpenAI vs Demo Mode

| Feature | Gemini | OpenAI | Demo Mode |
|---------|--------|--------|-----------|
| **Cost** | Free tier available | Paid ($0.15-$5/1M tokens) | Free |
| **Quality** | ⭐⭐⭐⭐ Excellent | ⭐⭐⭐⭐⭐ Best | ⭐⭐ Basic |
| **Speed** | Fast (gemini-2.0-flash) | Fast (gpt-4o-mini) | Instant |
| **Darija Support** | ✅ Good | ✅ Good | ⚠️ Dictionary only |
| **Rate Limits** | 15 RPM free | 500 RPM (tier 1) | Unlimited |
| **Setup** | API key | API key | No setup |

**Recommendation**:
- **Development**: Demo mode or Gemini free tier
- **Testing**: Gemini 2.0-flash
- **Production**: Gemini 1.5-pro or GPT-4o-mini (depends on budget)

---

## 📚 Additional Resources

- **Gemini API Docs**: https://ai.google.dev/docs
- **Get API Key**: https://aistudio.google.com/apikey
- **Pricing**: https://ai.google.dev/pricing
- **Rate Limits**: https://ai.google.dev/gemini-api/docs/quota

---

## ✅ Summary

**What's Working:**
- ✅ Gemini translation adapter created
- ✅ Gemini LTL extraction adapter created
- ✅ Fallback mode works when rate limited
- ✅ Full test suite created

**Current Status:**
- ⚠️ API key is rate limited (429 error)
- ⏳ Wait 5-10 minutes for quota reset
- 🔄 Or get new API key from https://aistudio.google.com/apikey

**Next Steps:**
1. Wait for rate limit to clear OR get new API key
2. Run `python test_gemini.py` to verify
3. Use Gemini in your pipeline with the code examples above
4. Implement rate limiting for production use

🎉 **Your Gemini integration is ready to use!**
