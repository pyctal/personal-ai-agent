# Personal AI Agent

A command-line interface (CLI) tool that acts as an autonomous AI agent capable of navigating your filesystem, modifying code, and executing scripts. Powered by the `openrouter/free` model via the OpenAI SDK, the agent takes natural language coding tasks and iterates using built-in tools until the task is resolved or it hits its 20-iteration limit.

For safety, the agent is hardcoded to operate exclusively within the `./calculator` sandbox directory.

## Available Tools

The agent uses a custom tool-calling loop equipped with several built-in functions located in the `functions/` directory:

- **Scan Directory (`get_files_info.py`)**: Lists files in a specified directory alongside their file sizes and directory status.

- **Read File (`get_file_content.py`)**: Retrieves the content of a specific file, truncating the output if it exceeds the 10,000 character limit defined in your configuration.

- **Write File (`write_file.py`)**: Writes or overwrites text content to a specified file, automatically creating any necessary parent directories.

- **Run Python Script (`run_python_file.py`)**: Executes a local `.py` script with optional command-line arguments, capturing both standard output (STDOUT) and standard error (STDERR) with a 30-second timeout.

## Prerequisites

To run this project, you will need:

- **Python 3.13 or higher**, as specified in the `.python-version` and `pyproject.toml` files.

- **The `uv` package manager** for dependency resolution.

- **An OpenRouter API Key** to power the agent's LLM requests.

## Setup Instructions

1. **Clone the repository** and navigate to the project's root directory.
2. **Install dependencies** using `uv`. This will ensure your environment safely installs the required `openai` and `python-dotenv` packages based on the `uv.lock` file:

```bash
uv sync
```

3. **Activate the virtual environment** that `uv` just created:

- On macOS/Linux: `source .venv/bin/activate`
- On Windows: `.venv\Scripts\activate`

4. **Configure your API Key**:
   Create or open the `.env` file in the root directory and insert your OpenRouter API key:

```env
OPENROUTER_API_KEY="your_api_key_here"
```

(Note: Core operational settings, like `MAX_CHARS` and `MAX_ITERATIONS`, are handled separately in `config.py`.)

## Usage

You interact with the agent directly through the CLI by passing your coding task as a string argument.

Example:

```bash
python main.py "fix my calculator app, it's not starting correctly"
```

**Verbose Mode:**
If you want to see the agent's thought process, token usage, and the exact function arguments it is passing in real-time, append the `--verbose` flag:

```bash
python main.py "fix my calculator app" --verbose
```

## Project Structure

- `main.py`: The core entry point that parses CLI arguments and handles the agentic loop.

- `config.py`: Stores constants like the maximum iteration limit and file read length.

- `prompts.py`: Contains the system instructions that dictate the agent's planning behavior.

- `call_function.py`: The routing logic that maps the LLM's tool requests to your Python functions and locks the working directory to `./calculator`.

- `functions/`: The directory housing all the executable capabilities.

- `calculator/`: A sample workspace containing a basic CLI calculator application with tests. This is the dedicated sandbox where the agent operates.

## Testing

The project includes standard Python scripts to verify that the agent's tools work correctly. You can run these directly from the root directory using the standard Python command rather than a framework like `pytest`:

```bash
python test_get_file_content.py
python test_run_python_file.py
python test_get_files_info.py
python test_write_file.py
```

To verify the calculator app itself, you can run its included `unittest` suite:

```bash
python calculator/tests.py
```
