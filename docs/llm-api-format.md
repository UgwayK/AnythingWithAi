# LLM API 규격

같은 에이전트를 Claude와 OpenAI로 각각 만들어보면서 알게 된 내용입니다 :) (2026-12-30 기준)

## 흐름은 같고 형식만 다르다
도구를 쓰는 에이전트의 흐름은 어느 모델이든 같습니다.

```
모델 호출 → 도구 요청이 있나? → 실행해서 결과 전달 → 다시 호출 → 글이 나오면 끝
```

모델은 도구를 직접 실행하지 않고 **이름과 입력값으로 요청만** 합니다. 실행은 내 코드가 합니다. 이전 호출도 기억하지 못해서, 시스템 프롬프트와 대화 기록을 매번 함께 보냅니다. 다른 것은 이 내용을 적는 형식입니다.

| | Claude (Messages API) | OpenAI (Chat Completions) |
|---|---|---|
| 시스템 프롬프트 | `system=` 별도 자리 | `messages` 맨 앞에 `system` 역할로 |
| 도구 정보 | `name`, `description`, `input_schema` | `function` 안에 `name`, `description`, `parameters` |
| 응답 꺼내기 | `response.content` (블록 리스트) | `response.choices[0].message` |
| 도구 요청 확인 | `stop_reason == "tool_use"` | `finish_reason == "tool_calls"` |
| 도구 입력값 | 딕셔너리 | JSON 문자열이라 `json.loads` 필요 |
| 도구 결과 | `user` 메시지 하나에 `tool_result`로 모아서 | `tool` 메시지로 하나씩 |
| 요청과 결과 짝짓기 | `tool_use_id` | `tool_call_id` |

모델과 대화하는 코드와 도구를 실행하는 코드를 나눠 두면, 모델을 바꿀 때 대화하는 쪽만 고치면 됩니다.

## OpenAI에는 규격이 두 개 있다
- **Chat Completions**: 먼저 나온 방식입니다. 다른 회사의 서버와 도구도 많이 따라서, 흔히 "OpenAI 규격"이라고 하면 이쪽을 말합니다.
- **Responses API**: 나중에 나온 방식이고, OpenAI는 새 프로젝트에 이쪽을 권장합니다. ([Migrate to Responses](https://developers.openai.com/api/docs/guides/migrate-to-responses))

모델에 따라 Chat Completions에서는 도구를 쓸 수 없거나, 추론을 꺼야(`reasoning_effort="none"`) 쓸 수 있습니다. 모델 이름만 바꾸면 안 될 수 있으니 모델 문서를 먼저 확인해야 합니다. ([Function calling](https://developers.openai.com/api/docs/guides/function-calling))

## 폐쇄망에서는 vLLM + OpenAI 규격
인터넷이 막힌 곳에서는 공개 모델을 사내 서버에 직접 띄워서 씁니다. 이때 많이 쓰는 vLLM이 OpenAI 규격을 지원해서, OpenAI용 코드에서 **주소와 모델 이름만 바꿔** 거의 그대로 쓸 수 있습니다. ([OpenAI-Compatible Server](https://docs.vllm.ai/en/latest/serving/online_serving/openai_compatible_server/))

```python
client = OpenAI(
    base_url="http://localhost:8000/v1",   # vLLM 서버 주소
    api_key="dummy",                       # 서버에 키를 설정했다면 그 값
)
```

**도구 호출은 서버에서 켜야 합니다.** ([Tool Calling](https://docs.vllm.ai/en/latest/features/tool_calling.html))

```bash
vllm serve <모델> --enable-auto-tool-choice --tool-call-parser <파서>
```

모델마다 도구 요청을 적는 방식이 달라서, 파서가 모델이 쓴 글에서 도구 요청을 찾아 `tool_calls`로 바꿔 줍니다. 그래서 **모델에 맞는 파서**를 골라야 합니다.

| 모델 | 파서 |
|---|---|
| Qwen2.5 | `hermes` |
| Llama 3.1 | `llama3_json` |
| Mistral | `mistral` |
| gpt-oss | `openai` |

**챙길 것**
- 모델이 알아서 도구를 고르는 방식(`auto`)에서는 입력값이 형식에 맞지 않을 수 있습니다. 도구에 `strict: true`를 넣어 줄이고, 그래도 `json.loads`가 실패할 때를 대비합니다.
- 추론을 켜고 끄는 방법은 모델마다 다릅니다. `chat_template_kwargs`로 넘기는 경우가 있습니다.
- 작은 모델은 도구를 안 부르거나 잘못 고르기 쉽습니다. 꼭 필요한 내용은 코드가 미리 넣어 주는 편이 안전합니다. (직접 재 본 것은 아니고 추론입니다)
- vLLM은 Claude 형식의 주소(`/v1/messages`)도 지원합니다. ([Online Serving](https://docs.vllm.ai/en/latest/serving/online_serving/))

vLLM 부분은 문서로만 확인했고, 직접 띄워보지는 않았습니다.
