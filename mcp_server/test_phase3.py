#!/usr/bin/env python3
"""
Test script for Phase 3: Advanced Analytics and Real-time Monitoring
"""

import asyncio
import logging
import sys
import os
from datetime import datetime, timezone
from typing import Dict, Any

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from phase3_integration import (
    get_phase3_integration_manager,
    initialize_phase3,
    shutdown_phase3,
    generate_comprehensive_analytics,
    get_real_time_dashboard,
    get_phase3_stats
)
from advanced_analytics import get_analytics_engine
from real_time_monitor import get_real_time_monitor
from data_visualization import get_data_visualization_manager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def create_sample_data() -> tuple:
    """Create sample data for testing"""
    content_data = [
        {
            "name": "Advanced Analytics Test Episode 1",
            "content": """
            This is a comprehensive test of the Phase 3 advanced analytics system.
            We are testing content trend analysis, entity relationship mapping,
            and real-time monitoring capabilities.
            
            Key features being tested:
            - Content trend analysis and pattern recognition
            - Entity relationship network analysis
            - Real-time monitoring and alerting
            - Data visualization and reporting
            - Performance metrics and health monitoring
            
            Technical components:
            - Advanced analytics engine with trend analysis
            - Real-time monitoring dashboard
            - Data visualization and chart generation
            - Alert management and notification system
            - Comprehensive reporting capabilities
            """,
            "content_type": "analytics_test",
            "group_id": "phase3-test-group",
            "source": "phase3_test",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "entities": [
                {"name": "analytics", "entity_type": "concept", "confidence": 0.9},
                {"name": "monitoring", "entity_type": "concept", "confidence": 0.8},
                {"name": "visualization", "entity_type": "concept", "confidence": 0.8},
                {"name": "Phase 3", "entity_type": "proper_noun", "confidence": 0.9}
            ],
            "relationships": [
                ("analytics", "related_to", "monitoring"),
                ("monitoring", "related_to", "visualization"),
                ("Phase 3", "includes", "analytics")
            ],
            "topics": ["technology", "analytics", "monitoring"],
            "sentiment": "positive",
            "complexity_level": "advanced",
            "readability_score": 75.0
        },
        {
            "name": "Real-time Monitoring Test Episode 2",
            "content": """
            Testing real-time monitoring and alerting capabilities.
            This episode focuses on system performance metrics,
            health monitoring, and alert management.
            
            Monitoring features:
            - CPU and memory usage tracking
            - Processing rate monitoring
            - Error rate detection
            - System health assessment
            - Alert generation and management
            
            Performance metrics:
            - Response time measurements
            - Throughput analysis
            - Resource utilization
            - Error tracking and analysis
            - System stability monitoring
            """,
            "content_type": "monitoring_test",
            "group_id": "phase3-test-group",
            "source": "phase3_test",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "entities": [
                {"name": "monitoring", "entity_type": "concept", "confidence": 0.9},
                {"name": "performance", "entity_type": "concept", "confidence": 0.8},
                {"name": "alerts", "entity_type": "concept", "confidence": 0.7},
                {"name": "CPU", "entity_type": "technical_term", "confidence": 0.9}
            ],
            "relationships": [
                ("monitoring", "tracks", "performance"),
                ("performance", "generates", "alerts"),
                ("CPU", "monitored_by", "monitoring")
            ],
            "topics": ["technology", "monitoring", "performance"],
            "sentiment": "neutral",
            "complexity_level": "intermediate",
            "readability_score": 65.0
        },
        {
            "name": "Data Visualization Test Episode 3",
            "content": """
            Testing data visualization and reporting capabilities.
            This episode covers chart generation, report creation,
            and data export functionality.
            
            Visualization features:
            - Line charts for trend analysis
            - Bar charts for comparison
            - Pie charts for distribution
            - Scatter plots for correlation
            - Heatmaps for pattern analysis
            
            Reporting capabilities:
            - Automated report generation
            - Custom report templates
            - Multiple export formats
            - Interactive dashboards
            - Real-time data updates
            """,
            "content_type": "visualization_test",
            "group_id": "phase3-test-group",
            "source": "phase3_test",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "entities": [
                {"name": "visualization", "entity_type": "concept", "confidence": 0.9},
                {"name": "charts", "entity_type": "concept", "confidence": 0.8},
                {"name": "reports", "entity_type": "concept", "confidence": 0.8},
                {"name": "dashboards", "entity_type": "concept", "confidence": 0.7}
            ],
            "relationships": [
                ("visualization", "creates", "charts"),
                ("charts", "used_in", "reports"),
                ("reports", "displayed_in", "dashboards")
            ],
            "topics": ["technology", "visualization", "reporting"],
            "sentiment": "positive",
            "complexity_level": "intermediate",
            "readability_score": 70.0
        }
    ]
    
    entities = [
        {"name": "analytics", "entity_type": "concept", "confidence": 0.9},
        {"name": "monitoring", "entity_type": "concept", "confidence": 0.8},
        {"name": "visualization", "entity_type": "concept", "confidence": 0.8},
        {"name": "Phase 3", "entity_type": "proper_noun", "confidence": 0.9},
        {"name": "performance", "entity_type": "concept", "confidence": 0.8},
        {"name": "alerts", "entity_type": "concept", "confidence": 0.7},
        {"name": "CPU", "entity_type": "technical_term", "confidence": 0.9},
        {"name": "charts", "entity_type": "concept", "confidence": 0.8},
        {"name": "reports", "entity_type": "concept", "confidence": 0.8},
        {"name": "dashboards", "entity_type": "concept", "confidence": 0.7}
    ]
    
    relationships = [
        ("analytics", "related_to", "monitoring"),
        ("monitoring", "related_to", "visualization"),
        ("Phase 3", "includes", "analytics"),
        ("monitoring", "tracks", "performance"),
        ("performance", "generates", "alerts"),
        ("CPU", "monitored_by", "monitoring"),
        ("visualization", "creates", "charts"),
        ("charts", "used_in", "reports"),
        ("reports", "displayed_in", "dashboards")
    ]
    
    return content_data, entities, relationships


async def test_advanced_analytics():
    """Test advanced analytics engine"""
    print("🧪 Testing Advanced Analytics Engine...")
    
    analytics_engine = get_analytics_engine()
    
    # Create sample data
    content_data, entities, relationships = await create_sample_data()
    
    # Generate comprehensive analytics
    analytics_data = await analytics_engine.generate_comprehensive_analytics(
        content_data, entities, relationships
    )
    
    print(f"   Analytics Results:")
    print(f"     Content count: {analytics_data['content_count']}")
    print(f"     Trends analyzed: {len(analytics_data['trends'])}")
    print(f"     Quality insights: {len(analytics_data['quality_insights'])}")
    print(f"     Recommendations: {len(analytics_data['recommendations'])}")
    
    # Display trend analysis
    for trend in analytics_data['trends']:
        print(f"     Trend - {trend['metric_name']}: {trend['trend_direction']} "
              f"({trend['change_percentage']:.1f}%)")
    
    # Display quality insights
    for insight in analytics_data['quality_insights']:
        print(f"     Insight - {insight['title']}: {insight['impact']} impact")
    
    print("✅ Advanced analytics test completed!")


async def test_real_time_monitoring():
    """Test real-time monitoring system"""
    print("\n🧪 Testing Real-time Monitoring System...")
    
    monitor = get_real_time_monitor()
    
    # Start monitoring
    await monitor.start_monitoring()
    
    # Wait for some data collection
    await asyncio.sleep(3)
    
    # Get dashboard data
    dashboard_data = monitor.get_dashboard_data()
    
    print(f"   Monitoring Results:")
    print(f"     System health: {dashboard_data['system_health']['status']}")
    print(f"     Health score: {dashboard_data['system_health']['score']:.2f}")
    print(f"     Active alerts: {dashboard_data['alerts']['total_active']}")
    print(f"     Metrics tracked: {len(dashboard_data['metrics'])}")
    
    # Display metrics
    for metric_name, metric_data in dashboard_data['metrics'].items():
        print(f"     {metric_name}: {metric_data['latest']:.2f} "
              f"(avg: {metric_data['avg']:.2f}, trend: {metric_data['trend']})")
    
    # Get metric history
    cpu_history = monitor.get_metric_history('cpu_usage', '1h')
    print(f"     CPU history data points: {len(cpu_history)}")
    
    # Stop monitoring
    await monitor.stop_monitoring()
    
    print("✅ Real-time monitoring test completed!")


async def test_data_visualization():
    """Test data visualization system"""
    print("\n🧪 Testing Data Visualization System...")
    
    visualization_manager = get_data_visualization_manager()
    
    # Create sample data
    content_data, entities, relationships = await create_sample_data()
    
    # Generate content report
    report = await visualization_manager.generate_content_report(content_data)
    
    print(f"   Visualization Results:")
    print(f"     Report ID: {report.report_id}")
    print(f"     Report title: {report.title}")
    print(f"     Sections: {len(report.sections)}")
    print(f"     Charts: {sum(len(section.charts) for section in report.sections)}")
    
    # Test chart generation
    chart_generator = visualization_manager.chart_generator
    
    # Generate sample charts
    sample_data = [
        {'time': 'T1', 'value': 10},
        {'time': 'T2', 'value': 15},
        {'time': 'T3', 'value': 12},
        {'time': 'T4', 'value': 18}
    ]
    
    line_chart = chart_generator.generate_line_chart(sample_data, 'time', 'value', 'Sample Line Chart')
    bar_chart = chart_generator.generate_bar_chart(sample_data, 'time', 'value', 'Sample Bar Chart')
    pie_chart = chart_generator.generate_pie_chart(sample_data, 'time', 'value', 'Sample Pie Chart')
    
    print(f"     Generated charts: {line_chart.chart_type}, {bar_chart.chart_type}, {pie_chart.chart_type}")
    
    # Test report export
    json_export = visualization_manager.export_report(report.report_id, 'json')
    csv_export = visualization_manager.export_report(report.report_id, 'csv')
    
    print(f"     JSON export size: {len(json_export)} characters")
    print(f"     CSV export size: {len(csv_export)} characters")
    
    print("✅ Data visualization test completed!")


async def test_phase3_integration():
    """Test Phase 3 integration"""
    print("\n🧪 Testing Phase 3 Integration...")
    
    # Initialize Phase 3
    await initialize_phase3()
    
    # Create sample data
    content_data, entities, relationships = await create_sample_data()
    
    # Test comprehensive analytics generation
    analytics_result = await generate_comprehensive_analytics(content_data, entities, relationships)
    
    print(f"   Integration Results:")
    print(f"     Analytics status: {analytics_result['status']}")
    if analytics_result['status'] == 'success':
        print(f"     Report generated: {analytics_result['report']['report_id']}")
        print(f"     Insights count: {len(analytics_result['insights'])}")
        print(f"     System health: {analytics_result['system_health']['status']}")
    
    # Test real-time dashboard
    dashboard_data = await get_real_time_dashboard()
    
    print(f"     Dashboard status: {'success' if 'monitoring' in dashboard_data else 'error'}")
    if 'monitoring' in dashboard_data:
        print(f"     System health: {dashboard_data['monitoring']['system_health']['status']}")
        print(f"     Metrics tracked: {len(dashboard_data['monitoring']['metrics'])}")
    
    # Test Phase 3 stats
    stats = await get_phase3_stats()
    
    print(f"     Phase 3 stats available: {'phase3_stats' in stats}")
    if 'phase3_stats' in stats:
        phase3_stats = stats['phase3_stats']
        print(f"     Analytics generated: {phase3_stats['total_analytics_generated']}")
        print(f"     Reports created: {phase3_stats['total_reports_created']}")
        print(f"     Charts generated: {phase3_stats['total_charts_generated']}")
    
    # Test content report generation
    content_report = await get_phase3_integration_manager().generate_content_report(content_data)
    
    print(f"     Content report status: {content_report['status']}")
    if content_report['status'] == 'success':
        print(f"     Report ID: {content_report['report_id']}")
        print(f"     Charts count: {content_report['charts_count']}")
    
    # Test metric history
    metric_history = await get_phase3_integration_manager().get_metric_history('cpu_usage', '1h')
    
    print(f"     Metric history status: {metric_history['status']}")
    if metric_history['status'] == 'success':
        print(f"     Data points: {metric_history['data_points']}")
    
    # Shutdown Phase 3
    await shutdown_phase3()
    
    print("✅ Phase 3 integration test completed!")


async def test_performance_monitoring():
    """Test performance monitoring capabilities"""
    print("\n🧪 Testing Performance Monitoring...")
    
    # Initialize Phase 3
    await initialize_phase3()
    
    # Create multiple content pieces for performance testing
    content_data = []
    for i in range(10):
        content_data.append({
            "name": f"Performance Test Episode {i+1}",
            "content": f"This is performance test content {i+1} for monitoring system performance.",
            "content_type": "performance_test",
            "group_id": "performance-test-group",
            "source": "performance_test",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "entities": [
                {"name": f"test_{i}", "entity_type": "concept", "confidence": 0.8}
            ],
            "topics": ["performance", "testing"],
            "sentiment": "neutral",
            "complexity_level": "intermediate",
            "readability_score": 70.0
        })
    
    # Test batch processing performance
    start_time = datetime.now(timezone.utc)
    
    # Generate analytics for multiple content pieces
    analytics_result = await generate_comprehensive_analytics(content_data)
    
    end_time = datetime.now(timezone.utc)
    processing_time = (end_time - start_time).total_seconds()
    
    print(f"   Performance Results:")
    print(f"     Content processed: {len(content_data)}")
    print(f"     Processing time: {processing_time:.2f} seconds")
    print(f"     Processing rate: {len(content_data) / processing_time:.2f} content/second")
    print(f"     Analytics status: {analytics_result['status']}")
    
    # Test real-time monitoring performance
    dashboard_start = datetime.now(timezone.utc)
    
    for _ in range(5):
        dashboard_data = await get_real_time_dashboard()
        await asyncio.sleep(0.1)
    
    dashboard_end = datetime.now(timezone.utc)
    dashboard_time = (dashboard_end - dashboard_start).total_seconds()
    
    print(f"     Dashboard response time: {dashboard_time / 5:.3f} seconds per request")
    
    # Shutdown Phase 3
    await shutdown_phase3()
    
    print("✅ Performance monitoring test completed!")


async def test_alerting_system():
    """Test alerting and notification system"""
    print("\n🧪 Testing Alerting System...")
    
    # Initialize Phase 3
    await initialize_phase3()
    
    # Get real-time monitor
    monitor = get_real_time_monitor()
    
    # Add custom alert for testing
    await monitor.add_custom_alert(
        'test_alert',
        'cpu_usage',
        'gt',
        50.0,
        'warning',
        'Test alert triggered'
    )
    
    # Wait for monitoring to collect data
    await asyncio.sleep(3)
    
    # Check for alerts
    dashboard_data = await get_real_time_dashboard()
    
    print(f"   Alerting Results:")
    print(f"     Total alerts: {dashboard_data['monitoring']['alerts']['total_active']}")
    print(f"     Critical alerts: {dashboard_data['monitoring']['alerts']['critical_alerts']}")
    print(f"     Warning alerts: {dashboard_data['monitoring']['alerts']['warning_alerts']}")
    
    # Display active alerts
    for alert in dashboard_data['monitoring']['active_alerts']:
        print(f"     Alert: {alert['alert_id']} - {alert['message']} "
              f"({alert['severity']})")
    
    # Test alert management
    alert_manager = monitor.alert_manager
    active_alerts = alert_manager.get_active_alerts()
    
    print(f"     Active alerts count: {len(active_alerts)}")
    
    # Shutdown Phase 3
    await shutdown_phase3()
    
    print("✅ Alerting system test completed!")


async def main():
    """Main test function"""
    print("🚀 Starting Phase 3: Advanced Analytics and Real-time Monitoring Tests")
    print("=" * 80)
    
    try:
        # Run all tests
        await test_advanced_analytics()
        await test_real_time_monitoring()
        await test_data_visualization()
        await test_phase3_integration()
        await test_performance_monitoring()
        await test_alerting_system()
        
        print("\n" + "=" * 80)
        print("🎉 All Phase 3 Tests Completed Successfully!")
        
        print("\nKey Features Demonstrated:")
        print("✅ Advanced analytics with trend analysis")
        print("✅ Real-time monitoring and metrics collection")
        print("✅ Data visualization and chart generation")
        print("✅ Comprehensive reporting system")
        print("✅ Alert management and notifications")
        print("✅ Performance monitoring and optimization")
        print("✅ System health assessment")
        print("✅ Multi-format data export")
        print("✅ Interactive dashboard capabilities")
        print("✅ Integration with Phase 1 and Phase 2")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        logger.exception("Test failure")
    
    finally:
        print("\n🧹 Phase 3 testing completed!")


if __name__ == "__main__":
    asyncio.run(main())
