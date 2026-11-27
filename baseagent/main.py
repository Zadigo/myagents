import asyncio
import json
from collections.abc import Sequence

import aiofiles
from models import Question
from openai import AsyncOpenAI
from openai.types.chat import (
    ChatCompletion,
    ChatCompletionMessage,
    ChatCompletionMessageParam,
)
from simplecron.base import default_scheduler
from simplecron.context import Context
from tools import tool_manager
from utils import API_KEY, BASE_URL, SYSTEM_PROMPT, WORKSPACE

LLM_CLIENT = AsyncOpenAI(base_url=BASE_URL, api_key=API_KEY)

MODEL_NAME: str = "deepseek-flash"


async def check_questions(context: Context, *args, **kwargs) -> Sequence[Question]:
    async with aiofiles.open(WORKSPACE / "test_questions.json") as f:
        content = await f.read()
        json_data = json.loads(content)
        questions = [Question(**item) for item in json_data]

    return list(filter(lambda x: not x.completed, questions))


async def mark_question_as_checked(question: Question, questions: Sequence[Question]):
    question.completed = True
    async with aiofiles.open(WORKSPACE / "test_questions.json", "w") as f:
        json_questions = json.dumps([q.model_dump() for q in questions])
        await f.write(json_questions)


async def check_tools(
    response: ChatCompletionMessage, messages: Sequence[ChatCompletionMessageParam]
) -> ChatCompletion:
    if response.tool_calls:
        for tool in response.tool_calls:
            func_args: dict = json.loads(tool.function.arguments)
            await tool_manager.call(tool.function.name, func_args)

            messages.append(
                {
                    "role": "tool",
                    "content": "",
                    "name": tool.function.name,
                    "tool_call_id": tool.id,
                }
            )

            # func = TOOLS.get(tool.function.name, None)

            # func_args: dict = json.loads(tool.function.arguments)
            # if func is None:
            #     return
            # await func(func_args)

        output = await LLM_CLIENT.chat.completions.create(
            model=MODEL_NAME, messages=messages
        )

        return output


async def run_model(context: Context, *args, **kwargs):
    questions = await check_questions(context)
    if not questions:
        return

    selected_question = questions[0]
    messages: Sequence[ChatCompletionMessageParam] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": selected_question.question},
    ]

    response = await LLM_CLIENT.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        tools=[],
        web_search_options={"search_context_size": "low"},
        reasoning_effort="minimal",
    )

    tool_response = await check_tools(response.choices[0].message, messages)
    print(tool_response)

    await asyncio.create_task(mark_question_as_checked(selected_question, questions))


async def main():
    default_scheduler.create_every(15).seconds.do(run_model)
    while True:
        default_scheduler.run_pending()
        await asyncio.sleep(1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Stopped")
