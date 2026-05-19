from unittest.mock import patch

import pytest

from anyparser_crewai.multi_file_read import MultiFileReadTool


class TestMultiFileReadTool:
    @pytest.fixture
    def multi_file_read_tool(self):
        return MultiFileReadTool()

    def test_multi_file_read_tool_init_default(self, multi_file_read_tool):
        assert multi_file_read_tool.name == "anyparser_multi_file_read"
        assert (
            "Read and extract content from multiple files"
            in multi_file_read_tool.description
        )
        assert multi_file_read_tool.file_paths is None
        assert multi_file_read_tool.max_files == 5

    def test_multi_file_read_tool_init_custom(self):
        tool = MultiFileReadTool(
            name="custom_multi_file_read_name",
            description="Custom tool description",
            file_paths=["/path/file1.pdf", "/path/file2.docx"],
            max_files=10,
        )
        assert tool.file_paths == ["/path/file1.pdf", "/path/file2.docx"]
        assert tool.max_files == 10

    def test_multi_file_read_tool_description_updated_name(self):
        tool = MultiFileReadTool(name="custom_multi_file_read_name")
        assert tool.name == "custom_multi_file_read_name"
        assert "Read and extract content from multiple files" in tool.description

    def test_multi_file_read_tool_description_updated_description(self):
        tool = MultiFileReadTool(description="Custom tool description")
        assert "Custom tool description" in tool.description

    @patch("anyparser_crewai.multi_file_read.AnyparserBaseTool._parse_sync")
    def test_multi_file_read_tool_run_with_list_arg(
        self, mock_parse_sync, multi_file_read_tool
    ):
        mock_parse_sync.return_value = "Files content"
        file_list = ["/test/file1.pdf", "/test/file2.docx"]
        result = multi_file_read_tool._run(file_list)
        mock_parse_sync.assert_called_once_with(file_list)
        assert result == "Files content"

    @patch("anyparser_crewai.multi_file_read.AnyparserBaseTool._parse_sync")
    def test_multi_file_read_tool_run_with_glob_arg(
        self, mock_parse_sync, multi_file_read_tool
    ):

        mock_parse_sync.return_value = "Glob files content"
        with patch(
            "anyparser_crewai.multi_file_read.glob.glob",
            return_value=["/test/file1.pdf", "/test/file2.docx"],
        ):
            result = multi_file_read_tool._run("/test/*.pdf")
        mock_parse_sync.assert_called_once_with(["/test/file1.pdf", "/test/file2.docx"])
        assert result == "Glob files content"

    @patch("anyparser_crewai.multi_file_read.glob.glob", return_value=[])
    def test_multi_file_read_tool_run_error_no_files_glob(
        self, mock_glob, multi_file_read_tool
    ):
        result = multi_file_read_tool._run("/nonexistent/*.pdf")
        assert "Error: No files found matching pattern: /nonexistent/*.pdf" in result

    @patch("anyparser_crewai.multi_file_read.AnyparserBaseTool._parse_sync")
    def test_multi_file_read_tool_run_with_dir_arg(
        self, mock_parse_sync, multi_file_read_tool
    ):

        mock_parse_sync.return_value = "Dir files content"
        with patch(
            "anyparser_crewai.multi_file_read.glob.glob",
            return_value=["/test/file1.pdf", "/test/file2.docx"],
        ):
            result = multi_file_read_tool._run("/test/")  # treat dir as glob pattern
        mock_parse_sync.assert_called_once_with(["/test/file1.pdf", "/test/file2.docx"])
        assert result == "Dir files content"

    def test_multi_file_read_tool_run_error_no_paths_provided(
        self, multi_file_read_tool
    ):
        result = multi_file_read_tool._run()
        assert "Error: No file paths provided" in result

    def test_multi_file_read_tool_run_error_path_mismatch(self):
        tool = MultiFileReadTool(
            file_paths=["/allowed/file1.pdf", "/allowed/file2.docx"]
        )
        result = tool._run(["/allowed/file1.pdf", "/invalid/file.pdf"])
        assert (
            "Error: Can only read the following files: ['/allowed/file1.pdf', '/allowed/file2.docx']"
            in result
        )

    @patch("anyparser_crewai.multi_file_read.AnyparserBaseTool._parse_sync")
    def test_multi_file_read_tool_run_parse_error(
        self, mock_parse_sync, multi_file_read_tool
    ):
        mock_parse_sync.side_effect = Exception("Parse error")
        result = multi_file_read_tool._run(["/test/file1.pdf"])
        assert "Error reading files" in result

    @patch(
        "anyparser_crewai.multi_file_read.glob.glob",
        return_value=[
            "/test/file1.pdf",
            "/test/file2.docx",
            "/test/file3.pdf",
            "/test/file4.pdf",
            "/test/file5.pdf",
            "/test/file6.pdf",
        ],
    )
    @patch("anyparser_crewai.multi_file_read.AnyparserBaseTool._parse_sync")
    def test_multi_file_read_tool_run_max_files_limit(
        self, mock_parse_sync, mock_glob, multi_file_read_tool
    ):
        mock_parse_sync.return_value = "Limited files content"
        result = multi_file_read_tool._run("/test/*.pdf")
        mock_parse_sync.assert_called_once_with(
            [
                "/test/file1.pdf",
                "/test/file2.docx",
                "/test/file3.pdf",
                "/test/file4.pdf",
                "/test/file5.pdf",
            ]
        )
        assert result == "Limited files content"

    @patch(
        "anyparser_crewai.multi_file_read.glob.glob", return_value=["/test/file1.pdf"]
    )
    @patch("anyparser_crewai.multi_file_read.AnyparserBaseTool._parse_sync")
    def test_multi_file_read_tool_run_list_input_string_path(
        self, mock_parse_sync, mock_glob, multi_file_read_tool
    ):
        mock_parse_sync.return_value = "String path in list content"
        result = multi_file_read_tool._run(["/test/file1.pdf"])  # list with string path
        mock_parse_sync.assert_called_once_with(["/test/file1.pdf"])
        assert result == "String path in list content"

    @patch("anyparser_crewai.multi_file_read.AnyparserBaseTool._parse_sync")
    def test_multi_file_read_tool_run_unexpected_result(
        self, mock_parse_sync, multi_file_read_tool
    ):
        """Test handling of unexpected result types"""

        class CustomResult:
            pass

        mock_parse_sync.return_value = CustomResult()
        result = multi_file_read_tool._run(["/test/file1.pdf"])
        assert result == "Error: Unexpected result type"

    @patch("anyparser_crewai.multi_file_read.glob.glob")
    def test_multi_file_read_tool_run_empty_glob_result(
        self, mock_glob, multi_file_read_tool
    ):
        """Test handling of empty glob results"""
        mock_glob.return_value = []
        result = multi_file_read_tool._run("/nonexistent/*.pdf")
        assert "Error: No files found matching pattern" in result

    @patch("anyparser_crewai.multi_file_read.AnyparserBaseTool._parse_sync")
    def test_multi_file_read_tool_run_with_default_file_paths(self, mock_parse_sync):
        """Test using default file_paths when no arguments are provided"""
        mock_parse_sync.return_value = "Default files content"
        tool = MultiFileReadTool(
            file_paths=["/default/file1.pdf", "/default/file2.docx"]
        )
        result = tool._run()
        mock_parse_sync.assert_called_once_with(
            ["/default/file1.pdf", "/default/file2.docx"]
        )
        assert result == "Default files content"
