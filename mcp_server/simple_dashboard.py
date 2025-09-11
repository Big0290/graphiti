#!/usr/bin/env python3
"""
Simple web dashboard for Graphiti MCP Server
Run this to access a web-based dashboard
"""

import asyncio
import json
import requests
from datetime import datetime
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="Graphiti MCP Dashboard")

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

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    """Main dashboard page"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Graphiti MCP Dashboard</title>
        <meta http-equiv="refresh" content="30">
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
            .container { max-width: 1200px; margin: 0 auto; }
            .card { background: white; padding: 20px; margin: 10px 0; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            .status { padding: 10px; border-radius: 4px; margin: 10px 0; }
            .healthy { background: #d4edda; color: #155724; }
            .warning { background: #fff3cd; color: #856404; }
            .error { background: #f8d7da; color: #721c24; }
            .metric { display: inline-block; margin: 10px; padding: 10px; background: #e9ecef; border-radius: 4px; }
            .metric-value { font-size: 24px; font-weight: bold; }
            .metric-label { font-size: 12px; color: #666; }
            .loading { color: #666; font-style: italic; }
            .error-msg { color: #dc3545; background: #f8d7da; padding: 10px; border-radius: 4px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🚀 Graphiti MCP Server Dashboard</h1>
            <p>Last updated: """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """</p>
            
            <div class="card">
                <h2>📊 System Status</h2>
                <div id="status" class="loading">Loading system status...</div>
            </div>
            
            <div class="card">
                <h2>📈 Server Information</h2>
                <div id="server-info" class="loading">Loading server information...</div>
            </div>
            
            <div class="card">
                <h2>🔧 Quick Actions</h2>
                <p>
                    <a href="/api/status" target="_blank">📊 System Status (JSON)</a> |
                    <a href="/api/server-info" target="_blank">📈 Server Info (JSON)</a> |
                    <a href="/api/health" target="_blank">❤️ Health Check (JSON)</a>
                </p>
            </div>
            
            <div class="card">
                <h2>📝 Instructions</h2>
                <p><strong>To use the full MCP functionality:</strong></p>
                <ol>
                    <li>Use the MCP tools in Cursor (recommended)</li>
                    <li>Or connect via MCP client to <code>localhost:8000</code></li>
                    <li>This dashboard shows basic server status only</li>
                </ol>
                <p><strong>Available MCP Tools:</strong></p>
                <ul>
                    <li>Memory operations (add, search, manage)</li>
                    <li>Real-time monitoring</li>
                    <li>Analytics and reporting</li>
                    <li>Phase 2/3 features</li>
                    <li>Background processing</li>
                </ul>
            </div>
        </div>
        
        <script>
            // Auto-refresh every 30 seconds
            setTimeout(() => location.reload(), 30000);
            
            // Load data on page load
            loadStatus();
            loadServerInfo();
            
            async function loadStatus() {
                try {
                    const response = await fetch('/api/status');
                    const data = await response.json();
                    const statusDiv = document.getElementById('status');
                    
                    if (data.mcp_server === 'accessible') {
                        statusDiv.className = 'status healthy';
                        statusDiv.textContent = '✅ MCP Server is accessible and running';
                    } else {
                        statusDiv.className = 'status error';
                        statusDiv.textContent = '❌ MCP Server is not accessible';
                    }
                } catch (error) {
                    const statusDiv = document.getElementById('status');
                    statusDiv.className = 'status error';
                    statusDiv.textContent = '❌ Error loading status: ' + error.message;
                }
            }
            
            async function loadServerInfo() {
                try {
                    const response = await fetch('/api/server-info');
                    const data = await response.json();
                    const infoDiv = document.getElementById('server-info');
                    
                    infoDiv.innerHTML = `
                        <p><strong>Name:</strong> ${data.name}</p>
                        <p><strong>Version:</strong> ${data.version}</p>
                        <p><strong>MCP Server URL:</strong> ${data.mcp_server_url}</p>
                        <p><strong>Dashboard URL:</strong> ${data.dashboard_url}</p>
                        <p><strong>Features:</strong> ${data.features.join(', ')}</p>
                    `;
                } catch (error) {
                    const infoDiv = document.getElementById('server-info');
                    infoDiv.className = 'error-msg';
                    infoDiv.textContent = 'Error loading server info: ' + error.message;
                }
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html)

@app.get("/api/status")
async def api_status():
    """API endpoint for system status"""
    try:
        # Check if MCP server is running
        response = requests.get(f"{MCP_SERVER_URL}/", timeout=5)
        return {
            "status": "success",
            "mcp_server": "running",
            "port": 8000,
            "timestamp": datetime.now().isoformat()
        }
    except requests.exceptions.ConnectionError:
        return {
            "status": "error",
            "mcp_server": "not_accessible",
            "message": "MCP server not accessible on localhost:8000",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }

@app.get("/api/server-info")
async def api_server_info():
    """API endpoint for server information"""
    try:
        # Try to get basic server info
        response = requests.get(f"{MCP_SERVER_URL}/", timeout=5)
        return {
            "status": "success",
            "server_url": MCP_SERVER_URL,
            "server_type": "MCP (Model Context Protocol)",
            "transport": "SSE (Server-Sent Events)",
            "timestamp": datetime.now().isoformat()
        }
    except requests.exceptions.ConnectionError:
        return {
            "status": "error",
            "message": "MCP server not accessible",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }

@app.get("/api/health")
async def api_health():
    """API endpoint for health check"""
    try:
        # Check if MCP server is responding
        response = requests.get(f"{MCP_SERVER_URL}/", timeout=5)
        return {
            "status": "healthy",
            "mcp_server": "accessible",
            "dashboard": "running",
            "timestamp": datetime.now().isoformat()
        }
    except requests.exceptions.ConnectionError:
        return {
            "status": "unhealthy",
            "mcp_server": "not_accessible",
            "dashboard": "running",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }

if __name__ == "__main__":
    print("🌐 Starting Graphiti MCP Dashboard...")
    print("📊 Dashboard will be available at: http://localhost:8080")
    print("🔄 Auto-refresh every 30 seconds")
    print("🔗 MCP Server should be running on: http://localhost:8000")
    print("⚠️  Note: This dashboard shows basic status only. Use MCP tools for full functionality.")
    uvicorn.run(app, host="0.0.0.0", port=8080)