import pytest
from unittest.mock import patch, MagicMock
from ingestion import read_cheatsheet_file


def test_read_cheatsheet_missing_env():
    with patch("os.getenv", return_value=None):
        with pytest.raises(ValueError, match="Missing DEUTSCH_GRAMMAR_CHEAT_SHEET env variable"):
            read_cheatsheet_file()


@patch("ingestion.urlopen")
@patch("os.getenv", return_value="http://fake-url.com/sheet.md")
def test_read_cheatsheet_success(_, mock_urlopen):

    mock_response = MagicMock()
    mock_response.read.return_value = b"""
---
layout: post
title: title
---
content
    """

    mock_response.__enter__.return_value = mock_response
    mock_urlopen.return_value = mock_response

    result = read_cheatsheet_file()

    # Assertions
    assert result["content"] == "content"
    assert result["title"] == "title"
    mock_urlopen.assert_called_once_with("http://fake-url.com/sheet.md")
