from unittest.mock import patch

import pytest
from anyparser_core.parser import AnyparserResultBase

from anyparser_crewai.base import (
    AnyparserBaseTool,
    AnyparserFormatEnum,
    AnyparserModelEnum,
    EncodingEnum,
)


class MockAnyparserPdfResult(AnyparserResultBase):
    def __init__(self, markdown):
        self.markdown = markdown


class MockAnyparserCrawlResult(AnyparserResultBase):
    def __init__(self, markdown):
        self.markdown = markdown


class MockAnyparserResultBase(AnyparserResultBase):
    def __init__(self, markdown):
        self.markdown = markdown


class ConcreteAnyparserBaseTool(AnyparserBaseTool):
    def _run(self, *args, **kwargs):
        pass


class TestAnyparserBaseTool:
    @pytest.fixture
    def base_tool(self):
        return ConcreteAnyparserBaseTool(
            name="test_tool",
            description="Test tool description",
            api_key="test_api_key",
            api_url="https://api.test.com",
            format=AnyparserFormatEnum.JSON,
            model=AnyparserModelEnum.TEXT,
            encoding=EncodingEnum.UTF8,
            image=True,
            table=True,
        )

    def test_base_tool_init(self, base_tool):
        assert base_tool.name == "test_tool"
        assert "Test tool description" in base_tool.description

    @patch("anyparser_crewai.base.AnyparserOption")
    def test_get_parser_options(self, mock_anyparser_option, base_tool):
        options = base_tool._get_parser_options()
        mock_anyparser_option.assert_called_once_with(
            api_key="test_api_key",
            api_url="https://api.test.com",
            format="json",
            model="text",
            encoding="utf-8",
            image=True,
            table=True,
        )
        assert options == mock_anyparser_option.return_value

    @patch("anyparser_crewai.base.Anyparser")
    def test_get_parser(self, mock_anyparser, base_tool):
        parser = base_tool._get_parser()
        mock_anyparser.assert_called_once_with(options=base_tool._get_parser_options())
        assert parser == mock_anyparser.return_value

    @patch("anyparser_crewai.base.Anyparser.parse")
    @pytest.mark.asyncio
    async def test_parse_async(self, mock_parse, base_tool):
        mock_parse.return_value = "parsed result"
        result = await base_tool._parse_async("test input")
        mock_parse.assert_called_once_with("test input")
        assert result == "parsed result"

    @patch("anyparser_crewai.base.Anyparser.parse")
    def test_parse_sync(self, mock_parse, base_tool):
        mock_parse.return_value = "parsed result"
        result = base_tool._parse_sync("test input")
        mock_parse.assert_called_once_with("test input")
        assert result == "parsed result"

    @patch("anyparser_crewai.base.Anyparser.parse")
    def test_parse_sync_multiple_results(self, mock_parse, base_tool):
        mock_parse.return_value = [
            MockAnyparserPdfResult(markdown="result 1"),
            MockAnyparserPdfResult(markdown="result 2"),
        ]
        result = base_tool._parse_sync("test input")
        assert result == "result 1\n\nresult 2"

    @patch("anyparser_crewai.base.Anyparser.parse")
    def test_parse_sync_no_markdown(self, mock_parse, base_tool):
        mock_parse.return_value = [
            MockAnyparserPdfResult(markdown=None),
            MockAnyparserPdfResult(markdown="result 2"),
        ]
        result = base_tool._parse_sync("test input")
        assert result == "result 2"
