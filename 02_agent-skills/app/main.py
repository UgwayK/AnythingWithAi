"""실행: uv run python -m app.main"""

from pathlib import Path
from app.services.skill_loader import SkillLoader
from app.services.debate_agent import DebateAgent

SKILLS_DIR = Path(__file__).resolve().parent / "skills"


def main() -> None:
    agent = DebateAgent(SkillLoader(SKILLS_DIR))
    print(agent.reply("민초는 치약이지 그걸 돈 주고 사먹는 애들은 혀가 고장난 거임ㅋㅋ"))
    print(agent.reply("그래 니는 평생 민트나 먹어라"))

if __name__ == "__main__":
    main()
