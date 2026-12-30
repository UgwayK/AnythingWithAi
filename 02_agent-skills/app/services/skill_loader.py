"""스킬 로더: 스킬 목록을 만들고, 모델이 고른 스킬만 읽어 준다."""

from dataclasses import dataclass
from pathlib import Path
import yaml


# 스킬 기본 포맷
@dataclass
class Skill:
    name: str
    description: str
    body: str
    path: Path  # 스킬 폴더


def parse_skill(path: Path) -> Skill:
    """SKILL.md 하나를 읽어 Skill로 만든다."""
    # TODO 1. '---' 사이의 name, description과 그 아래 본문을 나눈다
    text = path.read_text(encoding="utf-8")
    parts = text.split("---", 2)

    if len(parts) != 3:
        raise ValueError("frontmatter가 없습니다")

    skill_info = yaml.safe_load(parts[1])
    body = parts[-1]
    path = path.parent

    return Skill(
        name=skill_info["name"],
        description=skill_info["description"],
        body=body,
        path=path                      
    )


def scan_skills(skills_dir: Path) -> dict[str, Skill]:
    """스킬 폴더를 모두 읽어 {이름: Skill}로 돌려준다."""
    skills = {}
    for skill_path in skills_dir.glob("*/SKILL.md"):
        try:
            skill_data = parse_skill(skill_path)
        except ValueError as e:
            print(f"[건너뜀] {skill_path.parent.name}: {e}")
            continue
        skills[skill_data.name] = skill_data

    return skills


def build_catalog(skills: dict[str, Skill]) -> str:
    """시스템 프롬프트에 넣을 스킬 목록을 만든다.
    - fallacy-response: 토론 상대의 근거에서 결론이 ...
    - evidence-check: ... 
    """
    lines = []
    for skill in skills.values():
        lines.append(f"- {skill.name}: {skill.description}")

    return '\n'.join(lines)

def load_skill(skills: dict[str, Skill], name: str) -> str:
    """모델이 고른 스킬의 본문을 돌려준다."""
    # TODO 4. 없는 이름이 들어오면 어떻게 할지 정한다
    raise NotImplementedError


def read_reference(skills: dict[str, Skill], name: str, relative_path: str) -> str:
    """스킬 폴더 안의 참고 문서를 읽어 돌려준다."""
    # TODO 5. 스킬 폴더 밖의 파일은 읽지 못하게 막는다
    raise NotImplementedError
