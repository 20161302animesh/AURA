import re
from pathlib import Path

NAME_PATTERN = re.compile(r"^[A-Za-z0-9_-]+$")


def validate_name(name: str) -> str:
    if not isinstance(name, str) or not NAME_PATTERN.fullmatch(name):
        raise ValueError(f"Invalid name: {name}")

    return name

def validate_file_path(file_path: str | Path) -> Path:
    if not isinstance(file_path, (str, Path)):
        raise TypeError("file_path must be a string or Path object")

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"Path does not exist: {file_path}")

    if not file_path.is_file():
        raise IsADirectoryError(
            f"Expected a file, got a directory or non-file: {file_path}"
        )

    return file_path

def validate_directory_path(directory_path: str | Path) -> Path:
    if not isinstance(directory_path, (str, Path)):
        raise TypeError("file_path must be a string or Path object")

    directory_path = Path(directory_path)
    
    if not directory_path.exists():
        raise FileNotFoundError(
            f"Directory does not exist: {directory_path}"
        )

    if not directory_path.is_dir():
        raise NotADirectoryError(
            f"Expected a directory, got a file: {directory_path}"
        )

    return directory_path

