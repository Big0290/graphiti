#!/usr/bin/env python3
"""
HTTP Dashboard - Calls MCP server via HTTP requests
"""

import asyncio
import json
import requests
from datetime import datetime
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="Graphiti MCP HTTP Dashboard")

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

async def call_mcp_tool(tool_name: str, params: dict = None):
    """Call an MCP tool directly since we're in the same Docker container"""
    try:
        # Import MCP tools directly since we're in the same environment
        if tool_name == "get_episodes":
            from graphiti_mcp_server import get_episodes
            return await get_episodes(**params or {})
        elif tool_name == "search_memory_nodes":
            from graphiti_mcp_server import search_memory_nodes
            return await search_memory_nodes(**params or {})
        elif tool_name == "search_memory_facts":
            from graphiti_mcp_server import search_memory_facts
            return await search_memory_facts(**params or {})
        elif tool_name == "get_background_processing_stats":
            from graphiti_mcp_server import get_background_processing_stats
            return await get_background_processing_stats()
        elif tool_name == "get_real_time_monitoring_dashboard":
            from graphiti_mcp_server import get_real_time_monitoring_dashboard
            return await get_real_time_monitoring_dashboard()
        elif tool_name == "get_phase2_statistics":
            from graphiti_mcp_server import get_phase2_statistics
            return await get_phase2_statistics()
        elif tool_name == "get_phase3_statistics":
            from graphiti_mcp_server import get_phase3_statistics
            return await get_phase3_statistics()
        elif tool_name == "add_memory":
            from graphiti_mcp_server import add_memory
            return await add_memory(**params or {})
        else:
            return {"error": f"Unknown tool: {tool_name}"}
    except Exception as e:
        print(f"Error calling MCP tool {tool_name}: {e}")
        return {"error": str(e)}

async def get_real_mcp_data():
    """Get real data from MCP server"""
    try:
        # Get episodes from all groups
        default_episodes = await call_mcp_tool("get_episodes", {"last_n": 10})
        cursor_episodes = await call_mcp_tool("get_episodes", {"group_id": "cursor-docs", "last_n": 10})
        sample_episodes = await call_mcp_tool("get_episodes", {"group_id": "sample-project", "last_n": 10})
        
        # Combine episodes
        all_episodes = []
        if isinstance(default_episodes, dict) and "episodes" in default_episodes:
            all_episodes.extend(default_episodes["episodes"])
        elif isinstance(default_episodes, list):
            all_episodes.extend(default_episodes)
        elif isinstance(default_episodes, dict) and "name" in default_episodes:
            # Single episode object
            all_episodes.append(default_episodes)
        
        if isinstance(cursor_episodes, dict) and "episodes" in cursor_episodes:
            all_episodes.extend(cursor_episodes["episodes"])
        elif isinstance(cursor_episodes, list):
            all_episodes.extend(cursor_episodes)
        elif isinstance(cursor_episodes, dict) and "name" in cursor_episodes:
            # Single episode object
            all_episodes.append(cursor_episodes)
            
        if isinstance(sample_episodes, dict) and "episodes" in sample_episodes:
            all_episodes.extend(sample_episodes["episodes"])
        elif isinstance(sample_episodes, list):
            all_episodes.extend(sample_episodes)
        elif isinstance(sample_episodes, dict) and "name" in sample_episodes:
            # Single episode object
            all_episodes.append(sample_episodes)
        
        # Get memory stats
        entities_result = await call_mcp_tool("search_memory_nodes", {"query": "", "max_nodes": 1000})
        facts_result = await call_mcp_tool("search_memory_facts", {"query": "", "max_facts": 1000})
        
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
        background_stats = await call_mcp_tool("get_background_processing_stats")
        monitoring_data = await call_mcp_tool("get_real_time_monitoring_dashboard")
        phase2_stats = await call_mcp_tool("get_phase2_statistics")
        phase3_stats = await call_mcp_tool("get_phase3_statistics")
        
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
            .header { text-align: center; color: #333; margin-bottom: 30px; }
            .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; }
            .stat { text-align: center; padding: 15px; background: #e3f2fd; border-radius: 5px; }
            .stat-number { font-size: 2em; font-weight: bold; color: #1976d2; }
            .stat-label { color: #666; margin-top: 5px; }
            .episode { background: #f9f9f9; padding: 10px; margin: 5px 0; border-left: 3px solid #4caf50; }
            .error { color: #f44336; background: #ffebee; padding: 10px; border-radius: 5px; }
            .success { color: #4caf50; background: #e8f5e8; padding: 10px; border-radius: 5px; }
            .actions { display: flex; gap: 10px; margin: 20px 0; flex-wrap: wrap; }
            .btn { padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; font-size: 14px; }
            .btn-primary { background: #1976d2; color: white; }
            .btn-success { background: #4caf50; color: white; }
            .btn-warning { background: #ff9800; color: white; }
            .btn-info { background: #2196f3; color: white; }
            .btn:hover { opacity: 0.8; }
            .form-group { margin: 10px 0; }
            .form-group label { display: block; margin-bottom: 5px; font-weight: bold; }
            .form-group input, .form-group textarea, .form-group select { 
                width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; 
            }
            .modal { display: none; position: fixed; z-index: 1000; left: 0; top: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5); }
            .modal-content { background: white; margin: 5% auto; padding: 20px; border-radius: 8px; width: 80%; max-width: 600px; }
            .close { color: #aaa; float: right; font-size: 28px; font-weight: bold; cursor: pointer; }
            .close:hover { color: black; }
            .tabs { display: flex; border-bottom: 1px solid #ddd; margin-bottom: 20px; }
            .tab { padding: 10px 20px; cursor: pointer; border-bottom: 2px solid transparent; }
            .tab.active { border-bottom-color: #1976d2; color: #1976d2; }
            .tab-content { display: none; }
            .tab-content.active { display: block; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1 class="header">🧠 Graphiti MCP Real Dashboard</h1>
            
            <div class="actions">
                <button class="btn btn-primary" onclick="showAddMemoryModal()">➕ Add Memory</button>
                <button class="btn btn-success" onclick="exportData('json')">📄 Export JSON</button>
                <button class="btn btn-warning" onclick="exportData('csv')">📊 Export CSV</button>
                <button class="btn btn-info" onclick="refreshData()">🔄 Refresh Data</button>
                <button class="btn btn-primary" onclick="showSearchModal()">🔍 Search Memory</button>
            </div>
            
            <div class="tabs">
                <div class="tab active" onclick="switchTab('overview')">Overview</div>
                <div class="tab" onclick="switchTab('memory')">Memory</div>
                <div class="tab" onclick="switchTab('processing')">Processing</div>
                <div class="tab" onclick="switchTab('analytics')">Analytics</div>
                <div class="tab" onclick="switchTab('actions')">Actions</div>
            </div>
            
            <div id="content">
                <div class="card">
                    <h2>Loading real data from MCP server...</h2>
                </div>
            </div>
        </div>
        
        <!-- Add Memory Modal -->
        <div id="addMemoryModal" class="modal">
            <div class="modal-content">
                <span class="close" onclick="closeModal('addMemoryModal')">&times;</span>
                <h2>Add New Memory</h2>
                <form id="addMemoryForm">
                    <div class="form-group">
                        <label for="memoryName">Name:</label>
                        <input type="text" id="memoryName" required>
                    </div>
                    <div class="form-group">
                        <label for="memoryContent">Content:</label>
                        <textarea id="memoryContent" rows="4" required></textarea>
                    </div>
                    <div class="form-group">
                        <label for="memoryGroup">Group ID:</label>
                        <input type="text" id="memoryGroup" value="default">
                    </div>
                    <div class="form-group">
                        <label for="memorySource">Source:</label>
                        <input type="text" id="memorySource" value="manual">
                    </div>
                    <button type="submit" class="btn btn-primary">Add Memory</button>
                </form>
            </div>
        </div>
        
        <!-- Search Modal -->
        <div id="searchModal" class="modal">
            <div class="modal-content">
                <span class="close" onclick="closeModal('searchModal')">&times;</span>
                <h2>Search Memory</h2>
                <div class="form-group">
                    <label for="searchQuery">Search Query:</label>
                    <input type="text" id="searchQuery" placeholder="Enter search term...">
                </div>
                <button class="btn btn-primary" onclick="performSearch()">Search</button>
                <div id="searchResults" style="margin-top: 20px;"></div>
            </div>
        </div>
        
        <script>
            let currentData = null;
            
            async function loadData() {
                try {
                    const response = await fetch('/api/mcp-data');
                    const data = await response.json();
                    currentData = data;
                    displayData(data);
                } catch (error) {
                    document.getElementById('content').innerHTML = 
                        '<div class="card error">Error loading data: ' + error.message + '</div>';
                }
            }
            
            function switchTab(tabName) {
                // Hide all tab contents
                document.querySelectorAll('.tab-content').forEach(content => {
                    content.classList.remove('active');
                });
                
                // Remove active class from all tabs
                document.querySelectorAll('.tab').forEach(tab => {
                    tab.classList.remove('active');
                });
                
                // Show selected tab content
                document.getElementById(tabName + 'Content').classList.add('active');
                
                // Add active class to clicked tab
                event.target.classList.add('active');
            }
            
            function displayData(data) {
                if (data.error) {
                    document.getElementById('content').innerHTML = 
                        '<div class="card error">Error: ' + data.error + '</div>';
                    return;
                }
                
                const html = `
                    <div id="overviewContent" class="tab-content active">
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
                            ${data.memory.recent_episodes.length > 0 ? data.memory.recent_episodes.map(episode => `
                                <div class="episode">
                                    <strong>${episode.name || 'Unnamed Episode'}</strong>
                                    <br><small>Group: ${episode.group_id || 'default'} | Source: ${episode.source || 'unknown'}</small>
                                    <br><small>Created: ${new Date(episode.created_at || episode.timestamp).toLocaleString()}</small>
                                    <br><div style="margin-top: 5px; font-size: 0.9em; color: #666;">
                                        ${(episode.content || '').substring(0, 200)}${(episode.content || '').length > 200 ? '...' : ''}
                                    </div>
                                </div>
                            `).join('') : '<p>No episodes found. Add some memories to get started!</p>'}
                        </div>
                        
                        <div class="card">
                            <h2>⚙️ System Status</h2>
                            <div class="success">
                                Status: ${data.status} | Data Source: ${data.data_source} | 
                                Last Updated: ${new Date(data.timestamp).toLocaleString()}
                            </div>
                        </div>
                    </div>
                    
                    <div id="memoryContent" class="tab-content">
                        <div class="card">
                            <h2>🧠 Memory Management</h2>
                            <p>Total Episodes: <strong>${data.memory.total_episodes}</strong></p>
                            <p>Total Entities: <strong>${data.memory.total_entities}</strong></p>
                            <p>Total Relationships: <strong>${data.memory.total_relationships}</strong></p>
                        </div>
                    </div>
                    
                    <div id="processingContent" class="tab-content">
                        <div class="card">
                            <h2>⚙️ Background Processing</h2>
                            <pre>${JSON.stringify(data.background_processing, null, 2)}</pre>
                        </div>
                    </div>
                    
                    <div id="analyticsContent" class="tab-content">
                        <div class="card">
                            <h2>📈 Phase 2 Analytics</h2>
                            <pre>${JSON.stringify(data.phase2, null, 2)}</pre>
                        </div>
                        <div class="card">
                            <h2>📊 Phase 3 Analytics</h2>
                            <pre>${JSON.stringify(data.phase3, null, 2)}</pre>
                        </div>
                    </div>
                    
                    <div id="actionsContent" class="tab-content">
                        <div class="card">
                            <h2>🎯 Available Actions</h2>
                            <div class="actions">
                                <button class="btn btn-primary" onclick="showAddMemoryModal()">Add Memory</button>
                                <button class="btn btn-success" onclick="exportData('json')">Export JSON</button>
                                <button class="btn btn-warning" onclick="exportData('csv')">Export CSV</button>
                                <button class="btn btn-info" onclick="showSearchModal()">Search Memory</button>
                            </div>
                        </div>
                    </div>
                `;
                
                document.getElementById('content').innerHTML = html;
            }
            
            function showAddMemoryModal() {
                document.getElementById('addMemoryModal').style.display = 'block';
            }
            
            function showSearchModal() {
                document.getElementById('searchModal').style.display = 'block';
            }
            
            function closeModal(modalId) {
                document.getElementById(modalId).style.display = 'none';
            }
            
            async function addMemory() {
                const form = document.getElementById('addMemoryForm');
                const formData = new FormData(form);
                
                const memoryData = {
                    name: document.getElementById('memoryName').value,
                    episode_body: document.getElementById('memoryContent').value,
                    group_id: document.getElementById('memoryGroup').value,
                    source: document.getElementById('memorySource').value
                };
                
                try {
                    const response = await fetch('/api/add-memory', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(memoryData)
                    });
                    
                    const result = await response.json();
                    if (result.success) {
                        alert('Memory added successfully!');
                        closeModal('addMemoryModal');
                        form.reset();
                        loadData(); // Refresh data
                    } else {
                        alert('Error adding memory: ' + result.error);
                    }
                } catch (error) {
                    alert('Error adding memory: ' + error.message);
                }
            }
            
            async function performSearch() {
                const query = document.getElementById('searchQuery').value;
                if (!query) return;
                
                try {
                    const response = await fetch(`/api/search-memory?query=${encodeURIComponent(query)}`);
                    const results = await response.json();
                    
                    const resultsHtml = results.map(result => `
                        <div class="episode">
                            <strong>${result.name || 'Unnamed'}</strong>
                            <br><small>Type: ${result.type || 'Unknown'}</small>
                            <br><div style="margin-top: 5px; font-size: 0.9em; color: #666;">
                                ${(result.summary || result.content || '').substring(0, 200)}...
                            </div>
                        </div>
                    `).join('');
                    
                    document.getElementById('searchResults').innerHTML = 
                        resultsHtml || '<p>No results found.</p>';
                } catch (error) {
                    document.getElementById('searchResults').innerHTML = 
                        '<div class="error">Error searching: ' + error.message + '</div>';
                }
            }
            
            function exportData(format) {
                if (!currentData) {
                    alert('No data to export. Please refresh the page first.');
                    return;
                }
                
                let dataStr, mimeType, filename;
                
                if (format === 'json') {
                    dataStr = JSON.stringify(currentData, null, 2);
                    mimeType = 'application/json';
                    filename = 'graphiti-data.json';
                } else if (format === 'csv') {
                    // Convert to CSV format
                    const episodes = currentData.memory.recent_episodes || [];
                    const csvData = episodes.map(ep => ({
                        name: ep.name || '',
                        group_id: ep.group_id || '',
                        source: ep.source || '',
                        created_at: ep.created_at || ep.timestamp || '',
                        content: (ep.content || '').substring(0, 100)
                    }));
                    
                    const headers = ['name', 'group_id', 'source', 'created_at', 'content'];
                    const csvContent = [
                        headers.join(','),
                        ...csvData.map(row => headers.map(header => `"${(row[header] || '').toString().replace(/"/g, '""')}"`).join(','))
                    ].join('\\n');
                    
                    dataStr = csvContent;
                    mimeType = 'text/csv';
                    filename = 'graphiti-data.csv';
                }
                
                const blob = new Blob([dataStr], { type: mimeType });
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = filename;
                a.click();
                URL.revokeObjectURL(url);
            }
            
            function refreshData() {
                loadData();
            }
            
            // Event listeners
            document.getElementById('addMemoryForm').addEventListener('submit', function(e) {
                e.preventDefault();
                addMemory();
            });
            
            // Close modals when clicking outside
            window.onclick = function(event) {
                const modals = document.querySelectorAll('.modal');
                modals.forEach(modal => {
                    if (event.target === modal) {
                        modal.style.display = 'none';
                    }
                });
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

@app.post("/api/add-memory")
async def add_memory(request: Request):
    """Add a new memory episode"""
    try:
        data = await request.json()
        
        # Call the MCP add_memory tool
        result = await call_mcp_tool("add_memory", {
            "name": data.get("name"),
            "episode_body": data.get("episode_body"),
            "group_id": data.get("group_id", "default"),
            "source": data.get("source", "manual"),
            "source_description": "Added via dashboard"
        })
        
        return {"success": True, "result": result}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/api/search-memory")
async def search_memory(query: str):
    """Search memory nodes and facts"""
    try:
        # Search both nodes and facts
        nodes_result = await call_mcp_tool("search_memory_nodes", {"query": query, "max_nodes": 10})
        facts_result = await call_mcp_tool("search_memory_facts", {"query": query, "max_facts": 10})
        
        # Combine results
        results = []
        if isinstance(nodes_result, list):
            results.extend(nodes_result)
        if isinstance(facts_result, list):
            results.extend(facts_result)
            
        return results
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    print("🌐 Starting Graphiti MCP HTTP Dashboard...")
    print("📊 Dashboard will be available at: http://localhost:8080")
    print("🔄 Auto-refresh every 30 seconds")
    print("🔗 MCP Server should be running on: http://localhost:8000")
    print("✨ This dashboard shows REAL MCP server data!")
    
    uvicorn.run(app, host="0.0.0.0", port=8080)
