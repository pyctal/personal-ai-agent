import argparse
import os

from dotenv import load_dotenv
from openai import OpenAI


def main():
    load_dotenv()

    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("API key not found")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    parser = argparse.ArgumentParser(
        description="A command-line AI agent the interacts using OpenRouter"
    )
    parser.add_argument(
        "user_prompt", type=str, help="User provided prompt for the agent"
    )
    args = parser.parse_args()

    response = client.chat.completions.create(
        model="openrouter/free",
        messages=[
            {
                "role": "user",
                "content": args.user_prompt,
            }
        ],
    )

    if not response.usage:
        raise RuntimeError("API request failed")

    print(
        f"Prompt tokens: {response.usage.prompt_tokens}\n"
        f"Response tokens: {response.usage.completion_tokens}"
    )
    print(response.choices[0].message.content)


if __name__ == "__main__":
    main()
