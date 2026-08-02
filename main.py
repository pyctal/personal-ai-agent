import argparse
import os

from dotenv import load_dotenv
from openai import OpenAI
from openai.types.chat import ChatCompletion, ChatCompletionMessageParam

from prompts import system_prompt


def main() -> None:
    parser = argparse.ArgumentParser(
        description="A command-line AI agent that interacts using OpenRouter"
    )
    parser.add_argument(
        "user_prompt",
        type=str,
        help="User provided prompt for the agent",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output",
    )
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY environment variable not found.")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    messages: list[ChatCompletionMessageParam] = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.user_prompt},
    ]
    response = generate_content(client, messages)

    if not response.usage:
        raise RuntimeError("API request failed or returned invalid response.")

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {response.usage.prompt_tokens}")
        print(f"Response tokens: {response.usage.completion_tokens}")
    print(response.choices[0].message.content)


def generate_content(
    client: OpenAI, messages: list[ChatCompletionMessageParam]
) -> ChatCompletion:
    return client.chat.completions.create(
        model="openrouter/free",
        messages=messages,
        temperature=0,
    )


if __name__ == "__main__":
    main()
