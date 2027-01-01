"""Check link discovery in the Jenkins documentation collector."""

from unittest.mock import Mock, call

from data.collection import docs_crawler


def test_crawl_follows_cross_page_fragments_once(monkeypatch):
    """Section links can be the only references to a page."""
    root = docs_crawler.BASE_URL + "book/pipeline/"
    session = Mock()
    session.get.side_effect = [
        Mock(content=b"""
            <a href="#introduction">Introduction</a>
            <a href="syntax#agent">Agent</a>
            <a href="syntax#steps">Steps</a>
            <a href="https://example.org/guide#other">Elsewhere</a>
        """),
        Mock(content=b'<div class="col-lg-9">Pipeline Syntax</div>'),
    ]
    monkeypatch.setattr(docs_crawler, "create_session_with_retries", lambda: session)
    monkeypatch.setattr(docs_crawler, "visited_urls", set())
    monkeypatch.setattr(docs_crawler, "non_canonic_content_urls", set())
    monkeypatch.setattr(docs_crawler, "page_content", {})

    docs_crawler.crawl(root)

    assert session.get.call_args_list == [
        call(root, timeout=10),
        call(root + "syntax/", timeout=10),
    ]
    assert "Pipeline Syntax" in docs_crawler.page_content[root + "syntax/"]
