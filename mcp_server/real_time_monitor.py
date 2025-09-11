#!/usr/bin/env python3
"""
Real-time Monitoring Dashboard for Graphiti MCP Server
Phase 3: Real-time metrics, monitoring, and alerting system
"""

import asyncio
import logging
from collections import defaultdict, deque
from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional, Callable
import json
import threading
import time

logger = logging.getLogger(__name__)


@dataclass
class MetricDataPoint:
    """Represents a single metric data point"""
    metric_name: str
    value: float
    timestamp: datetime
    tags: Dict[str, str] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Alert:
    """Represents an alert condition"""
    alert_id: str
    metric_name: str
    condition: str  # 'gt', 'lt', 'eq', 'gte', 'lte'
    threshold: float
    severity: str  # 'critical', 'warning', 'info'
    message: str
    triggered_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SystemHealth:
    """Represents overall system health"""
    status: str  # 'healthy', 'degraded', 'critical'
    score: float  # 0.0 to 1.0
    components: Dict[str, str]  # component -> status
    alerts: List[Alert]
    last_updated: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


class MetricCollector:
    """Collects and stores system metrics"""
    
    def __init__(self, max_data_points: int = 1000):
        self.metrics = defaultdict(lambda: deque(maxlen=max_data_points))
        self.collectors = {}
        self.collection_interval = 5.0  # seconds
        self.is_collecting = False
        self.collection_task = None
    
    async def start_collection(self):
        """Start metric collection"""
        if self.is_collecting:
            return
        
        self.is_collecting = True
        self.collection_task = asyncio.create_task(self._collection_loop())
        logger.info("Metric collection started")
    
    async def stop_collection(self):
        """Stop metric collection"""
        self.is_collecting = False
        if self.collection_task:
            self.collection_task.cancel()
            try:
                await self.collection_task
            except asyncio.CancelledError:
                pass
        logger.info("Metric collection stopped")
    
    async def _collection_loop(self):
        """Main collection loop"""
        while self.is_collecting:
            try:
                await self._collect_metrics()
                await asyncio.sleep(self.collection_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in metric collection: {e}")
                await asyncio.sleep(self.collection_interval)
    
    async def _collect_metrics(self):
        """Collect all registered metrics"""
        for metric_name, collector_func in self.collectors.items():
            try:
                value = await collector_func()
                if value is not None:
                    data_point = MetricDataPoint(
                        metric_name=metric_name,
                        value=value,
                        timestamp=datetime.now(timezone.utc)
                    )
                    self.metrics[metric_name].append(data_point)
            except Exception as e:
                logger.error(f"Error collecting metric {metric_name}: {e}")
    
    def register_metric(self, metric_name: str, collector_func: Callable):
        """Register a metric collector function"""
        self.collectors[metric_name] = collector_func
        logger.info(f"Registered metric collector: {metric_name}")
    
    def get_metric_data(self, metric_name: str, time_range: Optional[timedelta] = None) -> List[MetricDataPoint]:
        """Get metric data for a specific metric"""
        if metric_name not in self.metrics:
            return []
        
        data_points = list(self.metrics[metric_name])
        
        if time_range:
            cutoff_time = datetime.now(timezone.utc) - time_range
            data_points = [dp for dp in data_points if dp.timestamp >= cutoff_time]
        
        return data_points
    
    def get_latest_metric(self, metric_name: str) -> Optional[MetricDataPoint]:
        """Get the latest value for a metric"""
        if metric_name not in self.metrics or not self.metrics[metric_name]:
            return None
        
        return self.metrics[metric_name][-1]
    
    def get_metric_summary(self, metric_name: str, time_range: Optional[timedelta] = None) -> Dict[str, Any]:
        """Get summary statistics for a metric"""
        data_points = self.get_metric_data(metric_name, time_range)
        
        if not data_points:
            return {'count': 0, 'avg': 0, 'min': 0, 'max': 0, 'latest': 0}
        
        values = [dp.value for dp in data_points]
        
        return {
            'count': len(values),
            'avg': sum(values) / len(values),
            'min': min(values),
            'max': max(values),
            'latest': values[-1],
            'trend': self._calculate_trend(values)
        }
    
    def _calculate_trend(self, values: List[float]) -> str:
        """Calculate trend direction for values"""
        if len(values) < 2:
            return 'stable'
        
        recent_avg = sum(values[-3:]) / min(3, len(values))
        older_avg = sum(values[:-3]) / max(1, len(values) - 3)
        
        if recent_avg > older_avg * 1.1:
            return 'increasing'
        elif recent_avg < older_avg * 0.9:
            return 'decreasing'
        else:
            return 'stable'


class AlertManager:
    """Manages alerts and notifications"""
    
    def __init__(self):
        self.alerts = {}
        self.alert_rules = {}
        self.notification_handlers = []
        self.alert_history = []
    
    def add_alert_rule(self, rule_id: str, metric_name: str, condition: str, 
                      threshold: float, severity: str, message: str):
        """Add an alert rule"""
        self.alert_rules[rule_id] = {
            'metric_name': metric_name,
            'condition': condition,
            'threshold': threshold,
            'severity': severity,
            'message': message
        }
        logger.info(f"Added alert rule: {rule_id}")
    
    async def check_alerts(self, metric_collector: MetricCollector):
        """Check all alert rules against current metrics"""
        for rule_id, rule in self.alert_rules.items():
            latest_metric = metric_collector.get_latest_metric(rule['metric_name'])
            
            if not latest_metric:
                continue
            
            # Check if condition is met
            condition_met = self._evaluate_condition(
                latest_metric.value, 
                rule['condition'], 
                rule['threshold']
            )
            
            if condition_met:
                await self._trigger_alert(rule_id, rule, latest_metric)
            else:
                await self._resolve_alert(rule_id)
    
    def _evaluate_condition(self, value: float, condition: str, threshold: float) -> bool:
        """Evaluate alert condition"""
        if condition == 'gt':
            return value > threshold
        elif condition == 'lt':
            return value < threshold
        elif condition == 'eq':
            return value == threshold
        elif condition == 'gte':
            return value >= threshold
        elif condition == 'lte':
            return value <= threshold
        else:
            return False
    
    async def _trigger_alert(self, rule_id: str, rule: Dict[str, Any], metric: MetricDataPoint):
        """Trigger an alert"""
        if rule_id in self.alerts and self.alerts[rule_id].triggered_at:
            return  # Alert already active
        
        alert = Alert(
            alert_id=rule_id,
            metric_name=rule['metric_name'],
            condition=rule['condition'],
            threshold=rule['threshold'],
            severity=rule['severity'],
            message=rule['message'],
            triggered_at=datetime.now(timezone.utc),
            metadata={'current_value': metric.value}
        )
        
        self.alerts[rule_id] = alert
        self.alert_history.append(alert)
        
        # Send notifications
        await self._send_notifications(alert)
        
        logger.warning(f"Alert triggered: {rule_id} - {rule['message']}")
    
    async def _resolve_alert(self, rule_id: str):
        """Resolve an alert"""
        if rule_id in self.alerts and self.alerts[rule_id].triggered_at and not self.alerts[rule_id].resolved_at:
            self.alerts[rule_id].resolved_at = datetime.now(timezone.utc)
            logger.info(f"Alert resolved: {rule_id}")
    
    async def _send_notifications(self, alert: Alert):
        """Send alert notifications"""
        for handler in self.notification_handlers:
            try:
                await handler(alert)
            except Exception as e:
                logger.error(f"Error sending notification: {e}")
    
    def add_notification_handler(self, handler: Callable):
        """Add a notification handler"""
        self.notification_handlers.append(handler)
    
    def get_active_alerts(self) -> List[Alert]:
        """Get all active alerts"""
        return [alert for alert in self.alerts.values() 
                if alert.triggered_at and not alert.resolved_at]
    
    def get_alert_summary(self) -> Dict[str, Any]:
        """Get alert summary"""
        active_alerts = self.get_active_alerts()
        
        severity_counts = defaultdict(int)
        for alert in active_alerts:
            severity_counts[alert.severity] += 1
        
        return {
            'total_active': len(active_alerts),
            'by_severity': dict(severity_counts),
            'critical_alerts': len([a for a in active_alerts if a.severity == 'critical']),
            'warning_alerts': len([a for a in active_alerts if a.severity == 'warning'])
        }


class SystemHealthMonitor:
    """Monitors overall system health"""
    
    def __init__(self, metric_collector: MetricCollector, alert_manager: AlertManager):
        self.metric_collector = metric_collector
        self.alert_manager = alert_manager
        self.health_checks = {}
        self.health_weights = {
            'cpu_usage': 0.2,
            'memory_usage': 0.2,
            'processing_rate': 0.3,
            'error_rate': 0.3
        }
    
    async def calculate_system_health(self) -> SystemHealth:
        """Calculate overall system health"""
        component_statuses = {}
        health_scores = []
        
        # Check individual components
        for component, check_func in self.health_checks.items():
            try:
                status = await check_func()
                component_statuses[component] = status
                health_scores.append(1.0 if status == 'healthy' else 0.5 if status == 'degraded' else 0.0)
            except Exception as e:
                component_statuses[component] = 'critical'
                health_scores.append(0.0)
                logger.error(f"Health check failed for {component}: {e}")
        
        # Calculate weighted health score
        weighted_score = 0.0
        total_weight = 0.0
        
        for metric_name, weight in self.health_weights.items():
            metric_summary = self.metric_collector.get_metric_summary(metric_name)
            if metric_summary['count'] > 0:
                # Normalize metric to 0-1 scale
                normalized_score = self._normalize_metric_score(metric_name, metric_summary['latest'])
                weighted_score += normalized_score * weight
                total_weight += weight
        
        if total_weight > 0:
            weighted_score = weighted_score / total_weight
        
        # Combine component and metric scores
        component_score = sum(health_scores) / len(health_scores) if health_scores else 0.0
        final_score = (weighted_score + component_score) / 2
        
        # Determine overall status
        if final_score >= 0.8:
            status = 'healthy'
        elif final_score >= 0.5:
            status = 'degraded'
        else:
            status = 'critical'
        
        # Get active alerts
        active_alerts = self.alert_manager.get_active_alerts()
        
        return SystemHealth(
            status=status,
            score=final_score,
            components=component_statuses,
            alerts=active_alerts,
            last_updated=datetime.now(timezone.utc),
            metadata={'weighted_score': weighted_score, 'component_score': component_score}
        )
    
    def _normalize_metric_score(self, metric_name: str, value: float) -> float:
        """Normalize metric value to 0-1 scale"""
        if metric_name in ['cpu_usage', 'memory_usage', 'error_rate']:
            # Lower is better
            return max(0.0, 1.0 - value / 100.0)
        elif metric_name in ['processing_rate']:
            # Higher is better, normalize based on expected range
            return min(1.0, value / 100.0)  # Assuming 100 is good processing rate
        else:
            return min(1.0, max(0.0, value))
    
    def add_health_check(self, component: str, check_func: Callable):
        """Add a health check for a component"""
        self.health_checks[component] = check_func
        logger.info(f"Added health check for component: {component}")


class RealTimeMonitor:
    """Main real-time monitoring system"""
    
    def __init__(self):
        self.metric_collector = MetricCollector()
        self.alert_manager = AlertManager()
        self.health_monitor = SystemHealthMonitor(self.metric_collector, self.alert_manager)
        self.is_running = False
        self.monitoring_task = None
        self.dashboard_data = {}
        self.update_interval = 2.0  # seconds
    
    async def start_monitoring(self):
        """Start real-time monitoring"""
        if self.is_running:
            return
        
        self.is_running = True
        
        # Start metric collection
        await self.metric_collector.start_collection()
        
        # Start monitoring loop
        self.monitoring_task = asyncio.create_task(self._monitoring_loop())
        
        # Setup default metrics and alerts
        await self._setup_default_monitoring()
        
        logger.info("Real-time monitoring started")
    
    async def stop_monitoring(self):
        """Stop real-time monitoring"""
        self.is_running = False
        
        # Stop metric collection
        await self.metric_collector.stop_collection()
        
        # Stop monitoring task
        if self.monitoring_task:
            self.monitoring_task.cancel()
            try:
                await self.monitoring_task
            except asyncio.CancelledError:
                pass
        
        logger.info("Real-time monitoring stopped")
    
    async def _monitoring_loop(self):
        """Main monitoring loop"""
        while self.is_running:
            try:
                # Check alerts
                await self.alert_manager.check_alerts(self.metric_collector)
                
                # Update dashboard data
                await self._update_dashboard_data()
                
                await asyncio.sleep(self.update_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                await asyncio.sleep(self.update_interval)
    
    async def _setup_default_monitoring(self):
        """Setup default metrics and alerts"""
        # Register default metrics
        self.metric_collector.register_metric('cpu_usage', self._get_cpu_usage)
        self.metric_collector.register_metric('memory_usage', self._get_memory_usage)
        self.metric_collector.register_metric('processing_rate', self._get_processing_rate)
        self.metric_collector.register_metric('error_rate', self._get_error_rate)
        self.metric_collector.register_metric('active_connections', self._get_active_connections)
        
        # Add default alert rules
        self.alert_manager.add_alert_rule(
            'high_cpu', 'cpu_usage', 'gt', 80.0, 'warning', 'High CPU usage detected'
        )
        self.alert_manager.add_alert_rule(
            'high_memory', 'memory_usage', 'gt', 85.0, 'warning', 'High memory usage detected'
        )
        self.alert_manager.add_alert_rule(
            'low_processing', 'processing_rate', 'lt', 10.0, 'critical', 'Low processing rate detected'
        )
        self.alert_manager.add_alert_rule(
            'high_errors', 'error_rate', 'gt', 5.0, 'critical', 'High error rate detected'
        )
        
        # Add health checks
        self.health_monitor.add_health_check('background_processing', self._check_background_processing)
        self.health_monitor.add_health_check('knowledge_graph', self._check_knowledge_graph)
        self.health_monitor.add_health_check('discovery_agents', self._check_discovery_agents)
    
    async def _update_dashboard_data(self):
        """Update dashboard data"""
        # Get system health
        health = await self.health_monitor.calculate_system_health()
        
        # Get metric summaries
        metrics = {}
        for metric_name in self.metric_collector.collectors.keys():
            metrics[metric_name] = self.metric_collector.get_metric_summary(metric_name)
        
        # Get alert summary
        alert_summary = self.alert_manager.get_alert_summary()
        
        # Update dashboard data
        self.dashboard_data = {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'system_health': {
                'status': health.status,
                'score': health.score,
                'components': health.components
            },
            'metrics': metrics,
            'alerts': alert_summary,
            'active_alerts': [self._alert_to_dict(alert) for alert in health.alerts]
        }
    
    async def _get_cpu_usage(self) -> float:
        """Get CPU usage percentage"""
        try:
            import psutil
            return psutil.cpu_percent(interval=1)
        except ImportError:
            # Fallback simulation
            return 45.0 + (hash(str(datetime.now())) % 20)
    
    async def _get_memory_usage(self) -> float:
        """Get memory usage percentage"""
        try:
            import psutil
            return psutil.virtual_memory().percent
        except ImportError:
            # Fallback simulation
            return 60.0 + (hash(str(datetime.now())) % 15)
    
    async def _get_processing_rate(self) -> float:
        """Get processing rate (episodes per second)"""
        # This would integrate with actual processing metrics
        return 50.0 + (hash(str(datetime.now())) % 30)
    
    async def _get_error_rate(self) -> float:
        """Get error rate percentage"""
        # This would integrate with actual error tracking
        return 2.0 + (hash(str(datetime.now())) % 3)
    
    async def _get_active_connections(self) -> float:
        """Get number of active connections"""
        # This would integrate with actual connection tracking
        return 10.0 + (hash(str(datetime.now())) % 5)
    
    async def _check_background_processing(self) -> str:
        """Check background processing health"""
        # This would check actual background processing status
        return 'healthy'
    
    async def _check_knowledge_graph(self) -> str:
        """Check knowledge graph health"""
        # This would check actual knowledge graph status
        return 'healthy'
    
    async def _check_discovery_agents(self) -> str:
        """Check discovery agents health"""
        # This would check actual discovery agents status
        return 'healthy'
    
    def _alert_to_dict(self, alert: Alert) -> Dict[str, Any]:
        """Convert Alert to dictionary"""
        return {
            'alert_id': alert.alert_id,
            'metric_name': alert.metric_name,
            'severity': alert.severity,
            'message': alert.message,
            'triggered_at': alert.triggered_at.isoformat() if alert.triggered_at else None,
            'resolved_at': alert.resolved_at.isoformat() if alert.resolved_at else None
        }
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Get current dashboard data"""
        return self.dashboard_data.copy()
    
    def get_metric_history(self, metric_name: str, time_range: str = '1h') -> List[Dict[str, Any]]:
        """Get metric history for dashboard"""
        # Convert time range string to timedelta
        time_ranges = {
            '1h': timedelta(hours=1),
            '24h': timedelta(days=1),
            '7d': timedelta(days=7),
            '30d': timedelta(days=30)
        }
        
        time_delta = time_ranges.get(time_range, timedelta(hours=1))
        data_points = self.metric_collector.get_metric_data(metric_name, time_delta)
        return [
            {
                'timestamp': dp.timestamp.isoformat(),
                'value': dp.value,
                'tags': dp.tags
            }
            for dp in data_points
        ]
    
    async def add_custom_metric(self, metric_name: str, collector_func: Callable):
        """Add a custom metric"""
        self.metric_collector.register_metric(metric_name, collector_func)
        logger.info(f"Added custom metric: {metric_name}")
    
    async def add_custom_alert(self, rule_id: str, metric_name: str, condition: str, 
                              threshold: float, severity: str, message: str):
        """Add a custom alert rule"""
        self.alert_manager.add_alert_rule(rule_id, metric_name, condition, threshold, severity, message)
        logger.info(f"Added custom alert rule: {rule_id}")


# Global real-time monitor instance
real_time_monitor: Optional[RealTimeMonitor] = None


def get_real_time_monitor() -> RealTimeMonitor:
    """Get the global real-time monitor instance"""
    global real_time_monitor
    if real_time_monitor is None:
        real_time_monitor = RealTimeMonitor()
    return real_time_monitor
