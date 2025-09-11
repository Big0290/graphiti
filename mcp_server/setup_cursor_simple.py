#!/usr/bin/env python3
"""
Simple Cursor Configuration Setup Script
"""

import os
import json
from pathlib import Path

def create_cursor_rules():
    """Create .cursorrules file"""
    cursor_rules = """# Graphiti MCP Server Integration Rules

## MCP Server Usage
- Always use the Graphiti MCP server for memory operations
- Prefer MCP tools over direct API calls when available
- Use background processing for large operations

## Available MCP Tools
### Core Memory Operations
- `add_memory()` - Add episodes to memory
- `search_memory_nodes()` - Search for memory nodes
- `search_memory_facts()` - Search for memory facts
- `get_episodes()` - Get recent episodes
- `crawl_website()` - Crawl websites and store content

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
        "editor.rulers": [80, 120]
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
            "ms-vscode.vscode-json",
            "redhat.vscode-yaml",
            "ms-vscode.vscode-markdown",
            "esbenp.prettier-vscode",
            "ms-vscode.vscode-docker"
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
"""
    
    with open('.env.template', 'w') as f:
        f.write(env_content)
    print("✅ Created .env.template file")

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
    create_mcp_config()
    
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

if __name__ == "__main__":
    main()
