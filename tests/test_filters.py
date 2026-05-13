"""Tests for the filtering engine."""

from datetime import datetime

from logparser.filters import FilterEngine


def test_filter_by_level():
    events = [
        {"level": "Error", "message": "fail"},
        {"level": "Information", "message": "ok"},
    ]
    fe = FilterEngine().by_level(["Error"])
    result = fe.apply(events)
    assert len(result) == 1
    assert result[0]["level"] == "Error"


def test_filter_by_keyword():
    events = [
        {"message": "disk full"},
        {"message": "all good"},
    ]
    fe = FilterEngine().by_keyword("disk")
    result = fe.apply(events)
    assert len(result) == 1
    assert "disk" in result[0]["message"]
