# Hindi and Hinglish Transcription Guide

## Overview

The transcription system now fully supports:
- **Hindi** transcription in Devanagari script (देवनागरी)
- **English** transcription
- **Hinglish** (code-mixed Hindi-English) with automatic detection
- **Code-switching** detection at segment level

## Key Features

### 1. Devanagari Script Output
- Hindi text is **always** output in Devanagari (देवनागरी), never in Urdu/Arabic script
- Automatic validation to detect and warn about script issues
- Proper Unicode range support for Devanagari characters (U+0900 to U+097F)

### 2. Code-Switching Detection
- Automatically detects when speakers switch between Hindi and English
- Word-level timestamps enable precise language switching points
- Each segment is labeled with its detected language

### 3. Multi-Language Intelligence
- Auto-detects primary language of audio
- Identifies Hinglish when both Hindi and English probabilities are similar
- Per-segment language detection for mixed content

## Usage Examples

### Basic Transcription

```python
from transcriber import Transcriber

# Initialize transcriber
transcriber = Transcriber(model_name='large')

# Auto-detect language (recommended for Hinglish)
result = transcriber.transcribe_full('audio.wav')

# Check what was detected
print(f"Primary Language: {result['language']}")
print(f"Hinglish Detected: {result['code_switching_detected']}")
print(f"Text: {result['text']}")
```

### Force Hindi (Devanagari)

```python
# Explicitly set language to Hindi
result = transcriber.transcribe_full('audio.wav', language='hi')

# Hindi text will be in Devanagari
print(result['text'])  # Output: "यह एक उदाहरण है"
```

### Detect Language First

```python
# Get detailed language information
lang_info = transcriber.detect_language('audio.wav')

print(f"Language: {lang_info['language']}")
print(f"Confidence: {lang_info['confidence']:.2f}")
print(f"Top 3 candidates: {lang_info['top_candidates']}")

# Will warn if potential Hinglish detected
# Example output:
# "Potential Hinglish detected (Hindi: 0.45, English: 0.42)"
```

### Transcribe with Speaker Diarization

```python
# Get speaker segments first (from speaker diarization)
speaker_segments = [
    {'start': 0.0, 'end': 5.2, 'speaker': 'Speaker_0'},
    {'start': 5.2, 'end': 10.5, 'speaker': 'Speaker_1'},
]

# Transcribe with speaker alignment
segments = transcriber.transcribe_with_speakers(
    'audio.wav', 
    speaker_segments,
    language='auto'  # or 'hi', 'en', None
)

# Analyze results
for seg in segments:
    print(f"{seg['speaker']}: {seg['text']}")
    print(f"  Language: {seg['language']}")
    if seg['is_code_switched']:
        print(f"  ⚠ Code-switched from {seg['primary_language']}")
```

## Language Codes

| Language | Code | Script |
|----------|------|--------|
| Auto-detect | `'auto'` or `None` | - |
| Hindi | `'hi'` | Devanagari (देवनागरी) |
| English | `'en'` | Latin |
| Hinglish | `'auto'` (recommended) | Mixed |

## Output Format

### Full Transcription Result

```python
{
    'text': 'Full transcribed text...',
    'language': 'hi',  # Primary detected language
    'code_switching_detected': True,  # Bool flag for Hinglish
    'segments': [
        {
            'start': 0.0,
            'end': 5.2,
            'text': 'यह एक example है',
            'words': [...]  # Word-level details
        },
        ...
    ]
}
```

### Speaker-Aligned Segments

```python
[
    {
        'speaker': 'Speaker_0',
        'start': 0.0,
        'end': 5.2,
        'text': 'यह एक example है',
        'language': 'hinglish',  # Detected language for this segment
        'primary_language': 'hi',  # Overall primary language
        'is_code_switched': True  # True if different from primary
    },
    ...
]
```

### Language Detection Result

```python
{
    'language': 'hi',
    'confidence': 0.85,
    'top_candidates': [
        ('hi', 0.85),
        ('en', 0.12),
        ('ur', 0.02)
    ],
    'all_probabilities': {...}  # All language probabilities
}
```

## How It Works

### 1. Script Detection

The system uses Unicode ranges to detect scripts:

```python
# Devanagari detection
Devanagari: [\u0900-\u097F]
Examples: अ आ इ ई उ ऊ ... क ख ग घ ...

# Latin detection
Latin: [a-zA-Z]
Examples: a b c ... A B C ...

# Code-switching detection
If both scripts present → Hinglish
```

### 2. Language Classification

For each segment:
- **Devanagari only** → `'hi'` (Hindi)
- **Latin only** → `'en'` (English)
- **Both scripts** → `'hinglish'` (Code-mixed)
- **Neither** → Falls back to primary language

### 3. Devanagari Validation

```python
# Checks for incorrect script output
if has_urdu_script and not has_devanagari:
    print("WARNING: Detected Urdu script instead of Devanagari")
    print("Recommendation: Set language='hi' explicitly")
```

## Configuration

In `config.py`:

```python
SUPPORTED_LANGUAGES = {
    'hindi': 'hi',
    'english': 'en',
    'hinglish': 'auto',  # Auto-detect for code-mixed
    'auto': 'auto',      # Auto-detect any language
}

# Using 'large' model for best accuracy with Hinglish
WHISPER_MODEL_SIZE = 'large'
```

## Best Practices

### For Pure Hindi Content
```python
# Explicitly set language to ensure Devanagari
result = transcriber.transcribe_full('hindi_audio.wav', language='hi')
```

### For Pure English Content
```python
result = transcriber.transcribe_full('english_audio.wav', language='en')
```

### For Hinglish Content (Recommended)
```python
# Use auto-detect to handle code-switching
result = transcriber.transcribe_full('hinglish_audio.wav', language='auto')
# or
result = transcriber.transcribe_full('hinglish_audio.wav')  # auto is default
```

### For Unknown Content
```python
# Detect language first
lang_info = transcriber.detect_language('audio.wav')

# Then transcribe with detected language
result = transcriber.transcribe_full(
    'audio.wav', 
    language=lang_info['language']
)
```

## Troubleshooting

### Issue: Getting Urdu Script Instead of Devanagari

**Solution:**
```python
# Explicitly set language to Hindi
result = transcriber.transcribe_full('audio.wav', language='hi')
```

The system will warn you:
```
WARNING: Detected Urdu script instead of Devanagari
Recommendation: Explicitly set language='hi' for Hindi content.
```

### Issue: Hinglish Not Detected

**Symptoms:**
- Code-switching not recognized
- All segments marked as single language

**Solution:**
```python
# Ensure you're using auto-detect mode
result = transcriber.transcribe_full('audio.wav', language='auto')

# Check the result
if result['code_switching_detected']:
    print("Hinglish detected!")
```

### Issue: Poor Hindi Accuracy

**Solutions:**
1. Use larger model: `Transcriber(model_name='large')`
2. Explicitly set language: `language='hi'`
3. Check audio quality (16kHz sample rate recommended)

## Model Requirements

- **Model**: OpenAI Whisper (any size)
- **Recommended**: `large` for best Hindi/Hinglish accuracy
- **Minimum**: `small` for basic Hindi support
- **VRAM**: 
  - Large: ~10GB
  - Medium: ~5GB
  - Small: ~2GB
- **CPU**: Works but slower (3-5x real-time)

## Examples of Output

### Hindi (Devanagari)
```
Input Audio: "यह एक परीक्षण है"
Output: यह एक परीक्षण है
Language: hi
Code-switching: False
```

### English
```
Input Audio: "This is a test"
Output: This is a test
Language: en
Code-switching: False
```

### Hinglish
```
Input Audio: "यह एक test है, let's see कैसे काम करता है"
Output: यह एक test है, let's see कैसे काम करता है
Language: hi (or en, depending on dominance)
Code-switching: True
```

## Integration with Main Pipeline

The transcription system integrates seamlessly with:

1. **Audio Extraction** → Extracts audio from video
2. **Language Detection** → Auto-detects or uses specified language
3. **Speaker Diarization** → Identifies who speaks when
4. **Transcription** → Converts speech to text (Devanagari for Hindi)
5. **Translation** → Translates to other languages if needed
6. **Summarization** → Creates summary from transcription

All steps support Hindi, English, and Hinglish!
