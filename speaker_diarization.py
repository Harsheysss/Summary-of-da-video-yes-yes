"""
Speaker Diarization Module
Separates and identifies different speakers in audio
"""
from pyannote.audio import Pipeline
from pathlib import Path
import torch


class SpeakerDiarizer:
    """Identify and separate different speakers in audio"""
    
    def __init__(self, use_auth_token=None):
        """
        Initialize speaker diarization pipeline
        
        Args:
            use_auth_token (str, optional): HuggingFace auth token for pyannote models
        """
        self.use_auth_token = use_auth_token
        self.pipeline = None
    
    def load_model(self):
        """Load the speaker diarization model"""
        if self.pipeline is None:
            print("Loading speaker diarization model...")
            try:
                # Use pyannote's speaker diarization pipeline
                # Note: This requires authentication from HuggingFace
                # You can get a token from: https://huggingface.co/settings/tokens
                # Accept conditions at: https://huggingface.co/pyannote/speaker-diarization
                self.pipeline = Pipeline.from_pretrained(
                    "pyannote/speaker-diarization-3.1",
                    use_auth_token=self.use_auth_token
                )
                
                # Send to GPU if available
                if torch.cuda.is_available():
                    self.pipeline.to(torch.device("cuda"))
                    print("Using GPU for speaker diarization")
                else:
                    print("Using CPU for speaker diarization")
                    
                print("Speaker diarization model loaded successfully")
            except Exception as e:
                raise RuntimeError(f"Error loading speaker diarization model: {str(e)}\n"
                                 f"Please ensure you have accepted the terms at:\n"
                                 f"https://huggingface.co/pyannote/speaker-diarization-3.1")
    
    def diarize(self, audio_path):
        """
        Perform speaker diarization on audio file
        
        Args:
            audio_path (str): Path to audio file
            
        Returns:
            list: List of segments with speaker labels and timestamps
                  Format: [{'speaker': 'SPEAKER_00', 'start': 0.0, 'end': 5.2}, ...]
        """
        audio_path = Path(audio_path)
        
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        # Load model if not already loaded
        self.load_model()
        
        print(f"Performing speaker diarization on {audio_path.name}...")
        
        try:
            # Perform diarization
            diarization = self.pipeline(str(audio_path))
            
            # Convert to list format
            segments = []
            for turn, _, speaker in diarization.itertracks(yield_label=True):
                segments.append({
                    'speaker': speaker,
                    'start': turn.start,
                    'end': turn.end
                })
            
            print(f"Found {len(set(s['speaker'] for s in segments))} speakers "
                  f"in {len(segments)} segments")
            
            return segments
            
        except Exception as e:
            raise RuntimeError(f"Error during speaker diarization: {str(e)}")
    
    def merge_consecutive_segments(self, segments, gap_threshold=1.0):
        """
        Merge consecutive segments from the same speaker
        
        Args:
            segments (list): List of speaker segments
            gap_threshold (float): Maximum gap (in seconds) to merge segments
            
        Returns:
            list: Merged segments
        """
        if not segments:
            return []
        
        merged = []
        current = segments[0].copy()
        
        for segment in segments[1:]:
            # If same speaker and gap is small, merge
            if (segment['speaker'] == current['speaker'] and 
                segment['start'] - current['end'] <= gap_threshold):
                current['end'] = segment['end']
            else:
                merged.append(current)
                current = segment.copy()
        
        merged.append(current)
        return merged
