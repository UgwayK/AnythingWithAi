"""실행: uv run python -m app.main"""

from pathlib import Path
from app.services.skill_loader import SkillLoader
from app.services.debate_agent import DebateAgent

SKILLS_DIR = Path(__file__).resolve().parent / "skills"


def main() -> None:
    agent = DebateAgent(SkillLoader(SKILLS_DIR))
    print(agent.reply("제 주변 친구 셋이 재택하고 다 게을러졌어요. 재택은 생산성 떨어뜨려요"))
    

if __name__ == "__main__":
    main()
