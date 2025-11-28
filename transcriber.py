"""
Speech-to-Text Transcription Module
Uses OpenAI Whisper for transcription
"""
import whisper
from pathlib import Path
import torch
import re
from deep_translator import GoogleTranslator


class Transcriber:
    def __init__(self, model_name='large-v3', device=None):
        """Initialize the transcriber with Whisper model.
        
        Args:
            model_name: Whisper model size ('tiny', 'base', 'small', 'medium', 'large')
            device: Device to use ('cuda' or 'cpu'). If None, will auto-detect.
        """
        self.model_name = model_name
        
        if device is None:
            self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        else:
            self.device = device
        
        self.model = None
        
        # Common English words to keep in English (not translate back to Hindi)
        self.keep_english = {
            'pizza', 'hut', 'chinese', 'chicken', 'restaurant', 'nature',
            'option', 'options', 'single', 'sentence', 'true', 'false',
            'yes', 'no', 'fusion', 'cuisine', 'french', 'italian',
            'chef', 'menu', 'dish', 'sauce', 'barbecue', 'architect',
            'painter', 'writer', 'makeup', 'indian', 'fusion',
        }
        
        print(f"Transcriber initialized with device: {self.device}")
    
    def load_model(self):
        """Load the Whisper model."""
        if self.model is None:
            print(f"Loading Whisper model '{self.model_name}'...")
            self.model = whisper.load_model(self.model_name, device=self.device)
            print(f"Model loaded successfully on {self.device}")
    
    def transcribe_full(self, audio_path, language=None):
        """Transcribe audio file to text with timestamps.
        
        Args:
            audio_path: Path to audio file
            language: Language code (optional, e.g., 'en', 'hi', 'ja')
            
        Returns:
            dict: Transcription results with text, segments, and language
        """
        if self.model is None:
            self.load_model()
        
        audio_path = Path(audio_path)
        print(f"Transcribing {audio_path.name}...")
        
        try:
            # For Hindi, let Whisper translate to English first (it does this perfectly)
            # Then we'll translate back to Hindi while keeping English words
            result = self.model.transcribe(
                str(audio_path),
                language=language,
                task='transcribe'
            )
            
            # If Hindi detected, convert English translation back to Hindi with English words preserved
            if language == 'hi' or result.get('language') == 'hi':
                print("Post-processing: Converting to Hindi while preserving English words...")
                result = self._english_to_hinglish(result)
                result['language'] = 'hi'
            
            print(f"Transcription completed - language: {result['language']}")
            return result
            
        except Exception as e:
            raise RuntimeError(f"Error during transcription: {str(e)}")
    
    def _english_to_hinglish(self, result):
        """Convert English transcription to Hindi while preserving English words.
        
        Args:
            result: Whisper transcription result (in English)
            
        Returns:
            dict: Result with Hindi + English mix
        """
        translator = GoogleTranslator(source='en', target='hi')
        
        # Process segments
        if 'segments' in result:
            for segment in result['segments']:
                if 'text' in segment:
                    text = segment['text'].strip()
                    if text:
                        # Translate to Hindi
                        try:
                            hindi_text = translator.translate(text)
                            # Restore English words that should stay in English
                            hindi_text = self._restore_english_words_from_translation(text, hindi_text)
                            segment['text'] = hindi_text
                        except Exception as e:
                            print(f"Translation error: {e}")
                            # Keep original if translation fails
        
        # Process full text
        if 'text' in result:
            try:
                hindi_text = translator.translate(result['text'])
                hindi_text = self._restore_english_words_from_translation(result['text'], hindi_text)
                result['text'] = hindi_text
            except:
                pass
        
        return result
    
    def _restore_english_words_from_translation(self, original_english, translated_hindi):
        """Restore English words that should remain in English.
        
        Args:
            original_english: Original English text
            translated_hindi: Translated Hindi text
            
        Returns:
            str: Hindi text with English words restored
        """
        # Find English words in original that should stay English
        words_original = original_english.lower().split()
        
        for word in words_original:
            # Clean punctuation
            clean_word = re.sub(r'[^\w]', '', word)
            if clean_word in self.keep_english:
                # Find this word in English and preserve it in the translation
                # Use case-insensitive replacement
                pattern = re.compile(re.escape(clean_word), re.IGNORECASE)
                # Find the word with its original case in original text
                match = pattern.search(original_english)
                if match:
                    original_word = match.group()
                    # The translated version might have translated this word
                    # We need to find and replace it back
                    # This is approximate - we'll just ensure the English word appears
                    if original_word.lower() not in translated_hindi.lower():
                        # Word was translated, try to put it back
                        # Simple approach: replace common Hindi translations
                        translated_hindi = self._replace_hindi_with_english(translated_hindi, original_word)
        
        return translated_hindi
    
    def _replace_hindi_with_english(self, hindi_text, english_word):
        """Replace Hindi translation of English word back to English.
        
        Args:
            hindi_text: Text in Hindi
            english_word: English word to restore
            
        Returns:
            str: Text with English word restored
        """
        # Common translations to reverse
        replacements = {
            'pizza': ['पिज्जा', 'पीज़ा'],
            'hut': ['झोपड़ी', 'हट'],
            'chinese': ['चीनी', 'चाइनीज'],
            'chicken': ['चिकन', 'मुर्गी'],
            'restaurant': ['रेस्तरां', 'रेस्टोरेंट'],
            'nature': ['प्रकृति', 'नेचर'],
            'option': ['विकल्प', 'ऑप्शन'],
            'options': ['विकल्प', 'ऑप्शंस'],
        }
        
        word_lower = english_word.lower()
        if word_lower in replacements:
            for hindi_version in replacements[word_lower]:
                hindi_text = hindi_text.replace(hindi_version, english_word)
        
        return hindi_text
    
    def transcribe_with_speakers(self, audio_path, speaker_segments, language=None):
        """Transcribe audio and align with speaker segments.
        
        Args:
            audio_path: Path to audio file
            speaker_segments: List of dicts with 'start', 'end', 'speaker' keys
            language: Language code
            
        Returns:
            list: Segments with speaker labels and text
        """
        if self.model is None:
            self.load_model()
        
        audio_path = Path(audio_path)
        print(f"Transcribing with speaker alignment...")
        
        try:
            # Transcribe the full audio
            result = self.model.transcribe(
                str(audio_path),
                language=language,
                task='transcribe'
            )
            
            # Align transcription segments with speaker segments
            segments_with_speakers = []
            
            for trans_seg in result['segments']:
                # Find which speaker segment this transcription belongs to
                speaker = 'Unknown'
                for spk_seg in speaker_segments:
                    if (trans_seg['start'] >= spk_seg['start'] and 
                        trans_seg['end'] <= spk_seg['end']):
                        speaker = spk_seg['speaker']
                        break
                    elif (trans_seg['start'] < spk_seg['end'] and 
                          trans_seg['end'] > spk_seg['start']):
                        # Overlapping segment - assign to speaker with most overlap
                        speaker = spk_seg['speaker']
                
                segments_with_speakers.append({
                    'speaker': speaker,
                    'start': trans_seg['start'],
                    'end': trans_seg['end'],
                    'text': trans_seg['text'].strip(),
                    'language': result['language']
                })
            
            print(f"Aligned {len(segments_with_speakers)} segments with speakers")
            return segments_with_speakers
            
        except Exception as e:
            raise RuntimeError(f"Error during transcription with speakers: {str(e)}")
    
    def detect_language(self, audio_path):
        """Detect the language of the audio.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            str: Language code (e.g., 'en', 'hi', 'ja')
        """
        if self.model is None:
            self.load_model()
        
        audio_path = Path(audio_path)
        print("Detecting language...")
        
        try:
            # Load audio and pad/trim to 30 seconds
            audio = whisper.load_audio(str(audio_path))
            audio = whisper.pad_or_trim(audio)
            
            # Make log-Mel spectrogram
            mel = whisper.log_mel_spectrogram(audio).to(self.model.device)
            
            # Detect language
            _, probs = self.model.detect_language(mel)
            detected_lang = max(probs, key=probs.get)
            
            print(f"Detected language: {detected_lang} (confidence: {probs[detected_lang]:.2f})")
            return detected_lang
            
        except Exception as e:
            print(f"Warning: Language detection failed ({str(e)}), defaulting to English")
            return 'en'

