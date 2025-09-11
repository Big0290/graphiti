#!/usr/bin/env python3
"""
Cursor Optimal Configuration Setup Script
Automatically configures Cursor for optimal MCP server integration
"""

import os
import json
import shutil
from pathlib import Path
from datetime import datetime

def create_cursor_rules():
    """Create .cursorrules file"""
    cursor_rules = """# Graphiti MCP Server Integration Rules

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

## Available MCP Tools
### Phase 1: Core Background Processing
- `get_background_processing_stats()` - Get background processing statistics
- `queue_episode_for_background_processing()` - Queue episodes with priority

### Phase 2: Intelligent Content Preprocessing
- `get_phase2_stats()` - Get Phase 2 processing statistics
- `process_episode_with_intelligent_analysis()` - Process episodes with intelligent analysis
- `enable_phase2_feature()` - Enable specific Phase 2 features
- `disable_phase2_feature()` - Disable specific Phase 2 features

### Phase 3: Advanced Analytics and Real-time Monitoring
- `get_phase3_stats()` - Get Phase 3 analytics and monitoring statistics
- `get_real_time_monitoring_dashboard()` - Get real-time system monitoring data
- `generate_comprehensive_analytics_report()` - Generate comprehensive analytics
- `create_content_report()` - Create content-specific reports with visualizations
- `export_report()` - Export reports in JSON or CSV format

### Core Memory Operations
- `add_memory()` - Add episodes to memory
- `search_memory_nodes()` - Search for memory nodes
- `search_memory_facts()` - Search for memory facts
- `get_episodes()` - Get recent episodes
- `crawl_website()` - Crawl websites and store content
- `clear_graph()` - Clear all data from memory

## Example Usage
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
"""
    
    with open('.cursorrules', 'w') as f:
        f.write(cursor_rules)
    print("✅ Created .cursorrules file")

def create_vscode_settings():
    """Create VS Code settings"""
    settings = {
        "mcp.enabled": True,
        "mcp.autoConnect": True,
        "mcp.retryAttempts": 3,
        "mcp.timeout": 30000,
        "mcp.logLevel": "info",
        
        "graphiti.mcpServer": {
            "enabled": True,
            "autoStart": True,
            "backgroundProcessing": True,
            "phase2Features": {
                "contentAnalysis": True,
                "knowledgeUpdates": True,
                "proactiveDiscovery": True
            },
            "phase3Features": {
                "analytics": True,
                "monitoring": True,
                "reporting": True
            }
        },
        
        "files.associations": {
            "*.md": "markdown",
            "*.py": "python",
            "*.json": "json"
        },
        
        "python.defaultInterpreterPath": "./venv/bin/python",
        "python.terminal.activateEnvironment": True,
        
        "editor.formatOnSave": True,
        "editor.codeActionsOnSave": {
            "source.organizeImports": True
        },
        
        "python.linting.enabled": True,
        "python.linting.pylintEnabled": True,
        "python.formatting.provider": "black",
        "python.sortImports.args": ["--profile", "black"],
        
        "jupyter.askForKernelRestart": False,
        "jupyter.autoStartDefaultKernel": True,
        
        "workbench.colorTheme": "Default Dark+",
        "editor.minimap.enabled": True,
        "editor.wordWrap": "on",
        "editor.rulers": [80, 120],
        
        "terminal.integrated.defaultProfile.osx": "zsh",
        "terminal.integrated.defaultProfile.linux": "bash",
        "terminal.integrated.defaultProfile.windows": "PowerShell"
    }
    
    # Create .vscode directory if it doesn't exist
    os.makedirs('.vscode', exist_ok=True)
    
    with open('.vscode/settings.json', 'w') as f:
        json.dump(settings, f, indent=2)
    print("✅ Created .vscode/settings.json")

def create_keybindings():
    """Create custom keybindings"""
    keybindings = [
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
        },
        {
            "key": "cmd+shift+p",
            "command": "mcp.graphiti.getPhase2Stats",
            "when": "editorTextFocus"
        },
        {
            "key": "cmd+shift+3",
            "command": "mcp.graphiti.getPhase3Stats",
            "when": "editorTextFocus"
        }
    ]
    
    with open('.vscode/keybindings.json', 'w') as f:
        json.dump(keybindings, f, indent=2)
    print("✅ Created .vscode/keybindings.json")

def create_extensions():
    """Create extensions recommendations"""
    extensions = {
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
            "ms-vscode.vscode-eslint",
            "ms-vscode.vscode-docker",
            "ms-kubernetes-tools.vscode-kubernetes-tools",
            "ms-azuretools.vscode-docker",
            "ms-vscode-remote.remote-containers"
        ]
    }
    
    with open('.vscode/extensions.json', 'w') as f:
        json.dump(extensions, f, indent=2)
    print("✅ Created .vscode/extensions.json")

def create_env_file():
    """Create .env file template"""
    env_content = """# Graphiti MCP Server Configuration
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

# Docker Configuration
DOCKER_COMPOSE_FILE=docker-compose.yml
DOCKER_NETWORK=graphiti_network

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=%(asctime)s - %(name)s - %(levelname)s - %(message)s
"""
    
    with open('.env.template', 'w') as f:
        f.write(env_content)
    print("✅ Created .env.template file")

def create_monitoring_script():
    """Create monitoring script"""
    monitoring_script = """#!/usr/bin/env python3
'''
Graphiti MCP Server Monitoring Script
Monitors server health and performance
'''

import asyncio
import requests
import json
import time
from datetime import datetime
from typing import Dict, Any

class MCPMonitor:
    def __init__(self, server_url: str = "http://localhost:8000"):
        self.server_url = server_url
        self.health_endpoint = f"{server_url}/health"
        
    async def check_server_health(self) -> Dict[str, Any]:
        """Check MCP server health"""
        try:
            response = requests.get(self.health_endpoint, timeout=5)
            if response.status_code == 200:
                return {
                    "status": "healthy",
                    "timestamp": datetime.now().isoformat(),
                    "response_time": response.elapsed.total_seconds()
                }
            else:
                return {
                    "status": "unhealthy",
                    "timestamp": datetime.now().isoformat(),
                    "error": f"HTTP {response.status_code}"
                }
        except Exception as e:
            return {
                "status": "error",
                "timestamp": datetime.now().isoformat(),
                "error": str(e)
            }
    
    async def get_system_stats(self) -> Dict[str, Any]:
        """Get system statistics"""
        try:
            # This would require implementing stats endpoints
            return {
                "timestamp": datetime.now().isoformat(),
                "status": "stats_not_implemented"
            }
        except Exception as e:
            return {
                "timestamp": datetime.now().isoformat(),
                "error": str(e)
            }
    
    async def monitor_continuously(self, interval: int = 30):
        """Monitor server continuously"""
        print(f"🔍 Starting MCP server monitoring (interval: {interval}s)")
        print("=" * 50)
        
        while True:
            health = await self.check_server_health()
            stats = await self.get_system_stats()
            
            print(f"\\n[{datetime.now().strftime('%H:%M:%S')}] Health Check:")
            print(f"  Status: {health['status']}")
            if 'response_time' in health:
                print(f"  Response Time: {health['response_time']:.3f}s")
            if 'error' in health:
                print(f"  Error: {health['error']}")
            
            await asyncio.sleep(interval)

async def main():
    """Main monitoring function"""
    monitor = MCPMonitor()
    
    try:
        await monitor.monitor_continuously(interval=30)
    except KeyboardInterrupt:
        print("\\n🛑 Monitoring stopped by user")
    except Exception as e:
        print(f"\\n❌ Monitoring error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
"""
    
    with open('monitor_mcp.py', 'w') as f:
        f.write(monitoring_script)
    
    # Make it executable
    os.chmod('monitor_mcp.py', 0o755)
    print("✅ Created monitor_mcp.py script")

def create_mcp_config():
    """Create MCP configuration for Cursor"""
    mcp_config = {
        "mcpServers": {
            "graphiti-mcp": {
                "command": "docker",
                "args": [
                    "exec",
                    "-i",
                    "mcp_server-graphiti-mcp-1",
                    "uv",
                    "run",
                    "graphiti_mcp_server.py",
                    "--transport",
                    "sse"
                ],
                "env": {
                    "NEO4J_URI": "bolt://neo4j:7687",
                    "NEO4J_USER": "neo4j",
                    "NEO4J_PASSWORD": "demodemo",
                    "OPENAI_API_KEY": "${OPENAI_API_KEY}"
                }
            }
        }
    }
    
    with open('cursor_mcp_config.json', 'w') as f:
        json.dump(mcp_config, f, indent=2)
    print("✅ Created cursor_mcp_config.json")

def create_usage_examples():
    """Create usage examples"""
    examples = """# Graphiti MCP Server Usage Examples

## Basic Memory Operations

### Add Memory
```python
# Add a new memory episode
result = await mcp.add_memory(
    name="Project Setup",
    episode_body="Successfully configured Cursor with Graphiti MCP server",
    group_id="project-setup",
    source="text",
    source_description="Configuration documentation"
)
```

### Search Memory
```python
# Search for nodes
nodes = await mcp.search_memory_nodes(
    query="cursor configuration",
    max_nodes=10,
    group_ids=["project-setup"]
)

# Search for facts
facts = await mcp.search_memory_facts(
    query="MCP server",
    max_facts=5,
    group_ids=["project-setup"]
)
```

## Advanced Operations

### Background Processing
```python
# Queue episode for background processing
result = await mcp.queue_episode_for_background_processing(
    name="Large Dataset Processing",
    episode_body="Processing large dataset with background workers",
    group_id="data-processing",
    priority="HIGH"
)

# Check background processing stats
stats = await mcp.get_background_processing_stats()
print(f"Queue size: {stats['queue_size']}")
print(f"Active workers: {stats['active_workers']}")
```

### Intelligent Content Analysis
```python
# Process with Phase 2 intelligent analysis
result = await mcp.process_episode_with_intelligent_analysis(
    name="Technical Documentation",
    episode_body="Complex technical documentation with code examples",
    group_id="tech-docs"
)

# Enable Phase 2 features
await mcp.enable_phase2_feature("content_analysis")
await mcp.enable_phase2_feature("knowledge_updates")
```

### Analytics and Monitoring
```python
# Generate comprehensive analytics
analytics = await mcp.generate_comprehensive_analytics_report(
    content_data=[
        {
            "name": "Project Analysis",
            "content": "Analysis of project structure and dependencies",
            "content_type": "analysis",
            "group_id": "project-analysis"
        }
    ]
)

# Get real-time monitoring dashboard
dashboard = await mcp.get_real_time_monitoring_dashboard()
print(f"System health: {dashboard['monitoring']['system_health']['status']}")

# Create content report
report = await mcp.create_content_report([
    {
        "name": "Code Review",
        "content": "Comprehensive code review findings",
        "content_type": "review"
    }
])
```

### Web Crawling
```python
# Crawl a website
crawl_result = await mcp.crawl_website(
    url="https://docs.cursor.com",
    project_name="cursor-docs",
    max_depth=3,
    max_pages=50,
    enable_js_rendering=True,
    group_id="cursor-docs-crawl"
)

print(f"Crawled {crawl_result['pages_crawled']} pages")
print(f"Created {crawl_result['episodes_created']} episodes")
```

## Monitoring and Maintenance

### Check System Status
```python
# Get Phase 2 stats
phase2_stats = await mcp.get_phase2_stats()
print(f"Content analyzed: {phase2_stats['phase2_stats']['total_content_analyzed']}")

# Get Phase 3 stats
phase3_stats = await mcp.get_phase3_stats()
print(f"Analytics generated: {phase3_stats['phase3_stats']['total_analytics_generated']}")

# Get episodes
episodes = await mcp.get_episodes(
    group_id="project-setup",
    last_n=10
)
```

### Error Handling
```python
try:
    result = await mcp.add_memory(
        name="Test Memory",
        episode_body="Test content",
        group_id="test"
    )
    if 'error' in result:
        print(f"Error: {result['error']}")
    else:
        print("Success!")
except Exception as e:
    print(f"Exception: {e}")
```

## Best Practices

1. **Always check for errors** in MCP responses
2. **Use appropriate group_ids** for organization
3. **Leverage background processing** for large operations
4. **Monitor system health** regularly
5. **Use batch operations** when possible
6. **Enable relevant features** based on your needs
7. **Clean up test data** regularly
"""
    
    with open('usage_examples.md', 'w') as f:
        f.write(examples)
    print("✅ Created usage_examples.md")

def main():
    """Main setup function"""
    print("🚀 Setting up Cursor for optimal Graphiti MCP Server integration")
    print("=" * 70)
    
    # Create all configuration files
    create_cursor_rules()
    create_vscode_settings()
    create_keybindings()
    create_extensions()
    create_env_file()
    create_monitoring_script()
    create_mcp_config()
    create_usage_examples()
    
    print("\n" + "=" * 70)
    print("✅ Cursor configuration setup complete!")
    print("\n📋 Next steps:")
    print("1. Copy the contents of cursor_mcp_config.json to your Cursor MCP settings")
    print("2. Update .env.template with your actual API keys and rename to .env")
    print("3. Install recommended VS Code extensions")
    print("4. Restart Cursor to apply settings")
    print("5. Test MCP server connection")
    print("\n🔧 Available keyboard shortcuts:")
    print("  Cmd+Shift+M: Add Memory")
    print("  Cmd+Shift+S: Search Memory")
    print("  Cmd+Shift+C: Crawl Website")
    print("  Cmd+Shift+A: Generate Analytics")
    print("  Cmd+Shift+D: Get Dashboard")
    print("  Cmd+Shift+P: Phase 2 Stats")
    print("  Cmd+Shift+3: Phase 3 Stats")
    print("\n📚 See usage_examples.md for detailed usage examples")
    print("📊 Run 'python monitor_mcp.py' to monitor server health")

if __name__ == "__main__":
    main()
