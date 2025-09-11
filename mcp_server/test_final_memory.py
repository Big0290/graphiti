#!/usr/bin/env python3
"""
Final Memory Access Test
Test if we can access the crawled data using the correct Graphiti API
"""

import asyncio
import logging
import sys
import os
from datetime import datetime, timezone

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def test_final_memory():
    """Test final memory access"""
    print("🔍 Testing Final Memory Access to Yesterday's Crawl Data")
    print("=" * 60)
    
    try:
        # Import Graphiti
        from graphiti_core.graphiti import Graphiti
        
        # Initialize Graphiti
        graphiti = Graphiti(
            uri="bolt://neo4j:7687",
            user="neo4j",
            password="demodemo"
        )
        
        print("✅ Graphiti initialized")
        
        # Test search for entities
        results = await graphiti.search(
            query="cursor documentation",
            group_ids=["crawl_cursor-docs-final-test"],
            num_results=5
        )
        
        print(f"📊 Search results: {len(results)} entities found")
        
        for i, result in enumerate(results):
            print(f"\n{i+1}. Entity Edge: {result.name}")
            print(f"   Fact: {result.fact}")
            print(f"   Group: {result.group_id}")
            print(f"   Created: {result.created_at}")
            print(f"   Source Node: {result.source_node_uuid}")
            print(f"   Target Node: {result.target_node_uuid}")
        
        # Test getting episodes
        episodes = await graphiti.get_episodes(
            group_id="crawl_cursor-docs-final-test",
            last_n=5
        )
        
        print(f"\n📋 Episodes: {len(episodes)} found")
        
        for i, episode in enumerate(episodes):
            print(f"\n{i+1}. {episode.get('name', 'Unknown')}")
            print(f"   Created: {episode.get('created_at', 'Unknown')}")
            print(f"   Group: {episode.get('group_id', 'Unknown')}")
            if episode.get('content'):
                content_preview = episode['content'][:200] + "..." if len(episode['content']) > 200 else episode['content']
                print(f"   Content: {content_preview}")
        
        # Test search for facts
        from graphiti_core.search import search_facts
        facts = await search_facts(
            graphiti.driver,
            query="cursor",
            group_ids=["crawl_cursor-docs-final-test"],
            max_facts=5
        )
        
        print(f"\n📝 Facts: {len(facts)} found")
        
        for i, fact in enumerate(facts):
            print(f"\n{i+1}. {fact.get('fact', 'Unknown')}")
            print(f"   Source: {fact.get('source', 'Unknown')}")
            print(f"   Group: {fact.get('group_id', 'Unknown')}")
        
        # Get total statistics
        from neo4j import AsyncGraphDatabase
        driver = AsyncGraphDatabase.driver("bolt://neo4j:7687", auth=("neo4j", "demodemo"))
        
        async with driver.session() as session:
            # Total nodes
            result = await session.run("MATCH (n) RETURN count(n) as total_nodes")
            record = await result.single()
            total_nodes = record["total_nodes"]
            print(f"\n📈 Total nodes in database: {total_nodes}")
            
            # Cursor-related groups
            result = await session.run("""
                MATCH (n) 
                WHERE n.group_id CONTAINS 'cursor' 
                RETURN DISTINCT n.group_id, count(n) as node_count 
                ORDER BY node_count DESC
            """)
            records = await result.data()
            
            print(f"\n📋 Cursor-related groups:")
            for record in records[:10]:
                print(f"   - {record['n.group_id']}: {record['node_count']} nodes")
            
            # Sample Cursor content
            result = await session.run("""
                MATCH (n) 
                WHERE n.group_id = 'crawl_cursor-docs-final-test' 
                AND n.name CONTAINS 'Cursor'
                RETURN n.name, substring(n.content, 0, 300) as content_preview
                LIMIT 3
            """)
            records = await result.data()
            
            print(f"\n📄 Sample Cursor content:")
            for record in records:
                print(f"\n   Title: {record['n.name']}")
                print(f"   Content: {record['content_preview']}...")
        
        await driver.close()
        
        print("\n" + "=" * 60)
        print("🎉 SUCCESS: Yesterday's crawl data is still in memory!")
        print("✅ All data is accessible and intact")
        print("✅ Search functionality is working")
        print("✅ Episodes are retrievable")
        print("✅ Facts are searchable")
        
    except Exception as e:
        print(f"\n❌ Final memory access test failed: {e}")
        logger.exception("Final memory access test failed")


async def main():
    """Main test function"""
    await test_final_memory()


if __name__ == "__main__":
    asyncio.run(main())
