"""
Quick Demo: Hindi/Hinglish Transcription
Run this to see a simple example of the new features
"""

from transcriber import Transcriber
import torch

print("=" * 70)
print("HINDI/HINGLISH TRANSCRIPTION DEMO")
print("=" * 70)

# Show GPU info
if torch.cuda.is_available():
    print(f"\n✓ Using GPU: {torch.cuda.get_device_name(0)}")
    print(f"  VRAM Available: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
else:
    print("\n⚠ Using CPU (transcription will be slower)")

print("\n" + "=" * 70)
print("INITIALIZING TRANSCRIBER")
print("=" * 70)

# Initialize with large model for best Hindi accuracy
transcriber = Transcriber(model_name='large')

print("\n" + "=" * 70)
print("KEY FEATURES")
print("=" * 70)

features = [
    "✓ Hindi transcription in Devanagari (देवनागरी) script",
    "✓ English transcription",
    "✓ Hinglish code-switching detection",
    "✓ Automatic language detection",
    "✓ Prevents Urdu script output (forces Devanagari)",
    "✓ Word-level timestamps",
    "✓ Segment-level language identification"
]

for feature in features:
    print(f"  {feature}")

print("\n" + "=" * 70)
print("USAGE EXAMPLES")
print("=" * 70)

print("\n1. TRANSCRIBE WITH AUTO-DETECT (Best for Hinglish):")
print("   " + "-" * 66)
print("   from transcriber import Transcriber")
print("   ")
print("   transcriber = Transcriber(model_name='large')")
print("   result = transcriber.transcribe_full('audio.wav')")
print("   ")
print("   # Check results")
print("   print(result['language'])              # Primary language")
print("   print(result['code_switching_detected']) # True if Hinglish")
print("   print(result['text'])                  # Transcribed text")

print("\n2. FORCE HINDI (Devanagari only):")
print("   " + "-" * 66)
print("   result = transcriber.transcribe_full('audio.wav', language='hi')")
print("   # Output will be in Devanagari: यह हिंदी में है")

print("\n3. DETECT LANGUAGE FIRST:")
print("   " + "-" * 66)
print("   lang_info = transcriber.detect_language('audio.wav')")
print("   ")
print("   print(f\"Language: {lang_info['language']}\")")
print("   print(f\"Confidence: {lang_info['confidence']:.2%}\")")
print("   ")
print("   # Will warn if Hinglish detected:")
print("   # 'Potential Hinglish detected (Hindi: 0.45, English: 0.42)'")

print("\n4. WITH SPEAKER DIARIZATION:")
print("   " + "-" * 66)
print("   segments = transcriber.transcribe_with_speakers(")
print("       'audio.wav',")
print("       speaker_segments,")
print("       language='auto'  # Auto-detect")
print("   )")
print("   ")
print("   for seg in segments:")
print("       print(f\"{seg['speaker']}: {seg['text']}\")")
print("       if seg['is_code_switched']:")
print("           print(\"  ⚠ Code-switched!\")")

print("\n" + "=" * 70)
print("LANGUAGE DETECTION")
print("=" * 70)

print("\nThe system detects languages by analyzing:")
print("  • Devanagari characters: [\u0900-\u097F]  → Hindi")
print("  • Latin characters: [a-zA-Z]       → English")
print("  • Both present:                    → Hinglish")

print("\nExamples:")
print("  'यह हिंदी है'                      → Hindi")
print("  'This is English'                  → English")
print("  'यह एक test है'                    → Hinglish (code-switched)")

print("\n" + "=" * 70)
print("SAMPLE OUTPUTS")
print("=" * 70)

print("\nHindi Input: 'यह एक परीक्षण है'")
print("Output:")
print("  {")
print("    'language': 'hi',")
print("    'text': 'यह एक परीक्षण है',")
print("    'code_switching_detected': False")
print("  }")

print("\nHinglish Input: 'यह एक test है, let's see कैसे काम करता है'")
print("Output:")
print("  {")
print("    'language': 'hi',")
print("    'text': 'यह एक test है, let's see कैसे काम करता है',")
print("    'code_switching_detected': True")
print("  }")

print("\n" + "=" * 70)
print("PREVENTING URDU SCRIPT")
print("=" * 70)

print("\nThe system automatically:")
print("  1. Validates output script")
print("  2. Warns if Urdu/Arabic script detected instead of Devanagari")
print("  3. Recommends using language='hi' to force Devanagari")

print("\nExample warning:")
print("  ⚠ WARNING: Detected Urdu script instead of Devanagari")
print("  ℹ Recommendation: Explicitly set language='hi' for Hindi content")

print("\n" + "=" * 70)
print("READY TO USE!")
print("=" * 70)

print("\nYou can now transcribe:")
print("  ✓ Pure Hindi videos (in Devanagari)")
print("  ✓ Pure English videos")
print("  ✓ Mixed Hindi-English (Hinglish) videos")
print("  ✓ Videos with code-switching between languages")

print("\nFor more details, see: HINDI_HINGLISH_GUIDE.md")

print("\n" + "=" * 70)
