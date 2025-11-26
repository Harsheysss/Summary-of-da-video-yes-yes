"""
Speech-to-Text Transcription Module
Uses OpenAI Whisper for transcription
"""
import whisper
from pathlib import Path
import torch


class Transcriber:
    def __init__(self, model_name='medium', device=None):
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
            result = self.model.transcribe(
                str(audio_path),
                language=language,
                task='transcribe'
            )
            
            print(f"Transcription completed - detected language: {result['language']}")
            return result
            
        except Exception as e:
            raise RuntimeError(f"Error during transcription: {str(e)}")
    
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
            # Transcribe the full audio with language detection per segment if no language specified
            transcribe_options = {
                'task': 'transcribe',
                'verbose': False
            }
            
            # If language is specified, use it; otherwise auto-detect per segment
            if language and language != 'auto':
                transcribe_options['language'] = language
            
            result = self.model.transcribe(
                str(audio_path),
                **transcribe_options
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
                    'language': trans_seg.get('language', result.get('language', 'unknown'))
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

