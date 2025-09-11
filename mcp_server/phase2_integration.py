#!/usr/bin/env python3
"""
Phase 2 Integration Module for Graphiti MCP Server
Integrates intelligent content preprocessing, knowledge graph updates, and proactive discovery
"""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
import json

from intelligent_content_analyzer import get_intelligent_analyzer, ContentAnalysis
from knowledge_graph_updater import get_knowledge_graph_updater, KnowledgeUpdate
from proactive_discovery import get_proactive_discovery_manager, DiscoveryResult
from background_integration import get_integration_manager

logger = logging.getLogger(__name__)


class Phase2IntegrationManager:
    """Manages Phase 2 features integration with background processing"""
    
    def __init__(self):
        self.intelligent_analyzer = get_intelligent_analyzer()
        self.knowledge_graph_updater = get_knowledge_graph_updater()
        self.proactive_discovery_manager = get_proactive_discovery_manager()
        self.background_integration = get_integration_manager()
        
        self.processing_stats = {
            'total_content_analyzed': 0,
            'total_entities_extracted': 0,
            'total_relationships_found': 0,
            'total_discoveries_made': 0,
            'total_knowledge_updates': 0,
            'start_time': datetime.now(timezone.utc)
        }
        
        self.enabled_features = {
            'content_analysis': True,
            'knowledge_graph_updates': True,
            'proactive_discovery': True,
            'intelligent_preprocessing': True
        }
    
    async def process_episode_with_phase2(self, episode_data: Dict[str, Any], group_id: str) -> Dict[str, Any]:
        """Process an episode with Phase 2 intelligent features"""
        try:
            logger.info(f"Processing episode with Phase 2 features for group {group_id}")
            
            # Extract content for analysis
            content = episode_data.get('content', '')
            content_type = episode_data.get('content_type', 'text')
            
            if not content:
                logger.warning("No content to analyze")
                return {'status': 'skipped', 'reason': 'no_content'}
            
            # Step 1: Intelligent content analysis
            analysis_result = await self._analyze_content_intelligently(content, content_type)
            
            # Step 2: Knowledge graph updates
            knowledge_updates = await self._update_knowledge_graph(analysis_result, group_id)
            
            # Step 3: Proactive discovery
            discovery_results = await self._run_proactive_discovery(group_id)
            
            # Step 4: Generate insights and recommendations
            insights = await self._generate_insights(analysis_result, knowledge_updates, discovery_results)
            
            # Update statistics
            self._update_processing_stats(analysis_result, knowledge_updates, discovery_results)
            
            result = {
                'status': 'success',
                'episode_id': episode_data.get('name', 'unknown'),
                'group_id': group_id,
                'content_analysis': analysis_result,
                'knowledge_updates': len(knowledge_updates),
                'discoveries': len(discovery_results),
                'insights': insights,
                'processing_timestamp': datetime.now(timezone.utc).isoformat()
            }
            
            logger.info(f"Phase 2 processing completed for episode {episode_data.get('name', 'unknown')}")
            return result
            
        except Exception as e:
            logger.error(f"Phase 2 processing failed: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'episode_id': episode_data.get('name', 'unknown'),
                'group_id': group_id
            }
    
    async def _analyze_content_intelligently(self, content: str, content_type: str) -> Dict[str, Any]:
        """Perform intelligent content analysis"""
        if not self.enabled_features['content_analysis']:
            return {'status': 'disabled'}
        
        try:
            # Perform comprehensive content analysis
            analysis = await self.intelligent_analyzer.analyze_content(content, content_type)
            
            # Get analysis summary
            summary = await self.intelligent_analyzer.get_analysis_summary(analysis)
            
            return {
                'status': 'success',
                'analysis': analysis,
                'summary': summary,
                'entities_count': len(analysis.entities),
                'relationships_count': len(analysis.relationships),
                'topics': analysis.topics,
                'sentiment': analysis.sentiment,
                'complexity_level': analysis.complexity_level,
                'readability_score': analysis.readability_score
            }
            
        except Exception as e:
            logger.error(f"Content analysis failed: {e}")
            return {'status': 'error', 'error': str(e)}
    
    async def _update_knowledge_graph(self, analysis_result: Dict[str, Any], group_id: str) -> List[KnowledgeUpdate]:
        """Update knowledge graph based on content analysis"""
        if not self.enabled_features['knowledge_graph_updates']:
            return []
        
        try:
            if analysis_result.get('status') != 'success':
                return []
            
            analysis = analysis_result['analysis']
            
            # Process content analysis and generate knowledge updates
            knowledge_updates = await self.knowledge_graph_updater.process_content_analysis(analysis, group_id)
            
            # Apply updates
            processed_updates = await self.knowledge_graph_updater.process_updates(max_updates=20)
            
            logger.info(f"Knowledge graph updated with {len(processed_updates)} updates")
            return processed_updates
            
        except Exception as e:
            logger.error(f"Knowledge graph update failed: {e}")
            return []
    
    async def _run_proactive_discovery(self, group_id: str) -> List[DiscoveryResult]:
        """Run proactive discovery for the group"""
        if not self.enabled_features['proactive_discovery']:
            return []
        
        try:
            # Run discovery agents
            discovery_results = await self.proactive_discovery_manager.run_discovery(group_id, max_agents=3)
            
            logger.info(f"Proactive discovery completed: {len(discovery_results)} results")
            return discovery_results
            
        except Exception as e:
            logger.error(f"Proactive discovery failed: {e}")
            return []
    
    async def _generate_insights(self, analysis_result: Dict[str, Any], 
                               knowledge_updates: List[KnowledgeUpdate], 
                               discovery_results: List[DiscoveryResult]) -> Dict[str, Any]:
        """Generate insights and recommendations"""
        insights = {
            'content_quality': 'unknown',
            'knowledge_growth': 'unknown',
            'recommendations': [],
            'alerts': [],
            'metrics': {}
        }
        
        try:
            # Analyze content quality
            if analysis_result.get('status') == 'success':
                readability = analysis_result.get('readability_score', 0)
                complexity = analysis_result.get('complexity_level', 'unknown')
                
                if readability > 70:
                    insights['content_quality'] = 'high'
                elif readability > 50:
                    insights['content_quality'] = 'medium'
                else:
                    insights['content_quality'] = 'low'
                    insights['alerts'].append("Content readability is low - consider simplifying")
                
                # Add complexity-based recommendations
                if complexity == 'expert':
                    insights['recommendations'].append("Content is expert-level - consider adding beginner explanations")
                elif complexity == 'beginner':
                    insights['recommendations'].append("Content is beginner-level - consider adding advanced details")
            
            # Analyze knowledge growth
            if knowledge_updates:
                entity_updates = len([u for u in knowledge_updates if u.update_type == 'add_entity'])
                relationship_updates = len([u for u in knowledge_updates if u.update_type == 'add_relationship'])
                
                if entity_updates > 5:
                    insights['knowledge_growth'] = 'high'
                    insights['recommendations'].append(f"Added {entity_updates} new entities - knowledge graph is growing well")
                elif entity_updates > 2:
                    insights['knowledge_growth'] = 'medium'
                else:
                    insights['knowledge_growth'] = 'low'
                    insights['recommendations'].append("Consider adding more content to expand knowledge graph")
                
                if relationship_updates > 3:
                    insights['recommendations'].append(f"Added {relationship_updates} new relationships - good connectivity")
            
            # Analyze discovery results
            if discovery_results:
                high_confidence_discoveries = [d for d in discovery_results if d.confidence > 0.7]
                if high_confidence_discoveries:
                    insights['recommendations'].extend([
                        f"Discovery agent suggests: {suggestion.get('description', 'N/A')}"
                        for discovery in high_confidence_discoveries
                        for suggestion in discovery.content_suggestions[:3]
                    ])
            
            # Generate metrics
            insights['metrics'] = {
                'entities_extracted': analysis_result.get('entities_count', 0),
                'relationships_found': analysis_result.get('relationships_count', 0),
                'knowledge_updates': len(knowledge_updates),
                'discoveries_made': len(discovery_results),
                'content_readability': analysis_result.get('readability_score', 0),
                'content_complexity': analysis_result.get('complexity_level', 'unknown')
            }
            
        except Exception as e:
            logger.error(f"Insight generation failed: {e}")
            insights['alerts'].append(f"Insight generation failed: {e}")
        
        return insights
    
    def _update_processing_stats(self, analysis_result: Dict[str, Any], 
                               knowledge_updates: List[KnowledgeUpdate], 
                               discovery_results: List[DiscoveryResult]):
        """Update processing statistics"""
        self.processing_stats['total_content_analyzed'] += 1
        
        if analysis_result.get('status') == 'success':
            self.processing_stats['total_entities_extracted'] += analysis_result.get('entities_count', 0)
            self.processing_stats['total_relationships_found'] += analysis_result.get('relationships_count', 0)
        
        self.processing_stats['total_knowledge_updates'] += len(knowledge_updates)
        self.processing_stats['total_discoveries_made'] += len(discovery_results)
    
    async def get_phase2_stats(self) -> Dict[str, Any]:
        """Get Phase 2 processing statistics"""
        # Get individual component stats
        discovery_stats = await self.proactive_discovery_manager.get_discovery_stats()
        knowledge_stats = await self.knowledge_graph_updater.get_knowledge_graph_stats()
        
        # Calculate uptime
        uptime = (datetime.now(timezone.utc) - self.processing_stats['start_time']).total_seconds()
        
        return {
            'phase2_stats': {
                **self.processing_stats,
                'uptime_seconds': uptime,
                'enabled_features': self.enabled_features
            },
            'discovery_stats': discovery_stats,
            'knowledge_graph_stats': knowledge_stats,
            'processing_rate': self.processing_stats['total_content_analyzed'] / max(uptime, 1),
            'efficiency_metrics': {
                'entities_per_content': self.processing_stats['total_entities_extracted'] / max(self.processing_stats['total_content_analyzed'], 1),
                'relationships_per_content': self.processing_stats['total_relationships_found'] / max(self.processing_stats['total_content_analyzed'], 1),
                'discoveries_per_content': self.processing_stats['total_discoveries_made'] / max(self.processing_stats['total_content_analyzed'], 1)
            }
        }
    
    async def enable_feature(self, feature_name: str):
        """Enable a Phase 2 feature"""
        if feature_name in self.enabled_features:
            self.enabled_features[feature_name] = True
            logger.info(f"Enabled Phase 2 feature: {feature_name}")
    
    async def disable_feature(self, feature_name: str):
        """Disable a Phase 2 feature"""
        if feature_name in self.enabled_features:
            self.enabled_features[feature_name] = False
            logger.info(f"Disabled Phase 2 feature: {feature_name}")
    
    async def get_feature_status(self) -> Dict[str, bool]:
        """Get status of all Phase 2 features"""
        return self.enabled_features.copy()
    
    async def run_batch_processing(self, episodes: List[Dict[str, Any]], group_id: str) -> List[Dict[str, Any]]:
        """Process multiple episodes in batch with Phase 2 features"""
        results = []
        
        logger.info(f"Starting batch processing for {len(episodes)} episodes in group {group_id}")
        
        # Process episodes in parallel (limited concurrency)
        semaphore = asyncio.Semaphore(3)  # Limit to 3 concurrent processing
        
        async def process_single_episode(episode_data: Dict[str, Any]) -> Dict[str, Any]:
            async with semaphore:
                return await self.process_episode_with_phase2(episode_data, group_id)
        
        # Create tasks for all episodes
        tasks = [process_single_episode(episode) for episode in episodes]
        
        # Wait for all tasks to complete
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle any exceptions
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append({
                    'status': 'error',
                    'error': str(result),
                    'episode_id': episodes[i].get('name', f'episode_{i}'),
                    'group_id': group_id
                })
            else:
                processed_results.append(result)
        
        logger.info(f"Batch processing completed: {len(processed_results)} episodes processed")
        return processed_results


# Global Phase 2 integration manager instance
phase2_integration_manager: Optional[Phase2IntegrationManager] = None


def get_phase2_integration_manager() -> Phase2IntegrationManager:
    """Get the global Phase 2 integration manager instance"""
    global phase2_integration_manager
    if phase2_integration_manager is None:
        phase2_integration_manager = Phase2IntegrationManager()
    return phase2_integration_manager


# Convenience functions for easy integration
async def process_episode_with_phase2(episode_data: Dict[str, Any], group_id: str) -> Dict[str, Any]:
    """Process an episode with Phase 2 features"""
    manager = get_phase2_integration_manager()
    return await manager.process_episode_with_phase2(episode_data, group_id)


async def get_phase2_stats() -> Dict[str, Any]:
    """Get Phase 2 processing statistics"""
    manager = get_phase2_integration_manager()
    return await manager.get_phase2_stats()


async def enable_phase2_feature(feature_name: str):
    """Enable a Phase 2 feature"""
    manager = get_phase2_integration_manager()
    await manager.enable_feature(feature_name)


async def disable_phase2_feature(feature_name: str):
    """Disable a Phase 2 feature"""
    manager = get_phase2_integration_manager()
    await manager.disable_feature(feature_name)
