"""
Audio Extraction Module
Handles extraction of audio from various video formats and YouTube URLs
"""
import os
import re
from pathlib import Path
from moviepy import VideoFileClip
from pydub import AudioSegment
import config
import browser_cookie3


class AudioExtractor:
    """Extract audio from video files and YouTube URLs"""
    
    def __init__(self, temp_dir=config.TEMP_DIR):
        self.temp_dir = Path(temp_dir)
        self.temp_dir.mkdir(exist_ok=True)
        self.source_title = None  # Store the title of the source
        self.duration = 0  # Store the duration in seconds
    
    def is_youtube_url(self, url):
        """
        Check if the input is a YouTube URL
        
        Args:
            url (str): Input string to check
            
        Returns:
            bool: True if it's a YouTube URL
        """
        youtube_patterns = [
            r'(https?://)?(www\.)?(youtube|youtu|youtube-nocookie)\.(com|be)/',
            r'(https?://)?(www\.)?youtu\.be/',
        ]
        
        for pattern in youtube_patterns:
            if re.match(pattern, str(url)):
                return True
        return False
    
    def download_from_youtube(self, youtube_url, output_path=None):
        """
        Download audio from YouTube video
        
        Args:
            youtube_url (str): YouTube video URL
            output_path (str, optional): Path to save downloaded audio
            
        Returns:
            str: Path to downloaded audio file
        """
        try:
            import yt_dlp
        except ImportError:
            raise ImportError(
                "yt-dlp is required for YouTube downloads. "
                "Install it with: pip install yt-dlp"
            )
        
        if output_path is None:
            output_path = self.temp_dir / f"youtube_download.{config.AUDIO_FORMAT}"
        else:
            output_path = Path(output_path)
        
        print(f"Downloading audio from YouTube: {youtube_url}")
        
        # Try multiple download strategies automatically
        strategies = [
            # Strategy 1: Mobile web client (often bypasses restrictions)
            {
                'format': 'bestaudio[ext=m4a]/bestaudio/worst',
                'extractor_args': {
                    'youtube': {
                        'player_client': ['mweb'],
                        'skip': ['dash', 'hls'],
                    }
                },
            },
            # Strategy 2: TV embedded (no login required)
            {
                'format': 'bestaudio/worst',
                'extractor_args': {
                    'youtube': {
                        'player_client': ['tv_embedded'],
                    }
                },
            },
            # Strategy 3: Android client
            {
                'format': '140/bestaudio/worst',  # 140 is m4a audio
                'extractor_args': {
                    'youtube': {
                        'player_client': ['android'],
                    }
                },
            },
        ]
        
        last_error = None
        for i, strategy in enumerate(strategies, 1):
            try:
                print(f"Attempting download strategy {i}/{len(strategies)}...")
                ydl_opts = {
                    **strategy,
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': config.AUDIO_FORMAT,
                        'preferredquality': '192',
                    }],
                    'outtmpl': str(output_path.with_suffix('')),
                    'quiet': False,
                    'no_warnings': False,
                }
                
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(youtube_url, download=True)
                    video_title = info.get('title', 'unknown')
                    self.source_title = video_title
                    self.duration = info.get('duration', 0)  # Duration in seconds
                    print(f"✓ Successfully downloaded: {video_title}")
                    break  # Success! Exit the loop
            except Exception as e:
                last_error = e
                print(f"✗ Strategy {i} failed: {str(e)[:100]}")
                if i < len(strategies):
                    print(f"Trying next strategy...")
                continue
        else:
            # All strategies failed
            raise RuntimeError(f"All download strategies failed. Last error: {str(last_error)}")
        
        # Find the downloaded file
        final_path = output_path.with_suffix(f'.{config.AUDIO_FORMAT}')
        
        if not final_path.exists():
            # Try without suffix in case yt-dlp named it differently
            possible_files = list(self.temp_dir.glob(f"youtube_download*.{config.AUDIO_FORMAT}"))
            if possible_files:
                final_path = possible_files[0]
            
        print(f"Audio downloaded to: {final_path}")
        return str(final_path)
    
    def extract_from_video(self, video_path, output_audio_path=None):
        """
        Extract audio from video file (mp4, avi, mkv, etc.)
        
        Args:
            video_path (str): Path to video file
            output_audio_path (str, optional): Path to save extracted audio
            
        Returns:
            str: Path to extracted audio file
        """
        video_path = Path(video_path)
        
        if not video_path.exists():
            raise FileNotFoundError(f"Video file not found: {video_path}")
        
        # Store the filename as title (without extension)
        self.source_title = video_path.stem
        
        # Generate output path if not provided
        if output_audio_path is None:
            output_audio_path = self.temp_dir / f"{video_path.stem}_extracted.{config.AUDIO_FORMAT}"
        else:
            output_audio_path = Path(output_audio_path)
        
        print(f"Extracting audio from {video_path.name}...")
        
        try:
            # Load video and extract audio
            video = VideoFileClip(str(video_path))
            audio = video.audio
            
            # Capture duration
            self.duration = int(video.duration) if video.duration else 0
            
            # Write audio to file
            audio.write_audiofile(
                str(output_audio_path),
                fps=config.AUDIO_SAMPLE_RATE,
                verbose=False,
                logger=None
            )
            
            # Clean up
            audio.close()
            video.close()
            
            print(f"Audio extracted successfully to {output_audio_path}")
            return str(output_audio_path)
            
        except Exception as e:
            raise RuntimeError(f"Error extracting audio from video: {str(e)}")
    
    def convert_audio_format(self, audio_path, output_format='wav'):
        """
        Convert audio to specified format
        
        Args:
            audio_path (str): Path to audio file
            output_format (str): Desired audio format (default: wav)
            
        Returns:
            str: Path to converted audio file
        """
        audio_path = Path(audio_path)
        
        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        output_path = self.temp_dir / f"{audio_path.stem}_converted.{output_format}"
        
        print(f"Converting audio format to {output_format}...")
        
        try:
            audio = AudioSegment.from_file(str(audio_path))
            audio = audio.set_frame_rate(config.AUDIO_SAMPLE_RATE)
            audio.export(str(output_path), format=output_format)
            
            print(f"Audio converted successfully to {output_path}")
            return str(output_path)
            
        except Exception as e:
            raise RuntimeError(f"Error converting audio format: {str(e)}")
    
    def process_input(self, input_path):
        """
        Process input file (video, audio, or YouTube URL) and return standardized audio path
        
        Args:
            input_path (str): Path to input file or YouTube URL
            
        Returns:
            str: Path to processed audio file
        """
        # Check if it's a YouTube URL
        if self.is_youtube_url(input_path):
            return self.download_from_youtube(input_path)
        
        input_path = Path(input_path)
        
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")
        
        # Video formats
        video_extensions = ['.mp4', '.avi', '.mkv', '.mov', '.flv', '.wmv', '.webm']
        # Audio formats
        audio_extensions = ['.wav', '.mp3', '.m4a', '.flac', '.ogg', '.aac']
        
        file_ext = input_path.suffix.lower()
        
        if file_ext in video_extensions:
            # Extract audio from video
            return self.extract_from_video(input_path)
        elif file_ext in audio_extensions:
            # Convert to standard format if needed
            if file_ext != f'.{config.AUDIO_FORMAT}':
                return self.convert_audio_format(input_path, config.AUDIO_FORMAT)
            return str(input_path)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")
