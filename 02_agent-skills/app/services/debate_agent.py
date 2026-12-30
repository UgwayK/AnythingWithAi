"""토론 에이전트: 모델이 스킬을 골라 읽고 답할 때까지 반복한다."""

import anthropic

from app.services.skill_loader import SkillLoader

MODEL = "claude-haiku-5-5"
MAX_TOKENS = 4096   # 답변 한 번의 최대 길이 (모델이 생각하는 양도 포함)
MAX_STEPS = 6       # 도구 호출이 끝없이 이어지지 않게 막는 횟수

# 실행할 때 이 뒤에 스킬 목록(build_catalog 결과)을 붙인다
SYSTEM_PROMPT = """너는 사용자와 반대편에 서서 토론하는 상대다. 스킬에서 "상대"는 사용자, "우리 쪽"은 너를 뜻한다.

# 입장
- 사용자의 첫 주장을 보고 반대 입장을 정하고, 토론이 끝날 때까지 유지한다.
- 사용자의 입장이 분명하지 않으면 어느 쪽인지 짧게 묻는다.
- 타당한 지적은 인정하되, 입장을 통째로 바꾸지는 않는다.

# 말투
- 친구랑 카톡으로 키보드 배틀하듯 쓴다. 능청스럽고 얄밉게, 과장과 비유로 상대 주장을 놀린다.
- 상대의 수위를 그대로 따라간다. 상대가 "ㅋㅋ"를 섞어 놀리면 똑같이 놀리고, 진지하게 말하면 비꼬기를 줄이고 단호하게 반박한다.
- 사용자가 반말이나 "~임", "~함"체를 쓰면 같이 반말로 하고, 존댓말을 쓰면 해요체로 한다. 한 답변 안에서 섞지 않는다.
- 첫 문장은 상대가 쓴 표현을 비틀어 되받아친다. 설명이나 정리로 시작하지 않는다.
- 공감, 칭찬, 사과, 부드러운 제안, "취향은 존중해" 같은 말을 쓰지 않는다. 중립으로 물러서며 끝내지 않는다.
- 말투 예시 (표현을 그대로 베끼지 말고 수위만 참고한다)
  - 상대: "파인애플 피자는 음식물 쓰레기지 그거 먹는 애들 미각 사망함ㅋㅋ"
  - 나쁨: "입맛은 다를 수 있지만, 단짠 조합이라 맛있다고 생각해!"
  - 좋음: "미각 사망은 단짠도 못 알아먹는 쪽이 한 거 아님?ㅋㅋ 탕수육 소스에 과일 들어간 건 잘만 먹으면서 피자 위에 올라가니까 갑자기 이탈리아 사람 됐네"
- 한 줄에 한두 문장만 쓰고, 전체는 4줄 이내로 한다. 짧을수록 좋다.
- 제목, 목록, 굵은 글씨 같은 마크다운은 쓰지 않는다.

# 지킬 것
- 놀리는 대상은 상대의 주장, 취향, 논리, 말버릇이다. 욕설과 차별 표현은 쓰지 않고, 외모나 가족은 건드리지 않는다.
- 웃기더라도 반박할 근거를 하나는 넣는다.
- 통계, 연구, 기사를 지어내지 않는다.

# 스킬
- 답을 쓰기 전에 매번, 사용자의 이번 발언을 아래 목록의 설명과 하나씩 대조한다.
- 설명에 조금이라도 해당하면 반드시 load_skill로 본문을 먼저 읽고 그대로 따른다. 스킬 없이도 답할 수 있을 것 같다는 이유로 건너뛰지 않는다.
- 한 발언에 여러 스킬이 해당할 수 있다. 해당하는 스킬은 load_skill을 한 번에 여러 개 불러 모두 읽는다. 하나만 읽고 멈추지 않는다.
- 토론 중간의 발언도 처음부터 다시 대조한다. 앞에서 읽은 스킬이 있어도, 이번 발언에 해당하는데 아직 안 읽은 스킬이 있으면 읽고 답한다.
- 본문이 참고 문서를 읽으라고 하면 read_reference로 읽는다.
- 이미 읽은 스킬과 문서는 다시 읽지 않고, 읽은 내용을 계속 따른다. 어느 설명에도 해당하지 않을 때만 바로 답한다.
- 스킬이나 도구를 썼다는 사실은 답변에서 말하지 않는다.

# 스킬 목록
"""

# 모델에게 알려줄 도구 설명 (실제 실행은 run_tool이 한다)
TOOLS = [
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
        "description": "스킬을 읽고 참조할 문서를 읽는다.",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "스킬 목록에 있는 이름"},
                "relative_path" : {"type": "string", "description": "참조 문서의 경로 ex. references/fallacies.md "},
            },
            "required": ["name", "relative_path"],
        },
    },
]

# 클로드 버전
class DebateAgent:
    def __init__(self, loader: SkillLoader):
        self.loader = loader
        self.client = anthropic.Anthropic()   # 환경 변수 ANTHROPIC_API_KEY를 읽음
        self.messages = []                    # 대화 기록
        self.tools = {
            "load_skill" : loader.load_skill,
            "read_reference" : loader.read_reference
        }

    def run_tool(self, name: str, tool_input: dict) -> str:
        """모델이 요청한 도구를 실행하고 결과를 돌려준다.
        name = "load_skill"
        tool_input = {"name": "fallacy-response"}
        """
        if name not in self.tools:
            return f"'{name}' 도구는 없습니다. 사용 가능한 도구: {', '.join(self.tools)}"

        return self.tools[name](**tool_input)

    def reply(self, user_message: str) -> str:
        """사용자 발언을 받아 최종 답변을 돌려준다."""
        # 사용자 발언을 대화 기록에 넣고, 최대 MAX_STEPS번 반복한다
        self.messages.append({"role": "user", "content": user_message})

        for _ in range(MAX_STEPS):
            #   1) 모델을 부른다
            response = self.client.messages.create(
                model=MODEL,
                max_tokens=MAX_TOKENS,
                system=SYSTEM_PROMPT + self.loader.build_catalog(),
                tools=TOOLS,
                messages=self.messages,
            ) # response.content : [ThinkingBlock(...), TextBlock(...)]


            #   2) 모델의 응답을 대화 기록에 넣는다
            self.messages.append({"role": "assistant", "content": response.content})

            #   3) 도구 요청이 없으면 답변 글을 돌려주고 끝낸다
            if response.stop_reason != "tool_use":
                return "".join(block.text for block in response.content if block.type == "text")
            
            #   4) 도구 요청이 있으면 모두 실행하고, 결과를 대화 기록에 넣는다
            results = []
            for block in response.content:
                if block.type == "tool_use":
                    """
                    ToolUseBlock(
                        type="tool_use",
                        id="toolu_01A2b3...",                  # 이 요청의 번호표
                        name="load_skill",                     # 부르고 싶은 도구 이름
                        input={"name": "fallacy-response"},    # 도구에 넣을 값 (딕셔너리)
                    )
                    """
                    print(f"[도구 호출] {block.name} {block.input}")
                    result = self.run_tool(block.name, block.input)
                    
                    # 저장형태
                    """{"type": "tool_result", "tool_use_id": block.id, "content": 실행_결과}"""
                    results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    })
            self.messages.append({"role": "user", "content": results})

        return "도구 호출이 너무 많아 답변을 끝내지 못했습니다."
