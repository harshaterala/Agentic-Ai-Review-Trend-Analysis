"""Trend Aggregation Agent - Aggregates topic frequencies by date."""

from datetime import datetime, timedelta
from typing import Dict, List
from collections import defaultdict
from dataclasses import dataclass


@dataclass
class DailyTopicFrequency:
    """Represents topic frequency for a single date."""
    date: str
    topic_name: str
    frequency: int


class TrendAggregationAgent:
    """Agent responsible for aggregating topic frequencies into trend data."""
    
    def __init__(self, window_days: int = 30):
        """
        Initialize the trend aggregation agent.
        
        Args:
            window_days: Number of days for rolling window (default 30)
        """
        self.window_days = window_days
    
    def aggregate_trends(
        self,
        canonicalized_topics_by_date: Dict[str, List],
        target_date: datetime
    ) -> Dict[str, Dict[str, int]]:
        """
        Aggregate topic frequencies into a trend table.
        
        Args:
            canonicalized_topics_by_date: Dict mapping date strings to lists of CanonicalizedTopic objects
            target_date: Target date T
            
        Returns:
            Dictionary mapping topic names to date->frequency mappings
        """
        # Calculate date range (T-30 to T)
        start_date = target_date - timedelta(days=self.window_days - 1)
        
        # Initialize trend structure
        trend_data = defaultdict(lambda: defaultdict(int))
        
        # Collect all dates in range
        date_range = []
        current = start_date
        while current <= target_date:
            date_str = current.strftime('%Y-%m-%d')
            date_range.append(date_str)
            current += timedelta(days=1)
        
        # Aggregate frequencies
        for date_str, topics in canonicalized_topics_by_date.items():
            # Only include dates in the window
            if date_str not in date_range:
                continue
            
            # Count frequencies per topic
            topic_counts = defaultdict(int)
            for topic in topics:
                topic_counts[topic.canonical_name] += 1
            
            # Add to trend data
            for topic_name, count in topic_counts.items():
                trend_data[topic_name][date_str] = count
        
        # Ensure all topics have entries for all dates (with 0 if missing)
        for topic_name in trend_data.keys():
            for date_str in date_range:
                if date_str not in trend_data[topic_name]:
                    trend_data[topic_name][date_str] = 0
        
        return dict(trend_data)
    
    def get_trend_table(
        self,
        trend_data: Dict[str, Dict[str, int]],
        target_date: datetime
    ) -> List[Dict]:
        """
        Convert trend data into table format.
        
        Args:
            trend_data: Dictionary mapping topic names to date->frequency mappings
            target_date: Target date T
            
        Returns:
            List of dictionaries, each representing a row with topic and date columns
        """
        # Calculate date range
        start_date = target_date - timedelta(days=self.window_days - 1)
        date_range = []
        current = start_date
        while current <= target_date:
            date_str = current.strftime('%Y-%m-%d')
            date_range.append(date_str)
            current += timedelta(days=1)
        
        # Build table rows
        table_rows = []
        for topic_name, date_frequencies in sorted(trend_data.items()):
            row = {"Topic": topic_name}
            for date_str in date_range:
                row[date_str] = date_frequencies.get(date_str, 0)
            table_rows.append(row)
        
        return table_rows
    
    def get_summary_statistics(
        self,
        trend_data: Dict[str, Dict[str, int]]
    ) -> Dict[str, Dict]:
        """
        Calculate summary statistics for each topic.
        
        Returns:
            Dictionary mapping topic names to statistics (total, avg, max, etc.)
        """
        stats = {}
        
        for topic_name, date_frequencies in trend_data.items():
            frequencies = list(date_frequencies.values())
            stats[topic_name] = {
                "total": sum(frequencies),
                "average": sum(frequencies) / len(frequencies) if frequencies else 0,
                "max": max(frequencies) if frequencies else 0,
                "min": min(frequencies) if frequencies else 0,
                "days_with_mentions": sum(1 for f in frequencies if f > 0)
            }
        
        return stats

