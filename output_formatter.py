"""
Output Formatter Module
Formats and exports meeting summaries
"""
import json
from pathlib import Path
from datetime import datetime
import config


class OutputFormatter:
    """Format and export meeting summaries"""
    
    def __init__(self, output_dir=config.OUTPUT_DIR):
        """
        Initialize output formatter
        
        Args:
            output_dir (str): Directory to save output files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def format_timestamp(self, seconds):
        """
        Format seconds to HH:MM:SS
        
        Args:
            seconds (float): Time in seconds
            
        Returns:
            str: Formatted timestamp
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    def generate_text_summary(self, segments, speaker_summary=None, metadata=None, content_summary=None):
        """
        Generate human-readable text summary
        
        Args:
            segments (list): List of segments with transcription and sentiment
            speaker_summary (dict, optional): Speaker-wise sentiment summary
            metadata (dict, optional): Additional metadata
            content_summary (dict, optional): AI-generated content summary
            
        Returns:
            str: Formatted text summary
        """
        lines = []
        lines.append("=" * 80)
        lines.append("VIDEO SUMMARY")
        lines.append("=" * 80)
        
        # Add metadata
        if metadata:
            lines.append("\nMetadata:")
            lines.append(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            for key, value in metadata.items():
                lines.append(f"  {key.capitalize()}: {value}")
        
        # Add content summary
        if content_summary:
            lines.append("\n" + "-" * 80)
            lines.append("CONTENT SUMMARY")
            lines.append("-" * 80)
            lines.append(f"\n{content_summary['overall_summary']}")
            
            # Add key points
            if content_summary.get('key_points'):
                lines.append("\n" + "-" * 80)
                lines.append("KEY POINTS")
                lines.append("-" * 80)
                for i, point in enumerate(content_summary['key_points'], 1):
                    timestamp = self.format_timestamp(point['timestamp'])
                    lines.append(f"\n{i}. [{timestamp}] {point['speaker']}")
                    lines.append(f"   {point['text']}")
            
            # Add speaker summaries
            if content_summary.get('speaker_summaries'):
                lines.append("\n" + "-" * 80)
                lines.append("WHAT EACH SPEAKER SAID")
                lines.append("-" * 80)
                for speaker, summary in sorted(content_summary['speaker_summaries'].items()):
                    lines.append(f"\n{speaker}:")
                    lines.append(f"  {summary}")
                    lines.append("")
        
        # Add speaker summary
        if speaker_summary:
            lines.append("\n" + "-" * 80)
            lines.append("SPEAKER SENTIMENT SUMMARY")
            lines.append("-" * 80)
            for speaker, data in speaker_summary.items():
                lines.append(f"\n{speaker}:")
                lines.append(f"  Total segments: {data['total_segments']}")
                lines.append(f"  Dominant sentiment: {data['dominant_sentiment'].upper()}")
                lines.append(f"  Positive: {data['positive']} | Negative: {data['negative']} | Neutral: {data['neutral']}")
                lines.append(f"  Average confidence: {data['avg_confidence']:.2%}")
        
        # Add transcription
        lines.append("\n" + "-" * 80)
        lines.append("TRANSCRIPTION")
        lines.append("-" * 80)
        
        for segment in segments:
            timestamp = f"[{self.format_timestamp(segment['start'])} - {self.format_timestamp(segment['end'])}]"
            speaker = segment['speaker']
            text = segment.get('text', '')
            
            sentiment_info = ""
            if 'sentiment' in segment:
                sentiment = segment['sentiment']
                sentiment_info = f" [{sentiment['label'].upper()} {sentiment['score']:.2f}]"
            
            lines.append(f"\n{timestamp} {speaker}{sentiment_info}")
            lines.append(f"  {text}")
            
            # Add translation if available
            if 'translated_text' in segment and segment['translated_text'] != text:
                target_lang = segment.get('translation_target', 'unknown')
                lines.append(f"  [{target_lang.upper()}] {segment['translated_text']}")
        
        lines.append("\n" + "=" * 80)
        return "\n".join(lines)
    
    def save_json(self, segments, speaker_summary=None, metadata=None, content_summary=None, filename=None):
        """
        Save summary as JSON file
        
        Args:
            segments (list): List of segments
            speaker_summary (dict, optional): Speaker summary
            metadata (dict, optional): Metadata
            content_summary (dict, optional): AI-generated content summary
            filename (str, optional): Output filename
            
        Returns:
            str: Path to saved file
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"meeting_summary_{timestamp}.json"
        
        # Ensure .json extension
        if not filename.endswith('.json'):
            filename += '.json'
        
        output_path = self.output_dir / filename
        
        # Handle duplicate filenames
        output_path = self._get_unique_filename(output_path)
        
        data = {
            'metadata': metadata or {},
            'content_summary': content_summary or {},
            'speaker_summary': speaker_summary or {},
            'segments': segments
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"JSON summary saved to: {output_path}")
        return str(output_path)
    
    def save_text(self, text_summary, filename=None):
        """
        Save text summary to file
        
        Args:
            text_summary (str): Text summary
            filename (str, optional): Output filename
            
        Returns:
            str: Path to saved file
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"meeting_summary_{timestamp}.txt"
        
        # Ensure .txt extension
        if not filename.endswith('.txt'):
            filename += '.txt'
        
        output_path = self.output_dir / filename
        
        # Handle duplicate filenames
        output_path = self._get_unique_filename(output_path)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text_summary)
        
        print(f"Text summary saved to: {output_path}")
        return str(output_path)
    
    def _get_unique_filename(self, filepath):
        """
        Get a unique filename by adding a number if file exists
        
        Args:
            filepath (Path): Original file path
            
        Returns:
            Path: Unique file path
        """
        if not filepath.exists():
            return filepath
        
        # Add number before filename
        counter = 2
        while True:
            new_name = f"{counter}-{filepath.name}"
            new_path = filepath.parent / new_name
            if not new_path.exists():
                return new_path
            counter += 1
        
        print(f"Text summary saved to: {output_path}")
        return str(output_path)
    
    def save_srt(self, segments, filename=None):
        """
        Save as SRT subtitle file
        
        Args:
            segments (list): List of segments
            filename (str, optional): Output filename
            
        Returns:
            str: Path to saved file
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"meeting_subtitles_{timestamp}.srt"
        
        # Ensure .srt extension
        if not filename.endswith('.srt'):
            filename += '.srt'
        
        output_path = self.output_dir / filename
        
        # Handle duplicate filenames
        output_path = self._get_unique_filename(output_path)
        
        lines = []
        for i, segment in enumerate(segments, 1):
            # Sequence number
            lines.append(str(i))
            
            # Timestamp
            start = self._seconds_to_srt_time(segment['start'])
            end = self._seconds_to_srt_time(segment['end'])
            lines.append(f"{start} --> {end}")
            
            # Text (with speaker label)
            speaker = segment['speaker']
            text = segment.get('text', '')
            lines.append(f"{speaker}: {text}")
            
            # Blank line
            lines.append("")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("\n".join(lines))
        
        print(f"SRT subtitles saved to: {output_path}")
        return str(output_path)
    
    def _seconds_to_srt_time(self, seconds):
        """
        Convert seconds to SRT timestamp format
        
        Args:
            seconds (float): Time in seconds
            
        Returns:
            str: SRT timestamp (HH:MM:SS,mmm)
        """
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
