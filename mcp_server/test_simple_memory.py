#!/usr/bin/env python3
"""
Simple Memory Access Test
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


async def test_simple_memory():
    """Test simple memory access"""
    print("🔍 Testing Simple Memory Access")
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
        
        # Test search
        results = await graphiti.search(
            query="cursor documentation",
            group_ids=["crawl_cursor-docs-final-test"],
            max_nodes=5
        )
        
        print(f"📊 Search results: {len(results)} nodes found")
        
        for i, result in enumerate(results):
            print(f"\n{i+1}. {result.get('name', 'Unknown')}")
            print(f"   Group: {result.get('group_id', 'Unknown')}")
            print(f"   Type: {result.get('content_type', 'Unknown')}")
        
        # Test getting episodes
        episodes = await graphiti.get_episodes(
            group_id="crawl_cursor-docs-final-test",
            last_n=5
        )
        
        print(f"\n📋 Episodes: {len(episodes)} found")
        
        for i, episode in enumerate(episodes):
            print(f"\n{i+1}. {episode.get('name', 'Unknown')}")
            print(f"   Created: {episode.get('created_at', 'Unknown')}")
        
        print("\n✅ Simple memory access test completed!")
        
    except Exception as e:
        print(f"\n❌ Simple memory access test failed: {e}")
        logger.exception("Simple memory access test failed")


async def main():
    """Main test function"""
    await test_simple_memory()


if __name__ == "__main__":
    asyncio.run(main())
