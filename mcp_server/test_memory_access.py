#!/usr/bin/env python3
"""
Test Memory Access
Test if we can access the crawled data from yesterday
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


async def test_memory_access():
    """Test memory access to yesterday's crawl data"""
    print("🔍 Testing Memory Access to Yesterday's Crawl Data")
    print("=" * 60)
    
    try:
        # Import Graphiti client
        from graphiti_core.client import GraphitiClient
        from graphiti_core.utils.maintenance.graph_data_operations import clear_data
        
        # Initialize client
        client = GraphitiClient(
            uri="bolt://neo4j:7687",
            user="neo4j",
            password="demodemo"
        )
        
        print("✅ Graphiti client initialized")
        
        # Test connection
        await client.build_indices_and_constraints()
        print("✅ Connected to Neo4j database")
        
        # Search for Cursor documentation nodes
        from graphiti_core.episodic_node import EpisodicNode
        
        # Get all nodes with 'cursor' in the name
        cursor_nodes = await EpisodicNode.search(
            client.driver,
            query="cursor",
            group_ids=["crawl_cursor-docs-final-test"],
            max_nodes=10
        )
        
        print(f"📊 Found {len(cursor_nodes)} Cursor-related nodes")
        
        # Display some sample nodes
        for i, node in enumerate(cursor_nodes[:5]):
            print(f"\n{i+1}. {node.name}")
            if hasattr(node, 'content') and node.content:
                content_preview = node.content[:200] + "..." if len(node.content) > 200 else node.content
                print(f"   Content: {content_preview}")
            print(f"   Group ID: {node.group_id}")
            print(f"   Created: {node.created_at}")
        
        # Get total node count
        from neo4j import AsyncGraphDatabase
        driver = AsyncGraphDatabase.driver("bolt://neo4j:7687", auth=("neo4j", "demodemo"))
        
        async with driver.session() as session:
            result = await session.run("MATCH (n) RETURN count(n) as total_nodes")
            record = await result.single()
            total_nodes = record["total_nodes"]
            print(f"\n📈 Total nodes in database: {total_nodes}")
            
            # Get Cursor-related groups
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
        
        await driver.close()
        print("\n✅ Memory access test completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Memory access test failed: {e}")
        logger.exception("Memory access test failed")


async def main():
    """Main test function"""
    await test_memory_access()


if __name__ == "__main__":
    asyncio.run(main())
