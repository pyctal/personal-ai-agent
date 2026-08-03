import argparse
import os

from dotenv import load_dotenv
from openai import OpenAI
from openai.types.chat import (
    ChatCompletion,
    ChatCompletionMessageParam,
    ChatCompletionMessageToolCallUnion,
)

from call_function import available_functions, call_function
from prompts import system_prompt


def main() -> None:
    args = parse_cli_args()
    client = create_client(load_api_key())

    messages: list[ChatCompletionMessageParam] = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.user_prompt},
    ]

    response = generate_content(client, messages)
    if not response.usage:
        raise RuntimeError("API request failed or returned invalid response.")

    message = response.choices[0].message
    if message.tool_calls:
        handle_tool_calls(message.tool_calls, verbose=args.verbose)

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {response.usage.prompt_tokens}")
        print(f"Response tokens: {response.usage.completion_tokens}")
    print(response.choices[0].message.content)


def parse_cli_args() -> argparse.Namespace:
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
    return parser.parse_args()


def handle_tool_calls(
    tool_calls: list[ChatCompletionMessageToolCallUnion], verbose: bool = False
) -> None:
    for tool_call in tool_calls:
        result_message = call_function(tool_call)
        if not result_message["content"]:
            raise RuntimeError("tool call failed")

        if verbose:
            print(f"-> {result_message['content']}")


def load_api_key() -> str:
    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY environment variable not set")

    return api_key


def create_client(
    api_key: str, base_url: str = "https://openrouter.ai/api/v1"
) -> OpenAI:
    return OpenAI(base_url=base_url, api_key=api_key)


def generate_content(
    client: OpenAI, messages: list[ChatCompletionMessageParam]
) -> ChatCompletion:
    return client.chat.completions.create(
        model="openrouter/free",
        messages=messages,
        tools=available_functions,
        temperature=0,
    )


if __name__ == "__main__":
    main()
