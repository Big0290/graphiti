#!/usr/bin/env python3
"""
Real-time Knowledge Graph Updater for Graphiti MCP Server
Phase 2: Proactive knowledge graph updates and relationship management
"""

import asyncio
import logging
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Set, Tuple
import json

from intelligent_content_analyzer import ContentAnalysis, ContentEntity, get_intelligent_analyzer

logger = logging.getLogger(__name__)


@dataclass
class KnowledgeUpdate:
    """Represents a knowledge graph update"""
    update_id: str
    update_type: str  # 'add_entity', 'add_relationship', 'update_entity', 'merge_entities'
    entity_data: Dict[str, Any]
    relationship_data: Optional[Dict[str, Any]] = None
    priority: int = 1  # 1=high, 2=medium, 3=low
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EntityNode:
    """Represents an entity in the knowledge graph"""
    name: str
    entity_type: str
    properties: Dict[str, Any]
    relationships: List[Tuple[str, str]]  # (relationship_type, target_entity)
    confidence: float
    last_updated: datetime
    source_count: int = 1
    metadata: Dict[str, Any] = field(default_factory=dict)


class KnowledgeGraphUpdater:
    """Manages real-time updates to the knowledge graph"""
    
    def __init__(self):
        self.entities: Dict[str, EntityNode] = {}
        self.relationships: List[Tuple[str, str, str]] = []  # (entity1, relation, entity2)
        self.update_queue: List[KnowledgeUpdate] = []
        self.update_history: List[KnowledgeUpdate] = []
        self.intelligent_analyzer = get_intelligent_analyzer()
        self.update_stats = {
            'total_updates': 0,
            'entities_created': 0,
            'entities_updated': 0,
            'relationships_created': 0,
            'merges_performed': 0,
            'start_time': datetime.now(timezone.utc)
        }
    
    async def process_content_analysis(self, analysis: ContentAnalysis, group_id: str) -> List[KnowledgeUpdate]:
        """Process content analysis and generate knowledge graph updates"""
        updates = []
        
        logger.info(f"Processing content analysis for group {group_id}: {len(analysis.entities)} entities")
        
        # Process entities
        for entity in analysis.entities:
            update = await self._create_entity_update(entity, analysis, group_id)
            if update:
                updates.append(update)
        
        # Process relationships
        for entity1, relation, entity2 in analysis.relationships:
            update = await self._create_relationship_update(entity1, relation, entity2, analysis, group_id)
            if update:
                updates.append(update)
        
        # Process topics as entities
        for topic in analysis.topics:
            update = await self._create_topic_update(topic, analysis, group_id)
            if update:
                updates.append(update)
        
        # Queue updates for processing
        for update in updates:
            await self._queue_update(update)
        
        return updates
    
    async def _create_entity_update(self, entity: ContentEntity, analysis: ContentAnalysis, group_id: str) -> Optional[KnowledgeUpdate]:
        """Create an entity update from content analysis"""
        entity_key = f"{entity.entity_type}:{entity.name.lower()}"
        
        # Check if entity already exists
        if entity_key in self.entities:
            existing_entity = self.entities[entity_key]
            
            # Update existing entity
            update = KnowledgeUpdate(
                update_id=f"update_{entity_key}_{datetime.now().timestamp()}",
                update_type="update_entity",
                entity_data={
                    'key': entity_key,
                    'name': entity.name,
                    'entity_type': entity.entity_type,
                    'confidence': max(existing_entity.confidence, entity.confidence),
                    'context': entity.context,
                    'position': entity.position,
                    'source_count': existing_entity.source_count + 1,
                    'last_updated': datetime.now(timezone.utc),
                    'metadata': {
                        **existing_entity.metadata,
                        'latest_context': entity.context,
                        'latest_position': entity.position,
                        'group_id': group_id
                    }
                },
                priority=2,  # Medium priority for updates
                metadata={
                    'source': 'content_analysis',
                    'group_id': group_id,
                    'content_hash': analysis.content_hash
                }
            )
        else:
            # Create new entity
            update = KnowledgeUpdate(
                update_id=f"create_{entity_key}_{datetime.now().timestamp()}",
                update_type="add_entity",
                entity_data={
                    'key': entity_key,
                    'name': entity.name,
                    'entity_type': entity.entity_type,
                    'confidence': entity.confidence,
                    'context': entity.context,
                    'position': entity.position,
                    'source_count': 1,
                    'last_updated': datetime.now(timezone.utc),
                    'metadata': {
                        'group_id': group_id,
                        'content_hash': analysis.content_hash,
                        'extraction_method': 'content_analysis'
                    }
                },
                priority=1,  # High priority for new entities
                metadata={
                    'source': 'content_analysis',
                    'group_id': group_id,
                    'content_hash': analysis.content_hash
                }
            )
        
        return update
    
    async def _create_relationship_update(self, entity1: str, relation: str, entity2: str, 
                                        analysis: ContentAnalysis, group_id: str) -> Optional[KnowledgeUpdate]:
        """Create a relationship update from content analysis"""
        # Check if relationship already exists
        relationship_key = f"{entity1}:{relation}:{entity2}"
        existing_relationship = any(
            rel[0] == entity1 and rel[1] == relation and rel[2] == entity2
            for rel in self.relationships
        )
        
        if not existing_relationship:
            update = KnowledgeUpdate(
                update_id=f"rel_{relationship_key}_{datetime.now().timestamp()}",
                update_type="add_relationship",
                entity_data={},
                relationship_data={
                    'entity1': entity1,
                    'relation': relation,
                    'entity2': entity2,
                    'confidence': 0.7,  # Default confidence for relationships
                    'source': 'content_analysis',
                    'group_id': group_id,
                    'content_hash': analysis.content_hash
                },
                priority=2,  # Medium priority for relationships
                metadata={
                    'source': 'content_analysis',
                    'group_id': group_id,
                    'content_hash': analysis.content_hash
                }
            )
            return update
        
        return None
    
    async def _create_topic_update(self, topic: str, analysis: ContentAnalysis, group_id: str) -> Optional[KnowledgeUpdate]:
        """Create a topic update from content analysis"""
        topic_key = f"topic:{topic.lower()}"
        
        if topic_key not in self.entities:
            update = KnowledgeUpdate(
                update_id=f"topic_{topic_key}_{datetime.now().timestamp()}",
                update_type="add_entity",
                entity_data={
                    'key': topic_key,
                    'name': topic,
                    'entity_type': 'topic',
                    'confidence': 0.6,  # Medium confidence for topics
                    'context': f"Topic extracted from content analysis",
                    'position': 0,
                    'source_count': 1,
                    'last_updated': datetime.now(timezone.utc),
                    'metadata': {
                        'group_id': group_id,
                        'content_hash': analysis.content_hash,
                        'extraction_method': 'topic_extraction'
                    }
                },
                priority=3,  # Low priority for topics
                metadata={
                    'source': 'content_analysis',
                    'group_id': group_id,
                    'content_hash': analysis.content_hash
                }
            )
            return update
        
        return None
    
    async def _queue_update(self, update: KnowledgeUpdate):
        """Queue an update for processing"""
        self.update_queue.append(update)
        self.update_stats['total_updates'] += 1
        
        # Sort by priority (1=high, 2=medium, 3=low)
        self.update_queue.sort(key=lambda x: x.priority)
        
        logger.debug(f"Queued update: {update.update_type} - {update.update_id}")
    
    async def process_updates(self, max_updates: int = 10) -> List[KnowledgeUpdate]:
        """Process queued updates"""
        processed_updates = []
        
        for _ in range(min(max_updates, len(self.update_queue))):
            if not self.update_queue:
                break
            
            update = self.update_queue.pop(0)
            await self._apply_update(update)
            processed_updates.append(update)
            self.update_history.append(update)
        
        return processed_updates
    
    async def _apply_update(self, update: KnowledgeUpdate):
        """Apply a knowledge graph update"""
        try:
            if update.update_type == "add_entity":
                await self._add_entity(update)
            elif update.update_type == "update_entity":
                await self._update_entity(update)
            elif update.update_type == "add_relationship":
                await self._add_relationship(update)
            elif update.update_type == "merge_entities":
                await self._merge_entities(update)
            
            logger.debug(f"Applied update: {update.update_type} - {update.update_id}")
            
        except Exception as e:
            logger.error(f"Failed to apply update {update.update_id}: {e}")
            update.metadata['error'] = str(e)
    
    async def _add_entity(self, update: KnowledgeUpdate):
        """Add a new entity to the knowledge graph"""
        entity_data = update.entity_data
        entity_key = entity_data['key']
        
        entity = EntityNode(
            name=entity_data['name'],
            entity_type=entity_data['entity_type'],
            properties=entity_data.get('properties', {}),
            relationships=[],
            confidence=entity_data['confidence'],
            last_updated=entity_data['last_updated'],
            source_count=entity_data['source_count'],
            metadata=entity_data['metadata']
        )
        
        self.entities[entity_key] = entity
        self.update_stats['entities_created'] += 1
        
        logger.info(f"Added entity: {entity_key}")
    
    async def _update_entity(self, update: KnowledgeUpdate):
        """Update an existing entity"""
        entity_data = update.entity_data
        entity_key = entity_data['key']
        
        if entity_key in self.entities:
            existing_entity = self.entities[entity_key]
            
            # Update properties
            existing_entity.confidence = max(existing_entity.confidence, entity_data['confidence'])
            existing_entity.source_count += 1
            existing_entity.last_updated = entity_data['last_updated']
            existing_entity.metadata.update(entity_data['metadata'])
            
            self.update_stats['entities_updated'] += 1
            logger.info(f"Updated entity: {entity_key}")
    
    async def _add_relationship(self, update: KnowledgeUpdate):
        """Add a new relationship to the knowledge graph"""
        if update.relationship_data:
            rel_data = update.relationship_data
            relationship = (rel_data['entity1'], rel_data['relation'], rel_data['entity2'])
            
            if relationship not in self.relationships:
                self.relationships.append(relationship)
                self.update_stats['relationships_created'] += 1
                logger.info(f"Added relationship: {rel_data['entity1']} -{rel_data['relation']}-> {rel_data['entity2']}")
    
    async def _merge_entities(self, update: KnowledgeUpdate):
        """Merge two entities"""
        # This would be implemented for entity deduplication
        self.update_stats['merges_performed'] += 1
        logger.info(f"Performed entity merge: {update.update_id}")
    
    async def find_similar_entities(self, entity_name: str, entity_type: str, threshold: float = 0.8) -> List[EntityNode]:
        """Find entities similar to the given entity"""
        similar_entities = []
        
        for entity_key, entity in self.entities.items():
            if entity.entity_type == entity_type:
                # Simple similarity check (in a real implementation, you'd use more sophisticated methods)
                similarity = self._calculate_entity_similarity(entity_name, entity.name)
                if similarity >= threshold:
                    similar_entities.append(entity)
        
        return similar_entities
    
    def _calculate_entity_similarity(self, name1: str, name2: str) -> float:
        """Calculate similarity between two entity names"""
        # Simple Jaccard similarity
        words1 = set(name1.lower().split())
        words2 = set(name2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union) if union else 0.0
    
    async def get_entity_relationships(self, entity_name: str) -> List[Tuple[str, str, str]]:
        """Get all relationships for a specific entity"""
        relationships = []
        
        for entity1, relation, entity2 in self.relationships:
            if entity1 == entity_name or entity2 == entity_name:
                relationships.append((entity1, relation, entity2))
        
        return relationships
    
    async def get_knowledge_graph_stats(self) -> Dict[str, Any]:
        """Get statistics about the knowledge graph"""
        entity_types = defaultdict(int)
        for entity in self.entities.values():
            entity_types[entity.entity_type] += 1
        
        relationship_types = defaultdict(int)
        for entity1, relation, entity2 in self.relationships:
            relationship_types[relation] += 1
        
        return {
            'total_entities': len(self.entities),
            'total_relationships': len(self.relationships),
            'entity_types': dict(entity_types),
            'relationship_types': dict(relationship_types),
            'pending_updates': len(self.update_queue),
            'processed_updates': len(self.update_history),
            'update_stats': self.update_stats,
            'uptime': (datetime.now(timezone.utc) - self.update_stats['start_time']).total_seconds()
        }
    
    async def export_knowledge_graph(self) -> Dict[str, Any]:
        """Export the knowledge graph as a dictionary"""
        return {
            'entities': {
                key: {
                    'name': entity.name,
                    'entity_type': entity.entity_type,
                    'properties': entity.properties,
                    'relationships': entity.relationships,
                    'confidence': entity.confidence,
                    'last_updated': entity.last_updated.isoformat(),
                    'source_count': entity.source_count,
                    'metadata': entity.metadata
                }
                for key, entity in self.entities.items()
            },
            'relationships': self.relationships,
            'stats': await self.get_knowledge_graph_stats()
        }
    
    async def clear_knowledge_graph(self):
        """Clear the knowledge graph"""
        self.entities.clear()
        self.relationships.clear()
        self.update_queue.clear()
        self.update_history.clear()
        self.update_stats = {
            'total_updates': 0,
            'entities_created': 0,
            'entities_updated': 0,
            'relationships_created': 0,
            'merges_performed': 0,
            'start_time': datetime.now(timezone.utc)
        }
        logger.info("Knowledge graph cleared")


# Global knowledge graph updater instance
knowledge_graph_updater: Optional[KnowledgeGraphUpdater] = None


def get_knowledge_graph_updater() -> KnowledgeGraphUpdater:
    """Get the global knowledge graph updater instance"""
    global knowledge_graph_updater
    if knowledge_graph_updater is None:
        knowledge_graph_updater = KnowledgeGraphUpdater()
    return knowledge_graph_updater
