#!/usr/bin/env python3
"""
Simple Phase 3 Usage Example
Shows how to use the Advanced Analytics and Real-time Monitoring system
"""

import asyncio
import logging
from datetime import datetime, timezone

# Import Phase 3 components
from phase3_integration import (
    initialize_phase3,
    shutdown_phase3,
    generate_comprehensive_analytics,
    get_real_time_dashboard,
    get_phase3_stats
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def main():
    """Main example function"""
    print("🚀 Phase 3: Advanced Analytics and Real-time Monitoring")
    print("=" * 60)
    
    try:
        # 1. Initialize Phase 3
        print("\n1️⃣ Initializing Phase 3...")
        await initialize_phase3()
        print("✅ Phase 3 initialized successfully!")
        
        # 2. Create sample content data
        print("\n2️⃣ Creating sample content data...")
        content_data = [
            {
                "name": "Python Programming Tutorial",
                "content": "Python is a versatile programming language used for web development, data science, and automation. It's known for its simple syntax and powerful libraries.",
                "content_type": "tutorial",
                "group_id": "python-tutorials",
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
                "content": "Machine learning algorithms can process large datasets to identify patterns and make predictions. Deep learning uses neural networks for complex tasks.",
                "content_type": "advanced_tutorial",
                "group_id": "python-tutorials",
                "source": "documentation",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "entities": [
                    {"name": "machine learning", "entity_type": "concept", "confidence": 0.9},
                    {"name": "algorithms", "entity_type": "concept", "confidence": 0.8},
                    {"name": "neural networks", "entity_type": "concept", "confidence": 0.8}
                ],
                "topics": ["machine learning", "algorithms", "deep learning"],
                "sentiment": "neutral",
                "complexity_level": "advanced",
                "readability_score": 65.0
            }
        ]
        print(f"✅ Created {len(content_data)} content pieces")
        
        # 3. Generate comprehensive analytics
        print("\n3️⃣ Generating comprehensive analytics...")
        analytics_result = await generate_comprehensive_analytics(content_data)
        
        print(f"📊 Analytics Status: {analytics_result['status']}")
        if analytics_result['status'] == 'success':
            print(f"📄 Report Generated: {analytics_result['report']['report_id']}")
            print(f"📈 Charts Created: {analytics_result['report']['charts_count']}")
            print(f"💡 Insights: {len(analytics_result.get('insights', []))}")
            
            # Show insights if available
            if 'insights' in analytics_result and analytics_result['insights']:
                print("\n💡 Key Insights:")
                for i, insight in enumerate(analytics_result['insights'][:3], 1):
                    print(f"   {i}. {insight}")
        
        # 4. Get real-time monitoring dashboard
        print("\n4️⃣ Getting real-time monitoring dashboard...")
        dashboard = await get_real_time_dashboard()
        
        print("📈 Real-time System Status:")
        if 'monitoring' in dashboard:
            monitoring = dashboard['monitoring']
            if 'system_health' in monitoring:
                health = monitoring['system_health']
                print(f"   🏥 System Health: {health['status']} (score: {health['score']:.2f})")
            if 'alerts' in monitoring:
                print(f"   🚨 Active Alerts: {monitoring['alerts']['total_active']}")
            if 'metrics' in monitoring:
                print(f"   📊 Metrics Tracked: {len(monitoring['metrics'])}")
                
                # Show key metrics
                print("\n📊 Key Metrics:")
                key_metrics = ['cpu_usage', 'memory_usage', 'processing_rate', 'error_rate']
                for metric in key_metrics:
                    if metric in monitoring['metrics']:
                        data = monitoring['metrics'][metric]
                        print(f"   {metric}: {data['latest']:.1f} (trend: {data['trend']})")
        else:
            print("   📊 Monitoring data not available")
        
        # 5. Get Phase 3 statistics
        print("\n5️⃣ Getting Phase 3 statistics...")
        stats = await get_phase3_stats()
        
        if 'phase3_stats' in stats:
            phase3_stats = stats['phase3_stats']
            print("📈 Phase 3 Statistics:")
            print(f"   Analytics Generated: {phase3_stats['total_analytics_generated']}")
            print(f"   Reports Created: {phase3_stats['total_reports_created']}")
            print(f"   Charts Generated: {phase3_stats['total_charts_generated']}")
            print(f"   Uptime: {phase3_stats['uptime_seconds']:.0f} seconds")
            
            print("\n🔧 Enabled Features:")
            for feature, enabled in phase3_stats['enabled_features'].items():
                status = "✅" if enabled else "❌"
                print(f"   {status} {feature.replace('_', ' ').title()}")
        
        # 6. Show usage examples
        print("\n6️⃣ Usage Examples:")
        print("""
🔧 How to use Phase 3 in your code:

1. Basic Analytics:
   ```python
   from phase3_integration import generate_comprehensive_analytics
   
   result = await generate_comprehensive_analytics(content_data)
   print(f"Status: {result['status']}")
   ```

2. Real-time Monitoring:
   ```python
   from phase3_integration import get_real_time_dashboard
   
   dashboard = await get_real_time_dashboard()
   health = dashboard['monitoring']['system_health']
   print(f"Health: {health['status']}")
   ```

3. Generate Reports:
   ```python
   from phase3_integration import get_phase3_integration_manager
   
   manager = get_phase3_integration_manager()
   report = await manager.generate_content_report(content_data)
   print(f"Report ID: {report['report_id']}")
   ```

4. Custom Metrics:
   ```python
   from real_time_monitor import get_real_time_monitor
   
   monitor = get_real_time_monitor()
   await monitor.add_custom_metric('my_metric', my_metric_function)
   ```

5. Custom Alerts:
   ```python
   await monitor.add_custom_alert(
       'my_alert', 'my_metric', 'gt', 50.0, 'warning', 'Alert message'
   )
   ```
        """)
        
        print("\n🎉 Phase 3 Usage Example Completed Successfully!")
        print("\nKey Features Demonstrated:")
        print("✅ Advanced analytics with content analysis")
        print("✅ Real-time monitoring and system health")
        print("✅ Comprehensive reporting and visualization")
        print("✅ Performance metrics and statistics")
        print("✅ Integration with existing system")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        logger.exception("Example failed")
    
    finally:
        # 7. Cleanup
        print("\n7️⃣ Cleaning up...")
        await shutdown_phase3()
        print("✅ Phase 3 shutdown complete")


if __name__ == "__main__":
    asyncio.run(main())
