# Cursor Optimal Configuration for Graphiti MCP Server

## Overview

This guide provides optimal Cursor settings to work seamlessly with our Graphiti MCP server, leveraging all the advanced features we've implemented.

## 1. MCP Server Configuration

### Enable MCP in Cursor

1. Open Cursor Settings (`Cmd/Ctrl + ,`)
2. Go to "Features" → "Model Context Protocol"
3. Enable MCP and add our server:

```json
{
  "mcpServers": {
    "graphiti-mcp": {
      "command": "docker",
      "args": ["exec", "-i", "mcp_server-graphiti-mcp-1", "uv", "run", "graphiti_mcp_server.py", "--transport", "sse"],
      "env": {
        "NEO4J_URI": "bolt://neo4j:7687",
        "NEO4J_USER": "neo4j",
        "NEO4J_PASSWORD": "demodemo",
        "OPENAI_API_KEY": "${OPENAI_API_KEY}"
      }
    }
  }
}
```

## 2. Cursor Rules Configuration

### Create `.cursorrules` file in your project root

```markdown
# Graphiti MCP Server Integration Rules

## MCP Server Usage

- Always use the Graphiti MCP server for memory operations
- Prefer MCP tools over direct API calls when available
- Use background processing for large operations

## Memory Management

- Use `add_memory` for storing important information
- Use `search_memory_nodes` and `search_memory_facts` for retrieval
- Leverage Phase 1 background processing for non-blocking operations

## Content Analysis

- Use `process_episode_with_intelligent_analysis` for complex content
- Enable Phase 2 features for intelligent preprocessing
- Use Phase 3 analytics for comprehensive insights

## Crawling Operations

- Use `crawl_website` for web content extraction
- Configure appropriate depth and page limits
- Leverage Playwright for JavaScript-heavy sites

## Performance Optimization

- Use batch operations when possible
- Monitor system health with real-time dashboard
- Enable appropriate Phase 2 and Phase 3 features

## Error Handling

- Always check for MCP server availability
- Use fallback mechanisms for critical operations
- Monitor background processing status
```

## 3. Workspace Settings

### VS Code Settings (`.vscode/settings.json`)

```json
{
  "mcp.enabled": true,
  "mcp.autoConnect": true,
  "mcp.retryAttempts": 3,
  "mcp.timeout": 30000,
  "mcp.logLevel": "info",

  "graphiti.mcpServer": {
    "enabled": true,
    "autoStart": true,
    "backgroundProcessing": true,
    "phase2Features": {
      "contentAnalysis": true,
      "knowledgeUpdates": true,
      "proactiveDiscovery": true
    },
    "phase3Features": {
      "analytics": true,
      "monitoring": true,
      "reporting": true
    }
  },

  "files.associations": {
    "*.md": "markdown",
    "*.py": "python",
    "*.json": "json"
  },

  "python.defaultInterpreterPath": "./venv/bin/python",
  "python.terminal.activateEnvironment": true,

  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.organizeImports": true
  }
}
```

## 4. Environment Configuration

### Create `.env` file

```bash
# Graphiti MCP Server Configuration
NEO4J_URI=bolt://neo4j:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=demodemo
OPENAI_API_KEY=your_openai_api_key_here
MODEL_NAME=gpt-4o-mini

# MCP Server Settings
MCP_TRANSPORT=sse
MCP_HOST=0.0.0.0
MCP_PORT=8000

# Phase Configuration
PHASE1_ENABLED=true
PHASE2_ENABLED=true
PHASE3_ENABLED=true

# Background Processing
MAX_WORKERS=4
MAX_QUEUE_SIZE=100
BATCH_SIZE=5

# Performance Tuning
CACHE_TTL=3600
MAX_RETRIES=3
TIMEOUT_SECONDS=60
```

## 5. Docker Compose Optimization

### Update `docker-compose.yml`

```yaml
services:
  neo4j:
    image: neo4j:5.26.0
    ports:
      - '7474:7474'
      - '7687:7687'
    environment:
      - NEO4J_AUTH=neo4j/demodemo
      - NEO4J_server_memory_heap_initial__size=1G
      - NEO4J_server_memory_heap_max__size=2G
      - NEO4J_server_memory_pagecache_size=1G
      - NEO4J_dbms_memory_pagecache_size=1G
    volumes:
      - neo4j_data:/data
      - neo4j_logs:/logs
    healthcheck:
      test: ['CMD', 'wget', '-O', '/dev/null', 'http://localhost:7474']
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 30s

  graphiti-mcp:
    image: zepai/knowledge-graph-mcp:latest
    build:
      context: .
      dockerfile: Dockerfile
    env_file:
      - .env
    depends_on:
      neo4j:
        condition: service_healthy
    environment:
      - NEO4J_URI=bolt://neo4j:7687
      - NEO4J_USER=neo4j
      - NEO4J_PASSWORD=demodemo
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - MODEL_NAME=${MODEL_NAME:-gpt-4o-mini}
      - MCP_TRANSPORT=sse
      - MCP_HOST=0.0.0.0
      - MCP_PORT=8000
    ports:
      - '8000:8000'
    command: ['uv', 'run', 'graphiti_mcp_server.py', '--transport', 'sse']
    restart: unless-stopped
    healthcheck:
      test: ['CMD', 'curl', '-f', 'http://localhost:8000/health']
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 60s

volumes:
  neo4j_data:
  neo4j_logs:
```

## 6. Cursor AI Configuration

### AI Settings in Cursor

```json
{
  "cursor.ai": {
    "enabled": true,
    "model": "gpt-4o-mini",
    "temperature": 0.7,
    "maxTokens": 4000,
    "contextWindow": 128000,
    "mcpIntegration": {
      "enabled": true,
      "autoUse": true,
      "preferMCP": true
    }
  }
}
```

## 7. Keyboard Shortcuts

### Custom Keybindings (`keybindings.json`)

```json
[
  {
    "key": "cmd+shift+m",
    "command": "mcp.graphiti.addMemory",
    "when": "editorTextFocus"
  },
  {
    "key": "cmd+shift+s",
    "command": "mcp.graphiti.searchMemory",
    "when": "editorTextFocus"
  },
  {
    "key": "cmd+shift+c",
    "command": "mcp.graphiti.crawlWebsite",
    "when": "editorTextFocus"
  },
  {
    "key": "cmd+shift+a",
    "command": "mcp.graphiti.generateAnalytics",
    "when": "editorTextFocus"
  },
  {
    "key": "cmd+shift+d",
    "command": "mcp.graphiti.getDashboard",
    "when": "editorTextFocus"
  }
]
```

## 8. Extension Recommendations

### Install these VS Code extensions

```json
{
  "recommendations": [
    "ms-python.python",
    "ms-python.pylint",
    "ms-python.black-formatter",
    "ms-python.isort",
    "ms-toolsai.jupyter",
    "ms-toolsai.vscode-jupyter-cell-tags",
    "ms-toolsai.vscode-jupyter-slideshow",
    "ms-vscode.vscode-json",
    "redhat.vscode-yaml",
    "ms-vscode.vscode-markdown",
    "bradlc.vscode-tailwindcss",
    "esbenp.prettier-vscode",
    "ms-vscode.vscode-typescript-next",
    "ms-vscode.vscode-eslint"
  ]
}
```

## 9. Performance Monitoring

### Create monitoring script (`monitor.py`)

```python
#!/usr/bin/env python3
"""
Graphiti MCP Server Monitoring Script
"""

import asyncio
import requests
import json
from datetime import datetime

async def monitor_mcp_server():
    """Monitor MCP server health and performance"""
    try:
        # Check server health
        response = requests.get('http://localhost:8000/health', timeout=5)
        if response.status_code == 200:
            print(f"✅ MCP Server is healthy at {datetime.now()}")
        else:
            print(f"❌ MCP Server health check failed: {response.status_code}")

        # Check background processing stats
        # This would require implementing a health endpoint

    except Exception as e:
        print(f"❌ MCP Server monitoring failed: {e}")

if __name__ == "__main__":
    asyncio.run(monitor_mcp_server())
```

## 10. Usage Examples

### Example MCP Tool Usage

```python
# Add memory
await mcp.add_memory(
    name="Project Configuration",
    episode_body="Configured Cursor for optimal MCP server integration",
    group_id="cursor-config"
)

# Search memory
results = await mcp.search_memory_nodes(
    query="cursor configuration",
    max_nodes=10
)

# Crawl website
crawl_result = await mcp.crawl_website(
    url="https://docs.cursor.com",
    project_name="cursor-docs",
    max_depth=3,
    max_pages=50
)

# Generate analytics
analytics = await mcp.generate_comprehensive_analytics_report(
    content_data=[{"name": "test", "content": "sample"}]
)
```

## 11. Troubleshooting

### Common Issues and Solutions

1. **MCP Server Not Connecting**:

   - Check Docker containers are running
   - Verify port 8000 is accessible
   - Check environment variables

2. **Memory Operations Failing**:

   - Ensure Neo4j is healthy
   - Check database credentials
   - Verify OpenAI API key

3. **Background Processing Issues**:

   - Check worker status
   - Monitor queue size
   - Review error logs

4. **Performance Issues**:
   - Adjust memory settings
   - Optimize batch sizes
   - Enable caching

## 12. Best Practices

1. **Regular Monitoring**: Use the real-time dashboard to monitor system health
2. **Batch Operations**: Group related operations for better performance
3. **Error Handling**: Always implement proper error handling for MCP operations
4. **Resource Management**: Monitor memory and CPU usage
5. **Data Backup**: Regularly backup Neo4j data
6. **Logging**: Enable comprehensive logging for debugging
7. **Testing**: Test MCP operations before production use

## Conclusion

This configuration ensures optimal integration between Cursor and your Graphiti MCP server, leveraging all the advanced features we've implemented including background processing, intelligent content analysis, and real-time monitoring.
