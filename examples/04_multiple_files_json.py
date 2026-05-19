#!/usr/bin/env python3
"""
Example of reading multiple files in JSON format.
This example shows how to:
1. Initialize the MultiFileReadTool with JSON format
2. Read multiple files (PDF and DOCX) and get their content in JSON
"""

import os

from anyparser_crewai import AnyparserFormatEnum, AnyparserModelEnum, MultiFileReadTool

# Initialize the tool with JSON format
tool = MultiFileReadTool(
    api_key=os.getenv("ANYPARSER_API_KEY"),
    api_url=os.getenv("ANYPARSER_API_URL"),
    format=AnyparserFormatEnum.JSON,
    model=AnyparserModelEnum.TEXT,
    file_paths=["docs/mb.pdf", "docs/sample.docx", "docs/sample.pdf"],
)

# Read multiple files
result = tool.run()

# Print the result
print("\nMultiple files content in JSON format:")
print(result)
