# 03. MCP (Model Context Protocol)

에이전트(클라이언트)가 외부 도구와 데이터(서버)에 연결하는 **표준 프로토콜**입니다.

## 핵심 개념
- **Host / Client / Server** 구조
- 서버가 제공하는 것: **Tools**(실행), **Resources**(읽기 데이터), **Prompts**(템플릿)
- 전송 방식: stdio(로컬) / HTTP(원격)

## 스킬과의 차이
| | Skills | MCP |
|---|---|---|
| 본질 | 방법과 절차 (지식) | 연결과 실행 (능력) |
| 형태 | 문서와 스크립트 | 실행 중인 서버 |

## 학습 체크리스트
- [ ] MCP 공식 문서 개요 읽기: https://modelcontextprotocol.io
- [ ] 아주 간단한 MCP 서버 만들기 (tool 1개)
- [ ] Jev 호출을 MCP tool로 감싸기 (`jev_choice`, `jev_score` 등)
- [ ] 에이전트(Claude Code 등)에 연결해 실제로 호출해 보기
