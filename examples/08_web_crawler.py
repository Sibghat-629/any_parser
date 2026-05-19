#!/usr/bin/env python3
"""
Example of web crawling.
This example shows how to:
1. Initialize the AnyparserCrawlerTool with custom settings
2. Crawl a website and extract its content
"""

import os

from anyparser_crewai import (
    AnyparserCrawlerTool,
    AnyparserFormatEnum,
    AnyparserModelEnum,
    StrategyEnum,
    TraversalScopeEnum,
)

# Initialize the crawler with custom settings
tool = AnyparserCrawlerTool(
    api_key=os.getenv("ANYPARSER_API_KEY"),
    api_url=os.getenv("ANYPARSER_API_URL"),
    format=AnyparserFormatEnum.MARKDOWN,
    model=AnyparserModelEnum.CRAWLER,
    strategy=StrategyEnum.LIFO,
    max_depth=50,
    max_executions=2,
    traversal_scope=TraversalScopeEnum.SUBTREE,
)

# Crawl the website
result = tool.run("https://anyparser.com/docs")

# Print the result
print("\nCrawled content:")
print(result)
