"""운세 도구 테스트. 네이버에 접속하지 않도록 크롤링 함수만 가짜로 바꾼다. 실행: uv run pytest"""

import asyncio

import pytest
from mcp import Client
from playwright.async_api import Error as PlaywrightError

from server import mcp
from tools import fortune

PERSON = {"gender": "남성", "birth_year": 1991, "birth_month": 1, "birth_day": 1}


def call(arguments: dict):
    """서버를 따로 띄우지 않고 같은 프로그램 안에서 연결해 도구를 부른다."""
    async def run():
        async with Client(mcp) as client:
            return await client.call_tool("get_today_fortune", arguments)
    return asyncio.run(run())


def test_returns_fortune_with_defaults(monkeypatch):
    received = []

    async def fake_crawl(*args):
        received.append(args)
        return {"total_luck": "총운 제목", "description": "총운 내용"}

    monkeypatch.setattr(fortune, "crawl_luck", fake_crawl)
    result = call(PERSON)

    assert not result.is_error
    assert result.content[0].text == "총운 제목\n총운 내용"
    assert received == [("남성", "양력", "12", 1991, 1, 1)]   # 말하지 않으면 양력, 시각 모름


def test_crawl_failure_is_reported_as_error(monkeypatch):
    async def broken_crawl(*args):
        raise PlaywrightError("화면이 바뀜")

    monkeypatch.setattr(fortune, "crawl_luck", broken_crawl)
    result = call(PERSON)

    assert result.is_error
    assert "지어내지 말고" in result.content[0].text


@pytest.mark.parametrize("wrong", [{"gender": "모름"}, {"birth_month": 13}, {"birth_time_code": "06:20"}])
def test_wrong_input_is_rejected_before_crawling(monkeypatch, wrong):
    async def must_not_run(*args):
        raise AssertionError("잘못된 입력으로 크롤링하면 안 된다")

    monkeypatch.setattr(fortune, "crawl_luck", must_not_run)
    result = call({**PERSON, **wrong})
    assert result.is_error
    assert "validation error" in result.content[0].text
