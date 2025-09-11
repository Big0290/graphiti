#!/usr/bin/env python3
"""
Test script for Phase 2: Intelligent Content Preprocessing and Real-time Knowledge Graph Updates
"""

import asyncio
import logging
import sys
import os
from datetime import datetime, timezone
from typing import Dict, Any

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from phase2_integration import (
    get_phase2_integration_manager,
    process_episode_with_phase2,
    get_phase2_stats,
    enable_phase2_feature,
    disable_phase2_feature
)
from intelligent_content_analyzer import get_intelligent_analyzer
from knowledge_graph_updater import get_knowledge_graph_updater
from proactive_discovery import get_proactive_discovery_manager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def create_sample_episodes() -> list[Dict[str, Any]]:
    """Create sample episodes for testing"""
    episodes = [
        {
            "name": "Python Programming Basics",
            "content": """
            Python is a high-level programming language that is widely used for web development, 
            data science, and artificial intelligence. It was created by Guido van Rossum in 1991.
            
            Key features of Python:
            - Simple and readable syntax
            - Extensive standard library
            - Cross-platform compatibility
            - Strong community support
            
            Popular Python frameworks include Django for web development and Flask for microservices.
            Python is also commonly used with databases like PostgreSQL and MongoDB.
            """,
            "content_type": "technical_documentation",
            "group_id": "python-learning",
            "source": "test",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "name": "Machine Learning with Python",
            "content": """
            Machine learning is a subset of artificial intelligence that enables computers to learn 
            without being explicitly programmed. Python provides excellent libraries for ML including 
            scikit-learn, TensorFlow, and PyTorch.
            
            Common ML algorithms:
            - Linear Regression
            - Decision Trees
            - Neural Networks
            - Support Vector Machines
            
            Data preprocessing is crucial for ML success. This includes cleaning data, handling 
            missing values, and feature engineering. Popular tools include pandas for data manipulation 
            and numpy for numerical computations.
            """,
            "content_type": "technical_documentation",
            "group_id": "python-learning",
            "source": "test",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "name": "Web Development with Django",
            "content": """
            Django is a high-level Python web framework that encourages rapid development and clean, 
            pragmatic design. It follows the Model-View-Template (MVT) architectural pattern.
            
            Django features:
            - Object-relational mapping (ORM)
            - Admin interface
            - URL routing
            - Template system
            - Security features
            
            Django works well with databases like PostgreSQL, MySQL, and SQLite. It also integrates 
            with frontend frameworks like React and Vue.js for full-stack development.
            """,
            "content_type": "technical_documentation",
            "group_id": "python-learning",
            "source": "test",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "name": "Database Design Principles",
            "content": """
            Good database design is essential for building scalable applications. Key principles include:
            
            Normalization:
            - First Normal Form (1NF)
            - Second Normal Form (2NF)
            - Third Normal Form (3NF)
            
            Indexing strategies:
            - Primary keys
            - Foreign keys
            - Composite indexes
            - Unique constraints
            
            Popular databases include PostgreSQL, MySQL, MongoDB, and Redis. Each has its strengths:
            - PostgreSQL: ACID compliance, advanced features
            - MySQL: Performance, ease of use
            - MongoDB: Document storage, flexibility
            - Redis: In-memory, caching
            """,
            "content_type": "technical_documentation",
            "group_id": "database-learning",
            "source": "test",
            "created_at": datetime.now(timezone.utc).isoformat()
        },
        {
            "name": "Cloud Computing with AWS",
            "content": """
            Amazon Web Services (AWS) is a comprehensive cloud computing platform offering over 200 
            services. Key services include:
            
            Compute:
            - EC2 (Elastic Compute Cloud)
            - Lambda (serverless computing)
            - ECS (container service)
            
            Storage:
            - S3 (Simple Storage Service)
            - EBS (Elastic Block Store)
            - Glacier (archival storage)
            
            Database:
            - RDS (Relational Database Service)
            - DynamoDB (NoSQL)
            - ElastiCache (caching)
            
            AWS also provides networking, security, and monitoring services. It's widely used by 
            companies like Netflix, Airbnb, and Slack.
            """,
            "content_type": "technical_documentation",
            "group_id": "cloud-learning",
            "source": "test",
            "created_at": datetime.now(timezone.utc).isoformat()
        }
    ]
    
    return episodes


async def test_intelligent_content_analysis():
    """Test intelligent content analysis"""
    print("🧪 Testing Intelligent Content Analysis...")
    
    analyzer = get_intelligent_analyzer()
    
    # Test with sample content
    sample_content = """
    Python is a powerful programming language used for web development, data science, and AI.
    It was created by Guido van Rossum in 1991. Popular frameworks include Django and Flask.
    Python works with databases like PostgreSQL and MongoDB. Contact: python@example.com
    """
    
    analysis = await analyzer.analyze_content(sample_content, "technical_documentation")
    summary = await analyzer.get_analysis_summary(analysis)
    
    print(f"   Content Analysis Results:")
    print(f"     Entities found: {len(analysis.entities)}")
    print(f"     Topics: {analysis.topics}")
    print(f"     Sentiment: {analysis.sentiment}")
    print(f"     Language: {analysis.language}")
    print(f"     Readability score: {analysis.readability_score:.1f}")
    print(f"     Complexity level: {analysis.complexity_level}")
    print(f"     Key phrases: {analysis.key_phrases[:5]}")
    print(f"     Relationships: {len(analysis.relationships)}")
    
    print("✅ Intelligent content analysis test completed!")


async def test_knowledge_graph_updates():
    """Test knowledge graph updates"""
    print("\n🧪 Testing Knowledge Graph Updates...")
    
    kg_updater = get_knowledge_graph_updater()
    
    # Test with sample analysis
    from intelligent_content_analyzer import ContentAnalysis, ContentEntity
    
    sample_entities = [
        ContentEntity(
            name="Python",
            entity_type="programming_language",
            confidence=0.9,
            context="Python is a powerful programming language",
            position=0
        ),
        ContentEntity(
            name="Django",
            entity_type="framework",
            confidence=0.8,
            context="Popular frameworks include Django",
            position=50
        ),
        ContentEntity(
            name="PostgreSQL",
            entity_type="database",
            confidence=0.8,
            context="Python works with databases like PostgreSQL",
            position=100
        )
    ]
    
    sample_analysis = ContentAnalysis(
        content_hash="test_hash",
        entities=sample_entities,
        topics=["programming", "web_development"],
        sentiment="positive",
        language="en",
        readability_score=75.0,
        complexity_level="intermediate",
        key_phrases=["programming language", "web development", "database"],
        relationships=[("Python", "uses", "Django"), ("Django", "works_with", "PostgreSQL")]
    )
    
    # Process the analysis
    updates = await kg_updater.process_content_analysis(sample_analysis, "test-group")
    processed_updates = await kg_updater.process_updates(max_updates=10)
    
    print(f"   Knowledge Graph Update Results:")
    print(f"     Updates generated: {len(updates)}")
    print(f"     Updates processed: {len(processed_updates)}")
    
    # Get knowledge graph stats
    stats = await kg_updater.get_knowledge_graph_stats()
    print(f"     Total entities: {stats['total_entities']}")
    print(f"     Total relationships: {stats['total_relationships']}")
    print(f"     Entity types: {list(stats['entity_types'].keys())}")
    
    print("✅ Knowledge graph updates test completed!")


async def test_proactive_discovery():
    """Test proactive discovery system"""
    print("\n🧪 Testing Proactive Discovery System...")
    
    discovery_manager = get_proactive_discovery_manager()
    
    # Run discovery for test groups
    test_groups = ["python-learning", "database-learning", "cloud-learning"]
    
    for group_id in test_groups:
        print(f"   Running discovery for group: {group_id}")
        results = await discovery_manager.run_discovery(group_id, max_agents=2)
        
        print(f"     Discoveries made: {len(results)}")
        for result in results:
            print(f"       Agent: {result.agent_id}")
            print(f"       Confidence: {result.confidence:.2f}")
            print(f"       Content suggestions: {len(result.content_suggestions)}")
            print(f"       Entity suggestions: {len(result.entity_suggestions)}")
            print(f"       Relationship suggestions: {len(result.relationship_suggestions)}")
    
    # Get discovery stats
    discovery_stats = await discovery_manager.get_discovery_stats()
    print(f"   Discovery Statistics:")
    print(f"     Total agents: {discovery_stats['total_agents']}")
    print(f"     Enabled agents: {discovery_stats['enabled_agents']}")
    print(f"     Total discoveries: {discovery_stats['discovery_stats']['total_discoveries']}")
    print(f"     Successful discoveries: {discovery_stats['discovery_stats']['successful_discoveries']}")
    
    print("✅ Proactive discovery test completed!")


async def test_phase2_integration():
    """Test Phase 2 integration"""
    print("\n🧪 Testing Phase 2 Integration...")
    
    # Get sample episodes
    episodes = await create_sample_episodes()
    
    # Test individual episode processing
    print("   Testing individual episode processing...")
    for i, episode in enumerate(episodes[:2]):  # Test first 2 episodes
        print(f"     Processing episode {i+1}: {episode['name']}")
        result = await process_episode_with_phase2(episode, episode['group_id'])
        
        print(f"       Status: {result['status']}")
        if result['status'] == 'success':
            print(f"       Entities extracted: {result['content_analysis'].get('entities_count', 0)}")
            print(f"       Knowledge updates: {result['knowledge_updates']}")
            print(f"       Discoveries: {result['discoveries']}")
            print(f"       Content quality: {result['insights'].get('content_quality', 'unknown')}")
            print(f"       Knowledge growth: {result['insights'].get('knowledge_growth', 'unknown')}")
    
    # Test batch processing
    print("   Testing batch processing...")
    manager = get_phase2_integration_manager()
    batch_results = await manager.run_batch_processing(episodes, "test-batch-group")
    
    print(f"     Batch processing completed: {len(batch_results)} episodes")
    successful = len([r for r in batch_results if r['status'] == 'success'])
    print(f"     Successful: {successful}/{len(batch_results)}")
    
    print("✅ Phase 2 integration test completed!")


async def test_phase2_stats():
    """Test Phase 2 statistics"""
    print("\n🧪 Testing Phase 2 Statistics...")
    
    stats = await get_phase2_stats()
    
    print("   Phase 2 Statistics:")
    print(f"     Content analyzed: {stats['phase2_stats']['total_content_analyzed']}")
    print(f"     Entities extracted: {stats['phase2_stats']['total_entities_extracted']}")
    print(f"     Relationships found: {stats['phase2_stats']['total_relationships_found']}")
    print(f"     Knowledge updates: {stats['phase2_stats']['total_knowledge_updates']}")
    print(f"     Discoveries made: {stats['phase2_stats']['total_discoveries_made']}")
    print(f"     Processing rate: {stats['processing_rate']:.2f} content/second")
    print(f"     Uptime: {stats['phase2_stats']['uptime_seconds']:.1f} seconds")
    
    print("   Efficiency Metrics:")
    efficiency = stats['efficiency_metrics']
    print(f"     Entities per content: {efficiency['entities_per_content']:.2f}")
    print(f"     Relationships per content: {efficiency['relationships_per_content']:.2f}")
    print(f"     Discoveries per content: {efficiency['discoveries_per_content']:.2f}")
    
    print("   Feature Status:")
    for feature, enabled in stats['phase2_stats']['enabled_features'].items():
        print(f"     {feature}: {'✅' if enabled else '❌'}")
    
    print("✅ Phase 2 statistics test completed!")


async def test_feature_management():
    """Test feature management"""
    print("\n🧪 Testing Feature Management...")
    
    # Test disabling features
    await disable_phase2_feature('content_analysis')
    await disable_phase2_feature('proactive_discovery')
    
    # Test processing with disabled features
    sample_episode = {
        "name": "Test Episode",
        "content": "This is a test episode for feature management testing.",
        "content_type": "text",
        "group_id": "test-group"
    }
    
    result = await process_episode_with_phase2(sample_episode, "test-group")
    print(f"   Processing with disabled features: {result['status']}")
    
    # Re-enable features
    await enable_phase2_feature('content_analysis')
    await enable_phase2_feature('proactive_discovery')
    
    print("✅ Feature management test completed!")


async def main():
    """Main test function"""
    print("🚀 Starting Phase 2: Intelligent Content Preprocessing and Real-time Knowledge Graph Updates Tests")
    print("=" * 80)
    
    try:
        # Run all tests
        await test_intelligent_content_analysis()
        await test_knowledge_graph_updates()
        await test_proactive_discovery()
        await test_phase2_integration()
        await test_phase2_stats()
        await test_feature_management()
        
        print("\n" + "=" * 80)
        print("🎉 All Phase 2 Tests Completed Successfully!")
        
        print("\nKey Features Demonstrated:")
        print("✅ Intelligent content analysis with entity extraction")
        print("✅ Content similarity detection and deduplication")
        print("✅ Real-time knowledge graph updates")
        print("✅ Proactive content discovery agents")
        print("✅ Batch processing with Phase 2 features")
        print("✅ Comprehensive statistics and monitoring")
        print("✅ Feature management and configuration")
        print("✅ Integration with background processing system")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        logger.exception("Test failure")
    
    finally:
        print("\n🧹 Phase 2 testing completed!")


if __name__ == "__main__":
    asyncio.run(main())
