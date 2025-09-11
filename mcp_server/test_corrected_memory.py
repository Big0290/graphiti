#!/usr/bin/env python3
"""
Corrected Memory Access Test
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


async def test_corrected_memory():
    """Test corrected memory access"""
    print("🔍 Testing Corrected Memory Access")
    print("=" * 40)
    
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
            print(f"\n{i+1}. Entity: {result.entity_name}")
            print(f"   Type: {result.entity_type}")
            print(f"   Group: {result.group_id}")
            print(f"   Created: {result.created_at}")
        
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
        
        print("\n✅ Corrected memory access test completed!")
        
    except Exception as e:
        print(f"\n❌ Corrected memory access test failed: {e}")
        logger.exception("Corrected memory access test failed")


async def main():
    """Main test function"""
    await test_corrected_memory()


if __name__ == "__main__":
    asyncio.run(main())
