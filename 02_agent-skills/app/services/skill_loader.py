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


# 스킬 데이터 불러오기 위한 유틸함수
def parse_skill(path: Path) -> Skill:
    """SKILL.md 하나를 읽어 Skill로 만든다."""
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



class SkillLoader:
    def __init__(self, skills_dir: Path):
        self.skills = scan_skills(skills_dir)   # 만들 때 한 번만 읽어 둠

    def build_catalog(self) -> str:
        lines = []
        for skill in self.skills.values():
            lines.append(f"- {skill.name}: {skill.description}")
    
        return '\n'.join(lines)

    def load_skill(self, name: str) -> str:
        """모델이 고른 스킬의 본문을 돌려준다."""
        # name에 해당하는 skill의 본문을 반환
        if name not in self.skills:
            return f"'{name}' 스킬은 없습니다. 사용 가능한 스킬: {', '.join(self.skills)}"

        skill = self.skills[name]
        return skill.body.strip()

    def read_reference(self, name: str, relative_path: str) -> str:
        """스킬 폴더 안의 참고 문서를 읽어 돌려준다."""
        if name not in self.skills:
            return f"'{name}' 스킬은 없습니다. 사용 가능한 스킬: {', '.join(self.skills)}"

        # 2. 실제 경로 구하기
        skill_dir = self.skills[name].path.resolve()
        file_path = (skill_dir / relative_path).resolve()

        # 3. file_path가 skill_dir 밖이면 안내 문장
        if not file_path.is_relative_to(skill_dir):
            return f"'{relative_path}'는 스킬 폴더 밖이라 읽을 수 없습니다. 스킬 폴더 안의 경로만 사용하세요."

        # 4. 파일이 없으면 안내 문장
        if not file_path.is_file():
            return f"'{relative_path}' 파일이 없습니다. SKILL.md에 적힌 경로를 확인하세요."

        # 5.파일 내용 돌려주기
        reference = file_path.read_text(encoding="utf-8")

        return reference

