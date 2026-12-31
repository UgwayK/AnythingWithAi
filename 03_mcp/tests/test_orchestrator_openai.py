"""OpenAI 버전 테스트. 진짜 OpenAI 대신 정해 둔 응답을 돌려주어 API 키가 필요 없다."""

import asyncio
import json

import httpx2
from mcp import Client
from mcp.server import MCPServer
from openai import AsyncOpenAI

from agent.orchestrator_openai import OpenAIOrchestrator
from agent.skill_loader import SkillLoader


def get_today_fortune(gender: str) -> str:
    """가짜 운세"""
    return f"{gender} 운세"


def completion(finish_reason: str, content: str | None = None, calls: list[tuple[str, str]] = ()) -> dict:
    """OpenAI 응답 모양. calls는 (도구 이름, 입력값 JSON 문자열) 목록이다."""
    message = {"role": "assistant", "content": content}
    if calls:
        message["tool_calls"] = [
            {"id": f"call_{i}", "type": "function", "function": {"name": name, "arguments": arguments}}
            for i, (name, arguments) in enumerate(calls)
        ]
    choice = {"index": 0, "finish_reason": finish_reason, "message": message}
    return {"id": "x", "object": "chat.completion", "created": 0, "model": "fake", "choices": [choice]}


def talk(tmp_path, responses: list[dict]) -> tuple[str, list[dict]]:
    """정해 둔 응답으로 대화하고, (답변, OpenAI에 보낸 요청들)을 돌려준다."""
    (tmp_path / "kind").mkdir()
    (tmp_path / "kind" / "SKILL.md").write_text("---\nname: kind\ndescription: 친절\n---\n친절하게", encoding="utf-8")
    requests = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        requests.append(json.loads(request.content))
        return httpx2.Response(200, json=responses[len(requests) - 1])

    server = MCPServer("fake")
    server.add_tool(get_today_fortune)

    async def run():
        model = AsyncOpenAI(api_key="fake", http_client=httpx2.AsyncClient(transport=httpx2.MockTransport(handler)))
        async with Client(server) as client:
            agent = OpenAIOrchestrator(client, SkillLoader(tmp_path), model)
            await agent.load_mcp_tools()
            return await agent.reply("운세 알려줘")
    return asyncio.run(run()), requests


def test_skill_and_mcp_tools_run_together(tmp_path):
    calls = [("load_skill", '{"name": "kind"}'), ("get_today_fortune", '{"gender": "여성"}')]
    answer, requests = talk(tmp_path, [completion("tool_calls", calls=calls), completion("stop", "끝")])

    assert answer == "끝"
    assert requests[0]["messages"][0]["role"] == "system"
    assert [tool["function"]["name"] for tool in requests[0]["tools"]] == ["load_skill", "read_reference", "get_today_fortune"]
    assert "gender" in requests[0]["tools"][2]["function"]["parameters"]["properties"]
    assert requests[1]["messages"][-2:] == [
        {"role": "tool", "tool_call_id": "call_0", "content": "친절하게"},
        {"role": "tool", "tool_call_id": "call_1", "content": "여성 운세"},
    ]


def test_failures_are_told_to_model(tmp_path):
    calls = [("get_today_fortune", "{깨진 JSON"), ("get_today_fortune", "{}"), ("delete_file", "{}")]
    _, requests = talk(tmp_path, [completion("tool_calls", calls=calls), completion("stop", "끝")])
    assert all(message["content"].startswith("[실패]") for message in requests[1]["messages"][-3:])
