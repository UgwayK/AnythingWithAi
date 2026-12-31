"""MCP 서버: 도구를 등록하고 서버를 켠다. 도구의 내용은 tools/에 있다.

실행: uv run python server.py  → http://localhost:8000/mcp 에서 요청을 기다린다 (끄기: Ctrl+C)
"""

from mcp.server import MCPServer
from mcp.types import ToolAnnotations

from tools.fortune import get_today_fortune

# [기본 형태] MCP 서버
#   mcp = MCPServer("서버 이름")   # 1) 서버를 만든다
#   mcp.add_tool(함수)             # 2) 함수를 도구로 등록한다
#   mcp.run()                      # 3) 서버를 켠다
mcp = MCPServer("fortune")

# 도구가 한 파일에 있을 때는 함수 위에 @mcp.tool()을 붙여도 똑같이 등록된다
# read_only_hint=True: 데이터를 바꾸지 않는 도구라는 표시 (힌트일 뿐, 막아 주지는 않는다)
mcp.add_tool(get_today_fortune, annotations=ToolAnnotations(read_only_hint=True))


if __name__ == "__main__":
    # [기본 형태] 서버를 켜는 방법
    #   mcp.run()                                                          # stdio: 에이전트가 켜고 끈다
    #   mcp.run(transport="streamable-http", host="주소", port=번호)         # HTTP: 따로 켜 두고 주소로 접속한다
    #
    # 127.0.0.1은 내 컴퓨터에서만 접속할 수 있다. 인증이 없으므로 0.0.0.0으로 바꿔 밖에 열지 않는다
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8000)

    # [이전 방식] stdio: 되돌리려면 위 줄을 지우고 아래 주석을 푼다. agent/main.py도 함께 바꾼다
    # mcp.run()
