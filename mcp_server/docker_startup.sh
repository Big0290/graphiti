#!/bin/bash

# Start MCP server in background
echo "🚀 Starting Graphiti MCP Server..."
/usr/local/bin/uv run graphiti_mcp_server.py &
MCP_PID=$!

# Wait for MCP server to be ready
echo "⏳ Waiting for MCP server to initialize..."
sleep 10

# Start dashboard
echo "🌐 Starting Graphiti Dashboard..."
/usr/local/bin/uv run http_dashboard.py &
DASHBOARD_PID=$!

# Function to handle shutdown
cleanup() {
    echo "🛑 Shutting down services..."
    kill $MCP_PID $DASHBOARD_PID 2>/dev/null
    exit 0
}

# Set up signal handlers
trap cleanup SIGTERM SIGINT

echo "✅ Both services are running:"
echo "   📡 MCP Server: http://localhost:8000"
echo "   📊 Dashboard: http://localhost:8080"
echo "   Press Ctrl+C to stop both services"

# Wait for any process to exit
wait
