#!/usr/bin/env python3
"""
Example of OCR processing in markdown format.
This example shows how to:
1. Initialize the AnyparserOCRTool with markdown format
2. Extract text from an image using OCR
"""

import os

from anyparser_crewai import (
    AnyparserFormatEnum,
    AnyparserModelEnum,
    AnyparserOCRTool,
    OcrLanguage,
    OCRPreset,
)

# Initialize the tool with markdown format
tool = AnyparserOCRTool(
    api_key=os.getenv("ANYPARSER_API_KEY"),
    api_url=os.getenv("ANYPARSER_API_URL"),
    format=AnyparserFormatEnum.MARKDOWN,
    model=AnyparserModelEnum.OCR,
    ocr_language=[OcrLanguage.JAPANESE],
    ocr_preset=OCRPreset.SCAN,
    file_path=["docs/document.png"],
)

# Process image with OCR
result = tool.run()

# Print the result
print("\nOCR result in markdown format:")
print(result)
