from unittest.mock import AsyncMock, Mock, patch

import pytest

from anyparser_crewai.crawler import (
    AnyparserCrawlerTool,
    StrategyEnum,
    TraversalScopeEnum,
)


def test_strategy_enum():
    assert StrategyEnum.LIFO == "LIFO"
    assert StrategyEnum.FIFO == "FIFO"


def test_traversal_scope_enum():
    assert TraversalScopeEnum.SUBTREE == "subtree"
    assert TraversalScopeEnum.DOMAIN == "domain"


class TestAnyparserCrawlerTool:
    @pytest.fixture
    def crawler_tool(self):
        return AnyparserCrawlerTool()

    def test_crawler_tool_init_default(self, crawler_tool):
        assert crawler_tool.name == "anyparserbot"
        assert "Crawl websites and extract their content" in crawler_tool.description
        assert crawler_tool.model == "crawler"
        assert crawler_tool.max_depth == 2
        assert crawler_tool.max_executions == 5
        assert crawler_tool.strategy == StrategyEnum.LIFO
        assert crawler_tool.traversal_scope == TraversalScopeEnum.SUBTREE

    def test_crawler_tool_init_custom(self):
        tool = AnyparserCrawlerTool(
            name="custom_crawler_name",
            description="Custom tool description",
            max_depth=3,
            max_executions=10,
            strategy=StrategyEnum.FIFO,
            traversal_scope=TraversalScopeEnum.DOMAIN,
        )
        assert tool.max_depth == 3
        assert tool.max_executions == 10
        assert tool.strategy == StrategyEnum.FIFO
        assert tool.traversal_scope == TraversalScopeEnum.DOMAIN

    def test_crawler_tool_description_updated_name(self):
        tool = AnyparserCrawlerTool(name="custom_crawler_name")
        assert tool.name == "custom_crawler_name"
        assert "Crawl websites and extract their content" in tool.description

    def test_crawler_tool_description_updated_description(self):
        tool = AnyparserCrawlerTool(description="Custom tool description")
        assert "Custom tool description" in tool.description

    @patch("anyparser_crewai.crawler.Anyparser")
    def test_crawler_tool_run_success(self, MockAnyparser, crawler_tool):
        mock_result = Mock()
        mock_result.markdown = "Crawled content"
        # Create async mock for parse method
        mock_parse = AsyncMock(return_value=mock_result)
        MockAnyparser.return_value.parse = mock_parse
        result = crawler_tool._run("http://testurl.com")
        MockAnyparser.assert_called_once()
        assert result == "Crawled content"

    @patch("anyparser_crewai.crawler.Anyparser")
    def test_crawler_tool_run_list_result(self, MockAnyparser, crawler_tool):

        mock_result1 = Mock()
        mock_result1.markdown = "Content 1"
        mock_result2 = Mock()
        mock_result2.markdown = "Content 2"
        # Create async mock for parse method
        mock_parse = AsyncMock(return_value=[mock_result1, mock_result2])
        MockAnyparser.return_value.parse = mock_parse
        result = crawler_tool._run("http://testurl.com")
        MockAnyparser.assert_called_once()
        assert result == "Content 1\n\nContent 2"

    @patch("anyparser_crewai.crawler.Anyparser")
    def test_crawler_tool_run_error(self, MockAnyparser, crawler_tool):
        # Create async mock that raises an exception
        mock_parse = AsyncMock(side_effect=Exception("Crawling failed"))
        MockAnyparser.return_value.parse = mock_parse
        result = crawler_tool._run("http://testurl.com")
        assert "Error crawling website" in result

    @patch("anyparser_crewai.crawler.Anyparser")
    def test_crawler_tool_run_no_markdown(self, MockAnyparser, crawler_tool):
        mock_result = Mock()
        mock_result.markdown = None
        # Create async mock for parse method
        mock_parse = AsyncMock(return_value=mock_result)
        MockAnyparser.return_value.parse = mock_parse
        result = crawler_tool._run("http://testurl.com")
        MockAnyparser.assert_called_once()
        assert result == ""

    @patch("anyparser_crewai.crawler.Anyparser")
    def test_crawler_tool_run_string_result(self, MockAnyparser, crawler_tool):
        mock_result = "Raw string content"
        # Create async mock for parse method
        mock_parse = AsyncMock(return_value=mock_result)
        MockAnyparser.return_value.parse = mock_parse
        result = crawler_tool._run("http://testurl.com")
        MockAnyparser.assert_called_once()
        assert result == "Raw string content"

    @patch("asyncio.new_event_loop")  # patch asyncio directly
    @patch("asyncio.set_event_loop")  # also patch set_event_loop
    @patch("anyparser_crewai.crawler.Anyparser")
    def test_crawler_tool_run_loop_cleanup(
        self, MockAnyparser, mock_set_event_loop, mock_new_event_loop, crawler_tool
    ):
        """Test event loop cleanup"""
        mock_loop = Mock()
        mock_new_event_loop.return_value = mock_loop
        mock_result = Mock()
        mock_result.markdown = "Test content"
        mock_parse = AsyncMock(return_value=mock_result)
        MockAnyparser.return_value.parse = mock_parse

        crawler_tool._run("http://testurl.com")

        mock_loop.close.assert_called_once()
        mock_set_event_loop.assert_called_once_with(mock_loop)
