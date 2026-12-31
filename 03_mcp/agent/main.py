"""MCP 서버에 연결해 터미널에서 대화한다.

실행 (터미널 2개)
  1) uv run python server.py                          # MCP 서버를 먼저 켠다
  2) uv run --env-file .env python -m agent.main      # 에이전트 (Claude)
     uv run --env-file .env python -m agent.main openai   # 에이전트 (OpenAI)
"""

import asyncio
import os
import sys
from pathlib import Path

import httpx2   # mcp가 쓰는 HTTP 라이브러리
from mcp import Client

from agent.orchestrator import Orchestrator
from agent.orchestrator_openai import OpenAIOrchestrator
from agent.skill_loader import SkillLoader

SKILLS_DIR = Path(__file__).resolve().parent / "skills"
MCP_SERVER_URL = os.environ.get("MCP_SERVER_URL", "http://localhost:8000/mcp")   # 다른 서버를 쓰려면 .env에 적는다


async def main() -> None:
    agent_class = OpenAIOrchestrator if "openai" in sys.argv[1:] else Orchestrator

    # [기본 형태] 켜져 있는 MCP 서버에 연결하기 (HTTP)
    #   async with Client("http://주소:포트/mcp") as client:   # 블록이 끝나면 연결만 끊는다 (서버는 계속 켜져 있음)
    #       ...
    #
    # [이전 방식] stdio: 에이전트가 서버를 직접 켜고, 블록이 끝나면 끈다
    #   되돌리려면 아래 주석을 풀고 Client(MCP_SERVER_URL)을 Client(server)로 바꾼다. server.py도 mcp.run()으로 바꾼다
    #
    #   import sys
    #   from mcp import StdioServerParameters
    #   ROOT = Path(__file__).resolve().parent.parent   # 03_mcp 폴더
    #   server = StdioServerParameters(command=sys.executable, args=["server.py"], cwd=ROOT)
    #   async with Client(server) as client:
    async with Client(MCP_SERVER_URL) as client:
        agent = agent_class(client, SkillLoader(SKILLS_DIR))
        await agent.load_mcp_tools()

        print("끝내려면 빈 줄에서 Enter")
        while message := input("[나] ").strip():
            print(f"[에이전트] {await agent.reply(message)}\n")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except* httpx2.ConnectError:   # except*: 여러 오류가 묶여 올라올 때 그 안에서 골라 잡는다
        print(f"MCP 서버에 연결하지 못했습니다: {MCP_SERVER_URL}\n다른 터미널에서 먼저 켜 주세요: uv run python server.py")
