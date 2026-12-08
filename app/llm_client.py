from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()


def generate_response(prompt: str) -> str:

    response = client.responses.create(
        model="gpt-6.2-sol",
        input=prompt,
        text={
            "format": {
                "type": "json_object"
            }
        },
        store=False
    )

    return response.output_text