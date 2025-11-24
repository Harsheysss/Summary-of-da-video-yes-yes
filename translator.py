"""
Translation Module
Translates text between Hindi, English, and Japanese
"""
from deep_translator import GoogleTranslator
import config


class Translator:
    """Translate text between supported languages"""
    
    def __init__(self):
        """Initialize translator"""
        self.supported_languages = config.SUPPORTED_LANGUAGES
        self.translators = {}
    
    def get_translator(self, source_lang, target_lang):
        """
        Get or create a translator for a language pair
        
        Args:
            source_lang (str): Source language code (en, hi, ja)
            target_lang (str): Target language code (en, hi, ja)
            
        Returns:
            GoogleTranslator: Translator instance
        """
        key = f"{source_lang}_{target_lang}"
        
        if key not in self.translators:
            self.translators[key] = GoogleTranslator(
                source=source_lang,
                target=target_lang
            )
        
        return self.translators[key]
    
    def translate(self, text, source_lang, target_lang):
        """
        Translate text from source to target language
        
        Args:
            text (str): Text to translate
            source_lang (str): Source language code or name
            target_lang (str): Target language code or name
            
        Returns:
            str: Translated text
        """
        if not text or text.strip() == '':
            return text
        
        # Convert language names to codes if needed
        source_code = self._get_language_code(source_lang)
        target_code = self._get_language_code(target_lang)
        
        # If source and target are the same, return original text
        if source_code == target_code:
            return text
        
        try:
            translator = self.get_translator(source_code, target_code)
            # Translate in chunks if text is too long
            if len(text) > 4500:  # Google Translate limit is ~5000
                return self._translate_long_text(text, source_code, target_code)
            else:
                return translator.translate(text)
        except Exception as e:
            print(f"Warning: Translation failed ({source_lang} -> {target_lang}): {str(e)}")
            return text  # Return original text if translation fails
    
    def _translate_long_text(self, text, source_code, target_code):
        """
        Translate long text by splitting into chunks
        
        Args:
            text (str): Long text to translate
            source_code (str): Source language code
            target_code (str): Target language code
            
        Returns:
            str: Translated text
        """
        translator = self.get_translator(source_code, target_code)
        
        # Split by sentences (simple approach)
        sentences = text.replace('。', '.').split('.')
        translated_sentences = []
        
        current_chunk = ""
        for sentence in sentences:
            if len(current_chunk) + len(sentence) < 4500:
                current_chunk += sentence + "."
            else:
                if current_chunk:
                    translated_sentences.append(translator.translate(current_chunk))
                current_chunk = sentence + "."
        
        if current_chunk:
            translated_sentences.append(translator.translate(current_chunk))
        
        return " ".join(translated_sentences)
    
    def _get_language_code(self, language):
        """
        Convert language name to code
        
        Args:
            language (str): Language name or code
            
        Returns:
            str: Language code
        """
        # If already a code, return it
        if language in ['en', 'hi', 'ja']:
            return language
        
        # Convert name to code
        language_lower = language.lower()
        if language_lower in self.supported_languages:
            return self.supported_languages[language_lower]
        
        # Default to treating as code
        return language
    
    def translate_segments(self, segments, target_lang):
        """
        Translate all segments to target language
        
        Args:
            segments (list): List of segments with 'text' and 'language' fields
            target_lang (str): Target language code or name
            
        Returns:
            list: Segments with added 'translated_text' field
        """
        target_code = self._get_language_code(target_lang)
        
        print(f"Translating {len(segments)} segments to {target_lang}...")
        
        translated_segments = []
        
        for i, segment in enumerate(segments):
            print(f"Translating segment {i+1}/{len(segments)}")
            
            source_lang = segment.get('language', 'auto')
            text = segment.get('text', '')
            
            # Auto-detect source language if needed
            if source_lang == 'auto':
                # Try to detect from text (simple heuristic)
                source_lang = self._detect_language_simple(text)
            
            translated_text = self.translate(text, source_lang, target_code)
            
            segment_copy = segment.copy()
            segment_copy['translated_text'] = translated_text
            segment_copy['translation_target'] = target_code
            translated_segments.append(segment_copy)
        
        print("Translation completed")
        return translated_segments
    
    def _detect_language_simple(self, text):
        """
        Simple language detection based on character ranges
        
        Args:
            text (str): Text to detect language from
            
        Returns:
            str: Detected language code
        """
        if not text:
            return 'en'
        
        # Check for Devanagari script (Hindi)
        if any('\u0900' <= char <= '\u097F' for char in text):
            return 'hi'
        
        # Check for Japanese scripts (Hiragana, Katakana, Kanji)
        if any('\u3040' <= char <= '\u30FF' or '\u4E00' <= char <= '\u9FFF' for char in text):
            return 'ja'
        
        # Default to English
        return 'en'
    
    def get_available_translations(self):
        """
        Get all available translation pairs
        
        Returns:
            list: List of available translation pairs
        """
        pairs = []
        langs = list(self.supported_languages.values())
        
        for source in langs:
            for target in langs:
                if source != target:
                    pairs.append(f"{source} -> {target}")
        
        return pairs
