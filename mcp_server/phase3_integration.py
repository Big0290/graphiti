#!/usr/bin/env python3
"""
Phase 3 Integration Module for Graphiti MCP Server
Integrates advanced analytics, real-time monitoring, and data visualization
"""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import json

from advanced_analytics import get_analytics_engine, AdvancedAnalyticsEngine
from real_time_monitor import get_real_time_monitor, RealTimeMonitor
from data_visualization import get_data_visualization_manager, DataVisualizationManager
from phase2_integration import get_phase2_integration_manager

logger = logging.getLogger(__name__)


class Phase3IntegrationManager:
    """Manages Phase 3 features integration with existing system"""
    
    def __init__(self):
        self.analytics_engine = get_analytics_engine()
        self.real_time_monitor = get_real_time_monitor()
        self.data_visualization = get_data_visualization_manager()
        self.phase2_integration = get_phase2_integration_manager()
        
        self.integration_stats = {
            'total_analytics_generated': 0,
            'total_reports_created': 0,
            'total_alerts_triggered': 0,
            'total_charts_generated': 0,
            'start_time': datetime.now(timezone.utc)
        }
        
        self.enabled_features = {
            'advanced_analytics': True,
            'real_time_monitoring': True,
            'data_visualization': True,
            'alerting_system': True,
            'reporting_system': True
        }
    
    async def initialize_phase3(self):
        """Initialize Phase 3 features"""
        try:
            # Start real-time monitoring
            await self.real_time_monitor.start_monitoring()
            
            # Setup custom metrics for our system
            await self._setup_custom_metrics()
            
            # Setup custom alerts
            await self._setup_custom_alerts()
            
            logger.info("Phase 3 features initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Phase 3 features: {e}")
            raise
    
    async def shutdown_phase3(self):
        """Shutdown Phase 3 features"""
        try:
            # Stop real-time monitoring
            await self.real_time_monitor.stop_monitoring()
            
            logger.info("Phase 3 features shutdown successfully")
            
        except Exception as e:
            logger.error(f"Error during Phase 3 shutdown: {e}")
    
    async def _setup_custom_metrics(self):
        """Setup custom metrics for our system"""
        # Content processing metrics
        await self.real_time_monitor.add_custom_metric(
            'episodes_processed',
            self._get_episodes_processed_count
        )
        
        await self.real_time_monitor.add_custom_metric(
            'entities_extracted',
            self._get_entities_extracted_count
        )
        
        await self.real_time_monitor.add_custom_metric(
            'knowledge_updates',
            self._get_knowledge_updates_count
        )
        
        await self.real_time_monitor.add_custom_metric(
            'discoveries_made',
            self._get_discoveries_made_count
        )
        
        # Quality metrics
        await self.real_time_monitor.add_custom_metric(
            'avg_content_quality',
            self._get_average_content_quality
        )
        
        await self.real_time_monitor.add_custom_metric(
            'knowledge_graph_density',
            self._get_knowledge_graph_density
        )
    
    async def _setup_custom_alerts(self):
        """Setup custom alerts for our system"""
        # Processing alerts
        await self.real_time_monitor.add_custom_alert(
            'low_processing_rate',
            'episodes_processed',
            'lt',
            5.0,
            'warning',
            'Episode processing rate is below threshold'
        )
        
        await self.real_time_monitor.add_custom_alert(
            'high_error_rate',
            'error_rate',
            'gt',
            10.0,
            'critical',
            'High error rate detected in system'
        )
        
        # Quality alerts
        await self.real_time_monitor.add_custom_alert(
            'low_content_quality',
            'avg_content_quality',
            'lt',
            0.6,
            'warning',
            'Average content quality is below threshold'
        )
        
        # Knowledge graph alerts
        await self.real_time_monitor.add_custom_alert(
            'low_knowledge_density',
            'knowledge_graph_density',
            'lt',
            0.1,
            'info',
            'Knowledge graph density is low'
        )
    
    async def _get_episodes_processed_count(self) -> float:
        """Get episodes processed count"""
        try:
            phase2_stats = await self.phase2_integration.get_phase2_stats()
            return float(phase2_stats['phase2_stats']['total_content_analyzed'])
        except:
            return 0.0
    
    async def _get_entities_extracted_count(self) -> float:
        """Get entities extracted count"""
        try:
            # Use local tracking instead of calling phase2_stats to avoid circular dependency
            return float(self.integration_stats.get('total_entities_extracted', 0))
        except:
            return 0.0
    
    async def _get_knowledge_updates_count(self) -> float:
        """Get knowledge updates count"""
        try:
            # Use local tracking instead of calling phase2_stats to avoid circular dependency
            return float(self.integration_stats.get('total_knowledge_updates', 0))
        except:
            return 0.0
    
    async def _get_discoveries_made_count(self) -> float:
        """Get discoveries made count"""
        try:
            # Use local tracking instead of calling phase2_stats to avoid circular dependency
            return float(self.integration_stats.get('total_discoveries_made', 0))
        except:
            return 0.0
    
    async def _get_average_content_quality(self) -> float:
        """Get average content quality score"""
        try:
            # This would calculate based on actual content quality metrics
            return 0.75  # Placeholder
        except:
            return 0.0
    
    async def _get_knowledge_graph_density(self) -> float:
        """Get knowledge graph density"""
        try:
            # This would calculate based on actual knowledge graph metrics
            return 0.15  # Placeholder
        except:
            return 0.0
    
    async def generate_comprehensive_analytics(self, content_data: List[Dict[str, Any]], 
                                             entities: List[Dict[str, Any]] = None,
                                             relationships: List[tuple] = None) -> Dict[str, Any]:
        """Generate comprehensive analytics using Phase 3 features"""
        try:
            logger.info(f"Generating comprehensive analytics for {len(content_data)} content pieces")
            
            # Generate analytics using the analytics engine
            analytics_data = await self.analytics_engine.generate_comprehensive_analytics(
                content_data, entities, relationships
            )
            
            # Get real-time monitoring data
            monitoring_data = self.real_time_monitor.get_dashboard_data()
            
            # Generate system report
            report = await self.data_visualization.generate_system_report(
                analytics_data, monitoring_data
            )
            
            # Update statistics
            self.integration_stats['total_analytics_generated'] += 1
            self.integration_stats['total_reports_created'] += 1
            self.integration_stats['total_charts_generated'] += len(report.sections) * 2  # Estimate
            
            result = {
                'status': 'success',
                'analytics_data': analytics_data,
                'monitoring_data': monitoring_data,
                'report': {
                    'report_id': report.report_id,
                    'title': report.title,
                    'sections_count': len(report.sections),
                    'charts_count': sum(len(section.charts) for section in report.sections),
                    'generated_at': report.generated_at.isoformat()
                },
                'insights': analytics_data.get('recommendations', []),
                'alerts': monitoring_data.get('alerts', {}),
                'system_health': monitoring_data.get('system_health', {}),
                'processing_timestamp': datetime.now(timezone.utc).isoformat()
            }
            
            logger.info(f"Comprehensive analytics generated successfully: {report.report_id}")
            return result
            
        except Exception as e:
            logger.error(f"Failed to generate comprehensive analytics: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'processing_timestamp': datetime.now(timezone.utc).isoformat()
            }
    
    async def get_real_time_dashboard(self) -> Dict[str, Any]:
        """Get real-time dashboard data"""
        try:
            # Get monitoring data
            monitoring_data = self.real_time_monitor.get_dashboard_data()
            
            # Get analytics summary
            analytics_summary = await self.analytics_engine.get_analytics_summary()
            
            # Get visualization summary
            visualization_summary = await self.data_visualization.get_visualization_summary()
            
            # Get Phase 2 stats (avoid circular dependency by using local data)
            phase2_stats = {
                'phase2_stats': {
                    'total_content_analyzed': self.integration_stats.get('total_content_analyzed', 0),
                    'total_entities_extracted': self.integration_stats.get('total_entities_extracted', 0),
                    'total_relationships_found': self.integration_stats.get('total_relationships_found', 0),
                    'total_discoveries_made': self.integration_stats.get('total_discoveries_made', 0),
                    'total_knowledge_updates': self.integration_stats.get('total_knowledge_updates', 0),
                    'uptime_seconds': (datetime.now(timezone.utc) - self.integration_stats['start_time']).total_seconds(),
                    'enabled_features': {'content_analysis': True, 'knowledge_graph_updates': True, 'proactive_discovery': True, 'intelligent_preprocessing': True}
                }
            }
            
            dashboard_data = {
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'monitoring': monitoring_data,
                'analytics': analytics_summary,
                'visualization': visualization_summary,
                'phase2_integration': phase2_stats,
                'phase3_stats': self.integration_stats,
                'enabled_features': self.enabled_features
            }
            
            return dashboard_data
            
        except Exception as e:
            logger.error(f"Failed to get real-time dashboard: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'timestamp': datetime.now(timezone.utc).isoformat()
            }
    
    async def generate_content_report(self, content_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate content-specific report"""
        try:
            # Generate content report
            report = await self.data_visualization.generate_content_report(content_data)
            
            # Update statistics
            self.integration_stats['total_reports_created'] += 1
            
            result = {
                'status': 'success',
                'report_id': report.report_id,
                'title': report.title,
                'sections_count': len(report.sections),
                'charts_count': sum(len(section.charts) for section in report.sections),
                'generated_at': report.generated_at.isoformat(),
                'export_formats': ['json', 'csv']
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to generate content report: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    async def export_report(self, report_id: str, format: str = 'json') -> Dict[str, Any]:
        """Export report in specified format"""
        try:
            export_data = self.data_visualization.export_report(report_id, format)
            
            if export_data is None:
                return {
                    'status': 'error',
                    'error': f'Report {report_id} not found'
                }
            
            return {
                'status': 'success',
                'report_id': report_id,
                'format': format,
                'data': export_data,
                'exported_at': datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to export report: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    async def get_metric_history(self, metric_name: str, time_range: str = '1h') -> Dict[str, Any]:
        """Get metric history for visualization"""
        try:
            # Convert time range to timedelta
            time_ranges = {
                '1h': 3600,
                '24h': 86400,
                '7d': 604800,
                '30d': 2592000
            }
            
            seconds = time_ranges.get(time_range, 3600)
            from datetime import timedelta
            time_delta = timedelta(seconds=seconds)
            
            # Get metric history
            history_data = self.real_time_monitor.get_metric_history(metric_name, time_delta)
            
            return {
                'status': 'success',
                'metric_name': metric_name,
                'time_range': time_range,
                'data_points': len(history_data),
                'data': history_data
            }
            
        except Exception as e:
            logger.error(f"Failed to get metric history: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    async def get_phase3_stats(self) -> Dict[str, Any]:
        """Get Phase 3 integration statistics"""
        try:
            # Get individual component stats
            analytics_summary = await self.analytics_engine.get_analytics_summary()
            monitoring_data = self.real_time_monitor.get_dashboard_data()
            visualization_summary = await self.data_visualization.get_visualization_summary()
            
            # Calculate uptime
            uptime = (datetime.now(timezone.utc) - self.integration_stats['start_time']).total_seconds()
            
            return {
                'phase3_stats': {
                    **self.integration_stats,
                    'uptime_seconds': uptime,
                    'enabled_features': self.enabled_features
                },
                'analytics_stats': analytics_summary,
                'monitoring_stats': monitoring_data.get('system_health', {}),
                'visualization_stats': visualization_summary,
                'performance_metrics': {
                    'analytics_per_hour': self.integration_stats['total_analytics_generated'] / max(uptime / 3600, 1),
                    'reports_per_hour': self.integration_stats['total_reports_created'] / max(uptime / 3600, 1),
                    'charts_per_report': self.integration_stats['total_charts_generated'] / max(self.integration_stats['total_reports_created'], 1)
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to get Phase 3 stats: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    async def enable_feature(self, feature_name: str):
        """Enable a Phase 3 feature"""
        if feature_name in self.enabled_features:
            self.enabled_features[feature_name] = True
            logger.info(f"Enabled Phase 3 feature: {feature_name}")
    
    async def disable_feature(self, feature_name: str):
        """Disable a Phase 3 feature"""
        if feature_name in self.enabled_features:
            self.enabled_features[feature_name] = False
            logger.info(f"Disabled Phase 3 feature: {feature_name}")
    
    async def get_feature_status(self) -> Dict[str, bool]:
        """Get status of all Phase 3 features"""
        return self.enabled_features.copy()


# Global Phase 3 integration manager instance
phase3_integration_manager: Optional[Phase3IntegrationManager] = None


def get_phase3_integration_manager() -> Phase3IntegrationManager:
    """Get the global Phase 3 integration manager instance"""
    global phase3_integration_manager
    if phase3_integration_manager is None:
        phase3_integration_manager = Phase3IntegrationManager()
    return phase3_integration_manager


# Convenience functions for easy integration
async def initialize_phase3():
    """Initialize Phase 3 features"""
    manager = get_phase3_integration_manager()
    await manager.initialize_phase3()


async def shutdown_phase3():
    """Shutdown Phase 3 features"""
    manager = get_phase3_integration_manager()
    await manager.shutdown_phase3()


async def generate_comprehensive_analytics(content_data: List[Dict[str, Any]], 
                                         entities: List[Dict[str, Any]] = None,
                                         relationships: List[tuple] = None) -> Dict[str, Any]:
    """Generate comprehensive analytics using Phase 3 features"""
    manager = get_phase3_integration_manager()
    return await manager.generate_comprehensive_analytics(content_data, entities, relationships)


async def get_real_time_dashboard() -> Dict[str, Any]:
    """Get real-time dashboard data"""
    manager = get_phase3_integration_manager()
    return await manager.get_real_time_dashboard()


async def get_phase3_stats() -> Dict[str, Any]:
    """Get Phase 3 processing statistics"""
    manager = get_phase3_integration_manager()
    return await manager.get_phase3_stats()
