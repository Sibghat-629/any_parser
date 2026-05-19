#!/usr/bin/env python3
"""
Example of reading all files in a directory.
This example shows how to:
1. Initialize the MultiFileReadTool with a maximum file limit
2. Read all supported files from a directory using a glob pattern
"""

import os

from anyparser_crewai import AnyparserFormatEnum, AnyparserModelEnum, MultiFileReadTool

# Initialize the tool with markdown format and file limit
tool = MultiFileReadTool(
    api_key=os.getenv("ANYPARSER_API_KEY"),
    api_url=os.getenv("ANYPARSER_API_URL"),
    format=AnyparserFormatEnum.MARKDOWN,
    model=AnyparserModelEnum.TEXT,
    max_files=5,
)

# Read all files in the docs directory
result = tool.run("docs/*")

# Print the result
print("\nAll files in directory (max 5):")
print(result)
