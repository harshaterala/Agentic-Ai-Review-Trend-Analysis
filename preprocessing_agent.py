"""Preprocessing Agent - Cleans and preprocesses review text."""

import re
import string
from typing import List, Dict
from dataclasses import dataclass
import langdetect
from langdetect import LangDetectException


@dataclass
class ProcessedReview:
    """Represents a preprocessed review."""
    original_text: str
    cleaned_text: str
    sentences: List[str]
    language: str
    rating: int
    date: str
    review_id: str = None


class PreprocessingAgent:
    """Agent responsible for cleaning and preprocessing review text."""
    
    def __init__(self, min_text_length: int = 10):
        """
        Initialize the preprocessing agent.
        
        Args:
            min_text_length: Minimum length for valid text after cleaning
        """
        self.min_text_length = min_text_length
        
        # Common spam patterns
        self.spam_patterns = [
            r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+',
            r'www\.[^\s]+',
            r'@[^\s]+',
            r'#\w+',
        ]
    
    def process_reviews(self, reviews: List) -> List[ProcessedReview]:
        """
        Process a batch of reviews.
        
        Args:
            reviews: List of Review objects
            
        Returns:
            List of ProcessedReview objects
        """
        processed = []
        
        for review in reviews:
            processed_review = self.process_single_review(review)
            if processed_review:
                processed.append(processed_review)
        
        return processed
    
    def process_single_review(self, review) -> ProcessedReview:
        """
        Process a single review.
        
        Args:
            review: Review object
            
        Returns:
            ProcessedReview object or None if invalid
        """
        # Clean text
        cleaned_text = self.clean_text(review.text)
        
        # Check minimum length
        if len(cleaned_text.strip()) < self.min_text_length:
            return None
        
        # Detect language
        language = self.detect_language(cleaned_text)
        
        # Filter non-English (optional - can be configured)
        # For now, we'll keep all languages
        
        # Segment sentences
        sentences = self.segment_sentences(cleaned_text)
        
        # Filter empty sentences
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return ProcessedReview(
            original_text=review.text,
            cleaned_text=cleaned_text,
            sentences=sentences,
            language=language,
            rating=review.rating,
            date=review.date.strftime('%Y-%m-%d') if hasattr(review.date, 'strftime') else str(review.date),
            review_id=getattr(review, 'review_id', None)
        )
    
    def clean_text(self, text: str) -> str:
        """
        Clean review text by removing spam, emojis, and normalizing.
        
        Args:
            text: Raw review text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove URLs
        for pattern in self.spam_patterns:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)
        
        # Remove emojis and special unicode characters (keep basic punctuation)
        # Keep letters, numbers, spaces, and basic punctuation
        text = re.sub(r'[^\w\s.,!?;:()\-\'"]', ' ', text)
        
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Strip
        text = text.strip()
        
        return text
    
    def detect_language(self, text: str) -> str:
        """
        Detect language of text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Language code (e.g., 'en', 'hi')
        """
        try:
            if len(text) < 3:
                return 'unknown'
            language = langdetect.detect(text)
            return language
        except LangDetectException:
            return 'unknown'
    
    def segment_sentences(self, text: str) -> List[str]:
        """
        Segment text into sentences.
        
        Args:
            text: Cleaned text
            
        Returns:
            List of sentences
        """
        # Simple sentence segmentation
        # Split on sentence-ending punctuation
        sentences = re.split(r'[.!?]+', text)
        
        # Clean and filter
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return sentences
    
    def remove_duplicates(self, processed_reviews: List[ProcessedReview]) -> List[ProcessedReview]:
        """
        Remove duplicate reviews based on cleaned text similarity.
        
        Args:
            processed_reviews: List of processed reviews
            
        Returns:
            Deduplicated list
        """
        seen_texts = set()
        unique_reviews = []
        
        for review in processed_reviews:
            # Normalize for comparison
            normalized = review.cleaned_text.lower().strip()
            
            if normalized not in seen_texts:
                seen_texts.add(normalized)
                unique_reviews.append(review)
        
        return unique_reviews

