"""에이전트의 [채우기 1~3] 확인용 테스트. API 키도 네이버 접속도 필요 없다.

실행: uv run pytest tests/test_agent.py
하나씩 확인: uv run pytest -k fill_2
"""

import asyncio
from pathlib import Path
from types import SimpleNamespace

from mcp import Client
from mcp.server import MCPServer

from agent.orchestrator import Orchestrator, to_claude_tool
from agent.skill_loader import SkillLoader


def get_today_fortune(gender: str) -> str:
    """가짜 운세"""
    return f"{gender} 운세"


def delete_everything() -> str:
    """허용하지 않은 도구"""
    return "삭제함"


def with_agent(use, skills_dir=Path("없는_폴더")):
    """가짜 서버에 연결한 에이전트로 use(agent)를 실행한다."""
    server = MCPServer("fake")
    server.add_tool(get_today_fortune)
    server.add_tool(delete_everything)

    async def run():
        async with Client(server) as client:
            return await use(Orchestrator(client, SkillLoader(skills_dir), model_client=object()))
    return asyncio.run(run())


def test_fill_2_converts_tool():
    schema = {"type": "object", "properties": {}}
    tool = SimpleNamespace(name="이름", description="설명", input_schema=schema)
    assert to_claude_tool(tool) == {"name": "이름", "description": "설명", "input_schema": schema}


def test_fill_1_loads_only_allowed_tools():
    async def use(agent):
        await agent.load_mcp_tools()
        return [tool["name"] for tool in agent.tools]
    assert with_agent(use) == ["get_today_fortune"]


def test_fill_3_runs_tool_on_server():
    assert with_agent(lambda a: a.run_tool("get_today_fortune", {"gender": "여성"})) == ("여성 운세", False)


def test_fill_3_reports_failure():
    text, is_error = with_agent(lambda a: a.run_tool("get_today_fortune", {}))   # 필수 인자 빠짐
    assert is_error and text


def test_blocked_tool_is_not_run():
    text, is_error = with_agent(lambda a: a.run_tool("delete_everything", {}))
    assert is_error and "사용할 수 없습니다" in text


def make_skill(folder: Path) -> None:
    (folder / "kind").mkdir()
    (folder / "kind" / "SKILL.md").write_text("---\nname: kind\ndescription: 친절\n---\n친절하게 답한다", encoding="utf-8")


def test_skill_tool_runs_without_server(tmp_path):
    make_skill(tmp_path)
    assert with_agent(lambda a: a.run_tool("load_skill", {"name": "kind"}), tmp_path) == ("친절하게 답한다", False)


def test_fill_1_keeps_skill_tools(tmp_path):
    make_skill(tmp_path)

    async def use(agent):
        await agent.load_mcp_tools()
        return [tool["name"] for tool in agent.tools]
    assert with_agent(use, tmp_path) == ["load_skill", "read_reference", "get_today_fortune"]
