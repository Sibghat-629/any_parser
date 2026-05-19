from unittest.mock import patch

import pytest
from anyparser_core import OcrLanguage, OCRPreset

from anyparser_crewai.ocr import AnyparserOCRTool


def test_ocr_language_enum():
    assert OcrLanguage.ENGLISH.value == "eng"


def test_ocr_preset_enum():
    assert OCRPreset.SCAN.value == "scan"


class TestAnyparserOCRTool:
    @pytest.fixture
    def ocr_tool(self):
        return AnyparserOCRTool()

    def test_ocr_tool_init_default(self, ocr_tool):
        assert ocr_tool.name == "anyparser_ocr"
        assert ocr_tool.description.startswith("Extract text from images using OCR")
        assert ocr_tool.model == "ocr"
        assert ocr_tool.file_path is None
        assert ocr_tool.ocr_language is None
        assert ocr_tool.ocr_preset is None

    # Updated to include name and description for custom init test
    # To check if custom name and description is set correctly and not overwritten
    def test_ocr_tool_init_custom(self):
        tool = AnyparserOCRTool(
            name="custom_ocr_name",
            description="Custom tool description",
            file_path=["/path/image1.png", "/path/image2.jpg"],
            ocr_language=[OcrLanguage.ENGLISH],
            ocr_preset=OCRPreset.SCAN,
        )
        assert tool.file_path == ["/path/image1.png", "/path/image2.jpg"]
        assert tool.ocr_language == [OcrLanguage.ENGLISH]
        assert tool.ocr_preset == OCRPreset.SCAN

    def test_ocr_tool_description_updated_name(self):
        tool = AnyparserOCRTool(name="custom_ocr_name")
        assert tool.name == "custom_ocr_name"
        assert tool.description.startswith("Extract text from images using OCR")

    def test_ocr_tool_description_updated_description(self):
        tool = AnyparserOCRTool(description="Custom tool description")
        assert tool.description.startswith(
            "Custom tool description"
        )  # Check startswith for custom description

    @patch("anyparser_crewai.ocr.AnyparserBaseTool._parse_sync")
    def test_ocr_tool_run_success_with_path_arg(self, mock_parse_sync, ocr_tool):
        mock_parse_sync.return_value = "OCR text"
        file_list = ["/test/image1.png", "/test/image2.jpg"]
        result = ocr_tool._run(file_list)
        mock_parse_sync.assert_called_once_with(file_list)
        assert result == "OCR text"

    @patch("anyparser_crewai.ocr.AnyparserBaseTool._parse_sync")
    def test_ocr_tool_run_success_no_path_arg(
        self, mock_parse_sync
    ):  # removed 'mocker'
        tool = AnyparserOCRTool(file_path=["/test/fixed_image.png"])
        mock_parse_sync.return_value = "Fixed image OCR text"
        result = tool._run()
        mock_parse_sync.assert_called_once_with(["/test/fixed_image.png"])
        assert result == "Fixed image OCR text"

    def test_ocr_tool_run_error_no_path_provided(self, ocr_tool):
        result = ocr_tool._run()
        assert "Error: No file paths provided" in result

    def test_ocr_tool_run_error_path_mismatch(self):
        tool = AnyparserOCRTool(file_path=["/allowed/image.png"])
        result = tool._run(["/invalid/image.png"])
        assert (
            "Error: Can only process the following files: ['/allowed/image.png']"
            in result
        )

    @patch("anyparser_crewai.ocr.AnyparserBaseTool._parse_sync")
    def test_ocr_tool_run_parse_error(self, mock_parse_sync, ocr_tool):
        mock_parse_sync.side_effect = Exception("Parse error")
        result = ocr_tool._run(["/test/image.png"])
        assert "Error processing images" in result

    @patch("anyparser_crewai.ocr.Anyparser")
    def test_ocr_tool_run_with_ocr_options(self, MockAnyparser, ocr_tool):
        ocr_tool.ocr_language = [OcrLanguage.TELUGU, OcrLanguage.JAPANESE]
        ocr_tool.ocr_preset = OCRPreset.DOCUMENT
        ocr_tool._run(["/test/image.png"])
        MockAnyparser.assert_called_once()
        _, kwargs = MockAnyparser.call_args
        options = kwargs["options"]
        assert options.ocr_language == [OcrLanguage.TELUGU, OcrLanguage.JAPANESE]
        assert options.ocr_preset == OCRPreset.DOCUMENT

    @patch("anyparser_crewai.ocr.AnyparserBaseTool._parse_sync")
    def test_ocr_tool_run_list_result(self, mock_parse_sync, ocr_tool):
        """Test handling of list results"""
        mock_parse_sync.return_value = ["Text 1", "Text 2"]
        result = ocr_tool._run(["/test/image.png"])
        mock_parse_sync.assert_called_once_with(["/test/image.png"])
        assert result == "Text 1\nText 2"
