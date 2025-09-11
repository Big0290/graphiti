#!/usr/bin/env python3
"""
Advanced Analytics Engine for Graphiti MCP Server
Phase 3: Comprehensive analytics, trends analysis, and insights generation
"""

import asyncio
import logging
from collections import defaultdict, Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional, Tuple, Union
import json
import statistics
import math

logger = logging.getLogger(__name__)


@dataclass
class AnalyticsMetric:
    """Represents a single analytics metric"""
    name: str
    value: float
    unit: str
    timestamp: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TrendAnalysis:
    """Represents trend analysis results"""
    metric_name: str
    trend_direction: str  # 'increasing', 'decreasing', 'stable'
    trend_strength: float  # 0.0 to 1.0
    change_percentage: float
    data_points: List[float]
    time_period: str
    confidence: float
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ContentInsight:
    """Represents an insight about content"""
    insight_type: str
    title: str
    description: str
    confidence: float
    impact: str  # 'high', 'medium', 'low'
    recommendations: List[str]
    metadata: Dict[str, Any] = field(default_factory=dict)


class ContentTrendAnalyzer:
    """Analyzes content trends and patterns"""
    
    def __init__(self):
        self.trend_data = defaultdict(list)
        self.trend_cache = {}
        self.cache_ttl = 300  # 5 minutes
    
    async def analyze_content_trends(self, content_data: List[Dict[str, Any]], 
                                   time_period: str = "24h") -> List[TrendAnalysis]:
        """Analyze content trends over time"""
        trends = []
        
        # Group content by time periods
        time_groups = self._group_content_by_time(content_data, time_period)
        
        # Analyze different metrics
        metrics_to_analyze = [
            'content_volume',
            'entity_density',
            'complexity_score',
            'sentiment_score',
            'topic_diversity'
        ]
        
        for metric in metrics_to_analyze:
            trend = await self._analyze_metric_trend(metric, time_groups, time_period)
            if trend:
                trends.append(trend)
        
        return trends
    
    def _group_content_by_time(self, content_data: List[Dict[str, Any]], 
                              time_period: str) -> Dict[str, List[Dict[str, Any]]]:
        """Group content by time periods"""
        groups = defaultdict(list)
        now = datetime.now(timezone.utc)
        
        for content in content_data:
            try:
                created_at = datetime.fromisoformat(content.get('created_at', '').replace('Z', '+00:00'))
                
                if time_period == "1h":
                    key = created_at.strftime("%Y-%m-%d %H:00")
                elif time_period == "24h":
                    key = created_at.strftime("%Y-%m-%d")
                elif time_period == "7d":
                    week_start = created_at - timedelta(days=created_at.weekday())
                    key = week_start.strftime("%Y-%m-%d")
                else:
                    key = created_at.strftime("%Y-%m")
                
                groups[key].append(content)
            except Exception as e:
                logger.warning(f"Error parsing content timestamp: {e}")
                continue
        
        return groups
    
    async def _analyze_metric_trend(self, metric_name: str, time_groups: Dict[str, List[Dict[str, Any]]], 
                                   time_period: str) -> Optional[TrendAnalysis]:
        """Analyze trend for a specific metric"""
        values = []
        timestamps = []
        
        for time_key in sorted(time_groups.keys()):
            content_list = time_groups[time_key]
            value = await self._calculate_metric_value(metric_name, content_list)
            if value is not None:
                values.append(value)
                timestamps.append(time_key)
        
        if len(values) < 2:
            return None
        
        # Calculate trend direction and strength
        trend_direction, trend_strength, change_percentage = self._calculate_trend(values)
        
        # Calculate confidence based on data points and consistency
        confidence = min(1.0, len(values) / 10.0)  # More data points = higher confidence
        
        return TrendAnalysis(
            metric_name=metric_name,
            trend_direction=trend_direction,
            trend_strength=trend_strength,
            change_percentage=change_percentage,
            data_points=values,
            time_period=time_period,
            confidence=confidence,
            metadata={
                'timestamps': timestamps,
                'data_points_count': len(values)
            }
        )
    
    async def _calculate_metric_value(self, metric_name: str, content_list: List[Dict[str, Any]]) -> Optional[float]:
        """Calculate metric value for a group of content"""
        if not content_list:
            return None
        
        if metric_name == "content_volume":
            return len(content_list)
        
        elif metric_name == "entity_density":
            total_entities = sum(len(content.get('entities', [])) for content in content_list)
            total_content = sum(len(content.get('content', '')) for content in content_list)
            return total_entities / max(total_content, 1) * 1000  # entities per 1000 characters
        
        elif metric_name == "complexity_score":
            complexity_scores = []
            for content in content_list:
                if 'complexity_level' in content:
                    level = content['complexity_level']
                    score = {'beginner': 1, 'intermediate': 2, 'advanced': 3, 'expert': 4}.get(level, 2)
                    complexity_scores.append(score)
            return statistics.mean(complexity_scores) if complexity_scores else None
        
        elif metric_name == "sentiment_score":
            sentiment_scores = []
            for content in content_list:
                if 'sentiment' in content:
                    sentiment = content['sentiment']
                    score = {'positive': 1, 'neutral': 0, 'negative': -1}.get(sentiment, 0)
                    sentiment_scores.append(score)
            return statistics.mean(sentiment_scores) if sentiment_scores else None
        
        elif metric_name == "topic_diversity":
            all_topics = []
            for content in content_list:
                topics = content.get('topics', [])
                all_topics.extend(topics)
            
            if not all_topics:
                return 0.0
            
            unique_topics = len(set(all_topics))
            total_topics = len(all_topics)
            return unique_topics / max(total_topics, 1)
        
        return None
    
    def _calculate_trend(self, values: List[float]) -> Tuple[str, float, float]:
        """Calculate trend direction, strength, and change percentage"""
        if len(values) < 2:
            return "stable", 0.0, 0.0
        
        # Simple linear regression
        n = len(values)
        x = list(range(n))
        
        # Calculate slope
        x_mean = statistics.mean(x)
        y_mean = statistics.mean(values)
        
        numerator = sum((x[i] - x_mean) * (values[i] - y_mean) for i in range(n))
        denominator = sum((x[i] - x_mean) ** 2 for i in range(n))
        
        if denominator == 0:
            return "stable", 0.0, 0.0
        
        slope = numerator / denominator
        
        # Calculate trend direction and strength
        if slope > 0.1:
            trend_direction = "increasing"
        elif slope < -0.1:
            trend_direction = "decreasing"
        else:
            trend_direction = "stable"
        
        trend_strength = min(abs(slope) * 10, 1.0)  # Normalize to 0-1
        
        # Calculate change percentage
        if values[0] != 0:
            change_percentage = ((values[-1] - values[0]) / values[0]) * 100
        else:
            change_percentage = 0.0
        
        return trend_direction, trend_strength, change_percentage


class EntityRelationshipAnalyzer:
    """Analyzes entity relationships and network patterns"""
    
    def __init__(self):
        self.relationship_data = defaultdict(list)
        self.entity_networks = {}
    
    async def analyze_entity_networks(self, entities: List[Dict[str, Any]], 
                                    relationships: List[Tuple[str, str, str]]) -> Dict[str, Any]:
        """Analyze entity relationship networks"""
        # Build network graph
        network = self._build_network_graph(entities, relationships)
        
        # Calculate network metrics
        metrics = {
            'total_entities': len(entities),
            'total_relationships': len(relationships),
            'network_density': self._calculate_network_density(network),
            'centrality_scores': self._calculate_centrality_scores(network),
            'community_structure': self._detect_communities(network),
            'influence_hubs': self._identify_influence_hubs(network),
            'relationship_patterns': self._analyze_relationship_patterns(relationships)
        }
        
        return metrics
    
    def _build_network_graph(self, entities: List[Dict[str, Any]], 
                           relationships: List[Tuple[str, str, str]]) -> Dict[str, List[str]]:
        """Build network graph from entities and relationships"""
        network = defaultdict(list)
        
        # Add all entities
        for entity in entities:
            entity_name = entity.get('name', '')
            if entity_name:
                network[entity_name] = []
        
        # Add relationships
        for entity1, relation, entity2 in relationships:
            if entity1 in network and entity2 in network:
                network[entity1].append(entity2)
                # For undirected graph, add reverse relationship
                network[entity2].append(entity1)
        
        return dict(network)
    
    def _calculate_network_density(self, network: Dict[str, List[str]]) -> float:
        """Calculate network density"""
        n = len(network)
        if n < 2:
            return 0.0
        
        total_possible_edges = n * (n - 1) / 2
        actual_edges = sum(len(connections) for connections in network.values()) / 2
        
        return actual_edges / total_possible_edges if total_possible_edges > 0 else 0.0
    
    def _calculate_centrality_scores(self, network: Dict[str, List[str]]) -> Dict[str, float]:
        """Calculate centrality scores for entities"""
        centrality_scores = {}
        
        for entity in network:
            # Degree centrality (number of connections)
            degree = len(network[entity])
            centrality_scores[entity] = degree
        
        # Normalize scores
        max_degree = max(centrality_scores.values()) if centrality_scores else 1
        for entity in centrality_scores:
            centrality_scores[entity] = centrality_scores[entity] / max_degree
        
        return centrality_scores
    
    def _detect_communities(self, network: Dict[str, List[str]]) -> Dict[str, int]:
        """Detect communities in the network (simplified algorithm)"""
        # Simple community detection based on connectivity
        visited = set()
        communities = {}
        community_id = 0
        
        def dfs(node, current_community):
            if node in visited:
                return
            visited.add(node)
            communities[node] = current_community
            
            for neighbor in network.get(node, []):
                dfs(neighbor, current_community)
        
        for node in network:
            if node not in visited:
                dfs(node, community_id)
                community_id += 1
        
        return communities
    
    def _identify_influence_hubs(self, network: Dict[str, List[str]]) -> List[str]:
        """Identify high-influence entities (hubs)"""
        centrality_scores = self._calculate_centrality_scores(network)
        
        # Sort by centrality and return top entities
        sorted_entities = sorted(centrality_scores.items(), key=lambda x: x[1], reverse=True)
        return [entity for entity, score in sorted_entities[:5] if score > 0.1]
    
    def _analyze_relationship_patterns(self, relationships: List[Tuple[str, str, str]]) -> Dict[str, Any]:
        """Analyze patterns in relationships"""
        relationship_types = Counter(rel[1] for rel in relationships)
        
        return {
            'most_common_relations': dict(relationship_types.most_common(5)),
            'total_relation_types': len(relationship_types),
            'relationship_diversity': len(relationship_types) / max(len(relationships), 1)
        }


class ContentQualityAnalyzer:
    """Analyzes content quality and provides recommendations"""
    
    def __init__(self):
        self.quality_metrics = {}
        self.quality_thresholds = {
            'readability_min': 30.0,
            'readability_good': 60.0,
            'entity_density_min': 0.1,
            'entity_density_good': 0.5,
            'complexity_balanced': 2.0
        }
    
    async def analyze_content_quality(self, content_data: List[Dict[str, Any]]) -> List[ContentInsight]:
        """Analyze content quality and generate insights"""
        insights = []
        
        # Analyze readability trends
        readability_insight = await self._analyze_readability(content_data)
        if readability_insight:
            insights.append(readability_insight)
        
        # Analyze entity coverage
        entity_insight = await self._analyze_entity_coverage(content_data)
        if entity_insight:
            insights.append(entity_insight)
        
        # Analyze content diversity
        diversity_insight = await self._analyze_content_diversity(content_data)
        if diversity_insight:
            insights.append(diversity_insight)
        
        # Analyze complexity balance
        complexity_insight = await self._analyze_complexity_balance(content_data)
        if complexity_insight:
            insights.append(complexity_insight)
        
        return insights
    
    async def _analyze_readability(self, content_data: List[Dict[str, Any]]) -> Optional[ContentInsight]:
        """Analyze readability trends"""
        readability_scores = []
        for content in content_data:
            if 'readability_score' in content:
                readability_scores.append(content['readability_score'])
        
        if not readability_scores:
            return None
        
        avg_readability = statistics.mean(readability_scores)
        low_readability_count = sum(1 for score in readability_scores if score < self.quality_thresholds['readability_min'])
        
        if avg_readability < self.quality_thresholds['readability_good']:
            impact = 'high' if low_readability_count > len(readability_scores) * 0.5 else 'medium'
            
            return ContentInsight(
                insight_type="readability",
                title="Content Readability Issues",
                description=f"Average readability score is {avg_readability:.1f}, with {low_readability_count} pieces below minimum threshold",
                confidence=0.8,
                impact=impact,
                recommendations=[
                    "Simplify sentence structure and vocabulary",
                    "Break down complex concepts into smaller parts",
                    "Add more examples and explanations",
                    "Use shorter paragraphs and bullet points"
                ],
                metadata={'avg_readability': avg_readability, 'low_readability_count': low_readability_count}
            )
        
        return None
    
    async def _analyze_entity_coverage(self, content_data: List[Dict[str, Any]]) -> Optional[ContentInsight]:
        """Analyze entity coverage and diversity"""
        entity_counts = []
        entity_types = Counter()
        
        for content in content_data:
            entities = content.get('entities', [])
            entity_counts.append(len(entities))
            
            for entity in entities:
                entity_type = entity.get('entity_type', 'unknown')
                entity_types[entity_type] += 1
        
        if not entity_counts:
            return None
        
        avg_entities = statistics.mean(entity_counts)
        low_entity_count = sum(1 for count in entity_counts if count < 3)
        
        if avg_entities < self.quality_thresholds['entity_density_good']:
            impact = 'medium' if low_entity_count > len(entity_counts) * 0.3 else 'low'
            
            return ContentInsight(
                insight_type="entity_coverage",
                title="Low Entity Coverage",
                description=f"Average entities per content: {avg_entities:.1f}, with {low_entity_count} pieces having fewer than 3 entities",
                confidence=0.7,
                impact=impact,
                recommendations=[
                    "Add more specific entities and proper nouns",
                    "Include technical terms and concepts",
                    "Mention people, places, and organizations",
                    "Use more descriptive language"
                ],
                metadata={'avg_entities': avg_entities, 'entity_types': dict(entity_types)}
            )
        
        return None
    
    async def _analyze_content_diversity(self, content_data: List[Dict[str, Any]]) -> Optional[ContentInsight]:
        """Analyze content diversity and topic coverage"""
        all_topics = []
        content_types = Counter()
        
        for content in content_data:
            topics = content.get('topics', [])
            all_topics.extend(topics)
            content_types[content.get('content_type', 'unknown')] += 1
        
        unique_topics = len(set(all_topics))
        total_topics = len(all_topics)
        topic_diversity = unique_topics / max(total_topics, 1)
        
        if topic_diversity < 0.3 and total_topics > 10:
            return ContentInsight(
                insight_type="content_diversity",
                title="Limited Content Diversity",
                description=f"Topic diversity is {topic_diversity:.2f} with {unique_topics} unique topics across {total_topics} total topics",
                confidence=0.6,
                impact='medium',
                recommendations=[
                    "Explore different subject areas and topics",
                    "Include content from various domains",
                    "Add diverse perspectives and viewpoints",
                    "Cover both technical and non-technical topics"
                ],
                metadata={'topic_diversity': topic_diversity, 'unique_topics': unique_topics}
            )
        
        return None
    
    async def _analyze_complexity_balance(self, content_data: List[Dict[str, Any]]) -> Optional[ContentInsight]:
        """Analyze complexity balance across content"""
        complexity_levels = Counter()
        
        for content in content_data:
            complexity = content.get('complexity_level', 'intermediate')
            complexity_levels[complexity] += 1
        
        if not complexity_levels:
            return None
        
        total_content = len(content_data)
        beginner_ratio = complexity_levels.get('beginner', 0) / total_content
        expert_ratio = complexity_levels.get('expert', 0) / total_content
        
        if expert_ratio > 0.7:
            return ContentInsight(
                insight_type="complexity_balance",
                title="Content Too Complex",
                description=f"{expert_ratio:.1%} of content is expert-level, which may limit accessibility",
                confidence=0.7,
                impact='medium',
                recommendations=[
                    "Add more beginner and intermediate content",
                    "Include introductory explanations",
                    "Provide step-by-step guides",
                    "Add prerequisites and learning paths"
                ],
                metadata={'complexity_distribution': dict(complexity_levels)}
            )
        elif beginner_ratio > 0.8:
            return ContentInsight(
                insight_type="complexity_balance",
                title="Content Too Basic",
                description=f"{beginner_ratio:.1%} of content is beginner-level, may lack depth for advanced users",
                confidence=0.6,
                impact='low',
                recommendations=[
                    "Add more advanced content and deep dives",
                    "Include technical details and implementations",
                    "Provide expert-level analysis",
                    "Add advanced use cases and examples"
                ],
                metadata={'complexity_distribution': dict(complexity_levels)}
            )
        
        return None


class AdvancedAnalyticsEngine:
    """Main analytics engine that coordinates all analysis components"""
    
    def __init__(self):
        self.trend_analyzer = ContentTrendAnalyzer()
        self.entity_analyzer = EntityRelationshipAnalyzer()
        self.quality_analyzer = ContentQualityAnalyzer()
        self.analytics_cache = {}
        self.metrics_history = defaultdict(list)
    
    async def generate_comprehensive_analytics(self, content_data: List[Dict[str, Any]], 
                                             entities: List[Dict[str, Any]] = None,
                                             relationships: List[Tuple[str, str, str]] = None) -> Dict[str, Any]:
        """Generate comprehensive analytics report"""
        logger.info(f"Generating comprehensive analytics for {len(content_data)} content pieces")
        
        # Content trends analysis
        trends = await self.trend_analyzer.analyze_content_trends(content_data)
        
        # Entity network analysis
        entity_metrics = {}
        if entities and relationships:
            entity_metrics = await self.entity_analyzer.analyze_entity_networks(entities, relationships)
        
        # Content quality analysis
        quality_insights = await self.quality_analyzer.analyze_content_quality(content_data)
        
        # Generate summary metrics
        summary_metrics = await self._generate_summary_metrics(content_data, trends, entity_metrics, quality_insights)
        
        # Generate recommendations
        recommendations = await self._generate_recommendations(trends, quality_insights, entity_metrics)
        
        analytics_report = {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'content_count': len(content_data),
            'trends': [self._trend_to_dict(trend) for trend in trends],
            'entity_metrics': entity_metrics,
            'quality_insights': [self._insight_to_dict(insight) for insight in quality_insights],
            'summary_metrics': summary_metrics,
            'recommendations': recommendations,
            'metadata': {
                'analysis_version': '1.0',
                'processing_time': datetime.now(timezone.utc).isoformat()
            }
        }
        
        # Cache the results
        cache_key = f"analytics_{len(content_data)}_{datetime.now().strftime('%Y%m%d%H')}"
        self.analytics_cache[cache_key] = analytics_report
        
        return analytics_report
    
    async def _generate_summary_metrics(self, content_data: List[Dict[str, Any]], 
                                      trends: List[TrendAnalysis],
                                      entity_metrics: Dict[str, Any],
                                      quality_insights: List[ContentInsight]) -> Dict[str, Any]:
        """Generate summary metrics"""
        # Content volume metrics
        total_content = len(content_data)
        total_entities = sum(len(content.get('entities', [])) for content in content_data)
        total_relationships = sum(len(content.get('relationships', [])) for content in content_data)
        
        # Quality metrics
        readability_scores = [content.get('readability_score', 0) for content in content_data if 'readability_score' in content]
        avg_readability = statistics.mean(readability_scores) if readability_scores else 0
        
        # Trend metrics
        increasing_trends = len([t for t in trends if t.trend_direction == 'increasing'])
        decreasing_trends = len([t for t in trends if t.trend_direction == 'decreasing'])
        
        # Quality insights
        high_impact_insights = len([i for i in quality_insights if i.impact == 'high'])
        medium_impact_insights = len([i for i in quality_insights if i.impact == 'medium'])
        
        return {
            'content_metrics': {
                'total_content': total_content,
                'total_entities': total_entities,
                'total_relationships': total_relationships,
                'avg_entities_per_content': total_entities / max(total_content, 1),
                'avg_relationships_per_content': total_relationships / max(total_content, 1)
            },
            'quality_metrics': {
                'avg_readability': avg_readability,
                'readability_distribution': self._calculate_distribution(readability_scores, [0, 30, 60, 80, 100])
            },
            'trend_metrics': {
                'total_trends': len(trends),
                'increasing_trends': increasing_trends,
                'decreasing_trends': decreasing_trends,
                'stable_trends': len(trends) - increasing_trends - decreasing_trends
            },
            'insight_metrics': {
                'total_insights': len(quality_insights),
                'high_impact_insights': high_impact_insights,
                'medium_impact_insights': medium_impact_insights,
                'low_impact_insights': len(quality_insights) - high_impact_insights - medium_impact_insights
            },
            'entity_metrics': entity_metrics.get('total_entities', 0),
            'network_metrics': {
                'network_density': entity_metrics.get('network_density', 0),
                'influence_hubs': len(entity_metrics.get('influence_hubs', [])),
                'communities': len(set(entity_metrics.get('community_structure', {}).values()))
            }
        }
    
    async def _generate_recommendations(self, trends: List[TrendAnalysis], 
                                      quality_insights: List[ContentInsight],
                                      entity_metrics: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Trend-based recommendations
        for trend in trends:
            if trend.trend_direction == 'decreasing' and trend.trend_strength > 0.5:
                recommendations.append(f"Address declining {trend.metric_name} trend (down {trend.change_percentage:.1f}%)")
            elif trend.trend_direction == 'increasing' and trend.trend_strength > 0.7:
                recommendations.append(f"Leverage growing {trend.metric_name} trend (up {trend.change_percentage:.1f}%)")
        
        # Quality-based recommendations
        for insight in quality_insights:
            if insight.impact in ['high', 'medium']:
                recommendations.extend(insight.recommendations[:2])  # Top 2 recommendations
        
        # Entity network recommendations
        if entity_metrics.get('network_density', 0) < 0.1:
            recommendations.append("Increase entity relationships to improve knowledge graph connectivity")
        
        if len(entity_metrics.get('influence_hubs', [])) < 3:
            recommendations.append("Develop more high-influence entities to strengthen the knowledge network")
        
        return list(set(recommendations))  # Remove duplicates
    
    def _calculate_distribution(self, values: List[float], bins: List[float]) -> Dict[str, int]:
        """Calculate distribution of values across bins"""
        distribution = {}
        for i in range(len(bins) - 1):
            bin_name = f"{bins[i]}-{bins[i+1]}"
            count = sum(1 for v in values if bins[i] <= v < bins[i+1])
            distribution[bin_name] = count
        return distribution
    
    def _trend_to_dict(self, trend: TrendAnalysis) -> Dict[str, Any]:
        """Convert TrendAnalysis to dictionary"""
        return {
            'metric_name': trend.metric_name,
            'trend_direction': trend.trend_direction,
            'trend_strength': trend.trend_strength,
            'change_percentage': trend.change_percentage,
            'confidence': trend.confidence,
            'time_period': trend.time_period,
            'metadata': trend.metadata
        }
    
    def _insight_to_dict(self, insight: ContentInsight) -> Dict[str, Any]:
        """Convert ContentInsight to dictionary"""
        return {
            'insight_type': insight.insight_type,
            'title': insight.title,
            'description': insight.description,
            'confidence': insight.confidence,
            'impact': insight.impact,
            'recommendations': insight.recommendations,
            'metadata': insight.metadata
        }
    
    async def get_analytics_summary(self) -> Dict[str, Any]:
        """Get analytics engine summary"""
        return {
            'cache_size': len(self.analytics_cache),
            'metrics_tracked': len(self.metrics_history),
            'analyzers': {
                'trend_analyzer': 'active',
                'entity_analyzer': 'active',
                'quality_analyzer': 'active'
            },
            'last_analysis': max(self.analytics_cache.keys()) if self.analytics_cache else None
        }


# Global analytics engine instance
analytics_engine: Optional[AdvancedAnalyticsEngine] = None


def get_analytics_engine() -> AdvancedAnalyticsEngine:
    """Get the global analytics engine instance"""
    global analytics_engine
    if analytics_engine is None:
        analytics_engine = AdvancedAnalyticsEngine()
    return analytics_engine
