#!/usr/bin/env python3
"""
Example of reading multiple files in markdown format.
This example shows how to:
1. Initialize the MultiFileReadTool with markdown format
2. Read multiple files (PDF and DOCX) and get their content in markdown
"""

import os

from anyparser_crewai import AnyparserFormatEnum, AnyparserModelEnum, MultiFileReadTool

# Initialize the tool with markdown format
tool = MultiFileReadTool(
    api_key=os.getenv("ANYPARSER_API_KEY"),
    api_url=os.getenv("ANYPARSER_API_URL"),
    format=AnyparserFormatEnum.MARKDOWN,
    model=AnyparserModelEnum.TEXT,
)

# Read multiple files
result = tool.run(["docs/mb.pdf", "docs/sample.docx", "docs/sample.pdf"])

# Print the result
print("\nMultiple files content in markdown format:")
print(result)
