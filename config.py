"""
Configuration file for Meeting Summarizer
"""

# Supported languages
SUPPORTED_LANGUAGES = {
    'hindi': 'hi',
    'english': 'en',
    'hinglish': 'auto',  # Auto-detect for code-mixed Hindi-English
    'auto': 'auto',  # Auto-detect any language
}

# Transcription output format
# 'romanized' - Hindi words in Roman/Latin script (aur unhone ye kaha)
# 'devanagari' - Hindi in Devanagari script (और उन्होंने ये कहा)
TRANSCRIPTION_FORMAT = 'romanized'  # Default to romanized for better readability

# Whisper model size options: tiny, base, small, medium, large, large-v3
# Using 'large-v3' for best accuracy with Hinglish and less hallucination
# Use 'medium' for balance, 'small' for speed
WHISPER_MODEL_SIZE = 'large-v3'

# Sentiment analysis model
SENTIMENT_MODEL = 'cardiffnlp/twitter-xlm-roberta-base-sentiment'

# Performance settings
BATCH_SIZE = 16  # For sentiment analysis batching

# Audio processing settings
AUDIO_SAMPLE_RATE = 16000
AUDIO_FORMAT = 'wav'

# Output settings
OUTPUT_DIR = 'outputs'
TEMP_DIR = 'temp'
