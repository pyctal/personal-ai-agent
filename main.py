import argparse
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI
from openai.types.chat import ChatCompletion

from call_function import available_functions, call_function
from config import MAX_ITERATIONS
from prompts import system_prompt


def main() -> None:
    args = parse_cli_args()
    client = create_client(load_api_key())

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.user_prompt},
    ]

    for _ in range(MAX_ITERATIONS):
        response = generate_content(client, messages)
        if not response.usage:
            raise RuntimeError("API request failed or returned invalid response.")

        if args.verbose:
            print(f"Prompt tokens: {response.usage.prompt_tokens}")
            print(f"Response tokens: {response.usage.completion_tokens}")

        message = response.choices[0].message
        messages.append(message)

        if message.tool_calls:
            result_messages = handle_tool_calls(
                message.tool_calls, verbose=args.verbose
            )
            messages.extend(result_messages)
        else:
            print(f"Final response:\n{message.content}")
            break

    else:
        print(
            "Error: Reached maximum iteration limit without receiving a final response from the model"
        )
        sys.exit(1)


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


def handle_tool_calls(tool_calls: list, verbose: bool = False) -> list[dict]:
    result_messages: list[dict] = []
    for tool_call in tool_calls:
        result_message = call_function(tool_call, verbose=verbose)
        if not result_message["content"]:
            raise RuntimeError(f"tool call failed: {tool_call.function.name}")

        result_messages.append(result_message)

        if verbose:
            print(f"-> {result_message['content']}")

    return result_messages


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


def generate_content(client: OpenAI, messages: list) -> ChatCompletion:
    return client.chat.completions.create(
        model="openrouter/free",
        messages=messages,
        tools=available_functions,
        temperature=0,
    )


if __name__ == "__main__":
    main()
