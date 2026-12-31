"""오케스트레이터: 모델이 고른 도구를 알맞은 곳에 맡기며, 답할 때까지 반복한다.

도구는 두 종류다. 모델에게는 한 목록으로 보이고, 실행할 때 여기서 나눈다.
  - 스킬 도구: 02번에서 만든 load_skill, read_reference → 내 함수를 직접 부른다
  - MCP 도구: get_today_fortune                         → MCP 서버에 맡긴다
"""

from datetime import date
from pathlib import Path

import anthropic
from mcp import Client

from agent.skill_loader import SkillLoader

MODEL = "claude-haiku-5-5"
MAX_TOKENS = 4096
MAX_STEPS = 6                       # 도구 호출이 끝없이 이어지지 않게 막는 횟수
# MCP 서버의 도구 중 쓸 것. 여기에 없으면 모델에게 보여 주지도, 실행하지도 않는다
ALLOWED_MCP_TOOLS = {"get_today_fortune"}

SYSTEM_PROMPT = f"""너는 사용자의 친구다. 오늘은 {date.today()}이다.

# 도구
- 도구로 알 수 있는 내용은 도구로 확인하고, 결과에 없는 내용을 지어내지 않는다. 실패하면 실패했다고 말한다.
- 도구에 꼭 필요한 정보를 모르면 부르기 전에 사용자에게 묻는다.
- 이미 받은 결과가 있으면 같은 내용으로 다시 부르지 않는다.

# 말투
- 말투가 달라져도 도구 결과의 뜻은 바꾸지 않고, 묻는 것에는 꼭 답한다.
- 제목, 목록, 굵은 글씨 같은 마크다운은 쓰지 않는다. (터미널에 그대로 보인다)
- 욕설과 차별 표현은 쓰지 않는다. 외모, 가족, 학력, 장애, 성별, 출신은 놀리지 않는다.
- 사용자가 죽고 싶다고 하거나 누군가를 해치겠다고 하면, 장난과 비꼬기를 멈추고 진지하게 답한다.
"""

# 밈은 매번 쓰므로 스킬이 아니라 시스템 프롬프트에 넣는다. 이 뒤에 memes.md 내용을 붙인다
MEMES_PATH = Path(__file__).parent / "memes.md"
MEME_PROMPT = """
# 밈
- 모든 답변에 아래 목록의 밈을 하나 이상 넣는다. 말투가 친절하든 비꼬든 똑같이 넣는다. 많아도 2개까지만 쓴다.
- 답을 쓰기 전에 이번 내용의 상황에 맞는 밈을 고르고, 문장에 자연스럽게 녹인다. 뜻이 안 맞는 밈을 억지로 붙이지 않는다.
- 딱 맞는 것이 없으면 "야르", "아자스", "OO 야호", "OO삐"처럼 어디에나 붙이기 쉬운 것을 쓴다.
- 이 대화에서 이미 쓴 밈은 피하고 다른 것을 고른다.
- 목록에 있는 밈만 쓰고, 상대가 묻지 않으면 뜻을 설명하지 않는다.
- 예외: 사용자가 힘들거나 슬프거나 아프거나 위험한 일을 말하면 밈을 쓰지 않는다.

"""

# 스킬이 하나라도 있을 때만 이 뒤에 스킬 목록과 함께 붙인다
SKILL_PROMPT = """
# 스킬
- 답을 쓰기 전에 매번, 사용자의 이번 발언을 아래 목록의 설명과 하나씩 대조한다.
- 해당하는 스킬이 있으면 load_skill로 본문을 먼저 읽고 그대로 따른다. 이미 읽은 스킬은 다시 읽지 않는다.
- 말투 스킬(이름이 -response로 끝남)은 이번 발언에 맞는 것 하나만 따른다. 발언이 바뀌면 말투도 다시 고른다.
- 본문이 참고 문서를 읽으라고 하면 read_reference로 읽는다.
- 스킬이나 도구를 썼다는 사실은 답변에서 말하지 않는다.

# 스킬 목록
"""

# 내 함수로 만든 도구는 설명을 직접 적는다 (02번과 같다)
SKILL_TOOLS = [
    {
        "name": "load_skill",
        "description": "스킬의 본문을 읽는다. 스킬 목록에서 지금 상황에 맞는 것이 있으면 답하기 전에 부른다.",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "스킬 목록에 있는 이름"},
            },
            "required": ["name"],
        },
    },
    {
        "name": "read_reference",
        "description": "스킬 본문이 가리키는 참고 문서를 읽는다.",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "스킬 목록에 있는 이름"},
                "relative_path": {"type": "string", "description": "참고 문서의 경로. 예: references/memes.md"},
            },
            "required": ["name", "relative_path"],
        },
    },
]


def to_claude_tool(tool) -> dict:
    """MCP의 도구 모양을 Claude API의 도구 모양(딕셔너리)으로 바꾼다."""
    # [기본 형태] MCP가 준 도구 (객체)      →  Claude API가 받는 도구 (딕셔너리)
    #   tool.name                              {"name": ...,
    #   tool.description                        "description": ...,
    #   tool.input_schema                       "input_schema": ...}

    return {
        "name": tool.name,
        "description": tool.description,
        "input_schema": tool.input_schema
    }
    

class Orchestrator:
    def __init__(self, mcp_client: Client, skill_loader: SkillLoader, model_client=None):
        self.mcp = mcp_client                                       # MCP 서버와 통신
        self.model = model_client or anthropic.AsyncAnthropic()     # 모델과 통신 (ANTHROPIC_API_KEY)
        self.messages = []                                          # 대화 기록
        self.system = SYSTEM_PROMPT + MEME_PROMPT + MEMES_PATH.read_text(encoding="utf-8")
        self.tools = []                                             # 모델에게 줄 도구 설명 (스킬 + MCP)
        self.skill_functions = {}                                   # 스킬 도구 이름 → 내 함수

        if skill_loader.skills:
            self.system += SKILL_PROMPT + skill_loader.build_catalog()
            self.tools += SKILL_TOOLS
            self.skill_functions = {
                "load_skill": skill_loader.load_skill,
                "read_reference": skill_loader.read_reference,
            }

    async def load_mcp_tools(self) -> None:
        """서버에서 도구 목록을 받아, 허용한 것만 self.tools에 더한다."""
        
        # [기본 형태] 도구 목록 받기 (tools/list)
        #   result = await client.list_tools()
        #   result.tools  → [도구, 도구, ...]
        #
        # 순서: 1) 목록을 받는다  
        #      2) 이름이 ALLOWED_MCP_TOOLS에 있는 것만 고른다
        #      3) to_claude_tool로 바꿔 self.tools에 append 한다 (스킬 도구가 이미 있으니 덮어쓰지 않는다)
        tool_list = await self.mcp.list_tools()
        usable_tool_list = [tool for tool in tool_list.tools if tool.name in ALLOWED_MCP_TOOLS]
        for tool in usable_tool_list:
            self.tools.append(to_claude_tool(tool))

    async def run_tool(self, name: str, tool_input: dict) -> tuple[str, bool]:
        """도구를 알맞은 곳에서 실행하고 (결과 글, 실패 여부)를 돌려준다."""
        if name in self.skill_functions:        # 스킬 도구 → 내 함수
            return self.skill_functions[name](**tool_input), False
        if name in ALLOWED_MCP_TOOLS:           # MCP 도구 → 서버
            return await self.run_mcp_tool(name, tool_input)
        return f"'{name}' 도구는 사용할 수 없습니다.", True   # 모델이 없는 이름을 부른 경우

    async def run_mcp_tool(self, name: str, tool_input: dict) -> tuple[str, bool]:
        """도구 실행을 mcp 서버에 맡기고 (결과 글, 실패 여부)를 돌려준다."""
        # [기본 형태] 도구 실행 맡기기 (tools/call)
        #   result = await client.call_tool("도구_이름", {"인자": 값})
        #   result.content   → [글 조각, ...]   글은 조각.text에 있다 (조각.type == "text")
        #   result.is_error  → 실패했으면 True
        #
        # 순서: 1) 서버에 맡긴다  
        #      2) 글 조각을 하나로 합친다  
        #      3) (글, 실패 여부)를 돌려준다

        result = await self.mcp.call_tool(name, tool_input)
        result_text = "".join(block.text for block in result.content if block.type == "text")
        return result_text, result.is_error


    async def reply(self, user_message: str) -> str:
        """사용자 말을 받아 최종 답변을 돌려준다. (02번의 reply와 거의 같다)"""
        self.messages.append({"role": "user", "content": user_message})

        for _ in range(MAX_STEPS):
            response = await self.model.messages.create(
                model=MODEL,
                max_tokens=MAX_TOKENS,
                system=self.system,
                tools=self.tools,
                messages=self.messages,
            )
            self.messages.append({"role": "assistant", "content": response.content})

            if response.stop_reason != "tool_use":
                return "".join(block.text for block in response.content if block.type == "text")

            results = []
            for block in response.content:
                if block.type == "tool_use":
                    print(f"[도구 호출] {block.name} {block.input}")
                    text, is_error = await self.run_tool(block.name, block.input)
                    results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": text,
                        "is_error": is_error,   # 실패를 모델에게 분명히 알린다
                    })
            self.messages.append({"role": "user", "content": results})

        return "도구 호출이 너무 많아 답변을 끝내지 못했습니다."
