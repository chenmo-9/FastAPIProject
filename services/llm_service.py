# 验证环境快照：
# Python 3.12.x
# openai 1.x
# python-dotenv 1.x

import os


from config import DEEPSEEK_API_KEY, DEEPSEEK_MODEL

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"
)

MODEL_NAME = DEEPSEEK_MODEL


def generate_answer(messages: list) -> str:
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        stream=False
    )

    return response.choices[0].message.content