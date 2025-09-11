#!/usr/bin/env python3
"""
Debug script to isolate recursion issues in Phase 2 and Phase 3 stats
"""

import asyncio
import logging
import sys
import traceback

# Setup logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

async def test_phase2_stats():
    """Test Phase 2 stats in isolation"""
    try:
        print("Testing Phase 2 stats...")
        from phase2_integration import get_phase2_stats
        stats = await get_phase2_stats()
        print(f"Phase 2 stats success: {type(stats)}")
        return True
    except Exception as e:
        print(f"Phase 2 stats error: {e}")
        traceback.print_exc()
        return False

async def test_phase3_stats():
    """Test Phase 3 stats in isolation"""
    try:
        print("Testing Phase 3 stats...")
        from phase3_integration import get_phase3_stats
        stats = await get_phase3_stats()
        print(f"Phase 3 stats success: {type(stats)}")
        return True
    except Exception as e:
        print(f"Phase 3 stats error: {e}")
        traceback.print_exc()
        return False

async def test_components_individually():
    """Test individual components"""
    try:
        print("Testing individual components...")
        
        # Test proactive discovery
        from proactive_discovery import get_proactive_discovery_manager
        discovery_manager = get_proactive_discovery_manager()
        discovery_stats = await discovery_manager.get_discovery_stats()
        print(f"Discovery stats: {type(discovery_stats)}")
        
        # Test knowledge graph updater
        from knowledge_graph_updater import get_knowledge_graph_updater
        kg_updater = get_knowledge_graph_updater()
        kg_stats = await kg_updater.get_knowledge_graph_stats()
        print(f"Knowledge graph stats: {type(kg_stats)}")
        
        return True
    except Exception as e:
        print(f"Component test error: {e}")
        traceback.print_exc()
        return False

async def main():
    """Main test function"""
    print("Starting recursion debug tests...")
    
    # Test individual components first
    await test_components_individually()
    
    # Test Phase 2 stats
    await test_phase2_stats()
    
    # Test Phase 3 stats
    await test_phase3_stats()
    
    print("Debug tests completed.")

if __name__ == "__main__":
    asyncio.run(main())
