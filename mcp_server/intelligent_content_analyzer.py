#!/usr/bin/env python3
"""
Intelligent Content Analyzer for Graphiti MCP Server
Phase 2: Advanced content analysis, entity extraction, and preprocessing
"""

import asyncio
import hashlib
import logging
import re
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Set, Tuple, Union
import json

logger = logging.getLogger(__name__)


@dataclass
class ContentEntity:
    """Represents an entity extracted from content"""
    name: str
    entity_type: str
    confidence: float
    context: str
    position: int
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ContentAnalysis:
    """Results of content analysis"""
    content_hash: str
    entities: List[ContentEntity]
    topics: List[str]
    sentiment: str
    language: str
    readability_score: float
    complexity_level: str
    key_phrases: List[str]
    relationships: List[Tuple[str, str, str]]  # (entity1, relation, entity2)
    metadata: Dict[str, Any] = field(default_factory=dict)


class EntityExtractor:
    """Extracts entities from content using various techniques"""
    
    def __init__(self):
        # Common entity patterns
        self.patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'url': r'https?://(?:[-\w.])+(?:[:\d]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:[\w.])*)?)?',
            'phone': r'\b(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}\b',
            'date': r'\b(?:\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{4}[-/]\d{1,2}[-/]\d{1,2})\b',
            'time': r'\b(?:[0-1]?[0-9]|2[0-3]):[0-5][0-9](?::[0-5][0-9])?(?:\s?[APap][Mm])?\b',
            'currency': r'\$\d+(?:,\d{3})*(?:\.\d{2})?|\d+(?:,\d{3})*(?:\.\d{2})?\s?(?:USD|EUR|GBP|JPY)',
            'percentage': r'\b\d+(?:\.\d+)?%\b',
            'version': r'\b(?:v|version)\s?\d+(?:\.\d+)*(?:-[a-zA-Z0-9]+)?\b',
            'code_block': r'```[\s\S]*?```',
            'function_call': r'\b\w+\s*\([^)]*\)',
            'variable': r'\b[a-zA-Z_][a-zA-Z0-9_]*\s*=',
            'class_name': r'\bclass\s+[A-Z][a-zA-Z0-9_]*',
            'function_name': r'\bdef\s+[a-zA-Z_][a-zA-Z0-9_]*\s*\(',
            'import_statement': r'\b(?:from\s+\w+\s+)?import\s+[\w\s,]+',
        }
        
        # Common technical terms and concepts
        self.technical_terms = {
            'programming_languages': ['python', 'javascript', 'typescript', 'java', 'c++', 'c#', 'go', 'rust', 'php', 'ruby'],
            'frameworks': ['react', 'vue', 'angular', 'django', 'flask', 'express', 'spring', 'laravel', 'rails'],
            'databases': ['mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'sqlite', 'oracle'],
            'cloud_platforms': ['aws', 'azure', 'gcp', 'heroku', 'digitalocean', 'linode'],
            'tools': ['docker', 'kubernetes', 'git', 'jenkins', 'terraform', 'ansible'],
            'concepts': ['api', 'rest', 'graphql', 'microservices', 'devops', 'ci/cd', 'agile', 'scrum']
        }
    
    async def extract_entities(self, content: str) -> List[ContentEntity]:
        """Extract entities from content using pattern matching and NLP techniques"""
        entities = []
        
        # Extract using regex patterns
        for entity_type, pattern in self.patterns.items():
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                entity = ContentEntity(
                    name=match.group().strip(),
                    entity_type=entity_type,
                    confidence=0.8,  # High confidence for regex matches
                    context=self._get_context(content, match.start(), match.end()),
                    position=match.start(),
                    metadata={'pattern': pattern, 'match_length': len(match.group())}
                )
                entities.append(entity)
        
        # Extract technical terms
        entities.extend(await self._extract_technical_terms(content))
        
        # Extract named entities using simple heuristics
        entities.extend(await self._extract_named_entities(content))
        
        # Remove duplicates and sort by position
        entities = self._deduplicate_entities(entities)
        entities.sort(key=lambda x: x.position)
        
        return entities
    
    async def _extract_technical_terms(self, content: str) -> List[ContentEntity]:
        """Extract technical terms and concepts"""
        entities = []
        content_lower = content.lower()
        
        for category, terms in self.technical_terms.items():
            for term in terms:
                if term.lower() in content_lower:
                    # Find all occurrences
                    start = 0
                    while True:
                        pos = content_lower.find(term.lower(), start)
                        if pos == -1:
                            break
                        
                        entity = ContentEntity(
                            name=term,
                            entity_type=f"technical_{category[:-1]}",  # Remove 's' from category
                            confidence=0.7,
                            context=self._get_context(content, pos, pos + len(term)),
                            position=pos,
                            metadata={'category': category, 'original_term': term}
                        )
                        entities.append(entity)
                        start = pos + 1
        
        return entities
    
    async def _extract_named_entities(self, content: str) -> List[ContentEntity]:
        """Extract named entities using simple heuristics"""
        entities = []
        
        # Extract capitalized words (potential proper nouns)
        capitalized_words = re.finditer(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', content)
        for match in capitalized_words:
            word = match.group()
            if len(word) > 2 and not word.isupper():  # Skip single letters and all caps
                entity = ContentEntity(
                    name=word,
                    entity_type="proper_noun",
                    confidence=0.5,
                    context=self._get_context(content, match.start(), match.end()),
                    position=match.start(),
                    metadata={'heuristic': 'capitalized_word'}
                )
                entities.append(entity)
        
        # Extract quoted strings
        quoted_strings = re.finditer(r'"[^"]*"|\'[^\']*\'', content)
        for match in quoted_strings:
            entity = ContentEntity(
                name=match.group(),
                entity_type="quoted_string",
                confidence=0.6,
                context=self._get_context(content, match.start(), match.end()),
                position=match.start(),
                metadata={'heuristic': 'quoted_string'}
            )
            entities.append(entity)
        
        return entities
    
    def _get_context(self, content: str, start: int, end: int, context_length: int = 50) -> str:
        """Get context around a match"""
        context_start = max(0, start - context_length)
        context_end = min(len(content), end + context_length)
        return content[context_start:context_end].strip()
    
    def _deduplicate_entities(self, entities: List[ContentEntity]) -> List[ContentEntity]:
        """Remove duplicate entities based on name and position"""
        seen = set()
        unique_entities = []
        
        for entity in entities:
            key = (entity.name.lower(), entity.position)
            if key not in seen:
                seen.add(key)
                unique_entities.append(entity)
        
        return unique_entities


class ContentSimilarityDetector:
    """Detects similar content and prevents duplicates"""
    
    def __init__(self):
        self.content_hashes = set()
        self.similarity_threshold = 0.8
    
    async def calculate_similarity(self, content1: str, content2: str) -> float:
        """Calculate similarity between two content pieces"""
        # Simple similarity based on common words
        words1 = set(content1.lower().split())
        words2 = set(content2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union) if union else 0.0
    
    async def is_duplicate(self, content: str) -> Tuple[bool, Optional[str]]:
        """Check if content is a duplicate"""
        content_hash = hashlib.md5(content.encode()).hexdigest()
        
        if content_hash in self.content_hashes:
            return True, content_hash
        
        # Check for similar content
        for existing_hash in self.content_hashes:
            # In a real implementation, you'd store content with hashes
            # For now, we'll just check hash equality
            if content_hash == existing_hash:
                return True, existing_hash
        
        return False, None
    
    async def add_content(self, content: str) -> str:
        """Add content to the similarity detector"""
        content_hash = hashlib.md5(content.encode()).hexdigest()
        self.content_hashes.add(content_hash)
        return content_hash


class ContentEnricher:
    """Enriches content with additional metadata and context"""
    
    def __init__(self):
        self.enrichment_cache = {}
    
    async def enrich_content(self, content: str, content_type: str = "text") -> Dict[str, Any]:
        """Enrich content with additional metadata"""
        cache_key = hashlib.md5(content.encode()).hexdigest()
        
        if cache_key in self.enrichment_cache:
            return self.enrichment_cache[cache_key]
        
        enrichment = {
            'word_count': len(content.split()),
            'character_count': len(content),
            'line_count': len(content.splitlines()),
            'paragraph_count': len([p for p in content.split('\n\n') if p.strip()]),
            'content_type': content_type,
            'has_code': bool(re.search(r'```|def\s+\w+|function\s+\w+|class\s+\w+', content)),
            'has_urls': bool(re.search(r'https?://', content)),
            'has_emails': bool(re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', content)),
            'has_numbers': bool(re.search(r'\d+', content)),
            'has_special_chars': bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', content)),
            'readability_score': await self._calculate_readability(content),
            'complexity_level': await self._assess_complexity(content),
            'language': await self._detect_language(content),
            'sentiment': await self._analyze_sentiment(content),
            'key_phrases': await self._extract_key_phrases(content),
            'topics': await self._extract_topics(content)
        }
        
        self.enrichment_cache[cache_key] = enrichment
        return enrichment
    
    async def _calculate_readability(self, content: str) -> float:
        """Calculate a simple readability score"""
        words = content.split()
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not words or not sentences:
            return 0.0
        
        avg_words_per_sentence = len(words) / len(sentences)
        avg_syllables_per_word = sum(self._count_syllables(word) for word in words) / len(words)
        
        # Simple readability formula
        readability = 206.835 - (1.015 * avg_words_per_sentence) - (84.6 * avg_syllables_per_word)
        return max(0, min(100, readability))
    
    def _count_syllables(self, word: str) -> int:
        """Count syllables in a word"""
        word = word.lower()
        vowels = 'aeiouy'
        syllable_count = 0
        prev_was_vowel = False
        
        for char in word:
            if char in vowels:
                if not prev_was_vowel:
                    syllable_count += 1
                prev_was_vowel = True
            else:
                prev_was_vowel = False
        
        if word.endswith('e'):
            syllable_count -= 1
        
        return max(1, syllable_count)
    
    async def _assess_complexity(self, content: str) -> str:
        """Assess content complexity level"""
        readability = await self._calculate_readability(content)
        
        if readability >= 80:
            return "beginner"
        elif readability >= 60:
            return "intermediate"
        elif readability >= 40:
            return "advanced"
        else:
            return "expert"
    
    async def _detect_language(self, content: str) -> str:
        """Detect content language (simplified)"""
        # Simple language detection based on common words
        english_words = ['the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by']
        content_lower = content.lower()
        
        english_count = sum(1 for word in english_words if word in content_lower)
        
        if english_count > 3:
            return "en"
        else:
            return "unknown"
    
    async def _analyze_sentiment(self, content: str) -> str:
        """Analyze content sentiment (simplified)"""
        positive_words = ['good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'love', 'like', 'happy', 'success']
        negative_words = ['bad', 'terrible', 'awful', 'hate', 'dislike', 'sad', 'angry', 'frustrated', 'problem', 'error']
        
        content_lower = content.lower()
        positive_count = sum(1 for word in positive_words if word in content_lower)
        negative_count = sum(1 for word in negative_words if word in content_lower)
        
        if positive_count > negative_count:
            return "positive"
        elif negative_count > positive_count:
            return "negative"
        else:
            return "neutral"
    
    async def _extract_key_phrases(self, content: str) -> List[str]:
        """Extract key phrases from content"""
        # Simple key phrase extraction based on word frequency
        words = re.findall(r'\b[a-zA-Z]{3,}\b', content.lower())
        word_freq = defaultdict(int)
        
        for word in words:
            word_freq[word] += 1
        
        # Get most frequent words
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        key_phrases = [word for word, freq in sorted_words[:10] if freq > 1]
        
        return key_phrases
    
    async def _extract_topics(self, content: str) -> List[str]:
        """Extract topics from content"""
        topics = []
        content_lower = content.lower()
        
        # Topic keywords
        topic_keywords = {
            'technology': ['tech', 'software', 'programming', 'code', 'development', 'computer', 'digital'],
            'business': ['business', 'company', 'market', 'sales', 'revenue', 'profit', 'customer'],
            'science': ['science', 'research', 'study', 'experiment', 'data', 'analysis', 'theory'],
            'education': ['education', 'learning', 'teaching', 'student', 'school', 'university', 'course'],
            'health': ['health', 'medical', 'doctor', 'patient', 'treatment', 'medicine', 'wellness'],
            'politics': ['politics', 'government', 'policy', 'election', 'vote', 'democracy', 'law'],
            'sports': ['sports', 'game', 'team', 'player', 'match', 'championship', 'athlete'],
            'entertainment': ['entertainment', 'movie', 'music', 'book', 'art', 'culture', 'media']
        }
        
        for topic, keywords in topic_keywords.items():
            if any(keyword in content_lower for keyword in keywords):
                topics.append(topic)
        
        return topics


class IntelligentContentAnalyzer:
    """Main intelligent content analyzer that coordinates all analysis components"""
    
    def __init__(self):
        self.entity_extractor = EntityExtractor()
        self.similarity_detector = ContentSimilarityDetector()
        self.content_enricher = ContentEnricher()
        self.analysis_cache = {}
    
    async def analyze_content(self, content: str, content_type: str = "text") -> ContentAnalysis:
        """Perform comprehensive content analysis"""
        # Check cache first
        content_hash = hashlib.md5(content.encode()).hexdigest()
        if content_hash in self.analysis_cache:
            return self.analysis_cache[content_hash]
        
        logger.info(f"Analyzing content: {content[:100]}...")
        
        # Check for duplicates
        is_duplicate, duplicate_hash = await self.similarity_detector.is_duplicate(content)
        if is_duplicate:
            logger.warning(f"Content is duplicate of {duplicate_hash}")
            return ContentAnalysis(
                content_hash=duplicate_hash,
                entities=[],
                topics=[],
                sentiment="unknown",
                language="unknown",
                readability_score=0.0,
                complexity_level="unknown",
                key_phrases=[],
                relationships=[],
                metadata={'is_duplicate': True, 'duplicate_of': duplicate_hash}
            )
        
        # Add content to similarity detector
        await self.similarity_detector.add_content(content)
        
        # Perform analysis in parallel
        entities_task = self.entity_extractor.extract_entities(content)
        enrichment_task = self.content_enricher.enrich_content(content, content_type)
        
        entities, enrichment = await asyncio.gather(entities_task, enrichment_task)
        
        # Extract relationships between entities
        relationships = await self._extract_relationships(content, entities)
        
        # Create analysis result
        analysis = ContentAnalysis(
            content_hash=content_hash,
            entities=entities,
            topics=enrichment['topics'],
            sentiment=enrichment['sentiment'],
            language=enrichment['language'],
            readability_score=enrichment['readability_score'],
            complexity_level=enrichment['complexity_level'],
            key_phrases=enrichment['key_phrases'],
            relationships=relationships,
            metadata={
                **enrichment,
                'is_duplicate': False,
                'analysis_timestamp': datetime.now(timezone.utc).isoformat()
            }
        )
        
        # Cache the result
        self.analysis_cache[content_hash] = analysis
        
        logger.info(f"Content analysis completed: {len(entities)} entities, {len(relationships)} relationships")
        return analysis
    
    async def _extract_relationships(self, content: str, entities: List[ContentEntity]) -> List[Tuple[str, str, str]]:
        """Extract relationships between entities"""
        relationships = []
        
        # Simple relationship extraction based on proximity
        for i, entity1 in enumerate(entities):
            for j, entity2 in enumerate(entities[i+1:], i+1):
                # Check if entities are close to each other
                distance = abs(entity1.position - entity2.position)
                if distance < 100:  # Within 100 characters
                    # Determine relationship type based on entity types
                    relation_type = self._determine_relation_type(entity1, entity2)
                    if relation_type:
                        relationships.append((entity1.name, relation_type, entity2.name))
        
        return relationships
    
    def _determine_relation_type(self, entity1: ContentEntity, entity2: ContentEntity) -> Optional[str]:
        """Determine the relationship type between two entities"""
        # Simple relationship rules
        if entity1.entity_type == "email" and entity2.entity_type == "proper_noun":
            return "belongs_to"
        elif entity1.entity_type == "url" and entity2.entity_type == "proper_noun":
            return "references"
        elif entity1.entity_type == "technical_programming_language" and entity2.entity_type == "technical_framework":
            return "uses"
        elif entity1.entity_type == "technical_database" and entity2.entity_type == "technical_tool":
            return "managed_by"
        else:
            return "related_to"
    
    async def get_analysis_summary(self, analysis: ContentAnalysis) -> Dict[str, Any]:
        """Get a summary of the content analysis"""
        return {
            'content_hash': analysis.content_hash,
            'entity_count': len(analysis.entities),
            'entity_types': list(set(entity.entity_type for entity in analysis.entities)),
            'topics': analysis.topics,
            'sentiment': analysis.sentiment,
            'language': analysis.language,
            'readability_score': analysis.readability_score,
            'complexity_level': analysis.complexity_level,
            'key_phrases': analysis.key_phrases[:5],  # Top 5 key phrases
            'relationship_count': len(analysis.relationships),
            'is_duplicate': analysis.metadata.get('is_duplicate', False),
            'analysis_timestamp': analysis.metadata.get('analysis_timestamp')
        }
    
    def clear_cache(self):
        """Clear the analysis cache"""
        self.analysis_cache.clear()
        self.content_enricher.enrichment_cache.clear()
        logger.info("Content analysis cache cleared")


# Global analyzer instance
intelligent_analyzer: Optional[IntelligentContentAnalyzer] = None


def get_intelligent_analyzer() -> IntelligentContentAnalyzer:
    """Get the global intelligent content analyzer instance"""
    global intelligent_analyzer
    if intelligent_analyzer is None:
        intelligent_analyzer = IntelligentContentAnalyzer()
    return intelligent_analyzer
