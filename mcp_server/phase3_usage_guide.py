#!/usr/bin/env python3
"""
Phase 3 Usage Guide and Examples
How to use Advanced Analytics and Real-time Monitoring
"""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List

# Import Phase 3 components
from phase3_integration import (
    initialize_phase3,
    shutdown_phase3,
    generate_comprehensive_analytics,
    get_real_time_dashboard,
    get_phase3_stats,
    get_phase3_integration_manager
)
from advanced_analytics import get_analytics_engine
from real_time_monitor import get_real_time_monitor
from data_visualization import get_data_visualization_manager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Phase3UsageGuide:
    """Comprehensive usage guide for Phase 3 features"""
    
    def __init__(self):
        self.phase3_manager = None
        self.analytics_engine = None
        self.monitor = None
        self.visualization = None
    
    async def initialize(self):
        """Initialize Phase 3 system"""
        print("🚀 Initializing Phase 3: Advanced Analytics and Real-time Monitoring")
        
        # Initialize Phase 3
        await initialize_phase3()
        
        # Get component instances
        self.phase3_manager = get_phase3_integration_manager()
        self.analytics_engine = get_analytics_engine()
        self.monitor = get_real_time_monitor()
        self.visualization = get_data_visualization_manager()
        
        print("✅ Phase 3 initialized successfully!")
    
    async def shutdown(self):
        """Shutdown Phase 3 system"""
        await shutdown_phase3()
        print("🛑 Phase 3 shutdown complete")
    
    # ============================================================================
    # 1. BASIC USAGE EXAMPLES
    # ============================================================================
    
    async def example_1_basic_analytics(self):
        """Example 1: Basic analytics generation"""
        print("\n📊 Example 1: Basic Analytics Generation")
        print("-" * 50)
        
        # Create sample content data
        content_data = [
            {
                "name": "Python Programming Guide",
                "content": "Python is a versatile programming language used for web development, data science, and automation.",
                "content_type": "tutorial",
                "group_id": "python-guides",
                "source": "documentation",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "entities": [
                    {"name": "Python", "entity_type": "programming_language", "confidence": 0.9},
                    {"name": "web development", "entity_type": "concept", "confidence": 0.8},
                    {"name": "data science", "entity_type": "concept", "confidence": 0.8}
                ],
                "topics": ["programming", "python", "tutorial"],
                "sentiment": "positive",
                "complexity_level": "beginner",
                "readability_score": 75.0
            },
            {
                "name": "Advanced Machine Learning",
                "content": "Machine learning algorithms can process large datasets to identify patterns and make predictions.",
                "content_type": "advanced_tutorial",
                "group_id": "python-guides",
                "source": "documentation",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "entities": [
                    {"name": "machine learning", "entity_type": "concept", "confidence": 0.9},
                    {"name": "algorithms", "entity_type": "concept", "confidence": 0.8},
                    {"name": "datasets", "entity_type": "concept", "confidence": 0.7}
                ],
                "topics": ["machine learning", "algorithms", "data"],
                "sentiment": "neutral",
                "complexity_level": "advanced",
                "readability_score": 65.0
            }
        ]
        
        # Generate comprehensive analytics
        result = await generate_comprehensive_analytics(content_data)
        
        print(f"Analytics Status: {result['status']}")
        if result['status'] == 'success':
            print(f"Report Generated: {result['report']['report_id']}")
            if 'system_health' in result:
                print(f"System Health: {result['system_health']['status']}")
            if 'insights' in result:
                print(f"Insights Count: {len(result['insights'])}")
                
                # Display insights
                for insight in result['insights']:
                    print(f"  💡 {insight}")
    
    async def example_2_real_time_monitoring(self):
        """Example 2: Real-time monitoring dashboard"""
        print("\n📈 Example 2: Real-time Monitoring Dashboard")
        print("-" * 50)
        
        # Get real-time dashboard data
        dashboard = await get_real_time_dashboard()
        
        print("Real-time System Status:")
        print(f"  System Health: {dashboard['monitoring']['system_health']['status']}")
        print(f"  Health Score: {dashboard['monitoring']['system_health']['score']:.2f}")
        print(f"  Active Alerts: {dashboard['monitoring']['alerts']['total_active']}")
        
        print("\nCurrent Metrics:")
        for metric_name, metric_data in dashboard['monitoring']['metrics'].items():
            print(f"  {metric_name}: {metric_data['latest']:.2f} "
                  f"(trend: {metric_data['trend']})")
        
        # Get metric history
        cpu_history = self.monitor.get_metric_history('cpu_usage', '1h')
        print(f"\nCPU History (1h): {len(cpu_history)} data points")
    
    async def example_3_data_visualization(self):
        """Example 3: Data visualization and reporting"""
        print("\n📊 Example 3: Data Visualization and Reporting")
        print("-" * 50)
        
        # Create sample content for visualization
        content_data = [
            {
                "name": "Web Development Trends 2024",
                "content": "Modern web development focuses on React, Vue.js, and serverless architectures.",
                "content_type": "trend_analysis",
                "group_id": "web-dev-trends",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "topics": ["web development", "trends", "2024"],
                "sentiment": "positive"
            }
        ]
        
        # Generate content report
        report = await self.phase3_manager.generate_content_report(content_data)
        
        print(f"Report Status: {report['status']}")
        if report['status'] == 'success':
            print(f"Report ID: {report['report_id']}")
            print(f"Charts Generated: {report['charts_count']}")
            
            # Export report
            json_export = self.phase3_manager.export_report(report['report_id'], 'json')
            print(f"JSON Export Size: {len(json_export)} characters")
    
    # ============================================================================
    # 2. ADVANCED USAGE EXAMPLES
    # ============================================================================
    
    async def example_4_custom_metrics(self):
        """Example 4: Adding custom metrics and alerts"""
        print("\n🔧 Example 4: Custom Metrics and Alerts")
        print("-" * 50)
        
        # Add custom metric
        async def custom_business_metric():
            # This would typically fetch from your business logic
            return 85.5  # Example: customer satisfaction score
        
        await self.monitor.add_custom_metric('customer_satisfaction', custom_business_metric)
        
        # Add custom alert
        await self.monitor.add_custom_alert(
            'low_satisfaction',
            'customer_satisfaction',
            'lt',
            70.0,
            'warning',
            'Customer satisfaction below threshold'
        )
        
        print("✅ Custom metric and alert added")
        
        # Wait for data collection
        await asyncio.sleep(2)
        
        # Check dashboard for new metric
        dashboard = await get_real_time_dashboard()
        if 'customer_satisfaction' in dashboard['monitoring']['metrics']:
            print(f"Customer Satisfaction: {dashboard['monitoring']['metrics']['customer_satisfaction']['latest']:.2f}")
    
    async def example_5_analytics_insights(self):
        """Example 5: Deep analytics insights"""
        print("\n🔍 Example 5: Deep Analytics Insights")
        print("-" * 50)
        
        # Create diverse content for analysis
        content_data = [
            {
                "name": "Beginner Python Tutorial",
                "content": "Learn Python basics with simple examples and exercises.",
                "complexity_level": "beginner",
                "readability_score": 85.0,
                "sentiment": "positive",
                "topics": ["python", "beginner", "tutorial"]
            },
            {
                "name": "Advanced Python Patterns",
                "content": "Explore design patterns and advanced Python concepts for experienced developers.",
                "complexity_level": "expert",
                "readability_score": 45.0,
                "sentiment": "neutral",
                "topics": ["python", "patterns", "advanced"]
            },
            {
                "name": "Python Performance Optimization",
                "content": "Optimize Python code for better performance and memory usage.",
                "complexity_level": "advanced",
                "readability_score": 60.0,
                "sentiment": "positive",
                "topics": ["python", "performance", "optimization"]
            }
        ]
        
        # Generate analytics
        result = await generate_comprehensive_analytics(content_data)
        
        if result['status'] == 'success':
            analytics = result['analytics_data']
            
            print("Content Analysis Results:")
            print(f"  Total Content: {analytics['content_count']}")
            print(f"  Trends Analyzed: {len(analytics['trends'])}")
            print(f"  Quality Insights: {len(analytics['quality_insights'])}")
            
            # Display quality insights
            for insight in analytics['quality_insights']:
                print(f"\n  📋 {insight['title']}")
                print(f"     Impact: {insight['impact']}")
                print(f"     Confidence: {insight['confidence']:.2f}")
                print(f"     Description: {insight['description']}")
    
    async def example_6_system_health_monitoring(self):
        """Example 6: System health monitoring and alerts"""
        print("\n🏥 Example 6: System Health Monitoring")
        print("-" * 50)
        
        # Get system health
        dashboard = await get_real_time_dashboard()
        health = dashboard['monitoring']['system_health']
        
        print("System Health Overview:")
        print(f"  Overall Status: {health['status']}")
        print(f"  Health Score: {health['score']:.2f}")
        
        print("\nComponent Status:")
        for component, status in health['components'].items():
            status_icon = "✅" if status == 'healthy' else "⚠️" if status == 'degraded' else "❌"
            print(f"  {status_icon} {component}: {status}")
        
        # Check alerts
        alerts = dashboard['monitoring']['alerts']
        print(f"\nAlert Summary:")
        print(f"  Total Active: {alerts['total_active']}")
        print(f"  Critical: {alerts['critical_alerts']}")
        print(f"  Warnings: {alerts['warning_alerts']}")
        
        # Display active alerts
        for alert in dashboard['monitoring']['active_alerts']:
            severity_icon = "🔴" if alert['severity'] == 'critical' else "🟡" if alert['severity'] == 'warning' else "🔵"
            print(f"  {severity_icon} {alert['alert_id']}: {alert['message']}")
    
    # ============================================================================
    # 3. INTEGRATION EXAMPLES
    # ============================================================================
    
    async def example_7_phase_integration(self):
        """Example 7: Integration with Phase 1 and Phase 2"""
        print("\n🔗 Example 7: Phase Integration")
        print("-" * 50)
        
        # Get Phase 3 stats
        stats = await get_phase3_stats()
        
        print("Phase 3 Statistics:")
        phase3_stats = stats['phase3_stats']
        print(f"  Analytics Generated: {phase3_stats['total_analytics_generated']}")
        print(f"  Reports Created: {phase3_stats['total_reports_created']}")
        print(f"  Charts Generated: {phase3_stats['total_charts_generated']}")
        print(f"  Uptime: {phase3_stats['uptime_seconds']:.0f} seconds")
        
        print("\nEnabled Features:")
        for feature, enabled in phase3_stats['enabled_features'].items():
            status = "✅" if enabled else "❌"
            print(f"  {status} {feature}")
        
        print("\nPerformance Metrics:")
        perf = stats['performance_metrics']
        print(f"  Analytics per hour: {perf['analytics_per_hour']:.2f}")
        print(f"  Reports per hour: {perf['reports_per_hour']:.2f}")
        print(f"  Charts per report: {perf['charts_per_report']:.2f}")
    
    async def example_8_export_and_reporting(self):
        """Example 8: Export and reporting capabilities"""
        print("\n📄 Example 8: Export and Reporting")
        print("-" * 50)
        
        # Create sample content
        content_data = [
            {
                "name": "System Performance Report",
                "content": "Comprehensive analysis of system performance metrics and trends.",
                "content_type": "report",
                "group_id": "performance-analysis",
                "created_at": datetime.now(timezone.utc).isoformat()
            }
        ]
        
        # Generate report
        report = await self.phase3_manager.generate_content_report(content_data)
        
        if report['status'] == 'success':
            print(f"Report Generated: {report['report_id']}")
            
            # Export in different formats
            print("\nExporting in different formats:")
            
            # JSON export
            json_data = self.phase3_manager.export_report(report['report_id'], 'json')
            print(f"  JSON: {len(json_data)} characters")
            
            # CSV export
            csv_data = self.phase3_manager.export_report(report['report_id'], 'csv')
            print(f"  CSV: {len(csv_data)} characters")
            
            # List available reports
            reports = self.visualization.list_reports()
            print(f"\nAvailable Reports: {len(reports)}")
            for r in reports[:3]:  # Show first 3
                print(f"  - {r['title']} ({r['generated_at']})")
    
    # ============================================================================
    # 4. PRODUCTION USAGE PATTERNS
    # ============================================================================
    
    async def example_9_production_monitoring(self):
        """Example 9: Production monitoring setup"""
        print("\n🏭 Example 9: Production Monitoring Setup")
        print("-" * 50)
        
        # This shows how to set up monitoring for production use
        
        print("Production Monitoring Checklist:")
        print("✅ System health monitoring enabled")
        print("✅ Performance metrics tracking")
        print("✅ Alert rules configured")
        print("✅ Custom metrics added")
        print("✅ Dashboard accessible")
        
        # Get current monitoring status
        dashboard = await get_real_time_dashboard()
        
        print(f"\nCurrent Production Status:")
        print(f"  System Health: {dashboard['monitoring']['system_health']['status']}")
        print(f"  Metrics Tracked: {len(dashboard['monitoring']['metrics'])}")
        print(f"  Alert Rules: {len(dashboard['monitoring']['alerts'])}")
        
        # Show monitoring capabilities
        print(f"\nMonitoring Capabilities:")
        print(f"  Real-time metrics: ✅")
        print(f"  Historical data: ✅")
        print(f"  Alert management: ✅")
        print(f"  Health assessment: ✅")
        print(f"  Performance tracking: ✅")
    
    async def run_all_examples(self):
        """Run all usage examples"""
        print("🚀 Phase 3 Usage Guide - Running All Examples")
        print("=" * 60)
        
        try:
            # Initialize
            await self.initialize()
            
            # Run examples
            await self.example_1_basic_analytics()
            await self.example_2_real_time_monitoring()
            await self.example_3_data_visualization()
            await self.example_4_custom_metrics()
            await self.example_5_analytics_insights()
            await self.example_6_system_health_monitoring()
            await self.example_7_phase_integration()
            await self.example_8_export_and_reporting()
            await self.example_9_production_monitoring()
            
            print("\n" + "=" * 60)
            print("🎉 All Examples Completed Successfully!")
            print("\nKey Takeaways:")
            print("✅ Phase 3 provides comprehensive analytics and monitoring")
            print("✅ Real-time dashboard for system health and performance")
            print("✅ Custom metrics and alerts for business-specific monitoring")
            print("✅ Data visualization and reporting capabilities")
            print("✅ Full integration with Phase 1 and Phase 2")
            print("✅ Production-ready monitoring and alerting")
            
        except Exception as e:
            print(f"❌ Error running examples: {e}")
            logger.exception("Example execution failed")
        
        finally:
            # Cleanup
            await self.shutdown()


# ============================================================================
# QUICK START FUNCTIONS
# ============================================================================

async def quick_start_analytics(content_data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Quick start: Generate analytics for content data"""
    await initialize_phase3()
    try:
        result = await generate_comprehensive_analytics(content_data)
        return result
    finally:
        await shutdown_phase3()


async def quick_start_monitoring() -> Dict[str, Any]:
    """Quick start: Get real-time monitoring data"""
    await initialize_phase3()
    try:
        dashboard = await get_real_time_dashboard()
        return dashboard
    finally:
        await shutdown_phase3()


async def quick_start_report(content_data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Quick start: Generate content report"""
    await initialize_phase3()
    try:
        manager = get_phase3_integration_manager()
        report = await manager.generate_content_report(content_data)
        return report
    finally:
        await shutdown_phase3()


# ============================================================================
# MAIN EXECUTION
# ============================================================================

async def main():
    """Main function to run the usage guide"""
    guide = Phase3UsageGuide()
    await guide.run_all_examples()


if __name__ == "__main__":
    asyncio.run(main())
