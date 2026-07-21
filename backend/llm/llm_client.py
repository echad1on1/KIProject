import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


client = OpenAI(
    api_key=os.getenv("SAIA_API_KEY"),
    base_url=os.getenv("SAIA_BASE_URL")
)


def call_llm(prompt):

    response = client.chat.completions.create(
        model=os.getenv("SAIA_MODEL"),
        messages=[
            {
                "role": "system",
                "content": "You are an expert Python developer that generates pytest unit tests."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    return response.choices[0].message.content