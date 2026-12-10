import requests
from src.client import fetch_pages
from unittest.mock import MagicMock
import pytest

def test_two_pages_pagination() -> None:
    max_pages = 5
    resp1 = MagicMock(status_code = 200, text = "page1", headers = {})
    resp1.links = {"next": {"url": "https://api.github.com/page2"}}

    resp2 = MagicMock(status_code = 200, text = "page2", headers = {})
    resp2.links = {}

    fake_session = MagicMock()
    fake_session.get.side_effect = [resp1, resp2]
    result = list(fetch_pages(token = "fake_token", session=fake_session, max_pages=max_pages))
    assert fake_session.get.call_count == 2
    assert len(result) == 2
    assert result == [resp1.text, resp2.text]

def test_max_pages_less_than_total_pages() -> None:
    max_pages = 2
    resp1 = MagicMock(status_code = 200, text = "page1", headers = {})
    resp1.links = {"next": {"url": "https://api.github.com/page2"}}

    resp2 = MagicMock(status_code = 200, text = "page2", headers = {})
    resp2.links = {"next": {"url": "https://api.github.com/page3"}}

    resp3 = MagicMock(status_code = 200, text = "page 3", headers = {})
    resp3.links = {}

    fake_session = MagicMock()
    fake_session.get.side_effect = [resp1, resp2, resp3] 
    result = list(fetch_pages(token = "fake_token", max_pages=max_pages, session=fake_session))
    assert len(result)==2
    assert fake_session.get.call_count == 2
    assert result == [resp1.text, resp2.text]
    
@pytest.mark.parametrize("max_pages",
    [
        -1,
        0
    ])
def test_invalid_max_pages(max_pages : int) -> None:
    fake_session = MagicMock()
    fake_session.get.side_effect = []
    with pytest.raises(ValueError):
        list(fetch_pages(token = "fake_token", max_pages=max_pages))
        fake_session.get.assert_not_called()

@pytest.mark.parametrize("per_page",
    [
        -1,
        0,
        101
    ])
def test_invalid_per_pages(per_page : int) -> None:
    fake_session = MagicMock()
    fake_session.get.side_effect = []
    with pytest.raises(ValueError):
        list(fetch_pages(token = "fake_token", per_page=per_page))
        fake_session.get.assert_not_called()
