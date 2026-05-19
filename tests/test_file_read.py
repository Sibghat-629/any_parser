from unittest.mock import patch

import pytest

from anyparser_crewai.file_read import FileReadTool


class TestFileReadTool:
    @pytest.fixture
    def file_read_tool(self):
        return FileReadTool()

    def test_file_read_tool_init_default(self, file_read_tool):
        assert file_read_tool.name == "anyparser_file_read"
        assert "Read and extract content from files" in file_read_tool.description
        assert file_read_tool.file_path is None

    def test_file_read_tool_init_custom(self):
        tool = FileReadTool(
            name="custom_file_read_name",
            description="Custom tool description",
            file_path="/path/to/file.pdf",
        )
        assert tool.file_path == "/path/to/file.pdf"

    def test_file_read_tool_description_updated_name(self):
        tool = FileReadTool(name="custom_file_read_name")
        assert tool.name == "custom_file_read_name"
        assert "Read and extract content from files" in tool.description

    def test_file_read_tool_description_updated_description(self):
        tool = FileReadTool(description="Custom tool description")
        assert "Custom tool description" in tool.description

    @patch("anyparser_crewai.file_read.AnyparserBaseTool._parse_sync")
    def test_file_read_tool_run_success_with_path_arg(
        self, mock_parse_sync, file_read_tool
    ):
        mock_parse_sync.return_value = "File content"
        result = file_read_tool._run("/test/file.pdf")
        mock_parse_sync.assert_called_once_with("/test/file.pdf")
        assert result == "File content"

    @patch("anyparser_crewai.file_read.AnyparserBaseTool._parse_sync")
    def test_file_read_tool_run_success_no_path_arg(
        self, mock_parse_sync
    ):  # removed 'mocker'
        tool = FileReadTool(file_path="/test/fixed_file.pdf")
        mock_parse_sync.return_value = "Fixed file content"
        result = tool._run()
        mock_parse_sync.assert_called_once_with("/test/fixed_file.pdf")
        assert result == "Fixed file content"

    def test_file_read_tool_run_error_no_path_provided(self, file_read_tool):
        result = file_read_tool._run()
        assert "Error: No file path provided" in result

    def test_file_read_tool_run_error_path_mismatch(self):
        tool = FileReadTool(file_path="/allowed/file.pdf")
        result = tool._run("/invalid/file.pdf")
        assert "Error: Can only read the following file: /allowed/file.pdf" in result

    @patch("anyparser_crewai.file_read.AnyparserBaseTool._parse_sync")
    def test_file_read_tool_run_parse_error(self, mock_parse_sync, file_read_tool):
        mock_parse_sync.side_effect = Exception("Parse error")
        result = file_read_tool._run("/test/file.pdf")
        assert "Error reading file" in result

    @patch("anyparser_crewai.file_read.AnyparserBaseTool._parse_sync")
    def test_file_read_tool_run_non_string_result(
        self, mock_parse_sync, file_read_tool
    ):
        """Test handling of non-string result types"""

        class CustomResult:
            def __str__(self):
                return "Custom result string"

        mock_parse_sync.return_value = CustomResult()
        result = file_read_tool._run("/test/file.pdf")
        assert result == "Custom result string"
