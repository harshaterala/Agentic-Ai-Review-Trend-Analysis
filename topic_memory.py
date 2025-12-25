"""Topic Memory and Ontology Store - Persistent topic storage."""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
import uuid


@dataclass
class Topic:
    """Represents a canonical topic."""
    topic_id: str
    canonical_name: str
    alternate_phrasings: List[str]
    creation_date: str
    merge_history: List[Dict]
    embedding: Optional[List[float]] = None  # For semantic similarity
    frequency: int = 0  # Total frequency across all dates
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Topic':
        """Create Topic from dictionary."""
        return cls(**data)


class TopicMemory:
    """Manages persistent storage of canonical topics."""
    
    def __init__(self, ontology_path: str = "ontology/topic_memory.json"):
        """
        Initialize topic memory.
        
        Args:
            ontology_path: Path to JSON file storing topics
        """
        self.ontology_path = ontology_path
        os.makedirs(os.path.dirname(ontology_path), exist_ok=True)
        
        # Load existing topics
        self.topics: Dict[str, Topic] = self._load_topics()
    
    def _load_topics(self) -> Dict[str, Topic]:
        """Load topics from JSON file."""
        if not os.path.exists(self.ontology_path):
            return {}
        
        try:
            with open(self.ontology_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            topics = {}
            for topic_id, topic_data in data.items():
                topics[topic_id] = Topic.from_dict(topic_data)
            
            return topics
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Error loading topics: {e}. Starting with empty memory.")
            return {}
    
    def save_topics(self):
        """Save topics to JSON file."""
        data = {
            topic_id: topic.to_dict()
            for topic_id, topic in self.topics.items()
        }
        
        os.makedirs(os.path.dirname(self.ontology_path), exist_ok=True)
        
        with open(self.ontology_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def get_topic(self, topic_id: str) -> Optional[Topic]:
        """Get topic by ID."""
        return self.topics.get(topic_id)
    
    def get_all_topics(self) -> Dict[str, Topic]:
        """Get all topics."""
        return self.topics
    
    def add_topic(
        self, 
        canonical_name: str, 
        alternate_phrasings: Optional[List[str]] = None,
        embedding: Optional[List[float]] = None
    ) -> str:
        """
        Add a new canonical topic.
        
        Args:
            canonical_name: Canonical name for the topic
            alternate_phrasings: List of alternate phrasings
            embedding: Optional embedding vector
            
        Returns:
            Topic ID
        """
        topic_id = str(uuid.uuid4())
        
        topic = Topic(
            topic_id=topic_id,
            canonical_name=canonical_name,
            alternate_phrasings=alternate_phrasings or [],
            creation_date=datetime.now().isoformat(),
            merge_history=[],
            embedding=embedding
        )
        
        self.topics[topic_id] = topic
        return topic_id
    
    def merge_topic(
        self,
        target_topic_id: str,
        source_phrasing: str,
        source_embedding: Optional[List[float]] = None
    ):
        """
        Merge a new phrasing into an existing topic.
        
        Args:
            target_topic_id: ID of existing topic to merge into
            source_phrasing: New phrasing to add
            source_embedding: Optional embedding for the new phrasing
        """
        if target_topic_id not in self.topics:
            raise ValueError(f"Topic {target_topic_id} not found")
        
        topic = self.topics[target_topic_id]
        
        # Add to alternate phrasings if not already present
        if source_phrasing not in topic.alternate_phrasings:
            topic.alternate_phrasings.append(source_phrasing)
        
        # Record merge history
        merge_entry = {
            "phrasing": source_phrasing,
            "merge_date": datetime.now().isoformat(),
            "embedding_provided": source_embedding is not None
        }
        topic.merge_history.append(merge_entry)
    
    def increment_frequency(self, topic_id: str, count: int = 1):
        """Increment frequency count for a topic."""
        if topic_id in self.topics:
            self.topics[topic_id].frequency += count
    
    def update_topic_embedding(self, topic_id: str, embedding: List[float]):
        """Update embedding for a topic."""
        if topic_id in self.topics:
            self.topics[topic_id].embedding = embedding
    
    def get_topic_by_name(self, name: str) -> Optional[Topic]:
        """Find topic by canonical name or alternate phrasing."""
        name_lower = name.lower().strip()
        
        for topic in self.topics.values():
            if topic.canonical_name.lower() == name_lower:
                return topic
            if name_lower in [p.lower() for p in topic.alternate_phrasings]:
                return topic
        
        return None
    
    def get_all_canonical_names(self) -> List[str]:
        """Get list of all canonical topic names."""
        return [topic.canonical_name for topic in self.topics.values()]

