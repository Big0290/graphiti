# Phase 3 API Reference

## Quick Start

### 1. Basic Analytics

```python
from phase3_integration import generate_comprehensive_analytics

# Your content data
content_data = [
    {
        "name": "My Content",
        "content": "Content text here...",
        "content_type": "article",
        "group_id": "my-group",
        "created_at": "2024-01-01T00:00:00Z"
    }
]

# Generate analytics
result = await generate_comprehensive_analytics(content_data)
print(f"Status: {result['status']}")
print(f"Report: {result['report']['report_id']}")
```

### 2. Real-time Monitoring

```python
from phase3_integration import get_real_time_dashboard

# Get dashboard data
dashboard = await get_real_time_dashboard()
print(f"System Health: {dashboard['monitoring']['system_health']['status']}")
print(f"Active Alerts: {dashboard['monitoring']['alerts']['total_active']}")
```

### 3. Generate Reports

```python
from phase3_integration import get_phase3_integration_manager

manager = get_phase3_integration_manager()
report = await manager.generate_content_report(content_data)
print(f"Report ID: {report['report_id']}")
```

## Core Functions

### Analytics Functions

#### `generate_comprehensive_analytics(content_data, entities=None, relationships=None)`

Generate comprehensive analytics for content data.

**Parameters:**

- `content_data` (List[Dict]): List of content objects to analyze
- `entities` (List[Dict], optional): Entity data for relationship analysis
- `relationships` (List[Tuple], optional): Relationship data for network analysis

**Returns:**

- `Dict`: Analytics result with status, report, insights, and system health

**Example:**

```python
result = await generate_comprehensive_analytics(
    content_data=my_content,
    entities=my_entities,
    relationships=my_relationships
)
```

### Monitoring Functions

#### `get_real_time_dashboard()`

Get real-time system monitoring dashboard data.

**Returns:**

- `Dict`: Dashboard data with monitoring, analytics, and system status

**Example:**

```python
dashboard = await get_real_time_dashboard()
health = dashboard['monitoring']['system_health']
metrics = dashboard['monitoring']['metrics']
```

#### `get_phase3_stats()`

Get Phase 3 processing statistics and performance metrics.

**Returns:**

- `Dict`: Statistics including analytics generated, reports created, uptime

**Example:**

```python
stats = await get_phase3_stats()
print(f"Analytics generated: {stats['phase3_stats']['total_analytics_generated']}")
```

### Report Functions

#### `generate_content_report(content_data)`

Generate a content-specific report with visualizations.

**Parameters:**

- `content_data` (List[Dict]): Content data to analyze

**Returns:**

- `Dict`: Report result with report_id, charts_count, and export formats

**Example:**

```python
manager = get_phase3_integration_manager()
report = await manager.generate_content_report(content_data)
```

#### `export_report(report_id, format='json')`

Export a report in specified format.

**Parameters:**

- `report_id` (str): ID of the report to export
- `format` (str): Export format ('json' or 'csv')

**Returns:**

- `Dict`: Export result with data and status

**Example:**

```python
export_data = manager.export_report('report_123', 'json')
```

## Advanced Usage

### Custom Metrics

```python
from real_time_monitor import get_real_time_monitor

monitor = get_real_time_monitor()

# Add custom metric
async def my_custom_metric():
    return 42.0  # Your metric value

await monitor.add_custom_metric('my_metric', my_custom_metric)
```

### Custom Alerts

```python
# Add custom alert
await monitor.add_custom_alert(
    'my_alert',
    'my_metric',
    'gt',  # greater than
    50.0,  # threshold
    'warning',  # severity
    'My custom alert message'
)
```

### Metric History

```python
# Get metric history
history = monitor.get_metric_history('cpu_usage', '24h')
print(f"Data points: {len(history)}")
```

## Content Data Format

### Required Fields

```python
content_data = {
    "name": "Content Title",
    "content": "Content text...",
    "content_type": "article|tutorial|documentation",
    "group_id": "group-identifier",
    "created_at": "2024-01-01T00:00:00Z"
}
```

### Optional Fields

```python
content_data = {
    # ... required fields ...
    "entities": [
        {"name": "entity_name", "entity_type": "type", "confidence": 0.9}
    ],
    "relationships": [
        ("entity1", "relation", "entity2")
    ],
    "topics": ["topic1", "topic2"],
    "sentiment": "positive|negative|neutral",
    "complexity_level": "beginner|intermediate|advanced|expert",
    "readability_score": 75.0
}
```

## System Health

### Health Status

- `healthy`: System operating normally (score ≥ 0.8)
- `degraded`: System has minor issues (score 0.5-0.8)
- `critical`: System has major issues (score < 0.5)

### Health Components

- `background_processing`: Background task processing
- `knowledge_graph`: Knowledge graph database
- `discovery_agents`: Proactive discovery agents

## Alert Severity Levels

- `critical`: Immediate attention required
- `warning`: Attention recommended
- `info`: Informational only

## Export Formats

### JSON Export

```python
json_data = manager.export_report('report_123', 'json')
# Returns JSON string with full report data
```

### CSV Export

```python
csv_data = manager.export_report('report_123', 'csv')
# Returns CSV string with report tables
```

## Error Handling

All functions return a dictionary with:

- `status`: 'success' or 'error'
- `error`: Error message (if status is 'error')
- Additional data based on the function

**Example:**

```python
result = await generate_comprehensive_analytics(content_data)
if result['status'] == 'success':
    print(f"Report: {result['report']['report_id']}")
else:
    print(f"Error: {result['error']}")
```

## Performance Tips

1. **Batch Processing**: Process multiple content pieces together for better performance
2. **Custom Metrics**: Add business-specific metrics for better monitoring
3. **Alert Tuning**: Set appropriate thresholds to avoid false positives
4. **Regular Cleanup**: Export and archive old reports to manage storage

## Integration with Other Phases

Phase 3 integrates seamlessly with:

- **Phase 1**: Background processing metrics and monitoring
- **Phase 2**: Content analysis and knowledge graph metrics
- **MCP Server**: Real-time system health and performance monitoring

The system automatically tracks metrics from all phases and provides unified monitoring and analytics.
