import os

schema_get_files_info = {
    "type": "function",
    "function": {
        "name": "get_files_info",
        "description": "Lists files in a specified directory relative to the working directory, providing file size and directory status",
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Directory path to list files from, relative to the working directory (default is the working directory itself)",
                },
            },
        },
    },
}


def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        absolute_path = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(absolute_path, directory))

        is_valid_target_dir = (
            os.path.commonpath([absolute_path, target_dir]) == absolute_path
        )
        if not is_valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        item_names = os.listdir(target_dir)
        formatted_lines = []
        for name in item_names:
            item_path = os.path.join(target_dir, name)
            file_size = os.path.getsize(item_path)
            is_dir = os.path.isdir(item_path)
            formatted_lines.append(f"- {name}: file_size={file_size}, is_dir={is_dir}")

        return "\n".join(formatted_lines)

    except Exception as e:
        return f"Error: reading file information {e}"
