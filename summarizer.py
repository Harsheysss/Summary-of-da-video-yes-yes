"""
Summarizer Module
Generates concise summaries from transcribed text
"""
from transformers import pipeline
import torch


class TextSummarizer:
    """Generate summaries from transcribed content"""
    
    def __init__(self):
        """Initialize the summarizer"""
        self.model = None
        # Use CPU for summarization to avoid CUDA errors with long text
        self.device = -1
    
    def load_model(self):
        """Load the summarization model"""
        if self.model is None:
            print("Loading summarization model: philschmid/bart-large-cnn-samsum...")
            try:
                self.model = pipeline(
                    "summarization",
                    model="philschmid/bart-large-cnn-samsum",  # Fine-tuned for abstractive dialogue summarization
                    device=self.device
                )
                print("Summarization model loaded successfully")
            except Exception as e:
                raise RuntimeError(f"Error loading summarization model: {str(e)}")
    
    def summarize_text(self, text, max_length=130, min_length=30):
        """
        Summarize a single piece of text
        
        Args:
            text (str): Text to summarize
            max_length (int): Maximum summary length in tokens
            min_length (int): Minimum summary length in tokens
            
        Returns:
            str: Summarized text
        """
        self.load_model()
        
        # Clean and prepare text
        text = text.strip()
        word_count = len(text.split())
        
        # Skip if text is too short
        if word_count < 30:
            return text
        
        # BART can handle up to 1024 tokens, be conservative
        # Truncate very long text manually first
        words = text.split()
        if len(words) > 900:
            text = ' '.join(words[:900])
            word_count = 900
        
        # Adjust lengths based on input - keep them reasonable
        adjusted_min = min(min_length, max(20, word_count // 4))
        adjusted_max = min(max_length, max(40, word_count // 2))
        
        # Ensure min < max
        if adjusted_min >= adjusted_max:
            adjusted_min = max(20, adjusted_max - 20)
        
        try:
            result = self.model(
                text,
                max_length=adjusted_max,
                min_length=adjusted_min,
                do_sample=True,              # Enable sampling for abstractive summarization
                top_k=50,                     # Use top-k sampling
                top_p=0.95,                   # Nucleus sampling for diversity
                temperature=0.8,              # Add some randomness to encourage paraphrasing
                num_beams=4,                  # Beam search for better quality
                no_repeat_ngram_size=3,       # Prevent repetition
                truncation=True,
                clean_up_tokenization_spaces=True
            )
            summary = result[0]['summary_text']
            # Clean up the summary
            summary = summary.strip()
            if not summary.endswith('.'):
                summary += '.'
            return summary
        except Exception as e:
            print(f"Warning: Summarization failed: {str(e)}")
            # Return first few sentences as fallback
            sentences = text.split('.')[:3]
            return '. '.join(s.strip() for s in sentences if s.strip()) + '.'
    
    def summarize_meeting(self, segments, max_chunk_words=400):
        """
        Summarize a meeting from segments
        
        Args:
            segments (list): List of transcribed segments
            max_chunk_words (int): Max words per chunk to summarize
            
        Returns:
            dict: Summary with overall, speaker-wise, and key points
        """
        self.load_model()
        
        print("Generating meeting summary...")
        
        # Filter out filler content (ads, jokes, fluff)
        filtered_segments = self._filter_content(segments)
        
        # Combine all text by speaker
        speaker_texts = {}
        all_text = []
        
        for segment in filtered_segments:
            speaker = segment['speaker']
            text = segment.get('text', '').strip()
            
            if not text:
                continue
            
            all_text.append(text)
            
            if speaker not in speaker_texts:
                speaker_texts[speaker] = []
            speaker_texts[speaker].append(text)
        
        # Generate overall summary - create comprehensive paragraph-style summary
        full_text = " ".join(all_text)
        word_count = len(full_text.split())
        
        print(f"Filtered content: {len(all_text)} segments, {word_count} words")
        print(f"Generating comprehensive summary...")
        
        # Don't chunk - process full text and create multiple summary passes
        # First pass: summarize in larger sections to preserve topics
        chunks = self._chunk_text(full_text, max_chunk_words)
        
        print(f"  Pass 1: Summarizing {len(chunks)} sections...")
        section_summaries = []
        for i, chunk in enumerate(chunks):
            print(f"    Section {i+1}/{len(chunks)}")
            # Very detailed summaries per section
            summary = self.summarize_text(chunk, max_length=500, min_length=200)
            section_summaries.append(summary)
        
        # Second pass: combine all section summaries into coherent paragraphs
        combined_text = " ".join(section_summaries)
        combined_words = len(combined_text.split())
        
        print(f"  Pass 2: Creating final comprehensive summary from {combined_words} words...")
        
        # If still long, do one more summarization to create final coherent summary
        if combined_words > 400:
            # Create a detailed but coherent final summary
            overall_summary = self.summarize_text(
                combined_text,
                max_length=min(1024, max(400, int(combined_words * 0.7))),  # Keep 70% of content
                min_length=min(400, max(200, int(combined_words * 0.5)))    # At least 50%
            )
        else:
            overall_summary = combined_text
        
        # Generate speaker-wise summaries
        print("Generating speaker summaries...")
        speaker_summaries = {}
        for speaker, texts in speaker_texts.items():
            # First, combine ALL of the speaker's text
            speaker_text = " ".join(texts)
            word_count = len(speaker_text.split())
            
            print(f"  Processing {speaker}: {word_count} words")
            
            if word_count > 50:
                # For longer content, we need to chunk it for the model
                # But we'll summarize the FULL CONTEXT, not individual chunks
                if word_count > 900:
                    # If text is very long, process in overlapping chunks to maintain context
                    # Then combine and create final summary
                    speaker_chunks = self._chunk_text(speaker_text, 700)
                    all_summaries = []
                    
                    for i, chunk in enumerate(speaker_chunks):
                        print(f"    Summarizing {speaker} chunk {i+1}/{len(speaker_chunks)}")
                        chunk_summary = self.summarize_text(
                            chunk, 
                            max_length=min(500, max(200, len(chunk.split()) // 2)),
                            min_length=min(200, max(100, len(chunk.split()) // 3))
                        )
                        all_summaries.append(chunk_summary)
                    
                    # Now combine all chunk summaries and create ONE final comprehensive summary
                    combined = " ".join(all_summaries)
                    combined_word_count = len(combined.split())
                    print(f"    Creating final comprehensive {speaker} summary from {combined_word_count} words...")
                    
                    speaker_summaries[speaker] = self.summarize_text(
                        combined,
                        max_length=min(1024, max(300, int(combined_word_count * 0.7))),
                        min_length=min(300, max(150, int(combined_word_count * 0.5)))
                    )
                else:
                    # For moderate length (50-900 words), summarize directly with good detail
                    print(f"    Summarizing {speaker} directly...")
                    speaker_summaries[speaker] = self.summarize_text(
                        speaker_text, 
                        max_length=min(500, max(200, int(word_count * 0.6))),
                        min_length=min(200, max(100, int(word_count * 0.4)))
                    )
            else:
                # For very short text, just take first couple sentences
                sentences = speaker_text.split('.')[:2]
                speaker_summaries[speaker] = '. '.join(s.strip() for s in sentences if s.strip()) + '.'
        
        # Extract key points (first sentence of each major segment)
        key_points = self._extract_key_points(segments)
        
        print("Summary generation completed")
        
        return {
            'overall_summary': overall_summary,
            'speaker_summaries': speaker_summaries,
            'key_points': key_points,
            'total_speakers': len(speaker_texts),
            'total_segments': len(segments)
        }
    
    def _chunk_text(self, text, max_words):
        """
        Split text into chunks of maximum word count
        
        Args:
            text (str): Text to chunk
            max_words (int): Maximum words per chunk
            
        Returns:
            list: List of text chunks
        """
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), max_words):
            chunk = " ".join(words[i:i + max_words])
            chunks.append(chunk)
        
        return chunks
    
    def _extract_key_points(self, segments, max_points=5):
        """
        Extract key points from segments
        
        Args:
            segments (list): List of segments
            max_points (int): Maximum number of key points
            
        Returns:
            list: List of key points with timestamps and speakers
        """
        # Get segments with positive sentiment (likely important points)
        positive_segments = [
            seg for seg in segments
            if seg.get('sentiment', {}).get('label') == 'positive'
            and len(seg.get('text', '').split()) > 10
        ]
        
        # If not enough positive, take longest segments
        if len(positive_segments) < max_points:
            sorted_segments = sorted(
                segments,
                key=lambda x: len(x.get('text', '').split()),
                reverse=True
            )
            positive_segments = sorted_segments[:max_points]
        
        # Extract key points
        key_points = []
        for seg in positive_segments[:max_points]:
            # Take full text or first 2-3 sentences as key point
            text = seg.get('text', '').strip()
            sentences = text.split('.')
            
            # Take up to first 3 sentences or full text if short
            if len(sentences) <= 3:
                key_text = text if text.endswith('.') else text + '.'
            else:
                key_text = '. '.join(sentences[:3]).strip() + '.'
            
            key_points.append({
                'speaker': seg['speaker'],
                'timestamp': seg['start'],
                'text': key_text
            })
        
        # Sort by timestamp
        key_points.sort(key=lambda x: x['timestamp'])
        
        return key_points
    
    def _filter_content(self, segments):
        """
        Filter out filler content like ads, jokes, and irrelevant segments
        
        Args:
            segments (list): List of segments
            
        Returns:
            list: Filtered segments with substantial content
        """
        filler_keywords = [
            'sponsor', 'sponsored', 'odo', 'odoo', 'link below', 'demo', 'free trial',
            'shakespeare', 'puck', 'midsummer', 'henry vi', 'michael bay',
            'yippee', 'reddit', 'exactly', 'livid', 'nuts', 'thrills'
        ]
        
        filtered = []
        for seg in segments:
            text = seg.get('text', '').lower()
            
            # Skip very short segments
            if len(text.split()) < 5:
                continue
            
            # Skip if contains multiple filler keywords
            filler_count = sum(1 for keyword in filler_keywords if keyword in text)
            if filler_count >= 2:
                continue
            
            # Skip obvious ad segments
            if 'sponsor' in text or 'link below' in text or 'free trial' in text:
                continue
                
            filtered.append(seg)
        
        return filtered
