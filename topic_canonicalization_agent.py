"""Topic Canonicalization Agent - Maps similar topics to canonical names."""

import os
from typing import List, Optional, Tuple
from dataclasses import dataclass
import openai
from openai import OpenAI
import numpy as np

from ontology.topic_memory import TopicMemory, Topic

# Try to use OpenAI for embeddings
try:
    api_key = os.getenv('OPENAI_API_KEY', '')
    embedding_client = OpenAI(api_key=api_key) if api_key else None
except:
    embedding_client = None


@dataclass
class CanonicalizedTopic:
    """Represents a topic mapped to its canonical form."""
    canonical_name: str
    topic_id: str
    original_statement: str
    match_confidence: float


class TopicCanonicalizationAgent:
    """Agent responsible for mapping topics to canonical names using semantic similarity."""
    
    def __init__(
        self,
        topic_memory: TopicMemory,
        similarity_threshold: float = 0.75,
        embedding_model: str = "text-embedding-3-small"
    ):
        """
        Initialize the canonicalization agent.
        
        Args:
            topic_memory: TopicMemory instance
            similarity_threshold: Minimum cosine similarity for merging (0-1)
            embedding_model: Model to use for embeddings
        """
        self.topic_memory = topic_memory
        self.similarity_threshold = similarity_threshold
        self.embedding_model = embedding_model
        self.embedding_client = embedding_client
    
    def canonicalize(
        self, 
        extracted_topics: List
    ) -> List[CanonicalizedTopic]:
        """
        Canonicalize extracted topics by mapping to existing or creating new canonical topics.
        
        Args:
            extracted_topics: List of ExtractedTopic objects
            
        Returns:
            List of CanonicalizedTopic objects
        """
        canonicalized = []
        
        for extracted in extracted_topics:
            canonicalized_topic = self._find_or_create_canonical(extracted)
            canonicalized.append(canonicalized_topic)
        
        # Save updated topic memory
        self.topic_memory.save_topics()
        
        return canonicalized
    
    def _find_or_create_canonical(self, extracted) -> CanonicalizedTopic:
        """
        Find matching canonical topic or create new one.
        
        Args:
            extracted: ExtractedTopic object
            
        Returns:
            CanonicalizedTopic object
        """
        statement = extracted.statement
        statement_embedding = self._get_embedding(statement)
        
        # Find best matching existing topic
        best_match = self._find_best_match(statement, statement_embedding)
        
        if best_match:
            topic_id, similarity = best_match
            topic = self.topic_memory.get_topic(topic_id)
            
            # Merge into existing topic if above threshold
            if similarity >= self.similarity_threshold:
                self.topic_memory.merge_topic(
                    topic_id,
                    statement,
                    statement_embedding
                )
                return CanonicalizedTopic(
                    canonical_name=topic.canonical_name,
                    topic_id=topic_id,
                    original_statement=statement,
                    match_confidence=similarity
                )
        
        # Create new canonical topic
        canonical_name = self._generate_canonical_name(statement)
        topic_id = self.topic_memory.add_topic(
            canonical_name=canonical_name,
            alternate_phrasings=[statement],
            embedding=statement_embedding
        )
        
        return CanonicalizedTopic(
            canonical_name=canonical_name,
            topic_id=topic_id,
            original_statement=statement,
            match_confidence=1.0
        )
    
    def _find_best_match(
        self, 
        statement: str, 
        statement_embedding: Optional[List[float]]
    ) -> Optional[Tuple[str, float]]:
        """
        Find the best matching existing topic.
        
        Returns:
            Tuple of (topic_id, similarity_score) or None
        """
        if not statement_embedding:
            # Fallback: use text-based matching
            return self._text_based_match(statement)
        
        best_match = None
        best_similarity = 0.0
        
        statement_vec = np.array(statement_embedding)
        
        for topic_id, topic in self.topic_memory.get_all_topics().items():
            if not topic.embedding:
                # Try to compute embedding if missing
                topic.embedding = self._get_embedding(topic.canonical_name)
                self.topic_memory.update_topic_embedding(topic_id, topic.embedding)
            
            if topic.embedding:
                topic_vec = np.array(topic.embedding)
                similarity = self._cosine_similarity(statement_vec, topic_vec)
                
                # Also check alternate phrasings
                for alt_phrasing in topic.alternate_phrasings[:5]:  # Limit to avoid too many API calls
                    alt_embedding = self._get_embedding(alt_phrasing)
                    if alt_embedding:
                        alt_vec = np.array(alt_embedding)
                        alt_similarity = self._cosine_similarity(statement_vec, alt_vec)
                        similarity = max(similarity, alt_similarity)
                
                if similarity > best_similarity:
                    best_similarity = similarity
                    best_match = (topic_id, similarity)
        
        return best_match if best_similarity > 0.0 else None
    
    def _text_based_match(self, statement: str) -> Optional[Tuple[str, float]]:
        """Fallback text-based matching when embeddings unavailable."""
        statement_lower = statement.lower()
        words = set(statement_lower.split())
        
        best_match = None
        best_score = 0.0
        
        for topic_id, topic in self.topic_memory.get_all_topics().items():
            # Check canonical name
            topic_words = set(topic.canonical_name.lower().split())
            overlap = len(words & topic_words) / max(len(words | topic_words), 1)
            
            # Check alternate phrasings
            for alt in topic.alternate_phrasings:
                alt_words = set(alt.lower().split())
                alt_overlap = len(words & alt_words) / max(len(words | alt_words), 1)
                overlap = max(overlap, alt_overlap)
            
            if overlap > best_score:
                best_score = overlap
                best_match = (topic_id, overlap)
        
        return best_match if best_score >= 0.5 else None
    
    def _get_embedding(self, text: str) -> Optional[List[float]]:
        """
        Get embedding vector for text.
        
        Falls back to simple hash-based embedding if API unavailable.
        """
        if self.embedding_client:
            try:
                response = self.embedding_client.embeddings.create(
                    model=self.embedding_model,
                    input=text
                )
                return response.data[0].embedding
            except Exception as e:
                print(f"Embedding API failed: {e}")
                return self._simple_embedding(text)
        else:
            # Fallback for demo
            return self._simple_embedding(text)
    
    def _simple_embedding(self, text: str) -> List[float]:
        """
        Simple fallback embedding (for demo purposes).
        
        In production, always use proper embeddings.
        """
        # Very basic word-based embedding (not semantic, just for demo structure)
        import hashlib
        hash_obj = hashlib.md5(text.encode())
        hash_int = int(hash_obj.hexdigest(), 16)
        # Generate a simple 384-dim vector (common embedding size)
        np.random.seed(hash_int % (2**32))
        return np.random.rand(384).tolist()
    
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors."""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def _generate_canonical_name(self, statement: str) -> str:
        """
        Generate a canonical name from a statement.
        
        Uses LLM if available, otherwise uses rule-based approach.
        """
        if self.embedding_client:
            try:
                prompt = f"""Convert this app review statement into a concise, canonical topic name.

Statement: "{statement}"

Rules:
- Use clear, specific language (e.g., "Delivery partner rude" not "Bad delivery")
- Keep it short (2-5 words typically)
- Focus on the core issue/request
- Use present tense, active voice
- Be specific about what/who (e.g., "Food stale" not just "Quality issue")

Return ONLY the canonical name, nothing else:"""
                
                response = self.embedding_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You generate concise canonical topic names."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.2,
                    max_tokens=50
                )
                
                canonical = response.choices[0].message.content.strip()
                return canonical
            except Exception as e:
                print(f"Canonical name generation failed: {e}. Using fallback.")
                return self._fallback_canonical_name(statement)
        else:
            return self._fallback_canonical_name(statement)
    
    def _fallback_canonical_name(self, statement: str) -> str:
        """Fallback rule-based canonical name generation."""
        # Simple approach: take key words, capitalize properly
        statement = statement.strip()
        
        # Remove common prefixes
        prefixes = ["the", "a", "an", "this", "that"]
        words = statement.lower().split()
        words = [w for w in words if w not in prefixes or len(words) <= 3]
        
        # Take first 3-5 meaningful words
        meaningful = words[:5]
        
        # Capitalize appropriately (Title Case)
        canonical = " ".join([w.capitalize() for w in meaningful])
        
        return canonical

