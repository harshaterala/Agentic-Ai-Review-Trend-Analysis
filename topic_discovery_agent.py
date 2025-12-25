"""Topic Discovery Agent - Extracts granular issues/requests from reviews."""

import os
from typing import List, Dict
from dataclasses import dataclass
import openai
from openai import OpenAI

# Fallback to environment variable or mock for demo
try:
    api_key = os.getenv('OPENAI_API_KEY', '')
    client = OpenAI(api_key=api_key) if api_key else None
except:
    client = None


@dataclass
class ExtractedTopic:
    """Represents an extracted topic statement."""
    statement: str  # Original phrasing (e.g., "Delivery guy was rude")
    category: str  # 'issue' or 'request'
    confidence: float
    source_sentence: str
    review_id: str = None


class TopicDiscoveryAgent:
    """Agent responsible for extracting granular topics from reviews."""
    
    def __init__(
        self,
        model: str = "gpt-4o-mini",
        max_tokens: int = 1000,
        temperature: float = 0.3
    ):
        """
        Initialize the topic discovery agent.
        
        Args:
            model: OpenAI model to use
            max_tokens: Max tokens for responses
            temperature: Temperature for generation
        """
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.client = client
        
        # Prompt template for topic extraction
        self.extraction_prompt = """You are analyzing app store reviews to extract specific issues and feature requests.

For each sentence, extract:
1. ISSUES: Problems, complaints, negative experiences (e.g., "Delivery was late", "Food was cold", "App crashed")
2. REQUESTS: Feature requests, suggestions, desired changes (e.g., "Add dark mode", "Bring back instant delivery", "Open 24 hours")

Guidelines:
- Extract granular, specific statements (not generic "bad service")
- Focus on actionable, concrete issues/requests
- One statement per issue/request
- Preserve the original wording when possible
- Over-extract rather than under-extract (high recall)

Return ONLY a JSON array of objects, each with:
- "statement": the extracted issue/request text
- "category": "issue" or "request"
- "confidence": 0.0 to 1.0

Example output:
[
  {{"statement": "Delivery partner was rude", "category": "issue", "confidence": 0.95}},
  {{"statement": "Food arrived cold and stale", "category": "issue", "confidence": 0.90}},
  {{"statement": "Bring back 10 minute instant delivery", "category": "request", "confidence": 0.85}}
]

Now extract topics from these sentences:
{sentences}

Return ONLY the JSON array, no other text:"""
    
    def extract_topics(self, processed_reviews: List) -> List[ExtractedTopic]:
        """
        Extract topics from processed reviews.
        
        Args:
            processed_reviews: List of ProcessedReview objects
            
        Returns:
            List of ExtractedTopic objects
        """
        all_extracted = []
        
        # Process in batches to manage API calls
        batch_size = 10
        
        for i in range(0, len(processed_reviews), batch_size):
            batch = processed_reviews[i:i + batch_size]
            batch_topics = self._extract_from_batch(batch)
            all_extracted.extend(batch_topics)
        
        return all_extracted
    
    def _extract_from_batch(self, reviews: List) -> List[ExtractedTopic]:
        """Extract topics from a batch of reviews."""
        # Collect all sentences with context
        sentences_with_context = []
        for review in reviews:
            for sentence in review.sentences:
                sentences_with_context.append({
                    "sentence": sentence,
                    "review_id": review.review_id,
                    "review_text": review.cleaned_text
                })
        
        if not sentences_with_context:
            return []
        
        # Format sentences for prompt
        sentences_text = "\n".join([
            f"- {ctx['sentence']}" 
            for ctx in sentences_with_context
        ])
        
        # Extract using LLM
        extracted_data = self._llm_extract(sentences_text)
        
        # Map back to ExtractedTopic objects
        # Note: LLM may extract multiple topics per sentence, so we can't zip directly
        # For now, we'll use the first sentence context for each extracted topic
        # In production, LLM should return sentence mapping or we match by content
        extracted_topics = []
        for i, item in enumerate(extracted_data):
            # Use first sentence context as fallback (in production, match by content)
            ctx_idx = min(i, len(sentences_with_context) - 1)
            ctx = sentences_with_context[ctx_idx]
            
            topic = ExtractedTopic(
                statement=item.get("statement", ""),
                category=item.get("category", "issue"),
                confidence=item.get("confidence", 0.5),
                source_sentence=ctx["sentence"],
                review_id=ctx["review_id"]
            )
            extracted_topics.append(topic)
        
        return extracted_topics
    
    def _llm_extract(self, sentences: str) -> List[Dict]:
        """
        Use LLM to extract topics from sentences.
        
        Falls back to rule-based extraction if API not available.
        """
        if self.client:
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "You are a topic extraction expert. Return only valid JSON arrays."},
                        {"role": "user", "content": self.extraction_prompt.format(sentences=sentences)}
                    ],
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )
                
                content = response.choices[0].message.content.strip()
                
                # Clean JSON response (remove markdown code blocks if present)
                if content.startswith("```"):
                    content = content.split("```")[1]
                    if content.startswith("json"):
                        content = content[4:]
                    content = content.strip()
                
                import json
                extracted = json.loads(content)
                return extracted if isinstance(extracted, list) else []
            
            except Exception as e:
                print(f"LLM extraction failed: {e}. Using fallback extraction.")
                return self._fallback_extract(sentences)
        else:
            # Fallback for demo/offline mode
            return self._fallback_extract(sentences)
    
    def _fallback_extract(self, sentences: str) -> List[Dict]:
        """
        Fallback rule-based extraction for demo purposes.
        
        In production, this should always use LLM.
        """
        import re
        
        extracted = []
        sentence_list = sentences.split("\n- ")
        sentence_list = [s.strip() for s in sentence_list if s.strip()]
        
        # Simple keyword-based extraction (for demo only)
        issue_keywords = [
            "rude", "bad", "late", "cold", "stale", "broken", "crash", 
            "error", "slow", "wrong", "missing", "not working", "problem"
        ]
        request_keywords = [
            "should", "need", "want", "please", "add", "bring back", 
            "open", "allow", "enable", "implement"
        ]
        
        for sentence in sentence_list:
            sentence_lower = sentence.lower()
            
            # Determine category
            category = "issue"
            if any(kw in sentence_lower for kw in request_keywords):
                category = "request"
            elif not any(kw in sentence_lower for kw in issue_keywords):
                continue  # Skip if no relevant keywords
            
            # Extract as topic
            extracted.append({
                "statement": sentence,
                "category": category,
                "confidence": 0.7
            })
        
        return extracted

