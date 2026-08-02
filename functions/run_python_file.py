import os
import subprocess

schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Executes a Python script (.py) relative to the working directory with optional command-line arguments, returning its STDOUT and STDERR",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the Python file (.py) to execute, relative to the working directory",
                },
                "args": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional command-line arguments to pass to the Python script",
                },
            },
            "required": ["file_path"],
        },
    },
}


def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        absolute_path = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(absolute_path, file_path))

        is_valid_target_dir = (
            os.path.commonpath([absolute_path, target_file]) == absolute_path
        )
        if not is_valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file]
        if args:
            command.extend(args)

        process = subprocess.run(
            command,
            cwd=absolute_path,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        formatted_lines = []
        if process.returncode != 0:
            formatted_lines.append(f"Process exited with code {process.returncode}")
        if not process.stdout and not process.stderr:
            formatted_lines.append("No output produced")
        else:
            if process.stdout:
                formatted_lines.append(f"STDOUT: {process.stdout}")
            if process.stderr:
                formatted_lines.append(f"STDERR: {process.stderr}")

        return "\n".join(formatted_lines)
    except Exception as e:
        return f"Error: executing Python file: {e}"
