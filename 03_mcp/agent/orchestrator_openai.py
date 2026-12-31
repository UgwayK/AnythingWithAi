"""OpenAI 버전 오케스트레이터. Claude 버전(orchestrator.py)과 다른 곳만 다시 쓴다.

그대로 물려받는 것: 프롬프트, 밈, 스킬 함수, run_tool, run_mcp_tool  → MCP 서버에 실행을 맡기는 코드는 바뀌지 않는다
다시 쓰는 것:       도구 모양 바꾸기, 모델을 부르는 반복문              → [차이 1~6]
"""

import json

from mcp import Client
from openai import AsyncOpenAI

from agent.orchestrator import ALLOWED_MCP_TOOLS, MAX_STEPS, MAX_TOKENS, Orchestrator
from agent.skill_loader import SkillLoader

MODEL = "gpt-6-luna"


def to_openai_tool(name: str, description: str, input_schema: dict) -> dict:
    """[차이 1] 도구 설명을 function으로 한 번 감싸고, input_schema를 parameters라는 이름으로 넣는다."""
    # [기본 형태] Claude                       →  OpenAI (Chat Completions)
    #   {"name": ...,                             {"type": "function",
    #    "description": ...,                       "function": {"name": ...,
    #    "input_schema": ...}                                   "description": ...,
    #                                                           "parameters": ...}}
    #
    # strict는 켜지 않는다. 모든 인자가 필수여야 하는데, 운세 도구에는 생략할 수 있는 인자가 있다
    return {
        "type": "function",
        "function": {"name": name, "description": description, "parameters": input_schema},
    }


class OpenAIOrchestrator(Orchestrator):
    def __init__(self, mcp_client: Client, skill_loader: SkillLoader, model_client=None):
        # super().__init__: 부모(Claude 버전)의 준비 과정을 그대로 실행한다. 모델만 OpenAI로 바꿔 넣는다
        super().__init__(mcp_client, skill_loader, model_client or AsyncOpenAI())   # OPENAI_API_KEY를 읽음

        # 부모가 넣어 둔 스킬 도구는 Claude 모양이라 OpenAI 모양으로 바꾼다
        self.tools = [to_openai_tool(t["name"], t["description"], t["input_schema"]) for t in self.tools]

        # [차이 2] 시스템 프롬프트를 별도 자리가 아니라 대화 기록 맨 앞에 넣는다
        self.messages = [{"role": "system", "content": self.system}]

    async def load_mcp_tools(self) -> None:
        """서버에서 도구를 받는 방법은 같고, 바꾸는 모양만 다르다."""
        tool_list = await self.mcp.list_tools()
        for tool in tool_list.tools:
            if tool.name in ALLOWED_MCP_TOOLS:
                self.tools.append(to_openai_tool(tool.name, tool.description, tool.input_schema))

    async def reply(self, user_message: str) -> str:
        """사용자 말을 받아 최종 답변을 돌려준다."""
        self.messages.append({"role": "user", "content": user_message})

        for _ in range(MAX_STEPS):
            response = await self.model.chat.completions.create(
                model=MODEL,
                max_completion_tokens=MAX_TOKENS,   # Claude의 max_tokens
                reasoning_effort="none",            # 이 모델은 Chat Completions에서 도구를 쓰려면 필요
                tools=self.tools,
                messages=self.messages,
            )

            # [차이 3] 응답이 choices 안에 있고, 글(content)과 도구 요청(tool_calls)이 따로 나뉘어 있다
            choice = response.choices[0]
            self.messages.append(choice.message)

            # [차이 4] stop_reason == "tool_use" 대신 finish_reason == "tool_calls"
            if choice.finish_reason != "tool_calls":
                return choice.message.content or ""

            for call in choice.message.tool_calls:
                print(f"[도구 호출] {call.function.name} {call.function.arguments}")
                # [차이 5] 입력값이 딕셔너리가 아니라 JSON 문자열이다. 모델이 쓴 글이라 형식이 깨질 수도 있다
                try:
                    tool_input = json.loads(call.function.arguments)
                except json.JSONDecodeError:
                    text, is_error = "입력값이 올바른 JSON이 아닙니다. 다시 불러 주세요.", True
                else:
                    text, is_error = await self.run_tool(call.function.name, tool_input)

                # [차이 6] user가 아니라 tool 역할로, 결과마다 메시지를 하나씩 넣는다
                #          is_error 자리가 없어서 실패했다는 사실을 글로 적는다
                self.messages.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": f"[실패] {text}" if is_error else text,
                })

        return "도구 호출이 너무 많아 답변을 끝내지 못했습니다."
