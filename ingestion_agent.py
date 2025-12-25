"""Review Ingestion Agent - Scrapes Google Play Store reviews."""

import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass
import re
import random


@dataclass
class Review:
    """Represents a single app review."""
    text: str
    rating: int
    date: datetime
    review_id: Optional[str] = None


class ReviewIngestionAgent:
    """Agent responsible for ingesting Google Play Store reviews."""
    
    def __init__(self, app_url: str, data_dir: str = "data/raw"):
        """
        Initialize the ingestion agent.
        
        Args:
            app_url: Google Play Store app URL (e.g., com.swiggy.android)
            data_dir: Directory to store raw review data
        """
        self.app_url = app_url
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        
        # Extract app ID from URL if full URL provided
        self.app_id = self._extract_app_id(app_url)
    
    def _extract_app_id(self, url: str) -> str:
        """Extract app ID from Google Play Store URL."""
        # Handle various URL formats
        if "play.google.com" in url:
            match = re.search(r'id=([^&]+)', url)
            if match:
                return match.group(1)
        # If already an app ID (com.swiggy.android)
        return url
    
    def fetch_reviews_for_date(self, target_date: datetime) -> List[Review]:
        """
        Fetch reviews for a specific date.
        
        In production, this would use google-play-scraper or similar library.
        For now, returns mock data structure.
        
        Args:
            target_date: Date to fetch reviews for
            
        Returns:
            List of Review objects
        """
        # In production, replace with actual scraping logic:
        # from google_play_scraper import app, reviews
        # result, continuation_token = reviews(
        #     self.app_id,
        #     lang='en',
        #     country='in',
        #     count=100,
        #     filter_by_with_text=True
        # )
        
        # Mock implementation for demonstration
        return self._get_mock_reviews(target_date)
    
    def _get_mock_reviews(self, target_date: datetime) -> List[Review]:
        """Generate mock reviews for demonstration purposes."""
        # This will be used for demo - in production, use actual scraper
        # More diverse mock reviews to demonstrate topic consolidation
        
        # Base review templates with variations to demonstrate consolidation
        review_templates = [
            # Delivery partner issues (should consolidate)
            ("Delivery guy was rude and didn't respond properly", 2),
            ("Delivery partner behaved badly", 1),
            ("Delivery person was impolite", 2),
            ("Rude delivery executive", 1),
            ("Delivery boy was unprofessional", 2),
            
            # Food quality issues
            ("Food was stale when it arrived", 1),
            ("Food arrived cold and stale", 1),
            ("Stale food delivered", 1),
            ("Food quality is poor", 2),
            
            # Maps/navigation issues
            ("Maps not working properly, delivery delayed", 3),
            ("App map not working", 2),
            ("Navigation not functioning", 3),
            ("Maps feature broken", 2),
            
            # Feature requests
            ("Instamart should be open all night", 4),
            ("Please keep Instamart open 24 hours", 5),
            ("Open Instamart all night", 4),
            ("Bring back 10 minute bolt delivery", 5),
            ("We want instant 10 minute delivery back", 4),
            ("Bring back quick delivery option", 5),
            
            # Other issues
            ("Order was cancelled without notice", 1),
            ("Cancellation happened suddenly", 2),
            ("App crashed multiple times", 1),
            ("App keeps crashing", 1),
            ("Payment failed error", 2),
            ("Payment gateway not working", 3),
        ]
        
        # Select 5-8 random reviews per day (varying frequency)
        num_reviews = random.randint(5, 8)
        selected_reviews = random.sample(review_templates, min(num_reviews, len(review_templates)))
        
        mock_reviews = [
            Review(
                text=text,
                rating=rating,
                date=target_date,
                review_id=f"mock_{target_date.strftime('%Y%m%d')}_{i+1}"
            )
            for i, (text, rating) in enumerate(selected_reviews)
        ]
        
        return mock_reviews
    
    def fetch_reviews_date_range(
        self, 
        start_date: datetime, 
        end_date: datetime
    ) -> Dict[str, List[Review]]:
        """
        Fetch reviews for a date range, organized by date.
        
        Args:
            start_date: Start date (inclusive)
            end_date: End date (inclusive)
            
        Returns:
            Dictionary mapping date strings (YYYY-MM-DD) to lists of reviews
        """
        reviews_by_date = {}
        current_date = start_date
        
        while current_date <= end_date:
            date_key = current_date.strftime('%Y-%m-%d')
            reviews = self.fetch_reviews_for_date(current_date)
            reviews_by_date[date_key] = reviews
            
            # Save raw data
            self._save_raw_reviews(date_key, reviews)
            
            current_date += timedelta(days=1)
        
        return reviews_by_date
    
    def _save_raw_reviews(self, date_key: str, reviews: List[Review]):
        """Save raw reviews to JSON file."""
        filepath = os.path.join(self.data_dir, f"reviews_{date_key}.json")
        
        reviews_data = [
            {
                "text": r.text,
                "rating": r.rating,
                "date": r.date.isoformat(),
                "review_id": r.review_id
            }
            for r in reviews
        ]
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(reviews_data, f, indent=2, ensure_ascii=False)
    
    def load_raw_reviews(self, date_key: str) -> List[Review]:
        """Load raw reviews from JSON file."""
        filepath = os.path.join(self.data_dir, f"reviews_{date_key}.json")
        
        if not os.path.exists(filepath):
            return []
        
        with open(filepath, 'r', encoding='utf-8') as f:
            reviews_data = json.load(f)
        
        return [
            Review(
                text=r["text"],
                rating=r["rating"],
                date=datetime.fromisoformat(r["date"]),
                review_id=r.get("review_id")
            )
            for r in reviews_data
        ]

