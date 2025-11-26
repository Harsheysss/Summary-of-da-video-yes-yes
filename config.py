"""
Configuration file for Meeting Summarizer
"""

# Supported languages
SUPPORTED_LANGUAGES = {
    'hindi': 'hi',
    'english': 'en',
}

# Whisper model size options: tiny, base, small, medium, large
# Using 'small' for better mixed-language handling (Hindi-English code-switching)
WHISPER_MODEL_SIZE = 'large'

# Sentiment analysis model
SENTIMENT_MODEL = 'cardiffnlp/twitter-xlm-roberta-base-sentiment'

# Audio processing settings
AUDIO_SAMPLE_RATE = 16000
AUDIO_FORMAT = 'wav'

# Output settings
OUTPUT_DIR = 'outputs'
TEMP_DIR = 'temp'
