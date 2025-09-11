#!/usr/bin/env python3
"""
Simple Real Dashboard - Shows actual MCP server data
"""

import asyncio
import json
import requests
from datetime import datetime
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="Graphiti MCP Real Dashboard")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MCP Server configuration
MCP_SERVER_URL = "http://localhost:8000"

async def get_real_mcp_data():
    """Get real data from MCP server by calling the tools directly"""
    try:
        # We'll use the MCP tools directly since we're in the same environment
        import sys
        sys.path.append('.')
        
        # Import the MCP tools
        from graphiti_mcp_server import (
            get_episodes, 
            search_memory_nodes, 
            search_memory_facts,
            get_background_processing_stats,
            get_real_time_monitoring_dashboard,
            get_phase2_statistics,
            get_phase3_statistics
        )
        
        # Get episodes from both groups
        default_episodes = await get_episodes(last_n=10)
        cursor_episodes = await get_episodes(group_id="cursor-docs", last_n=10)
        
        # Combine episodes
        all_episodes = []
        if isinstance(default_episodes, dict) and "episodes" in default_episodes:
            all_episodes.extend(default_episodes["episodes"])
        elif isinstance(default_episodes, list):
            all_episodes.extend(default_episodes)
        
        if isinstance(cursor_episodes, dict) and "episodes" in cursor_episodes:
            all_episodes.extend(cursor_episodes["episodes"])
        elif isinstance(cursor_episodes, list):
            all_episodes.extend(cursor_episodes)
        
        # Get memory stats
        entities_result = await search_memory_nodes("", max_nodes=1000)
        facts_result = await search_memory_facts("", max_facts=1000)
        
        total_entities = 0
        total_relationships = 0
        
        if isinstance(entities_result, dict) and "nodes" in entities_result:
            total_entities = len(entities_result["nodes"])
        elif isinstance(entities_result, list):
            total_entities = len(entities_result)
            
        if isinstance(facts_result, dict) and "facts" in facts_result:
            total_relationships = len(facts_result["facts"])
        elif isinstance(facts_result, list):
            total_relationships = len(facts_result)
        
        # Get other data
        background_stats = await get_background_processing_stats()
        monitoring_data = await get_real_time_monitoring_dashboard()
        phase2_stats = await get_phase2_statistics()
        phase3_stats = await get_phase3_statistics()
        
        return {
            "memory": {
                "total_episodes": len(all_episodes),
                "total_entities": total_entities,
                "total_relationships": total_relationships,
                "recent_episodes": all_episodes[:5]  # Show last 5 episodes
            },
            "background_processing": background_stats if isinstance(background_stats, dict) else {
                "queue_size": 0,
                "processed_today": 0,
                "active_workers": 0,
                "uptime_seconds": 0,
                "status": "unknown"
            },
            "phase2": phase2_stats if isinstance(phase2_stats, dict) else {},
            "phase3": phase3_stats if isinstance(phase3_stats, dict) else {},
            "monitoring": monitoring_data if isinstance(monitoring_data, dict) else {
                "system_health": {"status": "unknown", "score": 0},
                "metrics": {},
                "alerts": {"total_active": 0, "by_severity": {}}
            },
            "timestamp": datetime.now().isoformat(),
            "status": "healthy",
            "data_source": "real_mcp_server"
        }
    except Exception as e:
        return {
            "error": str(e),
            "timestamp": datetime.now().isoformat(),
            "status": "error",
            "data_source": "real_mcp_server"
        }

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    """Main dashboard page"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Graphiti MCP Real Dashboard</title>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
            .container { max-width: 1200px; margin: 0 auto; }
            .card { background: white; padding: 20px; margin: 10px 0; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            .header { text-align: center; color: #333; }
            .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; }
            .stat { text-align: center; padding: 15px; background: #e3f2fd; border-radius: 5px; }
            .stat-number { font-size: 2em; font-weight: bold; color: #1976d2; }
            .stat-label { color: #666; margin-top: 5px; }
            .episode { background: #f9f9f9; padding: 10px; margin: 5px 0; border-left: 3px solid #4caf50; }
            .error { color: #f44336; background: #ffebee; padding: 10px; border-radius: 5px; }
            .success { color: #4caf50; background: #e8f5e8; padding: 10px; border-radius: 5px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1 class="header">🧠 Graphiti MCP Real Dashboard</h1>
            <div id="content">
                <div class="card">
                    <h2>Loading real data from MCP server...</h2>
                </div>
            </div>
        </div>
        
        <script>
            async function loadData() {
                try {
                    const response = await fetch('/api/mcp-data');
                    const data = await response.json();
                    displayData(data);
                } catch (error) {
                    document.getElementById('content').innerHTML = 
                        '<div class="card error">Error loading data: ' + error.message + '</div>';
                }
            }
            
            function displayData(data) {
                if (data.error) {
                    document.getElementById('content').innerHTML = 
                        '<div class="card error">Error: ' + data.error + '</div>';
                    return;
                }
                
                const html = `
                    <div class="card">
                        <h2>📊 Memory Statistics</h2>
                        <div class="stats">
                            <div class="stat">
                                <div class="stat-number">${data.memory.total_episodes}</div>
                                <div class="stat-label">Total Episodes</div>
                            </div>
                            <div class="stat">
                                <div class="stat-number">${data.memory.total_entities}</div>
                                <div class="stat-label">Total Entities</div>
                            </div>
                            <div class="stat">
                                <div class="stat-number">${data.memory.total_relationships}</div>
                                <div class="stat-label">Total Relationships</div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="card">
                        <h2>📝 Recent Episodes</h2>
                        ${data.memory.recent_episodes.map(episode => `
                            <div class="episode">
                                <strong>${episode.name || 'Unnamed Episode'}</strong>
                                <br><small>Group: ${episode.group_id || 'default'} | Source: ${episode.source || 'unknown'}</small>
                                <br><small>Created: ${new Date(episode.created_at || episode.timestamp).toLocaleString()}</small>
                                <br><div style="margin-top: 5px; font-size: 0.9em; color: #666;">
                                    ${(episode.content || '').substring(0, 200)}${(episode.content || '').length > 200 ? '...' : ''}
                                </div>
                            </div>
                        `).join('')}
                    </div>
                    
                    <div class="card">
                        <h2>⚙️ System Status</h2>
                        <div class="success">
                            Status: ${data.status} | Data Source: ${data.data_source} | 
                            Last Updated: ${new Date(data.timestamp).toLocaleString()}
                        </div>
                    </div>
                `;
                
                document.getElementById('content').innerHTML = html;
            }
            
            // Load data on page load and refresh every 30 seconds
            loadData();
            setInterval(loadData, 30000);
        </script>
    </body>
    </html>
    """

@app.get("/api/mcp-data")
async def get_mcp_data():
    """Get MCP server data"""
    data = await get_real_mcp_data()
    return data

if __name__ == "__main__":
    print("🌐 Starting Graphiti MCP Real Dashboard...")
    print("📊 Dashboard will be available at: http://localhost:8080")
    print("🔄 Auto-refresh every 30 seconds")
    print("🔗 MCP Server should be running on: http://localhost:8000")
    print("✨ This dashboard shows REAL MCP server data!")
    
    uvicorn.run(app, host="0.0.0.0", port=8080)
