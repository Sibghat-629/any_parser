#!/usr/bin/env python3
"""
Example of OCR processing in JSON format.
This example shows how to:
1. Initialize the AnyparserOCRTool with JSON format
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

# Initialize the tool with JSON format
tool = AnyparserOCRTool(
    api_key=os.getenv("ANYPARSER_API_KEY"),
    api_url=os.getenv("ANYPARSER_API_URL"),
    format=AnyparserFormatEnum.JSON,
    model=AnyparserModelEnum.OCR,
    ocr_language=[OcrLanguage.JAPANESE],
    ocr_preset=OCRPreset.SCAN,
)

# Process image with OCR
result = tool.run(["docs/document.png"])

# Print the result
print("\nOCR result in JSON format:")
print(result)
