from pathlib import Path

from langchain_core.tools import tool

from packages.security.registry import secure_tool
from packages.tools.file_system.path_clarification import is_path_valid


ALLOWED_OPERATIONS = {
    "read": "medium",
    "write": "high",
    "delete": "destructive",
    "update": "high",
    "create": "high",
}


def _risk(args: dict) -> str:
    operation = args.get("operation")
    if not isinstance(operation, str) or operation not in ALLOWED_OPERATIONS:
        return "blocked"
    return ALLOWED_OPERATIONS[operation]


@secure_tool(risk=_risk)
@tool
async def file_system_tool(operation: str, path: str, content: str | None = None) -> dict:
    """Perform a file operation on a path within the configured directories.

    Args:
        operation (str): The operation to perform. Must be one of "read", "write", "delete", "update", or "create".
        path (str): The file system path to operate on.
        content (str | None): Content for "write" or "update" operations.

    Returns:
        dict: A dictionary containing the result of the operation.
    """
    if not isinstance(operation, str) or operation not in ALLOWED_OPERATIONS:
        return {
            "success": False,
            "status": "invalid_operation",
            "message": (
                "Operation must be one of "
                f"{', '.join(ALLOWED_OPERATIONS)}."
            ),
        }

    if not isinstance(path, str) or not path.strip():
        return {
            "success": False,
            "status": "invalid_path",
            "message": "Path must be a non-empty string.",
        }

    path_obj = Path(path)
    if not is_path_valid(path_obj, operation):
        return {
            "success": False,
            "status": "path_not_allowed",
            "message": f"Path '{path}' is outside the configured directories.",
        }

    if operation == "read":
        final = _read_file(path_obj)
    elif operation == "create":
        final = _create_file(path_obj)
    elif operation == "write":
        if content is None:
            return {
                "success": False,
                "status": "missing_content",
                "message": "Content must be provided for write operation.",
            }
        final = _write_file(path_obj, content)
    elif operation == "delete":
        final = _delete_file(path_obj)
    elif operation == "update":
        if content is None:
            return {
                "success": False,
                "status": "missing_content",
                "message": "Content must be provided for update operation.",
            }
        final = _update_file(path_obj, content)

    if final["success"]:
        result = {
            "success": True,
            "status": "success",
            "message": final["info"],
        }
        if operation == "read":
            result["content"] = final["content"]
        return result
    return {
        "success": False,
        "status": "failure",
        "message": final["info"],
    }


def _create_file(path: Path) -> dict:
    if not isinstance(path, Path):
        return {
            "success": False,
            "info": "Path must be a pathlib.Path.",
        }

    try:
        path.touch(exist_ok=False)
    except FileExistsError:
        return {
            "success": False,
            "info": f"The path already exists: {path}",
        }
    except (OSError, ValueError) as e:
        return {
            "success": False,
            "info": str(e),
        }

    return {
        "success": True,
        "info": f"The file with path {path} created successfully",
    }
    
def _write_file(path: Path, content: str) -> dict:
    """Create a file or replace the contents of an existing file."""
    if not isinstance(path, Path):
        return {
            "success": False,
            "info": "Path must be a pathlib.Path.",
        }
    if not isinstance(content, str):
        return {
            "success": False,
            "info": "Content must be a string.",
        }

    try:
        with path.open("w", encoding="utf-8") as f:
            f.write(content)
    except (OSError, ValueError) as e:
        return {
            "success": False,
            "info": str(e),
        }

    return {
        "success": True,
        "info": f"The file with path {path} written successfully",
    }
    
def _delete_file(path: Path) -> dict:
    """Delete a file or symlink without removing directories."""
    if not isinstance(path, Path):
        return {
            "success": False,
            "info": "Path must be a pathlib.Path.",
        }
    
    try:
        path.unlink()
    except FileNotFoundError:
        return {
            "success": False,
            "info": f"The file with path {path} does not exist.",
        }
    except (OSError, ValueError) as e:
        return {
            "success": False,
            "info": str(e),
        }
    
    return {
        "success": True,
        "info": f"The file with path {path} deleted successfully",
    }
    
def _update_file(path: Path, content: str) -> dict:
    """Update the contents of an existing file."""
    if not isinstance(path, Path):
        return {
            "success": False,
            "info": "Path must be a pathlib.Path.",
        }
    if not isinstance(content, str):
        return {
            "success": False,
            "info": "Content must be a string.",
        }

    if not path.exists():
        return {
            "success": False,
            "info": f"The file with path {path} does not exist.",
        }
    if not path.is_file():
        return {
            "success": False,
            "info": f"The path {path} is not a file.",
        }

    try:
        with path.open("r+", encoding="utf-8") as f:
            f.write(content)
            f.truncate()
    except (OSError, ValueError) as e:
        return {
            "success": False,
            "info": str(e),
        }

    return {
        "success": True,
        "info": f"The file with path {path} updated successfully",
    }
    
def _read_file(path: Path) -> dict:
    """Read the contents of a file."""
    if not isinstance(path, Path):
        return {
            "success": False,
            "info": "Path must be a pathlib.Path.",
        }

    if not path.exists():
        return {
            "success": False,
            "info": f"The file with path {path} does not exist.",
        }
    if not path.is_file():
        return {
            "success": False,
            "info": f"The path {path} is not a file.",
        }

    try:
        with path.open("r", encoding="utf-8") as f:
            content = f.read()
    except (OSError, ValueError) as e:
        return {
            "success": False,
            "info": str(e),
        }

    return {
        "success": True,
        "info": f"The file with path {path} read successfully",
        "content": content,
    }
