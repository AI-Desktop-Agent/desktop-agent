import asyncio
import sys
import tempfile
from pathlib import Path

if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from packages.tools.file_system import path_clarification
from packages.tools.file_system.filesystem_tool import file_system_tool


async def _run_crud_operations(file_path):
    created = await file_system_tool.ainvoke(
        {"operation": "create", "path": str(file_path)}
    )
    assert created["success"] is True
    assert file_path.is_file()

    written = await file_system_tool.ainvoke(
        {
            "operation": "write",
            "path": str(file_path),
            "content": "Hello, World!",
        }
    )
    assert written["success"] is True

    read = await file_system_tool.ainvoke(
        {"operation": "read", "path": str(file_path)}
    )
    assert read["success"] is True
    assert read["content"] == "Hello, World!"

    updated = await file_system_tool.ainvoke(
        {
            "operation": "update",
            "path": str(file_path),
            "content": "Updated content",
        }
    )
    assert updated["success"] is True

    read_updated = await file_system_tool.ainvoke(
        {"operation": "read", "path": str(file_path)}
    )
    assert read_updated["content"] == "Updated content"

    deleted = await file_system_tool.ainvoke(
        {"operation": "delete", "path": str(file_path)}
    )
    assert deleted["success"] is True
    assert not file_path.exists()


def test_file_system_crud_operations(tmp_path, monkeypatch):
    monkeypatch.setattr(path_clarification, "AVAILABLE_PATHS", (tmp_path,))
    file_path = tmp_path / "test.txt"

    asyncio.run(_run_crud_operations(file_path))


def test_file_system_rejects_path_outside_allowed_directory(tmp_path, monkeypatch):
    allowed_path = tmp_path / "allowed"
    allowed_path.mkdir()
    monkeypatch.setattr(path_clarification, "AVAILABLE_PATHS", (allowed_path,))
    outside_path = tmp_path / "outside.txt"

    result = asyncio.run(
        file_system_tool.ainvoke(
            {"operation": "create", "path": str(outside_path)}
        )
    )

    assert result["success"] is False
    assert result["status"] == "path_not_allowed"
    assert not outside_path.exists()


def test_file_system_requires_content_for_write_and_update(tmp_path, monkeypatch):
    monkeypatch.setattr(path_clarification, "AVAILABLE_PATHS", (tmp_path,))
    file_path = tmp_path / "test.txt"

    async def run_operations():
        for operation in ("write", "update"):
            result = await file_system_tool.ainvoke(
                {"operation": operation, "path": str(file_path)}
            )
            assert result["success"] is False
            assert result["status"] == "missing_content"

    asyncio.run(run_operations())


async def main():
    original_available_paths = path_clarification.AVAILABLE_PATHS
    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            allowed_path = Path(temp_dir) / "allowed"
            allowed_path.mkdir()
            path_clarification.AVAILABLE_PATHS = (allowed_path,)

            await _run_crud_operations(allowed_path / "test.txt")

            outside_path = Path(temp_dir) / "outside.txt"
            rejected = await file_system_tool.ainvoke(
                {"operation": "create", "path": str(outside_path)}
            )
            assert rejected["status"] == "path_not_allowed"
            assert not outside_path.exists()

            for operation in ("write", "update"):
                missing_content = await file_system_tool.ainvoke(
                    {"operation": operation, "path": str(allowed_path / "test.txt")}
                )
                assert missing_content["status"] == "missing_content"

            print("Filesystem checks passed.")
    finally:
        path_clarification.AVAILABLE_PATHS = original_available_paths


if __name__ == "__main__":
    asyncio.run(main())
