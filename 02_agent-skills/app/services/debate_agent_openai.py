"""토론 에이전트의 OpenAI 버전 (Chat Completions). debate_agent.py와 비교하기 위한 참고용.

스킬, 로더, 시스템 프롬프트는 그대로 쓰고, 모델과 주고받는 형식만 다르다.
형식 비교용이라 실제 API로는 실행해보지 않았다. 환경 변수 OPENAI_API_KEY가 필요하다.
"""

import json

from openai import OpenAI

from app.services.debate_agent import MAX_STEPS, MAX_TOKENS, SYSTEM_PROMPT
from app.services.skill_loader import SkillLoader

MODEL = "gpt-6-luna"

# [차이 1] 도구 정보를 "function" 안에 한 번 더 감싸고, input_schema 대신 parameters를 쓴다
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "load_skill",
            "description": "스킬의 본문을 읽는다. 스킬 목록에서 지금 상황에 맞는 것이 있으면 답하기 전에 부른다.",
            "strict": True,   # 입력을 아래 형식에 꼭 맞추게 한다
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "스킬 목록에 있는 이름"},
                },
                "required": ["name"],
                "additionalProperties": False,   # strict를 쓰려면 필요
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_reference",
            "description": "스킬 본문이 가리키는 참고 문서를 읽는다.",
            "strict": True,
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "스킬 목록에 있는 이름"},
                    "relative_path": {"type": "string", "description": "참고 문서의 경로. 예: references/fallacies.md"},
                },
                "required": ["name", "relative_path"],
                "additionalProperties": False,
            },
        },
    },
]


class OpenAIDebateAgent:
    def __init__(self, loader: SkillLoader):
        self.loader = loader
        self.client = OpenAI()   # 환경 변수 OPENAI_API_KEY를 읽음
        # [차이 2] 시스템 프롬프트를 별도 자리가 아니라 대화 기록 맨 앞에 넣는다
        self.messages = [
            {"role": "system", "content": SYSTEM_PROMPT + loader.build_catalog()},
        ]
        self.tools = {
            "load_skill": loader.load_skill,
            "read_reference": loader.read_reference,
        }

    def run_tool(self, name: str, tool_input: dict) -> str:
        """모델이 요청한 도구를 실행하고 결과를 돌려준다. (Claude 버전과 같음)"""
        if name not in self.tools:
            return f"'{name}' 도구는 없습니다. 사용 가능한 도구: {', '.join(self.tools)}"
        return self.tools[name](**tool_input)

    def reply(self, user_message: str) -> str:
        """사용자 발언을 받아 최종 답변을 돌려준다."""
        self.messages.append({"role": "user", "content": user_message})

        for _ in range(MAX_STEPS):
            response = self.client.chat.completions.create(
                model=MODEL,
                max_completion_tokens=MAX_TOKENS,   # Claude의 max_tokens
                reasoning_effort="none",            # 이 모델은 Chat Completions에서 도구를 쓰려면 필요
                tools=TOOLS,
                messages=self.messages,
            )

            # [차이 3] 응답이 choices 안에 들어 있고, 글과 도구 요청이 따로 나뉘어 있다
            choice = response.choices[0]
            message = choice.message
            self.messages.append(message)

            # [차이 4] stop_reason == "tool_use" 대신 finish_reason == "tool_calls"
            if choice.finish_reason != "tool_calls":
                return message.content or ""

            for call in message.tool_calls:
                print(f"[도구 호출] {call.function.name} {call.function.arguments}")
                # [차이 5] 입력값이 딕셔너리가 아니라 JSON 문자열이다
                result = self.run_tool(call.function.name, json.loads(call.function.arguments))
                # [차이 6] user가 아니라 tool 역할로, 결과마다 메시지를 하나씩 넣는다
                self.messages.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": result,
                })

        return "도구 호출이 너무 많아 답변을 끝내지 못했습니다."
