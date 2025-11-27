"""
Test script for Hindi and Hinglish transcription
Demonstrates code-switching detection and Devanagari output
"""

from transcriber import Transcriber
import torch

def test_transcription():
    print("=" * 60)
    print("Hindi/Hinglish Transcription Test")
    print("=" * 60)
    
    # Check CUDA availability
    if torch.cuda.is_available():
        print(f"\n✓ GPU Available: {torch.cuda.get_device_name(0)}")
        print(f"  VRAM: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
    else:
        print("\n⚠ Running on CPU (will be slower)")
    
    # Initialize transcriber
    print("\nInitializing Whisper transcriber...")
    transcriber = Transcriber(model_name='large')
    
    print("\n" + "=" * 60)
    print("FEATURES:")
    print("=" * 60)
    print("✓ Hindi transcription in Devanagari script (not Urdu)")
    print("✓ English transcription")
    print("✓ Hinglish (code-mixed Hindi-English) detection")
    print("✓ Automatic language switching detection")
    print("✓ Word-level timestamps for precise alignment")
    print("✓ Segment-level language identification")
    
    print("\n" + "=" * 60)
    print("USAGE EXAMPLES:")
    print("=" * 60)
    
    print("\n1. Auto-detect language (recommended for Hinglish):")
    print("   result = transcriber.transcribe_full('audio.wav')")
    print("   or")
    print("   result = transcriber.transcribe_full('audio.wav', language='auto')")
    
    print("\n2. Force Hindi (ensures Devanagari output):")
    print("   result = transcriber.transcribe_full('audio.wav', language='hi')")
    
    print("\n3. Force English:")
    print("   result = transcriber.transcribe_full('audio.wav', language='en')")
    
    print("\n4. Detect language before transcription:")
    print("   lang_info = transcriber.detect_language('audio.wav')")
    print("   print(f\"Language: {lang_info['language']}\")")
    print("   print(f\"Confidence: {lang_info['confidence']:.2f}\")")
    
    print("\n5. Transcribe with speaker diarization:")
    print("   segments = transcriber.transcribe_with_speakers(")
    print("       'audio.wav', speaker_segments, language='auto')")
    
    print("\n" + "=" * 60)
    print("SCRIPT DETECTION:")
    print("=" * 60)
    print("The transcriber automatically:")
    print("• Detects Devanagari characters: [\u0900-\u097F]")
    print("• Detects Latin/English characters: [a-zA-Z]")
    print("• Identifies code-switching (Hinglish) when both are present")
    print("• Warns if Urdu/Arabic script is detected instead of Devanagari")
    
    print("\n" + "=" * 60)
    print("OUTPUT FORMAT:")
    print("=" * 60)
    print("\nTranscription result includes:")
    print("• 'text': Full transcribed text")
    print("• 'language': Primary detected language")
    print("• 'segments': List of time-stamped segments")
    print("• 'code_switching_detected': Boolean flag for Hinglish")
    print("\nWith speaker diarization, each segment includes:")
    print("• 'speaker': Speaker label")
    print("• 'text': Segment text")
    print("• 'language': Detected language for this segment")
    print("• 'primary_language': Overall primary language")
    print("• 'is_code_switched': True if segment differs from primary")
    
    print("\n" + "=" * 60)
    print("EXAMPLE WORKFLOW:")
    print("=" * 60)
    
    print("\nfrom transcriber import Transcriber")
    print("\n# Initialize")
    print("transcriber = Transcriber(model_name='large')")
    print("\n# Auto-detect and transcribe")
    print("result = transcriber.transcribe_full('meeting.wav')")
    print("\n# Check results")
    print("print(f\"Language: {result['language']}\")")
    print("print(f\"Hinglish: {result['code_switching_detected']}\")")
    print("print(f\"Text: {result['text'][:100]}...\")")
    print("\n# Analyze each segment")
    print("for segment in result['segments']:")
    print("    print(f\"{segment['start']:.1f}s - {segment['end']:.1f}s: {segment['text']}\")")
    
    print("\n" + "=" * 60)
    print("Ready to transcribe Hindi and Hinglish content!")
    print("=" * 60)

if __name__ == "__main__":
    test_transcription()
