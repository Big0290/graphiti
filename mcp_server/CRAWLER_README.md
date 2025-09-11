# Graphiti Web Crawler

An efficient, async web crawler that integrates with Graphiti's knowledge graph system. The crawler intelligently extracts and analyzes web content using LLM, then stores it in a structured format for Graphiti's memory system.

## Features

- **Async Processing**: Concurrent crawling with configurable limits
- **LLM Integration**: Intelligent content analysis and summarization
- **Content Deduplication**: Prevents storing duplicate content
- **Smart Filtering**: Excludes irrelevant paths and content
- **Graphiti Integration**: Direct integration with MCP server
- **Flexible Configuration**: Customizable crawling parameters
- **Content Analysis**: Extracts entities, topics, and key points

## Quick Start

### 1. Basic Usage

```python
import asyncio
from crawler import crawl_and_prepare_for_graphiti, CrawlConfig

async def main():
    # Crawl a website
    crawl_data, episodes = await crawl_and_prepare_for_graphiti(
        url="https://docs.example.com",
        project_name="example_docs"
    )

    print(f"Crawled {crawl_data['pages_crawled']} pages")
    print(f"Created {len(episodes)} episodes for Graphiti")

asyncio.run(main())
```

### 2. Using the MCP Tool

If you have the Graphiti MCP server running, you can use the `crawl_website` tool directly:

```python
# In your MCP client
result = await crawl_website(
    url="https://docs.example.com",
    project_name="example_docs",
    max_depth=2,
    max_pages=20,
    group_id="my_project"
)
```

### 3. Command Line Interface

```bash
# Basic crawl
python crawler.py https://docs.example.com

# With options
python crawler.py https://docs.example.com \
    --project-name "example_docs" \
    --max-depth 3 \
    --max-pages 50 \
    --save-files
```

## Configuration

### CrawlConfig Parameters

```python
config = CrawlConfig(
    max_depth=2,                    # Maximum crawl depth
    max_pages=20,                   # Maximum pages to crawl
    max_concurrent=5,               # Concurrent requests
    delay_between_requests=0.5,     # Delay between requests (seconds)
    timeout=30,                     # Request timeout
    min_content_length=100,         # Minimum content length
    user_agent="MCP-Crawler/1.0",   # User agent string
    allowed_domains=None,           # Restrict to specific domains
    excluded_paths=[                # Paths to exclude
        '/api/', '/admin/', '/login/',
        '.pdf', '.doc', '.zip'
    ],
    llm_model="gpt-4o-mini"         # LLM model for analysis
)
```

## Content Analysis

The crawler uses LLM to analyze each page and extract:

- **Gist**: Concise summary of the content
- **Entities**: Important people, places, concepts, technologies
- **Topics**: Main topics discussed
- **Key Points**: 3-5 key takeaways
- **Content Type**: Type of content (documentation, blog, tutorial, etc.)

## Output Format

### Crawl Data Structure

```json
{
  "base_url": "https://docs.example.com",
  "domain": "https://docs.example.com",
  "crawl_started": "2024-01-01T12:00:00Z",
  "crawl_completed": "2024-01-01T12:05:00Z",
  "pages_crawled": 15,
  "pages": [
    {
      "url": "https://docs.example.com/getting-started",
      "title": "Getting Started",
      "description": "Learn how to get started with our platform",
      "summary": "This guide covers the basics...",
      "entities": ["API", "authentication", "tutorial"],
      "topics": ["getting-started", "tutorial", "basics"],
      "key_points": ["Create an account", "Get your API key", "Make your first request"],
      "content_type": "documentation",
      "paragraphs": ["Full text content..."],
      "links": ["https://docs.example.com/api-reference"],
      "crawled_at": "2024-01-01T12:01:00Z",
      "content_hash": "abc123..."
    }
  ]
}
```

### Graphiti Episodes

The crawler creates episodes ready for Graphiti's `add_memory` tool:

```json
[
  {
    "name": "example_docs - Project Overview",
    "episode_body": "{\"project\": \"example_docs\", ...}",
    "source": "json",
    "source_description": "Project overview for example_docs",
    "group_id": "crawl_example_docs_1704110400"
  },
  {
    "name": "example_docs - Getting Started",
    "episode_body": "{\"url\": \"https://docs.example.com/getting-started\", ...}",
    "source": "json",
    "source_description": "Page content from https://docs.example.com/getting-started",
    "group_id": "crawl_example_docs_1704110400"
  }
]
```

## Integration with Graphiti

### 1. Direct Integration

```python
from crawler import GraphitiCrawler, CrawlConfig

async with GraphitiCrawler(CrawlConfig()) as crawler:
    crawl_data = await crawler.crawl_website("https://docs.example.com")
    episodes = crawler.prepare_for_graphiti(crawl_data, "my_project")

    # Add to Graphiti using your preferred method
    for episode in episodes:
        await add_memory(**episode)
```

### 2. MCP Server Integration

The crawler is integrated as an MCP tool in the Graphiti server:

```python
# Available as crawl_website tool in MCP clients
await crawl_website(
    url="https://docs.example.com",
    project_name="my_project",
    group_id="project_docs"
)
```

## Best Practices

### 1. Respect robots.txt

The crawler doesn't automatically check robots.txt, so be mindful of website policies.

### 2. Rate Limiting

Use appropriate delays between requests to avoid overwhelming servers:

```python
config = CrawlConfig(
    delay_between_requests=1.0,  # 1 second delay
    max_concurrent=3             # Limit concurrent requests
)
```

### 3. Content Filtering

Configure excluded paths to avoid irrelevant content:

```python
config = CrawlConfig(
    excluded_paths=[
        '/api/', '/admin/', '/login/',
        '.pdf', '.doc', '.zip',
        '/search?', '/tag/', '/category/'
    ]
)
```

### 4. Domain Restrictions

Limit crawling to specific domains:

```python
config = CrawlConfig(
    allowed_domains=['docs.example.com', 'api.example.com']
)
```

## Error Handling

The crawler includes comprehensive error handling:

- **Network errors**: Retries and graceful failures
- **Content parsing**: Skips invalid HTML
- **LLM errors**: Falls back to basic extraction
- **Rate limiting**: Automatic delays and backoff

## Performance Tips

1. **Adjust concurrency**: Higher values for faster crawling, lower for politeness
2. **Filter content**: Use excluded paths to skip irrelevant pages
3. **Set limits**: Use max_pages and max_depth to control scope
4. **Monitor logs**: Check for errors and adjust configuration

## Examples

### Documentation Site Crawler

```python
config = CrawlConfig(
    max_depth=3,
    max_pages=50,
    excluded_paths=[
        '/api/', '/changelog/', '/releases/',
        '.pdf', '.zip', '/search?'
    ],
    min_content_length=200
)

crawl_data, episodes = await crawl_and_prepare_for_graphiti(
    "https://docs.python.org/3/",
    "python_docs",
    config
)
```

### Blog Crawler

```python
config = CrawlConfig(
    max_depth=2,
    max_pages=30,
    excluded_paths=[
        '/author/', '/tag/', '/category/',
        '/search?', '/archive/'
    ]
)

crawl_data, episodes = await crawl_and_prepare_for_graphiti(
    "https://blog.example.com",
    "example_blog",
    config
)
```

## Troubleshooting

### Common Issues

1. **No content found**: Check min_content_length and excluded_paths
2. **Rate limiting**: Increase delay_between_requests
3. **Memory issues**: Reduce max_pages or max_concurrent
4. **LLM errors**: Check OpenAI API key and model availability

### Debug Mode

Enable detailed logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Dependencies

- `aiohttp`: Async HTTP client
- `beautifulsoup4`: HTML parsing
- `openai`: LLM integration
- `python-dotenv`: Environment variables

## License

Same as the parent Graphiti project.
