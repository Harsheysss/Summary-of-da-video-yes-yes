"""
Sentiment Analysis Module
Analyzes sentiment of transcribed text
"""
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import torch
import config


class SentimentAnalyzer:
    """Analyze sentiment of text using pre-trained models"""
    
    def __init__(self, model_name=config.SENTIMENT_MODEL):
        """
        Initialize sentiment analysis model
        
        Args:
            model_name (str): Name of the pre-trained sentiment model
        """
        self.model_name = model_name
        self.sentiment_pipeline = None
        self.device = 0 if torch.cuda.is_available() else -1
    
    def load_model(self):
        """Load the sentiment analysis model"""
        if self.sentiment_pipeline is None:
            print(f"Loading sentiment analysis model: {self.model_name}...")
            try:
                self.sentiment_pipeline = pipeline(
                    "sentiment-analysis",
                    model=self.model_name,
                    device=self.device
                )
                print("Sentiment analysis model loaded successfully")
            except Exception as e:
                raise RuntimeError(f"Error loading sentiment model: {str(e)}")
    
    def analyze_text(self, text):
        """
        Analyze sentiment of a single text
        
        Args:
            text (str): Text to analyze
            
        Returns:
            dict: Sentiment result with label and score
                  Format: {'label': 'positive', 'score': 0.95}
        """
        if not text or text.strip() == '':
            return {'label': 'neutral', 'score': 0.0}
        
        self.load_model()
        
        try:
            # Truncate text if too long (max 512 tokens for most models)
            result = self.sentiment_pipeline(text[:512])[0]
            
            # Normalize label names
            label = result['label'].lower()
            if 'pos' in label:
                label = 'positive'
            elif 'neg' in label:
                label = 'negative'
            else:
                label = 'neutral'
            
            return {
                'label': label,
                'score': result['score']
            }
        except Exception as e:
            print(f"Warning: Error analyzing sentiment: {str(e)}")
            return {'label': 'unknown', 'score': 0.0}
    
    def analyze_segments(self, transcribed_segments):
        """
        Analyze sentiment for all transcribed segments
        
        Args:
            transcribed_segments (list): List of transcribed segments with text
            
        Returns:
            list: Segments with added sentiment information
                  Format: [..., 'sentiment': {'label': 'positive', 'score': 0.95}, ...]
        """
        self.load_model()
        
        print(f"Analyzing sentiment for {len(transcribed_segments)} segments...")
        
        segments_with_sentiment = []
        
        for i, segment in enumerate(transcribed_segments):
            print(f"Analyzing sentiment {i+1}/{len(transcribed_segments)}")
            
            sentiment = self.analyze_text(segment['text'])
            
            segment_copy = segment.copy()
            segment_copy['sentiment'] = sentiment
            segments_with_sentiment.append(segment_copy)
        
        print("Sentiment analysis completed")
        return segments_with_sentiment
    
    def get_speaker_sentiment_summary(self, segments_with_sentiment):
        """
        Get sentiment summary for each speaker
        
        Args:
            segments_with_sentiment (list): Segments with sentiment info
            
        Returns:
            dict: Speaker-wise sentiment summary
                  Format: {'SPEAKER_00': {'positive': 5, 'negative': 2, 'neutral': 3,
                                          'avg_score': 0.75, 'dominant_sentiment': 'positive'}}
        """
        from collections import defaultdict
        
        speaker_sentiments = defaultdict(lambda: {
            'positive': 0,
            'negative': 0,
            'neutral': 0,
            'unknown': 0,
            'scores': []
        })
        
        for segment in segments_with_sentiment:
            speaker = segment['speaker']
            sentiment = segment.get('sentiment', {})
            label = sentiment.get('label', 'unknown')
            score = sentiment.get('score', 0.0)
            
            speaker_sentiments[speaker][label] += 1
            speaker_sentiments[speaker]['scores'].append(score)
        
        # Calculate summary statistics
        summary = {}
        for speaker, data in speaker_sentiments.items():
            total = data['positive'] + data['negative'] + data['neutral'] + data['unknown']
            avg_score = sum(data['scores']) / len(data['scores']) if data['scores'] else 0.0
            
            # Determine dominant sentiment
            sentiment_counts = {
                'positive': data['positive'],
                'negative': data['negative'],
                'neutral': data['neutral']
            }
            dominant = max(sentiment_counts, key=sentiment_counts.get)
            
            summary[speaker] = {
                'positive': data['positive'],
                'negative': data['negative'],
                'neutral': data['neutral'],
                'unknown': data['unknown'],
                'total_segments': total,
                'avg_confidence': round(avg_score, 3),
                'dominant_sentiment': dominant
            }
        
        return summary
