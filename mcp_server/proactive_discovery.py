#!/usr/bin/env python3
"""
Proactive Content Discovery System for Graphiti MCP Server
Phase 2: Intelligent content discovery and recommendation agents
"""

import asyncio
import logging
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional, Set, Tuple
import json

from intelligent_content_analyzer import get_intelligent_analyzer, ContentAnalysis
from knowledge_graph_updater import get_knowledge_graph_updater, EntityNode

logger = logging.getLogger(__name__)


@dataclass
class DiscoveryAgent:
    """Represents a proactive discovery agent"""
    agent_id: str
    agent_type: str
    name: str
    description: str
    enabled: bool = True
    last_run: Optional[datetime] = None
    run_count: int = 0
    success_count: int = 0
    error_count: int = 0
    config: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DiscoveryResult:
    """Result of a discovery operation"""
    agent_id: str
    discovery_type: str
    content_suggestions: List[Dict[str, Any]]
    entity_suggestions: List[Dict[str, Any]]
    relationship_suggestions: List[Dict[str, Any]]
    confidence: float
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: Dict[str, Any] = field(default_factory=dict)


class ContentRecommendationAgent:
    """Agent that recommends content based on existing knowledge"""
    
    def __init__(self, agent_id: str = "content_recommendation"):
        self.agent_id = agent_id
        self.agent_type = "content_recommendation"
        self.name = "Content Recommendation Agent"
        self.description = "Recommends content based on existing knowledge graph patterns"
        self.enabled = True
        self.last_run = None
        self.run_count = 0
        self.success_count = 0
        self.error_count = 0
        self.config = {
            'min_confidence': 0.6,
            'max_recommendations': 10,
            'similarity_threshold': 0.7
        }
        self.metadata = {}
    
    async def discover(self, group_id: str, existing_content: List[Dict[str, Any]]) -> DiscoveryResult:
        """Discover content recommendations"""
        try:
            self.run_count += 1
            self.last_run = datetime.now(timezone.utc)
            
            logger.info(f"Content recommendation agent running for group {group_id}")
            
            # Analyze existing content patterns
            content_patterns = await self._analyze_content_patterns(existing_content)
            
            # Generate content suggestions
            content_suggestions = await self._generate_content_suggestions(content_patterns, group_id)
            
            # Generate entity suggestions
            entity_suggestions = await self._generate_entity_suggestions(content_patterns, group_id)
            
            # Generate relationship suggestions
            relationship_suggestions = await self._generate_relationship_suggestions(content_patterns, group_id)
            
            # Calculate overall confidence
            confidence = self._calculate_confidence(content_suggestions, entity_suggestions, relationship_suggestions)
            
            result = DiscoveryResult(
                agent_id=self.agent_id,
                discovery_type="content_recommendation",
                content_suggestions=content_suggestions,
                entity_suggestions=entity_suggestions,
                relationship_suggestions=relationship_suggestions,
                confidence=confidence,
                metadata={
                    'group_id': group_id,
                    'patterns_analyzed': len(content_patterns),
                    'existing_content_count': len(existing_content)
                }
            )
            
            self.success_count += 1
            logger.info(f"Content recommendation agent completed: {len(content_suggestions)} suggestions")
            return result
            
        except Exception as e:
            self.error_count += 1
            logger.error(f"Content recommendation agent failed: {e}")
            return DiscoveryResult(
                agent_id=self.agent_id,
                discovery_type="content_recommendation",
                content_suggestions=[],
                entity_suggestions=[],
                relationship_suggestions=[],
                confidence=0.0,
                metadata={'error': str(e)}
            )
    
    async def _analyze_content_patterns(self, existing_content: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze patterns in existing content"""
        patterns = {
            'common_topics': defaultdict(int),
            'common_entities': defaultdict(int),
            'common_relationships': defaultdict(int),
            'content_types': defaultdict(int),
            'temporal_patterns': defaultdict(int)
        }
        
        for content in existing_content:
            # Analyze topics
            if 'topics' in content:
                for topic in content['topics']:
                    patterns['common_topics'][topic] += 1
            
            # Analyze entities
            if 'entities' in content:
                for entity in content['entities']:
                    entity_type = entity.get('entity_type', 'unknown')
                    patterns['common_entities'][entity_type] += 1
            
            # Analyze relationships
            if 'relationships' in content:
                for rel in content['relationships']:
                    patterns['common_relationships'][rel[1]] += 1  # relationship type
            
            # Analyze content types
            content_type = content.get('content_type', 'text')
            patterns['content_types'][content_type] += 1
            
            # Analyze temporal patterns
            if 'created_at' in content:
                try:
                    created_at = datetime.fromisoformat(content['created_at'].replace('Z', '+00:00'))
                    hour = created_at.hour
                    patterns['temporal_patterns'][f"hour_{hour}"] += 1
                except:
                    pass
        
        return patterns
    
    async def _generate_content_suggestions(self, patterns: Dict[str, Any], group_id: str) -> List[Dict[str, Any]]:
        """Generate content suggestions based on patterns"""
        suggestions = []
        
        # Suggest content based on common topics
        common_topics = sorted(patterns['common_topics'].items(), key=lambda x: x[1], reverse=True)[:5]
        for topic, count in common_topics:
            suggestions.append({
                'type': 'topic_based',
                'title': f"Explore more about {topic}",
                'description': f"Based on {count} existing references to {topic}",
                'confidence': min(0.9, 0.5 + (count * 0.1)),
                'action': f"Search for content related to {topic}",
                'metadata': {'topic': topic, 'reference_count': count}
            })
        
        # Suggest content based on content types
        content_types = patterns['content_types']
        if 'code' in content_types and content_types['code'] > 0:
            suggestions.append({
                'type': 'content_type',
                'title': "Add more code examples",
                'description': "You have code content - consider adding more examples or documentation",
                'confidence': 0.7,
                'action': "Add code examples or technical documentation",
                'metadata': {'content_type': 'code'}
            })
        
        return suggestions[:self.config['max_recommendations']]
    
    async def _generate_entity_suggestions(self, patterns: Dict[str, Any], group_id: str) -> List[Dict[str, Any]]:
        """Generate entity suggestions based on patterns"""
        suggestions = []
        
        # Suggest entities based on common entity types
        common_entities = sorted(patterns['common_entities'].items(), key=lambda x: x[1], reverse=True)[:5]
        for entity_type, count in common_entities:
            suggestions.append({
                'type': 'entity_type',
                'entity_type': entity_type,
                'description': f"Consider adding more {entity_type} entities (you have {count})",
                'confidence': min(0.8, 0.4 + (count * 0.1)),
                'action': f"Look for content containing {entity_type} entities",
                'metadata': {'entity_type': entity_type, 'count': count}
            })
        
        return suggestions
    
    async def _generate_relationship_suggestions(self, patterns: Dict[str, Any], group_id: str) -> List[Dict[str, Any]]:
        """Generate relationship suggestions based on patterns"""
        suggestions = []
        
        # Suggest relationships based on common relationship types
        common_relationships = sorted(patterns['common_relationships'].items(), key=lambda x: x[1], reverse=True)[:5]
        for rel_type, count in common_relationships:
            suggestions.append({
                'type': 'relationship_type',
                'relationship_type': rel_type,
                'description': f"Consider exploring more {rel_type} relationships (you have {count})",
                'confidence': min(0.8, 0.4 + (count * 0.1)),
                'action': f"Look for content that establishes {rel_type} relationships",
                'metadata': {'relationship_type': rel_type, 'count': count}
            })
        
        return suggestions
    
    def _calculate_confidence(self, content_suggestions: List[Dict[str, Any]], 
                            entity_suggestions: List[Dict[str, Any]], 
                            relationship_suggestions: List[Dict[str, Any]]) -> float:
        """Calculate overall confidence for the discovery result"""
        if not content_suggestions and not entity_suggestions and not relationship_suggestions:
            return 0.0
        
        total_suggestions = len(content_suggestions) + len(entity_suggestions) + len(relationship_suggestions)
        if total_suggestions == 0:
            return 0.0
        
        # Calculate weighted average confidence
        total_confidence = 0.0
        total_weight = 0.0
        
        for suggestion in content_suggestions:
            confidence = suggestion.get('confidence', 0.0)
            total_confidence += confidence * 1.0  # Content suggestions have weight 1.0
            total_weight += 1.0
        
        for suggestion in entity_suggestions:
            confidence = suggestion.get('confidence', 0.0)
            total_confidence += confidence * 0.8  # Entity suggestions have weight 0.8
            total_weight += 0.8
        
        for suggestion in relationship_suggestions:
            confidence = suggestion.get('confidence', 0.0)
            total_confidence += confidence * 0.6  # Relationship suggestions have weight 0.6
            total_weight += 0.6
        
        return total_confidence / total_weight if total_weight > 0 else 0.0


class EntityExpansionAgent:
    """Agent that suggests entity expansions based on existing entities"""
    
    def __init__(self, agent_id: str = "entity_expansion"):
        self.agent_id = agent_id
        self.agent_type = "entity_expansion"
        self.name = "Entity Expansion Agent"
        self.description = "Suggests related entities to expand the knowledge graph"
        self.enabled = True
        self.last_run = None
        self.run_count = 0
        self.success_count = 0
        self.error_count = 0
        self.config = {
            'min_confidence': 0.5,
            'max_suggestions': 15,
            'similarity_threshold': 0.6
        }
        self.metadata = {}
    
    async def discover(self, group_id: str, existing_entities: List[EntityNode]) -> DiscoveryResult:
        """Discover entity expansion suggestions"""
        try:
            self.run_count += 1
            self.last_run = datetime.now(timezone.utc)
            
            logger.info(f"Entity expansion agent running for group {group_id}")
            
            # Analyze existing entities
            entity_patterns = await self._analyze_entity_patterns(existing_entities)
            
            # Generate entity suggestions
            entity_suggestions = await self._generate_entity_expansion_suggestions(entity_patterns, group_id)
            
            # Generate relationship suggestions
            relationship_suggestions = await self._generate_relationship_expansion_suggestions(entity_patterns, group_id)
            
            # Calculate confidence
            confidence = self._calculate_confidence(entity_suggestions, relationship_suggestions)
            
            result = DiscoveryResult(
                agent_id=self.agent_id,
                discovery_type="entity_expansion",
                content_suggestions=[],
                entity_suggestions=entity_suggestions,
                relationship_suggestions=relationship_suggestions,
                confidence=confidence,
                metadata={
                    'group_id': group_id,
                    'existing_entities': len(existing_entities),
                    'patterns_analyzed': len(entity_patterns)
                }
            )
            
            self.success_count += 1
            logger.info(f"Entity expansion agent completed: {len(entity_suggestions)} suggestions")
            return result
            
        except Exception as e:
            self.error_count += 1
            logger.error(f"Entity expansion agent failed: {e}")
            return DiscoveryResult(
                agent_id=self.agent_id,
                discovery_type="entity_expansion",
                content_suggestions=[],
                entity_suggestions=[],
                relationship_suggestions=[],
                confidence=0.0,
                metadata={'error': str(e)}
            )
    
    async def _analyze_entity_patterns(self, entities: List[EntityNode]) -> Dict[str, Any]:
        """Analyze patterns in existing entities"""
        patterns = {
            'entity_types': defaultdict(int),
            'common_words': defaultdict(int),
            'entity_relationships': defaultdict(int),
            'confidence_levels': defaultdict(int)
        }
        
        for entity in entities:
            # Count entity types
            patterns['entity_types'][entity.entity_type] += 1
            
            # Analyze common words in entity names
            words = entity.name.lower().split()
            for word in words:
                if len(word) > 2:  # Skip short words
                    patterns['common_words'][word] += 1
            
            # Analyze entity relationships
            for rel_type, target in entity.relationships:
                patterns['entity_relationships'][rel_type] += 1
            
            # Analyze confidence levels
            confidence_level = 'high' if entity.confidence > 0.8 else 'medium' if entity.confidence > 0.5 else 'low'
            patterns['confidence_levels'][confidence_level] += 1
        
        return patterns
    
    async def _generate_entity_expansion_suggestions(self, patterns: Dict[str, Any], group_id: str) -> List[Dict[str, Any]]:
        """Generate entity expansion suggestions"""
        suggestions = []
        
        # Suggest entities based on common words
        common_words = sorted(patterns['common_words'].items(), key=lambda x: x[1], reverse=True)[:10]
        for word, count in common_words:
            if count > 1:  # Only suggest words that appear multiple times
                suggestions.append({
                    'type': 'word_based',
                    'entity_name': word.title(),
                    'entity_type': 'concept',
                    'description': f"Consider adding entities related to '{word}' (appears {count} times)",
                    'confidence': min(0.8, 0.3 + (count * 0.1)),
                    'action': f"Look for content containing '{word}' to extract related entities",
                    'metadata': {'word': word, 'count': count}
                })
        
        # Suggest entities based on entity types
        entity_types = patterns['entity_types']
        for entity_type, count in entity_types.items():
            if count < 5:  # Suggest more entities for underrepresented types
                suggestions.append({
                    'type': 'type_based',
                    'entity_name': f"More {entity_type} entities",
                    'entity_type': entity_type,
                    'description': f"Consider adding more {entity_type} entities (you have {count})",
                    'confidence': min(0.7, 0.4 + (count * 0.05)),
                    'action': f"Look for content that contains {entity_type} entities",
                    'metadata': {'entity_type': entity_type, 'count': count}
                })
        
        return suggestions[:self.config['max_suggestions']]
    
    async def _generate_relationship_expansion_suggestions(self, patterns: Dict[str, Any], group_id: str) -> List[Dict[str, Any]]:
        """Generate relationship expansion suggestions"""
        suggestions = []
        
        # Suggest relationships based on existing relationship types
        relationship_types = patterns['entity_relationships']
        for rel_type, count in relationship_types.items():
            suggestions.append({
                'type': 'relationship_expansion',
                'relationship_type': rel_type,
                'description': f"Consider exploring more {rel_type} relationships (you have {count})",
                'confidence': min(0.8, 0.4 + (count * 0.1)),
                'action': f"Look for content that establishes {rel_type} relationships between entities",
                'metadata': {'relationship_type': rel_type, 'count': count}
            })
        
        return suggestions
    
    def _calculate_confidence(self, entity_suggestions: List[Dict[str, Any]], 
                            relationship_suggestions: List[Dict[str, Any]]) -> float:
        """Calculate overall confidence for the discovery result"""
        if not entity_suggestions and not relationship_suggestions:
            return 0.0
        
        total_suggestions = len(entity_suggestions) + len(relationship_suggestions)
        if total_suggestions == 0:
            return 0.0
        
        # Calculate weighted average confidence
        total_confidence = 0.0
        total_weight = 0.0
        
        for suggestion in entity_suggestions:
            confidence = suggestion.get('confidence', 0.0)
            total_confidence += confidence * 1.0
            total_weight += 1.0
        
        for suggestion in relationship_suggestions:
            confidence = suggestion.get('confidence', 0.0)
            total_confidence += confidence * 0.8
            total_weight += 0.8
        
        return total_confidence / total_weight if total_weight > 0 else 0.0


class ProactiveDiscoveryManager:
    """Manages all proactive discovery agents"""
    
    def __init__(self):
        self.agents: Dict[str, DiscoveryAgent] = {}
        self.discovery_history: List[DiscoveryResult] = []
        self.intelligent_analyzer = get_intelligent_analyzer()
        self.knowledge_graph_updater = get_knowledge_graph_updater()
        self.discovery_stats = {
            'total_discoveries': 0,
            'successful_discoveries': 0,
            'failed_discoveries': 0,
            'start_time': datetime.now(timezone.utc)
        }
        
        # Initialize default agents
        self._initialize_default_agents()
    
    def _initialize_default_agents(self):
        """Initialize default discovery agents"""
        # Content recommendation agent
        content_agent = ContentRecommendationAgent()
        self.agents[content_agent.agent_id] = content_agent
        
        # Entity expansion agent
        entity_agent = EntityExpansionAgent()
        self.agents[entity_agent.agent_id] = entity_agent
    
    async def run_discovery(self, group_id: str, max_agents: int = 5) -> List[DiscoveryResult]:
        """Run discovery for a specific group"""
        results = []
        enabled_agents = [agent for agent in self.agents.values() if agent.enabled]
        
        # Limit the number of agents to run
        agents_to_run = enabled_agents[:max_agents]
        
        logger.info(f"Running discovery for group {group_id} with {len(agents_to_run)} agents")
        
        for agent in agents_to_run:
            try:
                # Get existing content and entities for the group
                existing_content = await self._get_existing_content(group_id)
                existing_entities = await self._get_existing_entities(group_id)
                
                # Run the agent
                if agent.agent_type == "content_recommendation":
                    result = await agent.discover(group_id, existing_content)
                elif agent.agent_type == "entity_expansion":
                    result = await agent.discover(group_id, existing_entities)
                else:
                    logger.warning(f"Unknown agent type: {agent.agent_type}")
                    continue
                
                results.append(result)
                self.discovery_history.append(result)
                self.discovery_stats['total_discoveries'] += 1
                
                if result.confidence > 0.5:
                    self.discovery_stats['successful_discoveries'] += 1
                else:
                    self.discovery_stats['failed_discoveries'] += 1
                
            except Exception as e:
                logger.error(f"Discovery agent {agent.agent_id} failed: {e}")
                self.discovery_stats['failed_discoveries'] += 1
        
        return results
    
    async def _get_existing_content(self, group_id: str) -> List[Dict[str, Any]]:
        """Get existing content for a group (placeholder implementation)"""
        # In a real implementation, this would query the actual content store
        return []
    
    async def _get_existing_entities(self, group_id: str) -> List[EntityNode]:
        """Get existing entities for a group"""
        # Get entities from the knowledge graph updater
        kg_stats = await self.knowledge_graph_updater.get_knowledge_graph_stats()
        entities = []
        
        # Convert knowledge graph entities to EntityNode objects
        for entity_key, entity_data in self.knowledge_graph_updater.entities.items():
            if entity_data.metadata.get('group_id') == group_id:
                entities.append(entity_data)
        
        return entities
    
    async def get_discovery_stats(self) -> Dict[str, Any]:
        """Get discovery statistics"""
        agent_stats = {}
        for agent_id, agent in self.agents.items():
            agent_stats[agent_id] = {
                'name': agent.name,
                'enabled': agent.enabled,
                'run_count': agent.run_count,
                'success_count': agent.success_count,
                'error_count': agent.error_count,
                'last_run': agent.last_run.isoformat() if agent.last_run else None,
                'success_rate': agent.success_count / max(agent.run_count, 1)
            }
        
        return {
            'total_agents': len(self.agents),
            'enabled_agents': len([a for a in self.agents.values() if a.enabled]),
            'agent_stats': agent_stats,
            'discovery_stats': self.discovery_stats,
            'recent_discoveries': len(self.discovery_history),
            'uptime': (datetime.now(timezone.utc) - self.discovery_stats['start_time']).total_seconds()
        }
    
    async def enable_agent(self, agent_id: str):
        """Enable a discovery agent"""
        if agent_id in self.agents:
            self.agents[agent_id].enabled = True
            logger.info(f"Enabled discovery agent: {agent_id}")
    
    async def disable_agent(self, agent_id: str):
        """Disable a discovery agent"""
        if agent_id in self.agents:
            self.agents[agent_id].enabled = False
            logger.info(f"Disabled discovery agent: {agent_id}")
    
    async def add_agent(self, agent: DiscoveryAgent):
        """Add a new discovery agent"""
        self.agents[agent.agent_id] = agent
        logger.info(f"Added discovery agent: {agent.agent_id}")
    
    async def remove_agent(self, agent_id: str):
        """Remove a discovery agent"""
        if agent_id in self.agents:
            del self.agents[agent_id]
            logger.info(f"Removed discovery agent: {agent_id}")


# Global proactive discovery manager instance
proactive_discovery_manager: Optional[ProactiveDiscoveryManager] = None


def get_proactive_discovery_manager() -> ProactiveDiscoveryManager:
    """Get the global proactive discovery manager instance"""
    global proactive_discovery_manager
    if proactive_discovery_manager is None:
        proactive_discovery_manager = ProactiveDiscoveryManager()
    return proactive_discovery_manager
