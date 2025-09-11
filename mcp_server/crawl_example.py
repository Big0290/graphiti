#!/usr/bin/env python3
"""
Example script demonstrating how to use the Graphiti crawler.
This script shows how to crawl a website and add the content to Graphiti memory.
"""

import asyncio
import os
from dotenv import load_dotenv
from crawler import crawl_and_prepare_for_graphiti, CrawlConfig

# Load environment variables
load_dotenv()

async def main():
    """Example usage of the Graphiti crawler."""
    
    # Example URLs to crawl
    urls_to_crawl = [
        "https://docs.python.org/3/tutorial/",
        "https://fastapi.tiangolo.com/",
        "https://docs.neo4j.com/",
    ]
    
    for url in urls_to_crawl:
        print(f"\n{'='*60}")
        print(f"Crawling: {url}")
        print(f"{'='*60}")
        
        try:
            # Configure crawler for documentation sites
            config = CrawlConfig(
                max_depth=2,           # Crawl 2 levels deep
                max_pages=15,          # Limit to 15 pages
                max_concurrent=3,      # 3 concurrent requests
                delay_between_requests=1.0,  # 1 second delay
                min_content_length=200,      # Minimum 200 chars
                excluded_paths=[
                    '/api/', '/admin/', '/login/', '/logout/',
                    '/search?', '/tag/', '/category/', '/author/',
                    '.pdf', '.doc', '.docx', '.zip', '.tar', '.gz',
                    '/changelog/', '/releases/', '/download/'
                ]
            )
            
            # Perform the crawl
            crawl_data, episodes = await crawl_and_prepare_for_graphiti(
                url=url,
                project_name=f"docs_{url.split('//')[1].split('/')[0].replace('.', '_')}",
                config=config
            )
            
            # Print results
            print(f"✅ Crawl completed!")
            print(f"   Pages crawled: {crawl_data['pages_crawled']}")
            print(f"   Episodes created: {len(episodes)}")
            print(f"   Group ID: {episodes[0]['group_id'] if episodes else 'N/A'}")
            
            # Show sample of what was crawled
            if crawl_data['pages']:
                print(f"\n📄 Sample pages:")
                for i, page in enumerate(crawl_data['pages'][:3]):
                    print(f"   {i+1}. {page['title'][:60]}...")
                    print(f"      URL: {page['url']}")
                    print(f"      Type: {page.get('content_type', 'unknown')}")
                    print(f"      Topics: {', '.join(page.get('topics', [])[:3])}")
                    print()
            
            # Save results to file
            import json
            from datetime import datetime
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            project_name = episodes[0]['group_id'] if episodes else 'unknown'
            
            # Save crawl data
            with open(f"crawl_{project_name}_{timestamp}.json", "w") as f:
                json.dump(crawl_data, f, indent=2, ensure_ascii=False)
            
            # Save episodes for Graphiti
            with open(f"episodes_{project_name}_{timestamp}.json", "w") as f:
                json.dump(episodes, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Results saved to files with prefix: {project_name}_{timestamp}")
            
        except Exception as e:
            print(f"❌ Error crawling {url}: {e}")
            continue
    
    print(f"\n{'='*60}")
    print("🎉 Crawling examples completed!")
    print("You can now use the generated JSON files with Graphiti's add_memory tool.")
    print("Or use the crawl_website MCP tool directly in your MCP client.")
    print(f"{'='*60}")

if __name__ == "__main__":
    # Check if OpenAI API key is set
    if not os.getenv('OPENAI_API_KEY'):
        print("❌ Error: OPENAI_API_KEY environment variable not set")
        print("Please set your OpenAI API key in a .env file or environment variable")
        exit(1)
    
    asyncio.run(main())
