"""실행: uv run python -m app.main"""

from pathlib import Path
from app.services.skill_loader import build_catalog, scan_skills, parse_skill

SKILLS_DIR = Path(__file__).resolve().parent / "skills"


def main() -> None:
    skill = parse_skill(SKILLS_DIR / "fallacy-response" / "SKILL.md")
    print("--parse_skill--")
    print(skill.name)
    print(skill.description)
    print(skill.body[:100],end='\n\n')   # 본문은 앞부분만

    print("--scan_skills--")
    skills = scan_skills(SKILLS_DIR)
    print(list(skills),end='\n\n')


    print("--build_catalog--")
    print(build_catalog(skills),end='\n\n')

if __name__ == "__main__":
    main()
