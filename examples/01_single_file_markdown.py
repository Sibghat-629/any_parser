#!/usr/bin/env python3
"""
Example of reading a single file in markdown format.
This example shows how to:
1. Initialize the FileReadTool with markdown format
2. Read a PDF file and get its content in markdown
"""

import os

from anyparser_crewai import AnyparserFormatEnum, AnyparserModelEnum, FileReadTool

# Initialize the tool with markdown format
tool = FileReadTool(
    api_key=os.getenv("ANYPARSER_API_KEY"),
    api_url=os.getenv("ANYPARSER_API_URL"),
    format=AnyparserFormatEnum.MARKDOWN,
    model=AnyparserModelEnum.TEXT,
)

# Read a PDF file
result = tool.run("docs/mb.pdf")

# Print the result
print("\nPDF content in markdown format:")
print(result)
