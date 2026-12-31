"""운세 도구: 네이버 '오늘의 운세'에서 총운을 읽어 온다.

원본: https://github.com/cjkim97/my_n8n_tools (src/crawl_today_luck.py)

[경고] 공격 용도로 절대 사용하지 말 것.
개인 학습용 예제다. 반복·대량 요청, 서비스 방해, 차단 우회, 데이터 대량 수집과 재배포, 상업적 이용에 쓰지 않는다.
네이버의 허락을 받은 코드가 아니며, 사용에 따른 책임은 사용자에게 있다.
"""

import logging
from typing import Annotated, Literal

from mcp.server.mcpserver.exceptions import ToolError
from playwright.async_api import Error as PlaywrightError
from playwright.async_api import async_playwright
from pydantic import Field

# print()는 stdout으로 나가 MCP 메시지와 섞인다. logging은 stderr로 나가서 안전하다
logger = logging.getLogger(__name__)

URL = "https://search.naver.com/search.naver?query=오늘의+운세"
BOX = "#fortune_birthCondition > div.tb_box"
GENDER = f"{BOX} > div.system_select_box > div.gender._togglePanelSelect"
DATE = f"{BOX} > div.pop_select_box._dateCustomSelect > div > div.mod_select_option > div"

GENDER_CODES = {"남성": "m", "여성": "f"}
BIRTH_TYPE_CODES = {"양력": "solar", "음력 평달": "lunarGeneral", "음력 윤달": "lunarLeap"}


async def crawl_luck(
    gender: str, birth_type: str, birth_time_code: str, birth_year: int, birth_month: int, birth_day: int
) -> dict:
    """네이버 운세 화면에서 조건을 차례로 고르고, 총운의 제목과 내용을 읽는다."""
    gender_code = GENDER_CODES[gender]
    birth_type_code = BIRTH_TYPE_CODES[birth_type]

    # [기본 형태] Playwright (코드로 브라우저 조작하기)
    #   async with async_playwright() as p:
    #       browser = await p.chromium.launch()        # 1) 브라우저 켜기
    #       page = await browser.new_page()            # 2) 새 탭
    #       await page.goto("주소")                     # 3) 접속
    #       await page.click("선택자")                   # 4) 클릭
    #       await page.locator("선택자").text_content()  # 5) 글 읽기
    #       await browser.close()                      # 6) 닫기
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        try:
            page = await browser.new_page()

            async def scroll_to(selector: str):
                """목록에 가려진 항목을 화면 가운데로 가져온다."""
                await page.evaluate(
                    "s => document.querySelector(s)?.scrollIntoView({behavior: 'instant', block: 'center'})", selector
                )

            logger.info("네이버 운세 페이지 접속")
            await page.goto(URL)
            await page.wait_for_timeout(5000)

            logger.info("성별 선택")
            await page.click(f"{GENDER} > div > a")
            await page.wait_for_timeout(1000)
            option = f"{GENDER} li[data-kgs-option='{gender_code}']"
            await scroll_to(option)
            await page.click(f"{option} a", force=True)

            logger.info("양력/음력 선택")
            await page.evaluate("document.querySelector('.year ._trigger')?.click()")
            option = f"li.group_item[data-kgs-option='{birth_type_code}']"
            await page.wait_for_selector(f"{option} a", state="visible")
            await page.click(f"{option} a")

            logger.info("태어난 시 선택")
            await page.evaluate("document.querySelector('.time ._trigger')?.click()")
            option = f"li.group_item[data-kgs-option='{birth_time_code}']"
            await scroll_to(option)
            await page.wait_for_selector(f"{option} a", state="visible")
            await page.click(f"{option} a")

            logger.info("생년월일 선택")
            await page.click(".select_pop._trigger")
            for column, value in enumerate([birth_year, birth_month, birth_day], start=1):
                option = f"{DATE} > div:nth-child({column}) li.item._li[data-value='{value}']"
                await scroll_to(option)
                await page.wait_for_timeout(500)
                await page.click(f"{option} a", force=True)

            logger.info("결과 읽기")
            await page.click(".img_btn._resultBtn")
            await page.wait_for_selector("dl.infor._innerPanel")
            section = page.locator("dl.infor._innerPanel").first   # 첫 번째가 오늘의 총운
            return {
                "total_luck": await section.locator("strong").text_content(),
                "description": await section.locator("p").text_content(),
            }
        finally:
            await browser.close()


# [기본 형태] 도구
#   async def 도구_이름(인자: 타입) -> str:
#       """도구 설명"""
#       return "모델에게 돌려줄 글"
#
# 서버에 등록하면 함수가 tools/list의 내용으로 바뀐다
#   함수 이름 → name,  docstring → description,  인자와 타입 → inputSchema
#
# [기본 형태] 인자에 설명 붙이기
#   인자: Annotated[타입, Field(description="모델이 읽을 설명")]
#   Literal["a", "b"] → 적힌 값 중 하나만 받는다
#   ge=1, le=12       → 1 이상 12 이하만 받는다
async def get_today_fortune(
    gender: Annotated[Literal["남성", "여성"], Field(description="성별. 모르면 사용자에게 묻는다.")],
    birth_year: Annotated[int, Field(description="태어난 연도 4자리. 모르면 사용자에게 묻는다.", ge=1900, le=2100)],
    birth_month: Annotated[int, Field(description="태어난 월", ge=1, le=12)],
    birth_day: Annotated[int, Field(description="태어난 일", ge=1, le=31)],
    birth_type: Annotated[
        Literal["양력", "음력 평달", "음력 윤달"], Field(description="생일의 달력 종류. 말하지 않으면 양력.")
    ] = "양력",
    birth_time_code: Annotated[
        Literal["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"],
        Field(
            description="태어난 시각의 코드. 0=23:30~01:29, 1=01:30~03:29, 2=03:30~05:29, 3=05:30~07:29, "
            "4=07:30~09:29, 5=09:30~11:29, 6=11:30~13:29, 7=13:30~15:29, 8=15:30~17:29, "
            "9=17:30~19:29, 10=19:30~21:29, 11=21:30~23:29, 12=모름"
        ),
    ] = "12",
) -> str:
    """네이버에서 오늘의 운세(총운)를 조회한다. 10초 넘게 걸릴 수 있다."""
    try:
        luck = await crawl_luck(gender, birth_type, birth_time_code, birth_year, birth_month, birth_day)
    except PlaywrightError as e:
        # [기본 형태] raise ToolError("모델에게 전할 이유")  → isError: true와 함께 전달된다
        logger.error("운세 조회 실패: %s", e)   # 자세한 이유는 서버 기록에만 남긴다
        raise ToolError("네이버에서 운세를 가져오지 못했습니다. 운세를 지어내지 말고 조회에 실패했다고 알리세요.") from e

    return f"{luck['total_luck']}\n{luck['description']}"
