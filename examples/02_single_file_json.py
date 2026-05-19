#!/usr/bin/env python3
"""
Example of reading a single file in JSON format.
This example shows how to:
1. Initialize the FileReadTool with JSON format
2. Read a DOCX file and get its content in JSON
"""

import os

from anyparser_crewai import AnyparserFormatEnum, AnyparserModelEnum, FileReadTool

# Initialize the tool with JSON format
tool = FileReadTool(
    api_key=os.getenv("ANYPARSER_API_KEY"),
    api_url=os.getenv("ANYPARSER_API_URL"),
    format=AnyparserFormatEnum.JSON,
    model=AnyparserModelEnum.TEXT,
    file_path="docs/sample.docx",
)

# Read a DOCX file
result = tool.run()

# Print the result
print("\nDOCX content in JSON format:")
print(result)
