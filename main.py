"""
Meeting Summarizer - Main Application
Analyzes meetings from audio/video files with speaker diarization, 
transcription, sentiment analysis, and translation support.

Supports: Hindi, English, and Japanese
"""
import argparse
import sys
import os
from pathlib import Path

# Import our modules
from audio_extractor import AudioExtractor
from speaker_diarization import SpeakerDiarizer
from transcriber import Transcriber
from sentiment_analyzer import SentimentAnalyzer
from translator import Translator
from summarizer import TextSummarizer
from output_formatter import OutputFormatter
import config


class MeetingSummarizer:
    """Main application class for meeting summarization"""
    
    def __init__(self, huggingface_token=None):
        """
        Initialize the meeting summarizer
        
        Args:
            huggingface_token (str, optional): HuggingFace token for pyannote
        """
        import torch
        
        print("Initializing Meeting Summarizer...")
        
        # Check GPU availability
        if torch.cuda.is_available():
            gpu_name = torch.cuda.get_device_name(0)
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1024**3
            print(f"✓ GPU DETECTED: {gpu_name} ({gpu_memory:.1f} GB)")
            print(f"  CUDA Version: {torch.version.cuda}")
        else:
            print("⚠ No GPU detected - using CPU (processing will be slower)")
        
        self.audio_extractor = AudioExtractor()
        self.diarizer = SpeakerDiarizer(use_auth_token=huggingface_token)
        self.transcriber = Transcriber(model_name=config.WHISPER_MODEL_SIZE)
        self.sentiment_analyzer = SentimentAnalyzer()
        self.translator = Translator()
        self.summarizer = TextSummarizer()
        self.formatter = OutputFormatter()
        self.temp_files = []  # Track temporary files for cleanup
        print("Initialization complete!\n")
    
    def process_meeting(self, input_file, source_lang=None, target_lang=None, 
                       skip_diarization=False, merge_gap=1.0, progress_callback=None):
        """
        Process a meeting file end-to-end
        
        Args:
            input_file (str): Path to input audio/video file
            source_lang (str, optional): Source language (auto-detect if None)
            target_lang (str, optional): Target language for translation
            skip_diarization (bool): Skip speaker diarization
            merge_gap (float): Gap threshold for merging consecutive segments
            progress_callback (callable): Function(step, percentage, message) for progress updates
            
        Returns:
            dict: Processing results with segments and summaries
        """
        def update_progress(step, percentage, message):
            # Print progress in a format that can be captured
            print(f"[PROGRESS] Step {step}: {percentage}% - {message}")
            if progress_callback:
                progress_callback(step, percentage, message)
        
        print(f"\n{'='*80}")
        print(f"Processing: {Path(input_file).name}")
        print(f"{'='*80}\n")
        
        # Hindi words in Devanagari, English words in English
        print(f"Transcription: Hindi in Devanagari (और), English in English (okay)\n")
        
        # Step 1: Extract/Process Audio
        print("STEP 1: Audio Extraction")
        print("-" * 40)
        update_progress(0, 0, "Extracting audio from video...")
        audio_path = self.audio_extractor.process_input(input_file)
        update_progress(0, 0, "Audio extracted successfully")
        
        # Track temp file for cleanup (if it's in temp directory)
        if config.TEMP_DIR in str(audio_path):
            self.temp_files.append(audio_path)
        
        # Step 2: Detect language if not specified
        if source_lang is None:
            print("\nSTEP 2: Language Detection")
            print("-" * 40)
            update_progress(0, 0, "Detecting language...")
            
            lang_result = self.transcriber.detect_language(audio_path)
            
            # Handle new dict return format
            if isinstance(lang_result, dict):
                detected = lang_result['language']
                confidence = lang_result.get('confidence', 0)
                print(f"Detected language: {detected} (confidence: {confidence:.2f})")
                
                # Check for Hinglish - if both Hindi and English are top candidates
                top_langs = dict(lang_result.get('top_candidates', []))
                if 'hi' in top_langs and 'en' in top_langs:
                    hi_prob = top_langs.get('hi', 0)
                    en_prob = top_langs.get('en', 0)
                    # If probabilities are close (within 30%), it's likely Hinglish
                    if abs(hi_prob - en_prob) < 0.3:
                        print("Note: Hinglish detected")
                        # For Hinglish, force Hindi to get Devanagari with English words preserved
                        print("  → Forcing Hindi (hi) to preserve Devanagari + English code-switching")
                        source_lang = 'hi'
                    else:
                        # If Hindi is detected or is one of top langs, use Hindi
                        if detected == 'hi' or hi_prob > 0.2:
                            source_lang = 'hi'
                        else:
                            source_lang = detected
                else:
                    source_lang = detected
                    
            else:
                # Fallback for old format
                source_lang = lang_result
                print(f"Detected language: {source_lang}")
            
            lang_display = source_lang if source_lang else "auto-detect (Hinglish)"
            update_progress(0, 0, f"Language: {lang_display}")
        
        # Step 3: Speaker Diarization
        segments = None
        if not skip_diarization:
            print("\nSTEP 3: Speaker Diarization")
            print("-" * 40)
            update_progress(0, 0, "Identifying speakers...")
            try:
                speaker_segments = self.diarizer.diarize(audio_path)
                update_progress(0, 0, "Processing speaker segments...")
                segments = self.diarizer.merge_consecutive_segments(
                    speaker_segments, 
                    gap_threshold=merge_gap
                )
                num_speakers = len(set(s['speaker'] for s in segments))
                print(f"Identified {num_speakers} speakers")
                update_progress(0, 0, f"Found {num_speakers} speakers")
            except Exception as e:
                print(f"Warning: Speaker diarization failed: {str(e)}")
                update_progress(0, 0, "Skipped diarization")
                skip_diarization = True
        
        # Step 4: Transcription
        print("\nSTEP 4: Transcription")
        print("-" * 40)
        update_progress(1, 0, "Starting transcription...")
        
        # Start a progress updater thread for transcription
        import threading
        import time
        
        transcription_done = threading.Event()
        
        def simulate_transcription_progress():
            """Simulate progress during transcription"""
            progress = 10
            while not transcription_done.is_set() and progress < 90:
                time.sleep(2)  # Update every 2 seconds
                progress = min(90, progress + 5)  # Increment by 5% every 2 seconds
                update_progress(1, progress, "Transcribing audio...")
        
        progress_thread = threading.Thread(target=simulate_transcription_progress, daemon=True)
        progress_thread.start()
        
        try:
            if skip_diarization or segments is None:
                # Transcribe without speaker labels
                result = self.transcriber.transcribe_full(audio_path, language=source_lang)
                transcription_done.set()
                update_progress(1, 95, "Processing segments...")
                segments = [{
                    'speaker': 'Speaker 1',
                    'start': seg['start'],
                    'end': seg['end'],
                    'text': seg['text'],
                    'language': result['language']
                } for seg in result['segments']]
            else:
                # Transcribe with speaker labels
                segments = self.transcriber.transcribe_with_speakers(
                    audio_path, 
                    segments, 
                    language=source_lang
                )
                transcription_done.set()
        finally:
            transcription_done.set()
            
        update_progress(1, 100, f"Transcribed {len(segments)} segments")
        
        # Step 5: Sentiment Analysis (skip if AssemblyAI already provided it)
        print("\nSTEP 5: Sentiment Analysis")
        print("-" * 40)
        update_progress(0, 0, "Analyzing sentiment...")
        # Check if segments already have sentiment from AssemblyAI
        if not any('sentiment' in seg for seg in segments):
            segments = self.sentiment_analyzer.analyze_segments(segments, batch_size=config.BATCH_SIZE)
        else:
            print("Using AssemblyAI's sentiment analysis")
        update_progress(0, 0, "Generating speaker summaries...")
        speaker_summary = self.sentiment_analyzer.get_speaker_sentiment_summary(segments)
        update_progress(0, 0, "Sentiment analysis completed")
        
        # Step 6: Generate Content Summary
        print("\nSTEP 6: Content Summarization")
        print("-" * 40)
        update_progress(2, 0, "Generating summary...")
        
        # Simulate progress for summarization
        summarization_done = threading.Event()
        
        def simulate_summarization_progress():
            """Simulate progress during summarization"""
            progress = 10
            while not summarization_done.is_set() and progress < 90:
                time.sleep(3)  # Update every 3 seconds
                progress = min(90, progress + 10)  # Increment by 10%
                update_progress(2, progress, "Generating summary...")
        
        summary_thread = threading.Thread(target=simulate_summarization_progress, daemon=True)
        summary_thread.start()
        
        try:
            content_summary = self.summarizer.summarize_meeting(segments)
        finally:
            summarization_done.set()
            
        update_progress(2, 100, "Summary generated")
        
        # Step 7: Translation (if requested)
        if target_lang and target_lang != source_lang:
            print(f"\nSTEP 7: Translation to {target_lang}")
            print("-" * 40)
            segments = self.translator.translate_segments(segments, target_lang)
        
        # Prepare metadata
        metadata = {
            'input_file': str(Path(input_file).name),
            'source_title': self.audio_extractor.source_title or Path(input_file).stem,
            'source_language': source_lang,
            'target_language': target_lang or source_lang,
            'num_speakers': len(set(s['speaker'] for s in segments)),
            'total_segments': len(segments),
            'duration': self.audio_extractor.duration
        }
        
        return {
            'segments': segments,
            'speaker_summary': speaker_summary,
            'content_summary': content_summary,
            'metadata': metadata
        }
    
    def save_results(self, results, output_formats=['txt', 'json']):
        """
        Save processing results in specified formats
        
        Args:
            results (dict): Processing results
            output_formats (list): List of output formats ('txt', 'json', 'srt')
            
        Returns:
            dict: Paths to saved files
        """
        print(f"\nSTEP 8: Saving Results")
        print("-" * 40)
        
        # Generate filename from source title
        source_title = results['metadata'].get('source_title', 'meeting')
        # Clean filename (remove invalid characters)
        clean_title = "".join(c for c in source_title if c.isalnum() or c in (' ', '-', '_')).strip()
        clean_title = clean_title[:100]  # Limit length
        
        output_files = {}
        
        if 'txt' in output_formats:
            text_summary = self.formatter.generate_text_summary(
                results['segments'],
                results['speaker_summary'],
                results['metadata'],
                results.get('content_summary')
            )
            output_files['txt'] = self.formatter.save_text(text_summary, filename=clean_title)
        
        if 'json' in output_formats:
            output_files['json'] = self.formatter.save_json(
                results['segments'],
                results['speaker_summary'],
                results['metadata'],
                results.get('content_summary'),
                filename=clean_title
            )
        
        if 'srt' in output_formats:
            output_files['srt'] = self.formatter.save_srt(results['segments'], filename=clean_title)
        
        return output_files
    
    def cleanup_temp_files(self):
        """
        Clean up temporary files created during processing
        """
        print(f"\nCleaning up temporary files...")
        deleted_count = 0
        
        for temp_file in self.temp_files:
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
                    print(f"  Deleted: {temp_file}")
                    deleted_count += 1
            except Exception as e:
                print(f"  Warning: Could not delete {temp_file}: {str(e)}")
        
        if deleted_count > 0:
            print(f"Cleaned up {deleted_count} temporary file(s)")
        else:
            print("No temporary files to clean up")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Meeting Summarizer - Analyze meetings with speaker diarization, '
                   'transcription, sentiment analysis, and translation',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage - auto-detect language
  python main.py meeting.mp4
  
  # From YouTube URL
  python main.py "https://www.youtube.com/watch?v=VIDEO_ID"
  
  # YouTube with translation
  python main.py "https://youtu.be/VIDEO_ID" --target-lang english
  
  # Specify source language
  python main.py meeting.mp4 --source-lang english
  
  # Translate to another language
  python main.py meeting.mp4 --source-lang hindi --target-lang english
  
  # Skip speaker diarization (faster)
  python main.py meeting.mp4 --skip-diarization
  
  # Specify output formats
  python main.py meeting.mp4 --output-formats txt json srt

Supported Languages: Hindi, English, Japanese
Supported Inputs: Local files (MP4, MP3, WAV, etc.) and YouTube URLs
        """
    )
    
    parser.add_argument('input_file', help='Path to audio/video file or YouTube URL')
    parser.add_argument('--source-lang', '-s', 
                       choices=['hindi', 'english', 'japanese', 'hi', 'en', 'ja'],
                       help='Source language (auto-detect if not specified)')
    parser.add_argument('--target-lang', '-t',
                       choices=['hindi', 'english', 'japanese', 'hi', 'en', 'ja'],
                       help='Target language for translation')
    parser.add_argument('--skip-diarization', action='store_true',
                       help='Skip speaker diarization (faster but no speaker labels)')
    parser.add_argument('--merge-gap', type=float, default=1.0,
                       help='Gap threshold (seconds) for merging speaker segments (default: 1.0)')
    parser.add_argument('--output-formats', nargs='+', 
                       choices=['txt', 'json', 'srt'],
                       default=['txt', 'json'],
                       help='Output formats (default: txt json)')
    parser.add_argument('--hf-token', 
                       help='HuggingFace token for pyannote models')
    
    args = parser.parse_args()
    
    # Validate input (allow YouTube URLs to skip file existence check)
    from audio_extractor import AudioExtractor
    extractor = AudioExtractor()
    if not extractor.is_youtube_url(args.input_file) and not Path(args.input_file).exists():
        print(f"Error: Input file not found: {args.input_file}")
        sys.exit(1)
    
    try:
        # Initialize summarizer
        summarizer = MeetingSummarizer(huggingface_token=args.hf_token)
        
        # Process meeting
        results = summarizer.process_meeting(
            args.input_file,
            source_lang=args.source_lang,
            target_lang=args.target_lang,
            skip_diarization=args.skip_diarization,
            merge_gap=args.merge_gap
        )
        
        # Save results
        output_files = summarizer.save_results(results, args.output_formats)
        
        # Clean up temporary files
        summarizer.cleanup_temp_files()
        
        # Print summary
        print(f"\n{'='*80}")
        print("PROCESSING COMPLETE!")
        print(f"{'='*80}")
        print(f"\nResults saved to:")
        for format_type, filepath in output_files.items():
            print(f"  [{format_type.upper()}] {filepath}")
        print()
        
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nError: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
