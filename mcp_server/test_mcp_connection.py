#!/usr/bin/env python3
"""
Test MCP Server Connection
Quick test to verify MCP server is working properly
"""

import asyncio
import requests
import json
from datetime import datetime

async def test_mcp_connection():
    """Test MCP server connection and basic functionality"""
    print("🔍 Testing MCP Server Connection")
    print("=" * 40)
    
    # Test 1: Check if server is running
    try:
        response = requests.get('http://localhost:8000/health', timeout=5)
        if response.status_code == 200:
            print("✅ MCP Server is running and accessible")
        else:
            print(f"❌ MCP Server health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to MCP server: {e}")
        print("💡 Make sure Docker containers are running:")
        print("   docker ps")
        print("   docker logs mcp_server-graphiti-mcp-1")
        return False
    
    # Test 2: Check Docker containers
    print("\n🐳 Checking Docker containers...")
    try:
        import subprocess
        result = subprocess.run(['docker', 'ps'], capture_output=True, text=True)
        if 'mcp_server-graphiti-mcp-1' in result.stdout:
            print("✅ Graphiti MCP container is running")
        else:
            print("❌ Graphiti MCP container not found")
            return False
            
        if 'mcp_server-neo4j-1' in result.stdout:
            print("✅ Neo4j container is running")
        else:
            print("❌ Neo4j container not found")
            return False
    except Exception as e:
        print(f"⚠️  Could not check Docker containers: {e}")
    
    # Test 3: Check if we can access the data
    print("\n📊 Checking data access...")
    try:
        from graphiti_core.graphiti import Graphiti
        
        graphiti = Graphiti(
            uri="bolt://neo4j:7687",
            user="neo4j",
            password="demodemo"
        )
        
        # Try to search for existing data
        results = await graphiti.search(
            query="cursor",
            num_results=3
        )
        
        if results:
            print(f"✅ Found {len(results)} cursor-related entities")
            print("   Sample entities:")
            for i, result in enumerate(results[:3]):
                print(f"   {i+1}. {result.name}: {result.fact[:50]}...")
        else:
            print("⚠️  No cursor-related data found (this is normal for a fresh setup)")
        
        print("✅ Graphiti client connection successful")
        
    except Exception as e:
        print(f"❌ Graphiti client test failed: {e}")
        return False
    
    print("\n" + "=" * 40)
    print("🎉 MCP Server connection test completed successfully!")
    print("\n📋 Your MCP server is ready to use with Cursor!")
    print("\n🔧 Next steps:")
    print("1. Add the MCP configuration to Cursor settings")
    print("2. Restart Cursor")
    print("3. Test MCP tools in Cursor")
    
    return True

async def main():
    """Main test function"""
    success = await test_mcp_connection()
    if not success:
        print("\n❌ MCP server test failed. Please check the issues above.")
        exit(1)

if __name__ == "__main__":
    asyncio.run(main())
