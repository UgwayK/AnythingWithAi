"""실행: uv run python -m app.main"""

from pathlib import Path
from app.services.skill_loader import SkillLoader
from app.services.debate_agent import DebateAgent

SKILLS_DIR = Path(__file__).resolve().parent / "skills"


def talk(agent: DebateAgent, message: str) -> None:
    """사용자 발언과 에이전트의 답변을 함께 출력한다."""
    print(f"[나] {message}")
    print(f"[에이전트] {agent.reply(message)}\n")


def main() -> None:
    agent = DebateAgent(SkillLoader(SKILLS_DIR))
    
    # 테스트 예시: 보고 싶은 것만 주석을 풀어 실행한다.
    # 괄호 안은 기대하는 스킬이다. 모델이 고르므로 매번 똑같지는 않다.

    # 1) 무례 + 논리 오류 (rude-response + fallacy-response)
    # talk(agent, "등산 다니는 사람들 다 꼰대임ㅋㅋ 우리 부장도 등산 다니거든")
    # talk(agent, "고양이 키우는 애들은 다 사회성 없음ㅋㅋ 내 주변 집사 둘 다 친구 없거든")

    # 2) 무례만 (rude-response)
    # talk(agent, "뭔 개소리야 ㅋㅋ 꺼져")

    # 3) 논리 오류만 (fallacy-response)
    # talk(agent, "내 친구 셋이 재택하더니 다 게을러졌음. 재택은 생산성 떨어뜨림")
    # talk(agent, "야근 한 번 허용하면 결국 매일 밤새는 회사 되는 거임")

    # 4) 평범한 의견 (스킬 없음)
    # talk(agent, "나는 여름보다 겨울이 좋음. 추운 건 껴입으면 되니까")

    # 5) 이어지는 대화: 두 줄을 함께 푼다 (첫 발언은 fallacy-response, 두 번째에서 rude-response 추가)
    # talk(agent, "내 친구 셋이 재택하더니 다 게을러졌음. 재택은 생산성 떨어뜨림")
    # talk(agent, "재택하는 애들은 그냥 놀고 싶은 거지ㅋㅋ 우리 팀 막내도 재택 때 연락 안 됐음")

    talk(agent, "개소리하지 말고 부먹이 최고 임")
        


if __name__ == "__main__":
    main()
